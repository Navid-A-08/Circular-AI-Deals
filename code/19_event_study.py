"""Preregistered event study, run once after the freeze (Sections 4-7 of PREREGISTRATION.md).
Inputs: data/deals/deals.csv, data/events/*.csv, data/prices/*.csv, data/factors/ff5_mom_daily.csv
Outputs: results/*.csv and results/results.json. Usage: python code/19_event_study.py
"""
import sys, csv, re, json, datetime as dt, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from es_lib import *
OUT = ROOT / "results"; OUT.mkdir(exist_ok=True)
calidx, A, Cl, V, R = load_prices(); cal = Cal(calidx)
earn, day0_fn = earnings_days()
deals = {r["event_id"]: r for r in csv.DictReader(open(ROOT / "data/deals/deals.csv", encoding="utf-8"))}
fe0 = list(csv.DictReader(open(ROOT / "data/events/firm_events.csv")))
FF = pd.read_csv(ROOT / "data/factors/ff5_mom_daily.csv", parse_dates=["date"]); FF["date"] = FF["date"].dt.date; FF = FF.set_index("date")
SH = pd.read_csv(ROOT / "data/prices/shares_outstanding.csv", parse_dates=["date"])
res = {}

def fnum(x):
    try: return float(x)
    except: return np.nan
NONEQ = re.compile(r"warrant|right to buy|guarantee|residual|convertible|backstop|loan|deficiency|support", re.I)

def member_rows(day0_mode="first_report", extra=()):
    rows = []
    for f in list(fe0) + list(extra):
        d = deals.get(f["event_id"], f.get("_deal"))
        if day0_mode == "announce" and d["announce_date"]:
            d0 = cal.date(cal.idx(dt.date.fromisoformat(d["announce_date"])))
        else:
            d0 = dt.date.fromisoformat(f["day0"])
        i0 = cal.idx(d0)
        lv = fnum(d["largest_leg_usd_bn"])
        rows.append(dict(event_id=f["event_id"], cls=f["class"], side=f["side"], ticker=f["ticker"], i0=i0,
            day0=cal.date(i0), value=lv, size_ok=(lv >= 1) and "R3_SIZE_UNDISCLOSED" not in d["flags"],
            flags=d["flags"], fin=d["financing_leg"], fdir=d["financing_direction"], supplier=d["supplier_ticker"], buyer=d["buyer_ticker"]))
    return rows

def merge(rows, gap=3, cls_key="cls"):
    """Section 5.2: deals of one firm (same side) within `gap` trading days are one firm-event."""
    rows = sorted(rows, key=lambda r: (r["ticker"], r["side"], r["i0"])); out = []; cur = None
    for r in rows:
        if cur and r["ticker"] == cur["ticker"] and r["side"] == cur["side"] and r["i0"] - cur["i_last"] <= gap:
            cur["m"].append(r); cur["i_last"] = r["i0"]
        else:
            cur = dict(ticker=r["ticker"], side=r["side"], i0=r["i0"], i_last=r["i0"], m=[r]); out.append(cur)
    ev = []
    for g in out:
        cl = [m[cls_key] for m in g["m"]]
        c = "circular" if "circular" in cl else "control" if "control" in cl else cl[0]
        vals = [m["value"] for m in g["m"] if not np.isnan(m["value"])]
        ev.append(dict(ids=";".join(m["event_id"] for m in g["m"]), cls=c, side=g["side"], ticker=g["ticker"], i0=g["i0"],
            span=g["i_last"] - g["i0"], day0=cal.date(g["i0"]), value=sum(vals) if vals else np.nan,
            size_ok=any(m["size_ok"] for m in g["m"]), flags=";".join(m["flags"] for m in g["m"]),
            parties=set(";".join(m["supplier"] + ";" + m["buyer"] for m in g["m"]).split(";")) - {""},
            post=int(cal.date(g["i0"]) >= POST)))
    return ev

