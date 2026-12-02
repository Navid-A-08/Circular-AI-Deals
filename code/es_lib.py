"""Shared functions for the event study (preregistration Sections 4-7). Imported by 19_event_study.py."""
import csv, re, bisect, datetime as dt, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED = 20261202; NDRAW = 9999
POST = dt.date(2025, 10, 8)

# ---------- prices ----------
def load_prices():
    adj, close, vol = {}, {}, {}
    for f in (ROOT / "data/prices").glob("*.csv"):
        if f.stem in ("download_log", "shares_outstanding"): continue
        d = pd.read_csv(f, parse_dates=["date"]).drop_duplicates("date").set_index("date")
        adj[f.stem], close[f.stem], vol[f.stem] = d["adjclose"], d["close"], d["volume"]
    cal = adj["QQQ"].index.sort_values()
    A = pd.DataFrame(adj).reindex(cal); C = pd.DataFrame(close).reindex(cal); V = pd.DataFrame(vol).reindex(cal)
    R = np.log(A).diff()
    return cal, A, C, V, R

class Cal:
    def __init__(self, cal):
        self.d = [x.date() for x in cal]
    def idx(self, d):                       # first trading day on or after d
        i = bisect.bisect_left(self.d, d); return i
    def date(self, i): return self.d[i]

# ---------- earnings first-reaction days (same code as 05_firm_events.py) ----------
def earnings_days():
    src = (ROOT / "code/05_firm_events.py").read_text().split("US = lambda")[0]
    ns = {"__file__": str(ROOT / "code/05_firm_events.py")}; exec(src, ns)
    return ns["earn"], ns["day0"]

# ---------- models ----------
def mm_params(R, tk, i0, bench="QQQ", est=(-250, -31), market_adj=False):
    if market_adj: return 0.0, 1.0, 0
    a, b = i0 + est[0], i0 + est[1]
    if b < 0: return 0.0, 1.0, 0
    y = R[tk].iloc[max(a, 0): b + 1]; x = R[bench].iloc[max(a, 0): b + 1]
    ok = y.notna() & x.notna()
    n = int(ok.sum())
    if n < 120: return 0.0, 1.0, n
    X = np.column_stack([np.ones(n), x[ok].values]); co = np.linalg.lstsq(X, y[ok].values, rcond=None)[0]
    return float(co[0]), float(co[1]), n

def window_car(R, tk, i0, w0, w1, bench="QQQ", est=(-250, -31), market_adj=False, zero_days=()):
    if i0 + w0 < 1 or i0 + w1 >= len(R): return None, None
    al, be, n = mm_params(R, tk, i0, bench, est, market_adj)
    y = R[tk].iloc[i0 + w0: i0 + w1 + 1].values; x = R[bench].iloc[i0 + w0: i0 + w1 + 1].values
    if np.isnan(y).any() or np.isnan(x).any(): return None, be
    ar = y - (al + be * x)
    for k in zero_days:
        j = k - (i0 + w0)
        if 0 <= j < len(ar): ar[j] = 0.0
    return float(ar.sum()), be

def ff_car(R, FF, tk, i0, w0, w1, cal, est=(-250, -31)):
    lo, hi = i0 + est[0], i0 + w1
    if lo < 1: return None
    dates = [cal.date(i) for i in range(lo, hi + 1)]
    if any(d not in FF.index for d in dates): return None
    f = FF.loc[dates]; y = R[tk].iloc[lo: hi + 1].values - f["rf"].values
    Xf = np.column_stack([np.ones(len(f)), f[["mktrf", "smb", "hml", "rmw", "cma", "mom"]].values])
    ne = est[1] - est[0] + 1; ye, Xe = y[:ne], Xf[:ne]; ok = ~np.isnan(ye)
    if ok.sum() < 120: return None
    co = np.linalg.lstsq(Xe[ok], ye[ok], rcond=None)[0]
    k0 = i0 + w0 - lo; yw = y[k0:]; Xw = Xf[k0:]
    if np.isnan(yw).any(): return None
    return float((yw - Xw @ co).sum())

# ---------- inference ----------
def strat_perms(C, strata, rng, ndraw=NDRAW):
    C = np.asarray(C, float); P = np.empty((ndraw, len(C)))
    groups = [np.where(strata == s)[0] for s in np.unique(strata)]
    for r in range(ndraw):
        c = C.copy()
        for g in groups: c[g] = C[rng.permutation(g)]
        P[r] = c
    return P

def perm_test(y, C, Z, P, grid_halfwidth=0.25):
    """OLS coefficient on C given controls Z; two-sided randomization p and CI by test inversion (FWL)."""
    y = np.asarray(y, float); C = np.asarray(C, float); Z = np.asarray(Z, float)
    M = np.eye(len(y)) - Z @ np.linalg.pinv(Z)
    c0 = M @ C; b = float(c0 @ y / (c0 @ c0))
    Rm = P @ M; ss = (Rm ** 2).sum(1); Ry = Rm @ y; RC = Rm @ C
    p = (1 + np.sum(np.abs(Ry / ss) >= abs(b) - 1e-12)) / (len(P) + 1)
    grid = np.linspace(b - grid_halfwidth, b + grid_halfwidth, 2001); keep = []
    for d in grid:
        bp = (Ry - d * RC) / ss
        pd_ = (1 + np.sum(np.abs(bp) >= abs(b - d) - 1e-12)) / (len(P) + 1)
        if pd_ > 0.05: keep.append(d)
    ci = (min(keep), max(keep)) if keep else (np.nan, np.nan)
    return b, float(p), ci

def cr1(X, y, g):
    X = np.asarray(X, float); y = np.asarray(y, float)
    XtX = np.linalg.inv(X.T @ X); beta = XtX @ X.T @ y; u = y - X @ beta
    G = pd.get_dummies(pd.Series(g)).values.T.astype(float)
    S = G @ (X * u[:, None]); n, k = X.shape; nG = G.shape[0]
    c = nG / (nG - 1) * (n - 1) / (n - k)
    V = c * XtX @ (S.T @ S) @ XtX
    return beta, np.sqrt(np.diag(V)), G

WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
def wild_restricted(X, y, g, k, rng, ndraw=NDRAW):
    """Restricted wild cluster bootstrap (WCR), Webb weights, H0: beta_k = 0; returns t, two-sided p."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    beta, se, G = cr1(X, y, g); t0 = beta[k] / se[k]
    Xr = np.delete(X, k, axis=1); br = np.linalg.lstsq(Xr, y, rcond=None)[0]; fr = Xr @ br; ur = y - fr
    XtX = np.linalg.inv(X.T @ X); n, kk = X.shape; nG = G.shape[0]; c = nG / (nG - 1) * (n - 1) / (n - kk)
    cl = G.argmax(0); cnt = 0
    for _ in range(ndraw):
        w = rng.choice(WEBB, nG)[cl]; ys = fr + ur * w
        b = XtX @ X.T @ ys; u = ys - X @ b
        S = G @ (X * u[:, None]); V = c * XtX @ (S.T @ S) @ XtX
        if abs(b[k] / np.sqrt(V[k, k])) >= abs(t0) - 1e-12: cnt += 1
    return float(beta[k]), float(se[k]), float(t0), (1 + cnt) / (ndraw + 1)

def holm(pvals):
    items = sorted(pvals.items(), key=lambda x: x[1]); m = len(items); out = {}; run = 0
    for j, (k, p) in enumerate(items):
        run = max(run, min(1, (m - j) * p)); out[k] = run
    return out
