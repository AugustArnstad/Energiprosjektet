"""Monthly electricity generation per source in Germany, from SMARD (Bundesnetzagentur).

API: https://www.smard.de/app/chart_data/{filter}/DE/... (open, no key). One series per source,
monthly resolution, MWh. Data under CC BY 4.0, credited as «Bundesnetzagentur | SMARD.de».

Storage:
- ``data/raw/smard/generation_de.parquet``: monthly values as given, with fetch time
- ``data/processed/smard_generation_de.parquet``: month, source, gwh

    uv run python -m ingest.smard
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw, latest

BASE = "https://www.smard.de/app/chart_data/{f}/DE/"
ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "smard" / "generation_de.parquet"
PROCESSED_PATH = ROOT / "data" / "processed" / "smard_generation_de.parquet"
KEY = ["month", "filter"]

# SMARD filter id -> our source name (grouped as on the site)
FILTERS = {
    1223: "brunkull", 4069: "steinkull", 4071: "gass", 1224: "kjernekraft",
    1225: "vind", 4067: "vind", 4068: "sol", 1226: "vann", 4066: "bio",
    1228: "annet", 1227: "annet", 4070: "pumpekraft",
}  # fmt: skip


def _month_start(ts_ms: int) -> dt.date:
    """SMARD time stamps are midnight in Berlin; shift by two hours to stay in the month."""
    return (dt.datetime.fromtimestamp(ts_ms / 1000, dt.UTC) + dt.timedelta(hours=2)).date()


def fetch(client: httpx.Client, filter_id: int) -> pl.DataFrame:
    base = BASE.format(f=filter_id)
    index = client.get(base + "index_month.json")
    index.raise_for_status()
    parts = []
    for ts in index.json()["timestamps"]:
        r = client.get(base + f"{filter_id}_DE_month_{ts}.json")
        r.raise_for_status()
        series = [(s, v) for s, v in r.json()["series"] if v is not None]
        parts.append(
            pl.DataFrame(
                {"month": [_month_start(s) for s, _ in series], "filter": filter_id,
                 "mwh": [float(v) for _, v in series]},
                schema={"month": pl.Date, "filter": pl.Int64, "mwh": pl.Float64},
            )
        )  # fmt: skip
    return pl.concat(parts)


def process(raw: pl.DataFrame) -> pl.DataFrame:
    """GWh per month and source; the running month is left out."""
    this_month = dt.date.today().replace(day=1)
    return (
        latest(raw, KEY)
        .filter(pl.col("month") < this_month)
        .with_columns(source=pl.col("filter").replace_strict(FILTERS))
        .group_by("month", "source")
        .agg(gwh=pl.col("mwh").sum() / 1000)
        .sort("month", "source")
    )


def validate(df: pl.DataFrame) -> None:
    problems = []
    total = df.group_by("month").agg(pl.col("gwh").sum())["gwh"]
    if not total.is_between(25_000, 70_000).all():  # Germany makes 30-60 TWh a month
        problems.append("monthly totals outside 25-70 TWh")
    if df["month"].min() > dt.date(2015, 1, 1):
        problems.append("does not start in January 2015")
    months = df["month"].unique().sort()
    if len(months) != len(pl.date_range(months.min(), months.max(), "1mo", eager=True)):
        problems.append("missing months")
    if problems:
        raise ValueError("SMARD generation failed validation:\n- " + "\n- ".join(problems))


def update() -> None:
    with httpx.Client(timeout=60) as client:
        new = pl.concat([fetch(client, f) for f in FILTERS])
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    n = append_raw(new, RAW_PATH, KEY, fetched_at)
    df = process(pl.read_parquet(RAW_PATH))
    validate(df)
    df.write_parquet(PROCESSED_PATH)
    print(f"SMARD generation DE: {n} new rows, {df['month'].min()} to {df['month'].max()}")


if __name__ == "__main__":
    update()