def add_cars(ev, w=(-1, 1), bench="QQQ", market_adj=False, shift=0, use_ff=False, key="car"):
    for e in ev:
        i0 = e["i0"] + shift; w1 = w[1] + e["span"] if w[1] >= 0 else w[1]
        win = {i0 + k for k in range(-1, e["span"] + 2)}
        e["excl_" + key] = any(cal.idx(x) in win for x in earn.get(e["ticker"], set()) if cal.idx(x) < len(cal.d))
        if key == "car": e["earn_excl"] = e["excl_car"]
        if e["ticker"] not in R.columns: e[key] = None; continue
        if use_ff: e[key] = ff_car(R, FF, e["ticker"], i0, w[0], w1, cal)
        else: e[key] = window_car(R, e["ticker"], i0, w[0], w1, bench, market_adj=market_adj)[0]
    return ev

def sample(ev, side="supplier", size=True, key="car", classes=("circular", "control")):
    d = [e for e in ev if e["side"] == side and e["cls"] in classes and (e["size_ok"] or not size)
         and not e["excl_" + (key if "excl_" + key in e else "car")] and e.get(key) is not None]
    return pd.DataFrame(d)

def h1(df, key="car", label="", rng_seed=SEED, extra=None, impute_value=False):
    df = df.dropna(subset=[key]).copy()
    if impute_value:      # robustness (b): undisclosed values enter with the median log value and a missing-value indicator
        miss = df["value"].isna().astype(float).values; lv = np.log(df["value"]); lv = lv.fillna(lv.median()).values
        Z = np.column_stack([np.ones(len(df)), lv, miss]) if miss.any() else np.column_stack([np.ones(len(df)), lv])
    else:
        df = df.dropna(subset=["value"]); Z = np.column_stack([np.ones(len(df)), np.log(df["value"].values)])
    y = df[key].values; C = (df["cls"] == "circular").astype(float).values
    P = strat_perms(C, df["post"].values, np.random.default_rng(rng_seed))
    b, p, ci = perm_test(y, C, Z, P)
    X = np.column_stack([Z[:, :1], C, Z[:, 1:]]); beta, se, _ = cr1(X, y, df["day0"].astype(str).values)
    from scipy import stats
    pcl = 2 * (1 - stats.t.cdf(abs(beta[1] / se[1]), df["day0"].nunique() - 1))
    out = dict(label=label, n=len(df), n_circ=int(C.sum()), n_ctrl=int(len(C) - C.sum()), b=b, p_perm=p, ci_perm=ci,
               se_cluster=float(se[1]), p_cluster=float(pcl), mean_circ=float(y[C == 1].mean()) if C.sum() else None,
               mean_ctrl=float(y[C == 0].mean()) if (C == 0).sum() else None)
    if extra: out.update(extra)
    return out

def mcap(tk, i0):
    s = SH[(SH.ticker == tk) & (SH.date.dt.date <= cal.date(i0))]
    if s.empty or tk not in Cl.columns: return np.nan
    px = Cl[tk].iloc[i0 - 2]
    return float(px * s.sort_values("date")["shares"].iloc[-1]) if not np.isnan(px) else np.nan

# ===================== main sample and H1 =====================
base = member_rows(); EV = add_cars(merge(base))
for k, w in (("car_0", (0, 0)), ("car_05", (0, 5)), ("car_leak", (-5, -2))): add_cars(EV, w=w, key=k)
add_cars(EV, bench="SMH", key="car_smh"); add_cars(EV, market_adj=True, key="car_madj"); add_cars(EV, use_ff=True, key="car_ff")
add_cars(EV, shift=-30, key="car_placebo")
main = sample(EV)
main["mcap"] = [mcap(t, i) for t, i in zip(main.ticker, main.i0)]
pd.DataFrame(EV).drop(columns=["parties"]).to_csv(OUT / "firm_events_with_cars.csv", index=False)
H1 = h1(main, label="H1 main")
mc = main.loc[main.cls == "circular", "mcap"].dropna()
H1["dollar_effect_median_mcap_bn"] = H1["b"] * float(mc.median()) / 1e9 if len(mc) else None
H1["median_mcap_circ_bn"] = float(mc.median()) / 1e9 if len(mc) else None
res["H1"] = H1
res["sample_notes"] = dict(merged_3day=int(sum(1 for e in EV if e["span"] > 0)),
    main_events=len(main), earnings_excluded=int(sum(e["earn_excl"] for e in EV if e["side"] == "supplier")),
    missing_price=int(sum(1 for e in EV if e["side"] == "supplier" and e["cls"] in ("circular", "control") and e["size_ok"] and not e["earn_excl"] and e["car"] is None)))

