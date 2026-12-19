"""NVE reservoir statistics (magasinstatistikk).

Weekly reservoir filling per area, plus min/median/max per ISO week over the last
twenty years. Open API, no key: https://biapi.nve.no/magasinstatistikk/swagger/index.html

Storage:
- ``data/raw/nve/*.parquet``: append-only log of rows exactly as the API returned them,
  plus ``fetched_at`` (UTC). A row is only appended if it is new or its values changed,
  so earlier rows are never modified and revisions by NVE stay visible.
- ``data/processed/nve_reservoir.parquet``: latest value per area and week, with
  English column names, readable area codes and the weekly min/median/max joined in.

Run ``uv run python -m ingest.nve`` to fetch and update both.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import httpx
import polars as pl

BASE_URL = "https://biapi.nve.no/magasinstatistikk/api/Magasinstatistikk"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw" / "nve"
PROCESSED_PATH = DATA_DIR / "processed" / "nve_reservoir.parquet"

# Columns that identify one observation in each raw table.
FILLING_KEY = ["omrType", "omrnr", "dato_Id"]
STATS_KEY = ["omrType", "omrnr", "iso_uke"]

# Fyllingsgrad slightly above 1 occurs in the data (NO1 peaks at ~1.02), presumably
# because reservoirs can be filled a little above the registered capacity.
MAX_PLAUSIBLE_RATIO = 1.05


def _get(endpoint: str) -> list[dict]:
    response = httpx.get(f"{BASE_URL}/{endpoint}", timeout=60)
    response.raise_for_status()
    return response.json()


def fetch() -> pl.DataFrame:
    """Weekly reservoir filling for all areas since 1995, as returned by the API."""
    return pl.DataFrame(_get("HentOffentligData"))


def fetch_stats() -> pl.DataFrame:
    """Min/median/max filling per ISO week over the last 20 years, as returned by the API."""
    return pl.DataFrame(_get("HentOffentligDataMinMaxMedian"))


def append_raw(new: pl.DataFrame, path: Path, key: list[str], fetched_at: dt.datetime) -> int:
    """Append rows of ``new`` that are not already stored with identical values.

    Returns the number of rows appended. Existing rows are never changed.
    """
    new = new.with_columns(pl.lit(fetched_at).dt.replace_time_zone("UTC").alias("fetched_at"))
    if path.exists():
        old = pl.read_parquet(path)
        value_cols = [c for c in new.columns if c != "fetched_at"]
        # Compare against the most recent stored version of each key.
        latest = old.sort("fetched_at").unique(subset=key, keep="last").select(value_cols)
        to_add = new.join(latest, on=value_cols, how="anti", nulls_equal=True)
        combined = pl.concat([old, to_add], how="vertical_relaxed")
    else:
        to_add = new
        combined = new
    if to_add.height:
        path.parent.mkdir(parents=True, exist_ok=True)
        combined.write_parquet(path)
    return to_add.height


def _latest(raw: pl.DataFrame, key: list[str]) -> pl.DataFrame:
    return raw.sort("fetched_at").unique(subset=key, keep="last").drop("fetched_at")


def _area_code(omr_type: pl.Expr, omr_nr: pl.Expr) -> pl.Expr:
    """EL 2 -> NO2, NO 0 -> NO, VASS 1 -> VASS1."""
    return (
        pl.when(omr_type == "EL")
        .then(pl.lit("NO") + omr_nr.cast(pl.String))
        .when(omr_type == "NO")
        .then(pl.lit("NO"))
        .otherwise(omr_type + omr_nr.cast(pl.String))
    )


def process(filling_raw: pl.DataFrame, stats_raw: pl.DataFrame) -> pl.DataFrame:
    """Clean raw tables into one tidy table: one row per area and week."""
    filling = _latest(filling_raw, FILLING_KEY).select(
        area=_area_code(pl.col("omrType"), pl.col("omrnr")),
        area_type=pl.col("omrType"),
        # Last day (Sunday) of the ISO week the value refers to. Kept as a plain date:
        # NVE publishes weekly values, so a clock time would be false precision.
        week_end=pl.col("dato_Id").str.to_date("%Y-%m-%d"),
        iso_year=pl.col("iso_aar"),
        iso_week=pl.col("iso_uke"),
        filling_ratio=pl.col("fyllingsgrad"),
        filling_twh=pl.col("fylling_TWh"),
        capacity_twh=pl.col("kapasitet_TWh"),
    )
    stats = _latest(stats_raw, STATS_KEY).select(
        area=_area_code(pl.col("omrType"), pl.col("omrnr")),
        iso_week=pl.col("iso_uke"),
        min_ratio_20y=pl.col("minFyllingsgrad"),
        median_ratio_20y=pl.col("medianFyllingsGrad"),
        max_ratio_20y=pl.col("maxFyllingsgrad"),
    )
    return (
        filling.join(stats, on=["area", "iso_week"], how="left")
        .with_columns(
            deviation_from_median=pl.col("filling_ratio") - pl.col("median_ratio_20y"),
        )
        .sort("area", "week_end")
    )


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if the processed table looks wrong."""
    problems: list[str] = []

    expected_areas = {"NO", "NO1", "NO2", "NO3", "NO4", "NO5"}
    missing_areas = expected_areas - set(df["area"].unique())
    if missing_areas:
        problems.append(f"missing areas: {sorted(missing_areas)}")

    if df.select(pl.struct("area", "week_end").is_duplicated().any()).item():
        problems.append("duplicate (area, week_end) rows")

    gaps = (
        df.sort("week_end")
        .with_columns(step=pl.col("week_end").diff().over("area"))
        .filter(pl.col("step").is_not_null() & (pl.col("step") != dt.timedelta(days=7)))
    )
    if gaps.height:
        problems.append(f"{gaps.height} gaps in weekly series, e.g. {gaps.row(0, named=True)}")

    if df.filter(pl.col("week_end").dt.weekday() != 7).height:
        problems.append("week_end is not always a Sunday")

    ratio_cols = ["filling_ratio", "min_ratio_20y", "median_ratio_20y", "max_ratio_20y"]
    for col in ratio_cols:
        bad = df.filter(pl.col(col).is_null() | ~pl.col(col).is_between(0, MAX_PLAUSIBLE_RATIO))
        if bad.height:
            problems.append(f"{bad.height} rows with {col} missing or outside [0, 1.05]")

    if df.filter(pl.col("filling_twh") > pl.col("capacity_twh") * MAX_PLAUSIBLE_RATIO).height:
        problems.append("filling_twh exceeds capacity_twh")

    if problems:
        raise ValueError("NVE reservoir data failed validation:\n- " + "\n- ".join(problems))


def update() -> pl.DataFrame:
    """Fetch from the API, append to raw, rebuild and validate the processed table."""
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    filling_path = RAW_DIR / "filling.parquet"
    stats_path = RAW_DIR / "filling_stats.parquet"

    n_filling = append_raw(fetch(), filling_path, FILLING_KEY, fetched_at)
    n_stats = append_raw(fetch_stats(), stats_path, STATS_KEY, fetched_at)
    print(f"NVE: appended {n_filling} filling rows and {n_stats} stats rows to raw")

    processed = process(pl.read_parquet(filling_path), pl.read_parquet(stats_path))
    validate(processed)
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    processed.write_parquet(PROCESSED_PATH)
    print(f"NVE: wrote {processed.height} rows to {PROCESSED_PATH.relative_to(DATA_DIR.parent)}")
    return processed


if __name__ == "__main__":
    update()
