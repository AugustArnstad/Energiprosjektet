"""Put the grid and plotly.js into page.html, giving one file that opens without a server.

uv run --group site python build_page.py
"""

import json
from pathlib import Path

import plotly

HERE = Path(__file__).parent
js = (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text()
files = sorted(HERE.glob("scenarios_*.json"))
grid = {f.stem.removeprefix("scenarios_"): json.loads(f.read_text()) for f in files}
page = (HERE / "page.html").read_text()
page = page.replace("/*DATA*/", json.dumps(grid, separators=(",", ":")))
page = page.replace("/*PLOTLY*/", js)
(HERE / "scenario.html").write_text(page)
print("scenario.html", round((HERE / "scenario.html").stat().st_size / 1e6, 1), "MB")
