"""World Bank commodity prices ("Pink Sheet"): monthly European natural gas price.

Source: World Bank Commodity Price Data (The Pink Sheet), monthly prices in nominal US
dollars, https://www.worldbank.org/en/research/commodity-markets. "Natural gas, Europe" is
the Dutch TTF hub from April 2015 (before that an import border price index), in $/mmbtu.

LICENCE NOT CONFIRMED (checked 2026-12-20). The Pink Sheet page names no licence. The World
Bank Data Catalog says CC BY 4.0 is the default for datasets the World Bank produces, but
the general World Bank terms of use are stricter (non-commercial, no derivatives) for
material without its own licence. Until the licence is confirmed in writing:
- raw data stays local (data/raw/worldbank/ is gitignored),
- nothing derived from it is committed or published on the site.
Set ``LICENCE_CONFIRMED = True`` only after that check, and remove the gitignore line.

    uv run python -m ingest.worldbank
"""

from __future__ import annotations

import datetime as dt
import io
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw, latest

URL = (
    "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/"
    "related/CMO-Historical-Data-Monthly.xlsx"
)
RAW_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "raw" / "worldbank" / "pink_sheet.parquet"
)
SERIES = {"Natural gas, Europe": "gas_europe"}
LICENCE_CONFIRMED = False
SHEET = "Monthly Prices"
HEADER_ROW = 4  # series names; the row below holds the units


def parse(table: pl.DataFrame) -> pl.DataFrame:
    """Long table (month, series, value, unit) from the raw 'Monthly Prices' sheet."""
    names, units = table.row(HEADER_ROW), table.row(HEADER_ROW + 1)
    body = table.slice(HEADER_ROW + 2)
    frames = []
    for i, name in enumerate(names):
        if name not in SERIES:
            continue
        frames.append(
            body.select(
                month=pl.col(table.columns[0]).str.strip_chars(),
                value=pl.col(table.columns[i]).cast(pl.String).str.strip_chars(),
            ).with_columns(series=pl.lit(SERIES[name]), unit=pl.lit(str(units[i]).strip("()")))
        )
    if len(frames) != len(SERIES):
        raise ValueError(f"expected series {list(SERIES)} in row {HEADER_ROW}, got {names}")
    out = pl.concat(frames).filter(pl.col("month").str.contains(r"^\d{4}M\d{2}$"))
    return (
        out.with_columns(
            month=pl.col("month").str.strptime(pl.Date, "%YM%m"),
            value=pl.col("value").cast(pl.Float64, strict=False),
        )
        .drop_nulls("value")
        .select("month", "series", "value", "unit")
    )


def fetch(url: str = URL) -> pl.DataFrame:
    response = httpx.get(url, timeout=60, follow_redirects=True)
    response.raise_for_status()
    table = pl.read_excel(io.BytesIO(response.content), sheet_name=SHEET, has_header=False)
    return parse(table)


def load() -> pl.DataFrame:
    """Latest stored version of every month and series."""
    return latest(pl.read_parquet(RAW_PATH), ["month", "series"])


def main() -> None:
    df = fetch()
    added = append_raw(df, RAW_PATH, ["month", "series"], dt.datetime.now(dt.UTC))
    print(f"Pink Sheet: {df.height} rows, {added} new, last month {df['month'].max()}")
    if not LICENCE_CONFIRMED:
        print("Licence not confirmed: keep this data local (see module docstring).")


if __name__ == "__main__":
    main()