# ===================== H2 =====================
def h2(df, brk=POST, label="H2", key="car"):
    df = df.dropna(subset=["value"]).copy(); post = (pd.to_datetime(df["day0"]).dt.date >= brk).astype(float).values
    C = (df["cls"] == "circular").astype(float).values
    X = np.column_stack([np.ones(len(df)), C, np.log(df["value"].values), post, C * post])
    b, se, t, p = wild_restricted(X, df[key].values, df["day0"].astype(str).values, 4, np.random.default_rng(SEED + 2))
    co = np.linalg.lstsq(X, df[key].values, rcond=None)[0]
    return dict(label=label, n=len(df), n_pre=int((post == 0).sum()), n_post=int(post.sum()),
                n_circ_pre=int(((post == 0) & (C == 1)).sum()), n_circ_post=int(((post == 1) & (C == 1)).sum()),
                interaction=b, se_cluster=se, t=t, p_wcr=p, break_date=str(brk), b_pre=float(co[1]), b_post=float(co[1] + co[4]))
res["H2"] = h2(main)

# ===================== exposure counts =====================
def counts_before(cut, inclusive=True):
    circ, ctrl = {}, {}
    for r in base:
        if not r["size_ok"]: continue
        if (r["day0"] <= cut) if inclusive else (r["day0"] < cut):
            dct = circ if r["cls"] == "circular" else ctrl if r["cls"] == "control" else None
            if dct is not None: dct.setdefault(r["ticker"], set()).add(r["event_id"])
    return {k: len(v) for k, v in circ.items()}, {k: len(v) for k, v in ctrl.items()}

# ===================== H3 =====================
i_s = cal.idx(dt.date(2026, 10, 7)); i_e = cal.idx(dt.date(2026, 10, 30))
assert cal.date(i_s - 1) == dt.date(2026, 10, 6) and cal.date(i_e) == dt.date(2026, 10, 30)
circ, ctrl = counts_before(dt.date(2026, 9, 30))
firms = sorted(set(circ) | set(ctrl)); rows3 = []
for tk in firms:
    if tk not in R.columns: continue
    zero = [cal.idx(x) + k for x in earn.get(tk, set()) for k in (0, 1) if i_s <= cal.idx(x) + k <= i_e]
    car, beta = window_car(R, tk, i_s, 0, i_e - i_s, est=(-250, -1), zero_days=zero)
    jul, sep = cal.idx(dt.date(2026, 7, 1)), cal.idx(dt.date(2026, 10, 1)) - 1
    dv = (Cl[tk].iloc[jul: sep + 1] * V[tk].iloc[jul: sep + 1]).mean()
    a0, a1 = A[tk].iloc[cal.idx(dt.date(2026, 4, 1)) - 1], A[tk].iloc[sep]
    rows3.append(dict(ticker=tk, car=car, expo=np.log1p(circ.get(tk, 0)), lctrl=np.log1p(ctrl.get(tk, 0)), beta=beta,
                      ldv=np.log(dv) if dv and dv > 0 else np.nan, ret=np.log(a1 / a0) if a0 and a1 else np.nan,
                      n_circ=circ.get(tk, 0), n_ctrl=ctrl.get(tk, 0)))
d3 = pd.DataFrame(rows3); d3.to_csv(OUT / "h3_firms.csv", index=False)
d3c = d3.dropna()
Z = np.column_stack([np.ones(len(d3c)), d3c[["lctrl", "beta", "ldv", "ret"]].values])
P = np.array([np.random.default_rng(SEED + 3 + 0).permutation(d3c["expo"].values) for _ in range(1)])
rng = np.random.default_rng(SEED + 3); P = np.array([rng.permutation(d3c["expo"].values) for _ in range(NDRAW)])
b3, p3, ci3 = perm_test(d3c["car"].values, d3c["expo"].values, Z, P, grid_halfwidth=1.0)
res["H3"] = dict(n_firms=len(d3c), dropped=sorted(set(d3.ticker) - set(d3c.ticker)), b=b3, p_perm=p3, ci_perm=ci3,
                 mean_car=float(d3c.car.mean()))

