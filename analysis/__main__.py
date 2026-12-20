"""Run every analysis: ``uv run python -m analysis``."""

from analysis import coupling, daily_profile, filling_normal

filling_normal.main()
coupling.main()
daily_profile.main()
