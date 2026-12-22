"""Minimal PyPSA prototype: NO2, DE, NL, DK1, SE4, GB. ALL NUMBERS ARE PLACEHOLDER ASSUMPTIONS.
Purpose: show the set-up works and measure run time. Not a result.
Run: uv run --with pypsa --with highspy python proto.py [hours]
"""
import sys, time
import numpy as np, pandas as pd, pypsa

H = int(sys.argv[1]) if len(sys.argv) > 1 else 168
rng = np.random.default_rng(1)
t = pd.date_range("2023-01-02", periods=H, freq="h")
GAS, CO2 = 35.0, 70.0                      # scenario assumptions (EUR/MWh_th, EUR/t)
mc_ccgt = GAS / 0.55 + 0.37 * CO2          # ~ 89 EUR/MWh_el
mc_ocgt = GAS / 0.38 + 0.54 * CO2
load = {"NO2": 3500, "DE": 55000, "NL": 13000, "DK1": 2500, "SE4": 1500, "GB": 30000}  # MW, assumed
hour = np.arange(H) % 24
shape = 1 + 0.15 * np.sin((hour - 7) / 24 * 2 * np.pi)
def ar1(m, s, phi=0.97):
    x = np.zeros(H);
    for i in range(1, H): x[i] = phi * x[i-1] + rng.normal(0, s)
    return np.clip(m + x, 0.02, 0.95)
wind_cf = {"DE": ar1(.25, .05), "NL": ar1(.25, .05), "DK1": ar1(.3, .05), "SE4": ar1(.28, .05), "GB": ar1(.3, .05)}
wind_cap = {"DE": 65000, "NL": 12000, "DK1": 6000, "SE4": 3000, "GB": 28000}               # MW, assumed
gas_cap = {"DE": 45000, "NL": 15000, "DK1": 2000, "SE4": 500, "GB": 35000}                  # MW, assumed

n = pypsa.Network(); n.set_snapshots(t)
for z in load:
    n.add("Bus", z)
    n.add("Load", f"load_{z}", bus=z, p_set=pd.Series(load[z] * shape, t))
    n.add("Generator", f"shed_{z}", bus=z, p_nom=1e5, marginal_cost=3000)  # price cap
for z in wind_cap:
    n.add("Generator", f"wind_{z}", bus=z, p_nom=wind_cap[z], p_max_pu=pd.Series(wind_cf[z], t), marginal_cost=0.5)
    n.add("Generator", f"gas_{z}", bus=z, p_nom=gas_cap[z], marginal_cost=mc_ccgt)
    n.add("Generator", f"peak_{z}", bus=z, p_nom=gas_cap[z] * .3, marginal_cost=mc_ocgt)
# NO2 hydro: reservoir 34 TWh (NVE), 8 GW turbine (assumed), start fill 70 % (assumed), inflow assumed
E = 34.0e6  # MWh
P = 8000
n.add("StorageUnit", "hydro_NO2", bus="NO2", p_nom=P, max_hours=E / P, efficiency_dispatch=1.0,
      state_of_charge_initial=0.70 * E, cyclic_state_of_charge=False,
      inflow=pd.Series(2500.0, t))      # MW, assumed
links = [("NO2","DE",1400),("NO2","GB",1400),("NO2","NL",700),("NO2","DK1",1700),
         ("DK1","DE",2500),("DK1","GB",1400),("DK1","NL",700),("DK1","SE4",740),("SE4","DE",600),("NL","GB",1000),("NL","DE",5000)]
for a, b, c in links:
    n.add("Link", f"{a}-{b}", bus0=a, bus1=b, p_nom=c, p_min_pu=-1, efficiency=1.0)

def extra(n, sns):
    m = n.model
    soc = m.variables["StorageUnit-state_of_charge"].sel(snapshot=sns[-1], name="hydro_NO2")
    m.add_constraints(soc >= 0.70 * E, name="end_fill")   # end fill = start fill (assumed)

t0 = time.time()
n.optimize(solver_name="highs", extra_functionality=extra)
dt = time.time() - t0
p = n.buses_t.marginal_price
print(f"hours={H}  solve+build seconds={dt:.1f}")
print("mean shadow price EUR/MWh:\n", p.mean().round(1).to_string())
print("share of hours NO2 price == DE price:", float((p.NO2 - p.DE).abs().lt(0.01).mean().round(2)))
print("water value (end-fill dual) not extracted in prototype")
