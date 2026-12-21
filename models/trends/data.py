"""Weekly data for the trend models: targets, covariates, calendar terms and event steps.

Built from the analyses (computed with ``uv run python -m analysis``):
- results/coupling/weekly.parquet: time-weighted weekly mean price per zone and minutes
  with the same price as NO2 per neighbour (|difference| < 0.5 EUR/MWh), Monday weeks (Oslo).
- results/filling_normal/weekly.parquet: reservoir filling minus the moving normal per area.
- data/events.yaml: dated events.

Two kinds of target, one model (see model.py):
- level:    y_t = asinh(weekly mean price in a zone)
- coupling: y_t = empirical logit of the share of the week with the same price in two zones
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import polars as pl
import yaml

ROOT = Path(__file__).resolve().parents[2]
COUPLING = ROOT / "results" / "coupling" / "weekly.parquet"
FILLING = ROOT / "results" / "filling_normal" / "weekly.parquet"
FLOWS = ROOT / "data" / "processed" / "flows"
HYDROLOGY = ROOT / "data" / "processed" / "nve_hydrology.parquet"
RESERVOIR = ROOT / "data" / "processed" / "nve_reservoir.parquet"
EVENTS = ROOT / "data" / "events.yaml"

NORWAY = ("NO1", "NO2", "NO3", "NO4", "NO5")
FLOW_LAG = 4  # weeks: the lagged flow is the mean of the four weeks before
N_HARMONICS = 2
MIN_WEEKS_AFTER = 26  # an event needs half a year of data after it to be estimated
STEP_LAG_DAYS = 3  # a week counts as "after" when most of it lies after the event date


@dataclass(frozen=True)
class Event:
    id: str
    date: dt.date
    title: str


@dataclass
class WeeklyData:
    weeks: np.ndarray  # (T,) Monday dates
    y: np.ndarray  # (T,) target
    x: np.ndarray | None  # (T,) continental price, centred asinh; None if not used
    fill: np.ndarray | None  # (T,) filling minus moving normal, x 10 (1 unit = 10 pp)
    calendar: np.ndarray  # (T, 2 * N_HARMONICS) Fourier terms in week of year
    steps: np.ndarray  # (T, E) 0/1 step per event
    events: list[Event]
    target: str  # e.g. "level NO2" or "coupling NO2-DE"
    gas: np.ndarray | None = None  # (T,) centred log European gas price (local only, licence)
    flow: np.ndarray | None = None  # (T,) centred net export of the zone, GW
    snow: np.ndarray | None = None  # (T,) snow and soil water minus normal, unit as ``fill``

    def subset(self, mask: np.ndarray) -> WeeklyData:
        keep = [e for e, col in zip(self.events, self.steps[mask].T, strict=True) if col.sum()]
        idx = [self.events.index(e) for e in keep]
        return WeeklyData(
            self.weeks[mask],
            self.y[mask],
            None if self.x is None else self.x[mask],
            None if self.fill is None else self.fill[mask],
            self.calendar[mask],
            self.steps[mask][:, idx],
            keep,
            self.target,
            None if self.gas is None else self.gas[mask],
            None if self.flow is None else self.flow[mask],
            None if self.snow is None else self.snow[mask],
        )


def load_events(path: Path = EVENTS) -> list[Event]:
    raw = yaml.safe_load(path.read_text())
    return [Event(e["id"], e["dato"], e["tittel"]) for e in raw]


def event_steps(weeks: pl.Series, events: list[Event]) -> tuple[np.ndarray, list[Event]]:
    """0/1 step per event, dropping events with fewer than MIN_WEEKS_AFTER weeks after them.

    Events whose steps start in the same week cannot be told apart; they are merged into one
    step with both ids (e.g. Norgespris and 15-minute day-ahead, both 1 October 2025).
    """
    by_start: dict[int, list[Event]] = {}
    cols: dict[int, np.ndarray] = {}
    for e in sorted(events, key=lambda e: e.date):
        step = (weeks >= e.date - dt.timedelta(days=STEP_LAG_DAYS)).cast(pl.Float64).to_numpy()
        if MIN_WEEKS_AFTER <= step.sum() < len(step):
            start = int(np.argmax(step))
            by_start.setdefault(start, []).append(e)
            cols[start] = step
    kept = [
        group[0]
        if len(group) == 1
        else Event("+".join(e.id for e in group), group[0].date, " / ".join(e.title for e in group))
        for _, group in sorted(by_start.items())
    ]
    steps = np.column_stack([cols[k] for k in sorted(cols)]) if cols else np.zeros((len(weeks), 0))
    return steps, kept


def calendar(weeks: pl.Series) -> np.ndarray:
    phase = 2 * np.pi * (weeks.dt.ordinal_day().to_numpy() + 3) / 365.25  # mid-week
    return np.column_stack(
        [f(k * phase) for k in range(1, N_HARMONICS + 1) for f in (np.sin, np.cos)]
    )


def _week(col: str = "time_utc") -> pl.Expr:
    return pl.col(col).dt.convert_time_zone("Europe/Oslo").dt.truncate("1w").dt.date()


def local_prices() -> pl.DataFrame:
    """Weekly mean price for the zones without an open licence, one column per zone.

    Empty (only ``week``) on a machine without ``data/local/`` (see ingest/local_prices.py).
    """
    from ingest import local_prices

    df = local_prices.load()
    if df.is_empty():
        return pl.DataFrame(schema={"week": pl.Date})
    return (
        df.group_by("zone", week=_week())
        .agg(pl.col("price").mean())
        .pivot("zone", index="week", values="price")
        .select("week", pl.exclude("week").name.prefix("price_"))
    )


def net_export(flows: pl.DataFrame) -> pl.DataFrame:
    """Weekly mean net export in GW per Norwegian zone, over all its borders.

    Includes the borders to other Norwegian zones. A border without data that week (not built
    yet, or not reported) counts as zero.
    """
    borders = flows.group_by("border", week=_week()).agg(gw=pl.col("mw").mean() / 1000)
    sides = borders.with_columns(
        first=pl.col("border").str.split("-").list.first(),
        second=pl.col("border").str.split("-").list.last(),
    )
    both = pl.concat(
        [
            sides.select("week", zone="first", gw="gw"),
            sides.select("week", zone="second", gw=-pl.col("gw")),
        ]
    )
    return (
        both.filter(pl.col("zone").is_in(NORWAY))
        .group_by("week", "zone")
        .agg(pl.col("gw").sum())
        .pivot("zone", index="week", values="gw")
        .select("week", pl.exclude("week").name.prefix("export_"))
        .sort("week")
    )


def weekly_table() -> pl.DataFrame:
    """Complete weeks with prices, same-price shares, filling deviations and net export."""
    w = pl.read_parquet(COUPLING).filter("complete").sort("week")
    fill = (
        pl.read_parquet(FILLING)
        .filter(pl.col("area").is_in(NORWAY))
        .pivot("area", index=["iso_year", "iso_week"], values="deviation")
        .select("iso_year", "iso_week", pl.col(NORWAY).name.prefix("fill_"))
    )
    fills = [f"fill_{z}" for z in NORWAY]
    out = (
        w.with_columns(iso_year=pl.col("week").dt.iso_year(), iso_week=pl.col("week").dt.week())
        .join(fill, on=["iso_year", "iso_week"], how="left", maintain_order="left")
        .join(local_prices(), on="week", how="left", maintain_order="left")
        .with_columns(pl.col(fills).interpolate().forward_fill().backward_fill())
    )
    if any(FLOWS.glob("*.parquet")):
        flows = pl.concat(pl.read_parquet(p) for p in sorted(FLOWS.glob("*.parquet")))
        out = out.join(net_export(flows), on="week", how="left", maintain_order="left")
    return out


def weekly_gas(weeks: pl.Series) -> np.ndarray:
    """Centred log of the monthly European gas price, interpolated to weeks (mid-month).

    World Bank Pink Sheet via ingest/worldbank.py. Licence not confirmed: local use only.
    """
    from ingest import worldbank

    gas = worldbank.load().filter(pl.col("series") == "gas_europe").sort("month")
    t = gas["month"].to_numpy().astype("datetime64[D]").astype(float) + 14  # mid-month
    w = weeks.to_numpy().astype("datetime64[D]").astype(float) + 3  # mid-week
    g = np.log(np.interp(w, t, gas["value"].to_numpy()))
    return g - g.mean()


def _flow(export: pl.Series, kind: str) -> np.ndarray:
    export = export.interpolate().forward_fill().backward_fill()
    if kind == "lagged":
        export = export.shift(1).rolling_mean(FLOW_LAG, min_samples=1).backward_fill()
    elif kind != "same":
        raise ValueError(kind)
    n = export.to_numpy()
    return n - n.mean()


def weekly_snow(weeks: pl.Series, zone: str) -> np.ndarray:
    """Snow, soil and ground water minus NVE's normal, in the same unit as the filling.

    1 unit = the energy of 10 percentage points of the zone's reservoir capacity, so theta and
    zeta can be compared: does a TWh in the snow count as much as a TWh in the reservoirs?
    """
    capacity = (
        pl.read_parquet(RESERVOIR).filter(area=zone).sort("week_end")["capacity_twh"].to_list()[-1]
    )
    snow = (
        pl.read_parquet(HYDROLOGY)
        .filter(area=zone)
        .select(week=pl.col("week_end") - pl.duration(days=6), s="snow_ground_deviation_twh")
    )
    s = weeks.to_frame("week").join(snow, on="week", how="left", maintain_order="left")["s"]
    return 10 * s.interpolate().forward_fill().backward_fill().to_numpy() / capacity


def empirical_logit(same_minutes: np.ndarray, minutes: np.ndarray) -> np.ndarray:
    """log((k + 0.5) / (n - k + 0.5)) with k, n in hours: finite at 0 % and 100 %."""
    k, n = same_minutes / 60, minutes / 60
    return np.log((k + 0.5) / (n - k + 0.5))


def build(
    kind: str,
    zone: str,
    neighbour: str | None = None,
    continent: str | None = "DE",
    filling: str | None = "NO2",
    table: pl.DataFrame | None = None,
    events: list[Event] | None = None,
    price_scale: float = 1.0,
    gas: bool = False,
    flow: str | None = None,
    snow: bool = False,
) -> WeeklyData:
    """Weekly data for one model.

    kind="level":    target asinh(price_<zone> / price_scale); continent = the zone whose
                     price is the continental driver (None for the continent itself).
    kind="coupling": target logit share of time with the same price in zone and neighbour.
                     No continental regressor (the share is already relative).
    flow="same":     net export of the zone in the same week (GW, centred). Price and flow
                     are decided together in the auction, so its coefficient is a description.
    flow="lagged":   mean net export of the FLOW_LAG weeks before, known in advance.
    snow:            snow, soil and ground water in the zone minus normal (NVE).
    """
    t = weekly_table() if table is None else table
    if kind == "level":
        y = np.arcsinh(t[f"price_{zone}"].to_numpy() / price_scale)
        target = f"level {zone}"
    elif kind == "coupling":
        if zone != "NO2":
            raise ValueError("same-price minutes are only computed against NO2 so far")
        y = empirical_logit(
            t[f"same_{neighbour}_0_5"].to_numpy(), t[f"minutes_{neighbour}"].to_numpy()
        )
        target = f"coupling {zone}-{neighbour}"
        continent = None
    else:
        raise ValueError(kind)
    x = None
    if continent is not None and continent != zone:
        x = np.arcsinh(t[f"price_{continent}"].to_numpy() / price_scale)
        x = x - x.mean()
    fill = None if filling is None else 10 * t[f"fill_{filling}"].to_numpy()
    steps, kept = event_steps(t["week"], load_events() if events is None else events)
    g = weekly_gas(t["week"]) if gas else None
    n = None if flow is None else _flow(t[f"export_{zone}"], flow)
    s = weekly_snow(t["week"], zone) if snow else None
    return WeeklyData(
        t["week"].to_numpy(), y, x, fill, calendar(t["week"]), steps, kept, target, g, n, s
    )
