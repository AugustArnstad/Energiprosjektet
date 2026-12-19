"""Smoke test so CI has something to run until real ingest tests exist."""

import ingest


def test_ingest_package_imports() -> None:
    assert ingest.__doc__
