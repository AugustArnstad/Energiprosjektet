"""How much of the fall in "same price as NO2" is cable losses in the market coupling?

With an implicit loss factor l, an uncongested cable gives p_import * (1 - l) = p_export, so
the prices differ by about 3 % and the +-0.5 EUR/MWh test used by v4 calls the hour "different".
Open data only (DE, NL, DK1, SE4, NO2 via Energy-Charts / SMARD, CC BY 4.0).

    uv run python forskning/pypsa/2026-12-21/prototype-kobling/loss_check.py
"""

from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[4]
HOURLY = ROOT / "data" / "processed" / "prices" / "hourly" / "*.parquet"
LOSS = (0.028, 0.034)  # window read off the spikes in the price ratios (assumption)


def shares(no: np.ndarray, z: np.ndarray) -> dict:
    d = np.abs(z - no)
    rel = d / np.maximum(z, no)  # = l when the cable is uncongested with loss factor l
    same = d < 0.5
    width = LOSS[1] - LOSS[0]
    loss = ~same & (rel >= LOSS[0]) & (rel <= LOSS[1])
    # background: hours that land in the window by chance, from the windows on each side
    side = ~same & (
        ((rel >= LOSS[0] - width) & (rel < LOSS[0])) | ((rel > LOSS[1]) & (rel <= LOSS[1] + width))
    )
    return {
        "same": same.mean(),
        "loss_net": loss.mean() - side.mean() / 2,
    }


def main() -> None:
    p = (
        pl.read_parquet(HOURLY)
        .pivot(on="zone", index="time_utc", values="price")
        .sort("time_utc")
        .drop_nulls()
        .filter(pl.col("NO2") > 10)  # ratios are meaningless near zero
    )
    rows = []
    for y in range(2015, 2027):
        e = p.filter(pl.col("time_utc").dt.year() == y)
        row = {"year": y, "hours": len(e)}
        for z in ("DE", "NL", "DK1", "SE4"):
            s = shares(e["NO2"].to_numpy(), e[z].to_numpy())
            row[f"{z}_same"] = round(100 * s["same"], 1)
            row[f"{z}_loss"] = round(100 * s["loss_net"], 1)
        rows.append(row)
    with pl.Config(tbl_cols=-1, tbl_rows=-1, tbl_width_chars=160):
        print(pl.DataFrame(rows))
        print("DK1 by month around the change (per cent of hours)")
        m = p.filter(pl.col("time_utc").dt.year().is_in([2020, 2021]))
        out = []
        for (ym,), e in m.group_by(pl.col("time_utc").dt.strftime("%Y-%m"), maintain_order=True):
            s = shares(e["NO2"].to_numpy(), e["DK1"].to_numpy())
            out.append((ym, len(e), round(100 * s["same"], 1), round(100 * s["loss_net"], 1)))
        print(pl.DataFrame(out, schema=["month", "hours", "same", "loss"], orient="row"))


if __name__ == "__main__":
    main()
