"""The library follows docs/bibliotekprinsipper.md: flagship tags and number rows."""

from pathlib import Path

import polars as pl
import pytest
import yaml

LIBRARY = Path(__file__).resolve().parent.parent / "library"
SUMMARIES = sorted((LIBRARY / "summaries").glob("*.md"))
NUMBERS = sorted((LIBRARY / "tall").glob("*.csv"))
FLAGSHIPS = {"strømpris", "kjernekraft-havvind", "kraftbalanse", "verden", "politikk"}
COLUMNS = ["aktør", "scenario", "størrelse", "verdi", "enhet", "år", "forutsetning", "kilde",
           "side", "avlest_fra"]  # fmt: skip


@pytest.mark.parametrize("path", SUMMARIES, ids=lambda p: p.stem)
def test_summary_has_flagship(path):
    frontmatter = path.read_text().split("---")[1]
    line = next(row for row in frontmatter.splitlines() if row.startswith("flaggskip:"))
    tags = yaml.safe_load(line)["flaggskip"]
    assert tags and set(tags) <= FLAGSHIPS


@pytest.mark.parametrize("path", NUMBERS, ids=lambda p: p.stem)
def test_number_rows(path):
    rows = pl.read_csv(path)
    assert rows.columns == COLUMNS
    assert rows["kilde"].unique().to_list() == [path.stem]
    assert (LIBRARY / "summaries" / f"{path.stem}.md").exists()
    required = [c for c in COLUMNS if c != "forutsetning"]
    assert rows.select(required).null_count().sum_horizontal().item() == 0
