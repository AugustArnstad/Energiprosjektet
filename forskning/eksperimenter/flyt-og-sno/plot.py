"""Summary of the five zone models. Usage: plot.py <results/local/trends> <flow logs> <out.html>"""
import json, sys
from pathlib import Path
import numpy as np, polars as pl, plotly.graph_objects as go
from plotly.subplots import make_subplots

root, logs, out = Path(sys.argv[1]), sys.argv[2:-1], sys.argv[-1]
Z = {"NO2": ("Sørvest", "#257de0"), "NO1": ("Øst", "#86b8f2"), "NO5": ("Vest", "#1f9bb5"),
     "NO3": ("Midt", "#c98500"), "NO4": ("Nord", "#d6457a")}
names = [f"{z} {n}" for z, (n, _) in Z.items()]
snow = {z: json.loads((root / f"ext_{z}_snow.json").read_text())["snow"] for z in Z}
flow = {}
for log in logs:
    for line in Path(log).read_text().splitlines():
        z, body = line.split(" ", 1)
        flow[z] = json.loads(body)
fig = make_subplots(2, 2, vertical_spacing=0.15, horizontal_spacing=0.08, subplot_titles=[
    "Hvor sterkt prisen følger Tyskland (β, median)", "Prisnivået uten vann, sesong og Tyskland (EUR/MWh)",
    "Pris ved 10 prosentpoeng mer vann eller snø enn normalt", "Bedre treff ut av utvalget, 2024–2026 (log score ± SE)"])
for z, (n, c) in Z.items():
    d = pl.read_parquet(root / f"ext_{z}_snow.parquet")
    fig.add_scatter(x=d["week"], y=d["beta_q50"], line=dict(color=c, width=2.5), name=f"{z} {n}", row=1, col=1)
    fig.add_scatter(x=d["week"], y=np.sinh(d["trend_q50"].to_numpy()), line=dict(color=c, width=2.5), showlegend=False, row=1, col=2)
for key, label, c in (("theta", "Vann i magasinene", "#257de0"), ("zeta", "Snø, mark og grunnvann", "#a991d4")):
    q = 100 * (np.exp(np.array([snow[z][key] for z in Z])) - 1)
    fig.add_bar(x=names, y=q[:, 1], marker_color=c, name=label, row=2, col=1, error_y=dict(
        type="data", symmetric=False, array=q[:, 2] - q[:, 1], arrayminus=q[:, 1] - q[:, 0], color="#666", thickness=1.2))
for label, src, c in (("Med snø", snow, "#a991d4"), ("Med flyt, ukene før", {z: flow[z]["lagged"] for z in Z}, "#9aa3ad"),
                      ("Med flyt, samme uke (ikke kjent på forhånd)", {z: flow[z]["same"] for z in Z}, "#f47230")):
    fig.add_bar(x=names, y=[src[z]["gain"] for z in Z], marker_color=c, name=label, row=2, col=2,
                error_y=dict(type="data", array=[src[z]["gain_se"] for z in Z], color="#666", thickness=1.2))
fig.update_layout(template="simple_white", height=900, width=1350, font_size=13, separators=", ",
                  legend=dict(orientation="h", y=-0.06), margin=dict(l=60, r=20, t=50, b=90))
fig.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,.25)")
fig.update_yaxes(ticksuffix=" %", row=2, col=1)
fig.write_html(out)
