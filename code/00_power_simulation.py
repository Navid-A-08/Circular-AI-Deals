"""Power simulation for H1 and H2, run before any deal or price data is collected.

All inputs are assumptions (no real returns are used). Each firm-event's CAR[-1,+1] is
drawn as sqrt(3) * daily idiosyncratic volatility * t(4)-scaled noise, where daily
volatility is a mix of firm types: mega-cap (2.0%), semiconductor (3.0%),
neocloud/small cap (6.0%) in proportions 0.4/0.4/0.2. Events cluster on shared
dates: groups of 2 firm-events share a common shock with correlation 0.3.
Test: OLS of CAR on a circular dummy, SEs clustered by event date; alpha = 0.05 two-sided.
Output: minimum detectable difference at 80% power, results/power_simulation.csv
"""
import numpy as np, pandas as pd, statsmodels.api as sm
from pathlib import Path
rng = np.random.default_rng(20261102)
VOL = np.array([0.02, 0.03, 0.06]); P = np.array([0.4, 0.4, 0.2]); RHO = 0.3

def draw(n):
    v = rng.choice(VOL, size=n, p=P) * np.sqrt(3)
    t = rng.standard_t(4, size=n) / np.sqrt(2)          # unit variance, fat tails
    return v, t

def sim(nc, nk, delta, reps=2000):
    hits = 0
    for _ in range(reps):
        n = nc + nk
        v, e = draw(n)
        cl = np.arange(n) // 2                              # pairs share a date
        common = rng.standard_normal(cl.max() + 1)[cl]
        car = v * (np.sqrt(RHO) * common + np.sqrt(1 - RHO) * e)
        d = np.r_[np.ones(nc), np.zeros(nk)]
        rng.shuffle(cl)                                     # mix circular/control across dates
        car = car + delta * d
        X = sm.add_constant(d)
        r = sm.OLS(car, X).fit(cov_type="cluster", cov_kwds={"groups": cl})
        hits += r.pvalues[1] < 0.05
    return hits / reps

rows = []
for nc in (30, 50, 80):
    for nk in (30, 50):
        for delta in np.arange(0.01, 0.081, 0.005):
            pw = sim(nc, nk, delta, reps=800)
            rows.append(dict(n_circular=nc, n_control=nk, delta=round(delta, 3), power=pw))
df = pd.DataFrame(rows)
mde = (df[df.power >= 0.8].groupby(["n_circular", "n_control"]).delta.min().reset_index()
       .rename(columns={"delta": "mde_80pct_power"}))
size = sim(50, 50, 0.0, reps=2000)
print(mde.to_string(index=False)); print("empirical size at delta=0 (50/50):", size)
out = Path(__file__).resolve().parents[1] / "results"; out.mkdir(exist_ok=True)
df.to_csv(out / "power_simulation.csv", index=False); mde.to_csv(out / "power_mde.csv", index=False)