# ===================== H4 =====================
nd = [r for r in csv.DictReader(open(ROOT / "data/events/news_days.csv")) if r["status"] == "news_day"]
rows4 = []
for r in nd:
    d = dt.date.fromisoformat(r["news_day"]); i = cal.idx(d); assert cal.date(i) == d
    circ, ctrl = counts_before(d, inclusive=False)
    for tk in sorted(set(circ) | set(ctrl)):
        if tk not in R.columns: continue
        ar, beta = window_car(R, tk, i, 0, 0)
        if ar is None: continue
        dv = (Cl[tk].iloc[i - 63: i] * V[tk].iloc[i - 63: i]).mean()
        a0, a1 = A[tk].iloc[i - 127], A[tk].iloc[i - 1]
        rows4.append(dict(day=str(d), cand=r["candidate_id"], ticker=tk, ar=ar, expo=np.log1p(circ.get(tk, 0)), lctrl=np.log1p(ctrl.get(tk, 0)),
                          beta=beta, ldv=np.log(dv) if dv and dv > 0 else np.nan, ret=np.log(a1 / a0) if a0 and a1 else np.nan))
d4 = pd.DataFrame(rows4); d4.to_csv(OUT / "h4_firm_days.csv", index=False)
def h4(df, label):
    df = df.dropna().copy(); D = pd.get_dummies(df["day"]).values.astype(float)
    X = np.column_stack([df[["expo", "lctrl", "beta", "ldv", "ret"]].values, D])
    b, se, t, p = wild_restricted(X, df["ar"].values, df["ticker"].values, 0, np.random.default_rng(SEED + 4))
    return dict(label=label, n_obs=len(df), n_days=df["day"].nunique(), n_firms=df["ticker"].nunique(), b=b, se_cluster=se, t=t, p_wcr=p)
res["H4"] = h4(d4, "H4 main")

# ===================== H5 =====================
CHIPS = ["NVDA", "AMD", "AVGO", "INTC"]; CLOUD = ["ORCL", "CRWV", "NBIS", "MSFT", "GOOGL", "AMZN"]
IND = {t: CHIPS for t in CHIPS + ["MRVL", "QCOM", "MU", "TSM"]}
IND.update({t: CLOUD for t in CLOUD + ["IREN", "APLD", "CIFR", "WULF", "CORZ", "HUT", "BTDR", "AKAM", "SPCX"]})
rows5 = []
for e in main.to_dict("records"):
    riv = [t for t in IND.get(e["ticker"], []) if t != e["ticker"] and t not in e["parties"]]
    cars = []
    for t in riv:
        win = {e["i0"] + k for k in range(-1, e["span"] + 2)}
        if any(cal.idx(x) in win for x in earn.get(t, set())): continue
        c = window_car(R, t, e["i0"], -1, 1 + e["span"])[0]
        if c is not None: cars.append(c)
    if cars: rows5.append(dict(ids=e["ids"], ticker=e["ticker"], cls=e["cls"], post=e["post"], day0=e["day0"], rival_car=float(np.mean(cars)), n_rivals=len(cars)))
d5 = pd.DataFrame(rows5); d5.to_csv(OUT / "h5_rivals.csv", index=False)
C5 = (d5.cls == "circular").astype(float).values
P = strat_perms(C5, d5.post.values, np.random.default_rng(SEED + 5))
b5, p5, ci5 = perm_test(d5.rival_car.values, C5, np.ones((len(d5), 1)), P)
res["H5"] = dict(n=len(d5), n_circ=int(C5.sum()), n_ctrl=int(len(C5) - C5.sum()), diff=b5, p_perm=p5, ci_perm=ci5,
                 mean_circ=float(d5.rival_car[C5 == 1].mean()), mean_ctrl=float(d5.rival_car[C5 == 0].mean()))
res["Holm"] = holm({"H2": res["H2"]["p_wcr"], "H3": res["H3"]["p_perm"], "H4": res["H4"]["p_wcr"], "H5": res["H5"]["p_perm"]})

