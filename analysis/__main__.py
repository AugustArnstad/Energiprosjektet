"""Run every analysis: ``uv run python -m analysis``."""

from analysis import coupling, filling_normal

filling_normal.main()
coupling.main()
