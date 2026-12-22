"""Tests for ingest.events: the real event log must always be valid."""

import datetime as dt

import pytest

from ingest import events

VALID = {
    "id": "test-hendelse",
    "dato": dt.date(2026, 1, 1),
    "tittel": "Test",
    "beskrivelse": "En hendelse.",
    "prisområder": ["NO2"],
    "kategori": "kabel",
    "kilde": "Statnett",
    "url": "https://example.org",
}


def test_event_log_in_repo_is_valid():
    df = events.load()
    assert df.height > 0
    assert df["dato"].is_sorted()


def test_valid_entry_passes():
    events.validate([VALID])


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"dato": "13. desember"}, "dato must be a date"),
        ({"kategori": "vær"}, "kategori"),
        ({"prisområder": ["NO6"]}, "unknown prisområder"),
        ({"prisområder": [False]}, "in quotes"),  # what YAML makes of an unquoted NO
        ({"url": "http://example.org"}, "https"),
        ({"id": "Ugyldig ID"}, "lowercase"),
        ({"farge": "blå"}, "unknown fields"),
        ({"kilde": ""}, "missing"),
        ({"kort": "En altfor lang etikett"}, "kort must be"),
    ],
)
def test_invalid_entries_are_rejected(change, message):
    with pytest.raises(ValueError, match=message):
        events.validate([VALID | change])


def test_duplicate_ids_are_rejected():
    with pytest.raises(ValueError, match="duplicate"):
        events.validate([VALID, VALID])
