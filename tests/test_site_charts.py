"""The site loads plotly.js once per page and charts carry no MathJax (see site/_charts.py)."""

import re
import sys
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

SITE = Path(__file__).resolve().parents[1] / "site"
sys.path.insert(0, str(SITE))

import _charts as charts  # noqa: E402


def test_header_script_matches_installed_plotly() -> None:
    # If plotly is upgraded, copy the new tag from this expected value into site/_plotly.html.
    html = pio.to_html(go.Figure(), include_plotlyjs="cdn", include_mathjax=False, full_html=False)
    expected = re.search(r"<script[^>]*cdn\.plot\.ly[^>]*></script>", html).group(0)
    assert (SITE / "_plotly.html").read_text().strip() == expected


def test_site_renderer_is_default_and_emits_bare_chart() -> None:
    assert pio.renderers.default == "site"
    bundle = charts.SiteRenderer().to_mimebundle(go.Figure().to_dict())
    html = bundle["text/html"]
    assert "Plotly.newPlot" in html
    assert "cdn.plot.ly" not in html
    assert "mathjax" not in html.lower()


def test_dark_theme_covers_the_dark_accents_in_the_charts() -> None:
    """The theme script swaps colours by exact value, so a changed accent must be changed there."""
    theme = (SITE / "_chart_theme.html").read_text()
    assert f'"{charts.THIS_YEAR}":' in theme
    config = (SITE / "_quarto.yml").read_text()
    assert "include-in-header: [_plotly.html, _chart_theme.html]" in config
    for name in ("_daily.py", "_water.py"):  # light-to-dark scales, reversed on a dark page
        darkest = {"_daily.py": "#0a2f63", "_water.py": "#0f4a96"}[name]
        assert darkest in (SITE / name).read_text()
        assert f'"{darkest}":' in theme
