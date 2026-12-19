"""Shared storage helpers for raw data: an append-only log with fetch timestamps.

Raw files are never modified in place. A fetched row is appended only if it is new or
its values differ from the most recent stored version of the same key, so revisions by
the source stay visible. ``latest()`` gives the current view.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import polars as pl


def append_raw(new: pl.DataFrame, path: Path, key: list[str], fetched_at: dt.datetime) -> int:
    """Append rows of ``new`` that are not already stored with identical values.

    Returns the number of rows appended. Existing rows are never changed.
    """
    new = new.with_columns(pl.lit(fetched_at).dt.replace_time_zone("UTC").alias("fetched_at"))
    if path.exists():
        old = pl.read_parquet(path)
        value_cols = [c for c in new.columns if c != "fetched_at"]
        # Compare against the most recent stored version of each key.
        current = latest(old, key).select(value_cols)
        to_add = new.join(current, on=value_cols, how="anti", nulls_equal=True)
        combined = pl.concat([old, to_add], how="vertical_relaxed")
    else:
        to_add = new
        combined = new
    if to_add.height:
        path.parent.mkdir(parents=True, exist_ok=True)
        combined.write_parquet(path)
    return to_add.height


def append_raw_by_year(
    new: pl.DataFrame,
    directory: Path,
    key: list[str],
    fetched_at: dt.datetime,
    date_col: str = "date",
) -> int:
    """Like ``append_raw``, but one file per calendar year (``<directory>/<year>.parquet``).

    Only the files for years present in ``new`` are rewritten, which keeps git history
    small when recent data is updated often.
    """
    appended = 0
    for (year,), part in new.group_by(pl.col(date_col).dt.year(), maintain_order=True):
        appended += append_raw(part, directory / f"{year}.parquet", key, fetched_at)
    return appended


def append_raw_by_month(
    new: pl.DataFrame,
    directory: Path,
    key: list[str],
    fetched_at: dt.datetime,
    time_col: str = "time_utc",
) -> int:
    """Like ``append_raw_by_year``, but one file per month (``<directory>/YYYY-MM.parquet``).

    For data updated daily at high resolution (e.g. 15-minute prices), where rewriting a
    whole year on every run would make the git history grow quickly.
    """
    appended = 0
    months = new.group_by(
        pl.col(time_col).dt.year().alias("_y"),
        pl.col(time_col).dt.month().alias("_m"),
        maintain_order=True,
    )
    for (year, month), part in months:
        path = directory / f"{year:04d}-{month:02d}.parquet"
        appended += append_raw(part, path, key, fetched_at)
    return appended


def latest(raw: pl.DataFrame, key: list[str]) -> pl.DataFrame:
    """The most recently fetched version of each key, without the ``fetched_at`` column."""
    return (
        raw.sort("fetched_at")
        .unique(subset=key, keep="last", maintain_order=True)
        .drop("fetched_at")
    )


def read_years(directory: Path) -> pl.DataFrame:
    """Concatenate all partition files (yearly or monthly) in ``directory``."""
    return pl.concat(
        [pl.read_parquet(p) for p in sorted(directory.glob("*.parquet"))], how="vertical_relaxed"
    )
