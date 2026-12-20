"""Descriptive analyses for the website: plain data summaries, no fitted models.

Each module reads ``data/`` and writes ``results/<name>/``. They take seconds, so the Pages
workflow runs them before rendering and the results are not committed.
Run all of them with ``uv run python -m analysis``.
"""
