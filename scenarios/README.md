# Scenario tool

Computes the numbers behind the page `site/scenario.qmd`: what the price in the five
Norwegian areas would have been with a cable closed, more or less water, more or less use, or
another amount of German wind. It is a calculation from the observed year, not a forecast, and it
does not compete with the weekly model in `models/trends`.

## Model

Every hour starts from what happened, and the model solves for the **change** in price in eight
areas (NO1–NO5, northern Sweden SE1+SE2, southern Sweden SE3, Germany) so that each area balances.
The equations are on the page and in `model.py`. In short:

- **Borders.** A border with a price gap was full, so the observed flow is its limit. Without a gap,
  the flow moves over 4 EUR/MWh instead of jumping.
- **Water is conserved** in three stocks: southern Norway (57.4 TWh), the middle and north (30.0)
  and Sweden (33.7). Water that is not used stays and lowers the price in the weeks after.
- **Germany** follows use minus wind and sun, with a curve fitted to the same period. British and
  Finnish prices are fixed.
- Each scenario is run three times (weak, middle, strong); the page shows the lowest and highest.

## Assumptions that matter most

| Assumption | Value | Basis |
|---|---|---|
| $\theta$: price per 10 pp water | −0.16 / −0.21 / −0.27 south, −0.30 / −0.37 / −0.48 north | `models/trends` per area. **An association in history, used here as an effect** |
| `k_week`: share of the hourly price slope that holds for a week | 0.15 / 0.35 / 0.70 | **Chosen, not measured** |
| `follow`: share of a German price change that enters the water value at once | 0 / 0.35 / 0.70 | **Chosen, not measured** |
| Loss on the cable to Great Britain | 2.7 % | Assumption |

## Checks

- No change gives the observed year back, and every hour and week balances. A few hours in a few of
  the 5 400 runs do not (up to 900 MW in one hour). Two different solvers that fail in different
  hours give the same yearly price in all scenarios (less than 0.1 øre apart).
- From one day to the next (`check.py --days`) the model captures 45 % (2025) and 61 % (last 52
  weeks) of the price change in NO2, but only 18 % in NO3. On six borders in the middle and north it
  does worse than guessing no change, so the page shows Sweden and Finland only as a sum. This does
  **not** test the effect of water over a year.
- **Weakest point:** with both new cables closed the price in NO2 is 22–40 % lower in 2025. Statnett
  estimated about 10 % for southern Norway in 2021 (another year and method), so this may be too high.
- The equations are solved directly. This version is **not** checked against PyPSA.

## Data and licences

`fetch.py` stores what may not be published in `data/local/scenario/` (git-ignored): use per area
from ENTSO-E. Swedish prices come from `ingest/local_prices.py`, also git-ignored. The files on the
site hold only open observed prices (Norwegian areas), exchange, and the changes from the model.
**Unresolved:** we have found no terms that clearly allow publishing results derived from the
closed series. August chose on 2026-12-21 to publish for now and settle this later.

## Running

```bash
uv run python -m ingest.local_prices        # needs no key; slow the first time
uv run python -m scenarios.fetch            # needs ENTSOE_API_KEY in .env
uv run python -m scenarios.check --days     # seconds
uv run python -m scenarios.grid --verify 15 # recompute a sample and compare with the site
uv run python -m scenarios.grid             # all 900 scenarios, about 12 minutes per period
```

The two periods are fixed in `grid.py` (`PERIODS`). "Siste 52 uker" on the page is the 52 weeks from
15 December 2025, and gets old if the files are not rebuilt.