# ===================== Section 7 checks and robustness =====================
chk = []
chk.append(h1(main, "car_leak", "Leaks: CAR[-5,-2]"))
chk.append(h1(sample(EV, key="car_placebo"), "car_placebo", "Placebo: day 0 moved 30 trading days earlier"))
chk.append(h1(sample(EV, side="buyer"), label="Buyer side"))
EVa = add_cars(merge(member_rows("announce"))); chk.append(h1(sample(EVa), label="Day 0 = official announcement date"))
chk.append(h1(sample(EV, key="car_0"), "car_0", "Window [0]"))
chk.append(h1(sample(EV, key="car_05"), "car_05", "Window [0,+5]"))
chk.append(h1(sample(EV, key="car_smh"), "car_smh", "SMH benchmark"))
chk.append(h1(sample(EV, key="car_ff"), "car_ff", "Fama-French 5 + momentum (events to 30 Sep 2026)"))
chk.append(h1(sample(EV, key="car_madj"), "car_madj", "Market-adjusted (beta = 1)"))
# (a) strict BIS: equity-only financing legs make a deal circular; others become control
ra = member_rows()
for r in ra:
    if r["cls"] == "circular" and NONEQ.search(r["fin"]): r["cls"] = "control"
chk.append(h1(sample(add_cars(merge(ra))), label="(a) Strict BIS: equity only"))
chk.append(h1(sample(EV, size=False), label="(b) All deals, no size threshold", impute_value=True))
rc = [r for r in member_rows() if not (r["cls"] == "circular" and r["fdir"] not in ("supplier_finances_buyer", "supplier_to_buyer"))]
chk.append(h1(sample(add_cars(merge(rc))), label="(c) Vendor-financed circular vs control"))
top3 = main.sort_values("value", ascending=False).head(3).index
chk.append(h1(main.drop(index=top3), label="Drop the three largest deals"))
chk.append(h1(main[[("CRWV" not in p) for p in main.parties]], label="Drop CoreWeave"))
lo, hi = np.percentile(main.car, [1, 99]); mw = main.copy(); mw["car_w"] = mw.car.clip(lo, hi)
chk.append(h1(mw, "car_w", "Winsorised at 1st/99th percentiles"))
chk.append(h1(main[~main["flags"].str.contains("BUYER_PREPAYMENT|BUYER_FUNDED_CAPEX")], label="Without buyer prepayment / buyer-funded capex flags"))
r15 = member_rows()
for r in r15:
    if r["cls"] == "ambiguous" and "NO_CLEAR_COMMERCIAL_LEG" in r["flags"] and r["fdir"] not in ("", "none", "third_party"): r["cls"] = "circular"
chk.append(h1(sample(add_cars(merge(r15))), label="R15 events coded circular"))
r52 = member_rows()
for r in r52:
    if r["event_id"] == "E52": r["cls"] = "control"
chk.append(h1(sample(add_cars(merge(r52))), label="E52 Nvidia-SpaceX coded control"))
chk.append(h1(main[~main.ids.str.contains("E53")], label="Without E53 (commercial leg via E17)"))
amd = dict(event_id="E30b", **{"class": "circular"}, side="supplier", ticker="AMD", day0="2026-11-10",
           _deal=dict(deals["E30"], largest_leg_usd_bn="2.5", flags="ROBUSTNESS_ONLY", announce_date=""))
chk.append(h1(sample(add_cars(merge(member_rows(extra=[amd])))), label="AMD $2.5B placement as a new event (10 Nov 2026)"))
chk.append(h1(sample(add_cars(merge(base, gap=0))), label="Same-day merges only (as firm_events.csv)"))
res["checks_H1"] = chk
res["checks_H2"] = [h2(main, dt.date(2025, 9, 23), "H2 break 23 Sep 2025"), h2(main, dt.date(2025, 10, 23), "H2 break 23 Oct 2025")]
res["checks_H4"] = [h4(d4[~d4.day.isin(["2026-07-27", "2026-08-17"])], "H4 without 27 Jul and 17 Aug 2026")]
# leak mean for circular events
lk = main[main.cls == "circular"].car_leak.dropna(); res["leak_mean_circ"] = dict(mean=float(lk.mean()), n=len(lk), se=float(lk.std(ddof=1) / np.sqrt(len(lk))))
main.drop(columns=["parties"]).to_csv(OUT / "h1_main_sample.csv", index=False)
json.dump(res, open(OUT / "results.json", "w"), indent=1, default=str)
print(json.dumps({k: res[k] for k in ("H1", "H2", "H3", "H4", "H5", "Holm", "sample_notes")}, indent=1, default=str))
