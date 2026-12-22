"""The event log (data/events.yaml): curated decisions and events with sources.

Not fetched from an API: the YAML file is edited by hand (later via agent-proposed PRs)
and is the source of truth. This module loads and validates it, so a malformed entry
fails CI instead of breaking the website.
"""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

import polars as pl
import yaml

EVENTS_PATH = Path(__file__).resolve().parent.parent / "data" / "events.yaml"

REQUIRED = ["id", "dato", "tittel", "beskrivelse", "prisområder", "kategori", "kilde", "url"]
OPTIONAL = ["kort", "merknad", "bibliotek", "vis"]
SHORT_MAX = 16  # characters in the label on the charts
CATEGORIES = {"kabel", "politikk", "marked", "annet"}
NORWEGIAN_AREAS = {"NO", "NO1", "NO2", "NO3", "NO4", "NO5"}
# Neighbouring bidding zones we may refer to (ENTSO-E style short codes).
OTHER_AREAS = {"DE", "GB", "NL", "DK1", "DK2", "SE1", "SE2", "SE3", "SE4", "FI", "EU"}
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def validate(entries: list[dict]) -> None:
    """Raise ValueError listing every problem in the raw YAML entries."""
    problems = []
    seen_ids = set()
    for i, entry in enumerate(entries):
        where = f"entry {i} ({entry.get('id', '?')})"
        missing = [f for f in REQUIRED if f not in entry or entry[f] in (None, "", [])]
        if missing:
            problems.append(f"{where}: missing {missing}")
        unknown = set(entry) - set(REQUIRED) - set(OPTIONAL)
        if unknown:
            problems.append(f"{where}: unknown fields {sorted(unknown)}")
        if "id" in entry:
            if not ID_PATTERN.match(str(entry["id"])):
                problems.append(f"{where}: id must be lowercase-with-hyphens")
            if entry["id"] in seen_ids:
                problems.append(f"{where}: duplicate id")
            seen_ids.add(entry["id"])
        if "dato" in entry and not isinstance(entry["dato"], dt.date):
            problems.append(f"{where}: dato must be a date (YYYY-MM-DD)")
        if entry.get("kategori") and entry["kategori"] not in CATEGORIES:
            problems.append(f"{where}: kategori must be one of {sorted(CATEGORIES)}")
        areas = entry.get("prisområder") or []
        if any(isinstance(a, bool) for a in areas):
            # YAML 1.1 reads an unquoted NO as false ("the Norway problem").
            problems.append(f'{where}: write "NO" in quotes; unquoted NO is read as false')
            areas = [a for a in areas if not isinstance(a, bool)]
        bad_areas = set(areas) - NORWEGIAN_AREAS - OTHER_AREAS
        if bad_areas:
            problems.append(f"{where}: unknown prisområder {sorted(bad_areas)}")
        if "kort" in entry and not (
            isinstance(entry["kort"], str) and 0 < len(entry["kort"]) <= SHORT_MAX
        ):
            problems.append(f"{where}: kort must be text of at most {SHORT_MAX} characters")
        if "vis" in entry and not isinstance(entry["vis"], bool):
            problems.append(f"{where}: vis must be true or false")
        if entry.get("url") and not str(entry["url"]).startswith("https://"):
            problems.append(f"{where}: url must start with https://")
    if problems:
        raise ValueError("data/events.yaml failed validation:\n- " + "\n- ".join(problems))


def load(path: Path = EVENTS_PATH) -> pl.DataFrame:
    """Validated events as a table, sorted by date."""
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    validate(entries)
    rows = [
        {f: e.get(f) for f in REQUIRED + OPTIONAL} | {"vis": e.get("vis", True)} for e in entries
    ]
    return pl.DataFrame(
        rows,
        schema={
            "id": pl.String,
            "dato": pl.Date,
            "tittel": pl.String,
            "beskrivelse": pl.String,
            "prisområder": pl.List(pl.String),
            "kategori": pl.String,
            "kilde": pl.String,
            "url": pl.String,
            "kort": pl.String,
            "merknad": pl.String,
            "bibliotek": pl.List(pl.String),
            "vis": pl.Boolean,
        },
    ).sort("dato")
