"""Build firm-events, day 0 and the earnings exclusion (preregistration Sections 4-5). No prices used.

Day 0: the first NYSE trading day on or after first_report_date; if the report came after the close
or on a weekend/holiday, the next trading day (rule R6 for the report itself).
Earnings exclusion: drop a firm-event if the first trading day after that firm's earnings release
falls in [day0-1, day0+1] (trading days).
Earnings dates: SEC 8-K Item 2.02 acceptance times (data/events/earnings_8k.csv); for 6-K filers, a
hand-checked list (data/events/earnings_6k_hand.csv) covering the weeks around each of their events.
Same firm, same day 0 -> one merged firm-event (R7): column r7_group.
Usage: python code/05_firm_events.py
"""
import csv, datetime as dt, pathlib
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[1]
ET = ZoneInfo("America/New_York")
HOL = {dt.date.fromisoformat(d) for d in """
2022-01-17 2022-02-21 2022-04-15 2022-05-30 2022-06-20 2022-07-04 2022-09-05 2022-11-24 2022-12-26
2023-01-02 2023-01-16 2023-02-20 2023-04-07 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-11-23 2023-12-25
2024-01-01 2024-01-15 2024-02-19 2024-03-29 2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-11-28 2024-12-25
2025-01-01 2025-01-09 2025-01-20 2025-02-17 2025-04-18 2025-05-26 2025-06-19 2025-07-04 2025-09-01 2025-11-27 2025-12-25
2026-01-01 2026-01-19 2026-02-16 2026-04-03 2026-05-25 2026-06-19 2026-07-03 2026-09-07 2026-11-26 2026-12-25
""".split()}

def is_td(d): return d.weekday() < 5 and d not in HOL
def next_td(d, include=True):
    d = d if include else d + dt.timedelta(1)
    while not is_td(d): d += dt.timedelta(1)
    return d
def shift(d, n):
    step = 1 if n > 0 else -1
    for _ in range(abs(n)):
        d += dt.timedelta(step)
        while not is_td(d): d += dt.timedelta(step)
    return d

def day0(date, timing):
    d = dt.date.fromisoformat(date)
    return next_td(d, include=timing not in ("after_close", "weekend"))

def first_day_after_release(ts_et):
    d = ts_et.date()
    if not is_td(d): return next_td(d)
    t = ts_et.hour * 60 + ts_et.minute
    return d if t < 16 * 60 else next_td(d, include=False)   # before close -> same day reacts

# earnings first-reaction days by ticker
earn = {}
for r in csv.DictReader(open(ROOT / "data/events/earnings_8k.csv")):
    ts = dt.datetime.fromisoformat(r["acceptance_utc"].replace("Z", "+00:00")).astimezone(ET)
    earn.setdefault(r["ticker"], set()).add(first_day_after_release(ts))
for r in csv.DictReader(open(ROOT / "data/events/earnings_6k_hand.csv")):
    d = dt.date.fromisoformat(r["release_date"])
    earn.setdefault(r["ticker"], set()).add(next_td(d, include=r["timing"] != "after_close"))

US = lambda t: t and not t.endswith(".KS") and t not in ("(pre-IPO)",) and "?" not in t
out = []
for r in csv.DictReader(open(ROOT / "data/deals/deals.csv", encoding="utf-8")):
    if r["class"] not in ("circular", "control", "ambiguous"): continue
    d0 = day0(r["first_report_date"], r["report_timing"])
    for side, tks in (("supplier", r["supplier_ticker"]), ("buyer", r["buyer_ticker"])):
        for tk in [t for t in tks.split(";") if US(t)]:
            win = {shift(d0, -1), d0, shift(d0, 1)}
            hit = sorted(win & earn.get(tk, set()))
            out.append(dict(event_id=r["event_id"], **{"class": r["class"]}, side=side, ticker=tk,
                            first_report_date=r["first_report_date"], report_timing=r["report_timing"],
                            day0=d0.isoformat(), earnings_day_in_window=";".join(x.isoformat() for x in hit),
                            earnings_excluded=int(bool(hit)), no_earnings_data=int(tk not in earn),
                            r7_group=f"{tk}_{d0.isoformat()}", flags=r["flags"]))
cnt = {}
for o in out: cnt[o["r7_group"]] = cnt.get(o["r7_group"], 0) + 1
for o in out: o["r7_merged"] = int(cnt[o["r7_group"]] > 1)
f = ROOT / "data/events/firm_events.csv"
w = csv.DictWriter(open(f, "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)

from collections import Counter
print("firm-events:", len(out), "| earnings-excluded:", sum(o["earnings_excluded"] for o in out),
      "| tickers without earnings data:", sorted({o["ticker"] for o in out if o["no_earnings_data"]}))
usable = {}
for o in out:
    if o["earnings_excluded"]: continue
    usable.setdefault((o["class"], o["side"]), set()).add(o["r7_group"])
for k, v in sorted(usable.items()): print(k, "usable firm-events after R7 merge:", len(v))
print("excluded:", [(o["event_id"], o["ticker"], o["day0"], o["earnings_day_in_window"]) for o in out if o["earnings_excluded"]])
