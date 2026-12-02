"""H4 news days (preregistration Section 6): apply the earnings rule to the hand-coded candidates.

A news day is dropped if Nvidia, Microsoft, Alphabet, Amazon, Meta, Oracle or AMD released earnings
(ET date of the 8-K Item 2.02 acceptance) on the news day or on the previous trading day.
Input: data/events/news_days_candidates.csv (coded from news only). Output: data/events/news_days.csv
No prices are used. Usage: python code/06_news_days.py
"""
import csv, datetime as dt, pathlib, importlib.util
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[1]
# reuse the trading calendar from 05_firm_events.py without running the firm-event build
src = (ROOT / "code/05_firm_events.py").read_text().split("# earnings first-reaction days")[0]
ns = {"__file__": str(ROOT / "code/05_firm_events.py")}; exec(src, ns)
shift, is_td = ns["shift"], ns["is_td"]
ET = ZoneInfo("America/New_York")
BIG = {"NVDA", "MSFT", "GOOGL", "AMZN", "META", "ORCL", "AMD"}

rel = {}
for r in csv.DictReader(open(ROOT / "data/events/earnings_8k.csv")):
    if r["ticker"] not in BIG: continue
    d = dt.datetime.fromisoformat(r["acceptance_utc"].replace("Z", "+00:00")).astimezone(ET).date()
    rel.setdefault(d, set()).add(r["ticker"])

out = []
for c in csv.DictReader(open(ROOT / "data/events/news_days_candidates.csv")):
    if not c["decision"].startswith("include") or not c["news_day"]: continue
    nd = dt.date.fromisoformat(c["news_day"]); assert is_td(nd), c
    prev = shift(nd, -1)
    hits = sorted((rel.get(nd, set()) | rel.get(prev, set())))
    final = "drop_earnings" if hits else "news_day"
    out.append(dict(candidate_id=c["candidate_id"], news_day=c["news_day"], outlet=c["outlet"],
                    specific_arrangement=c["specific_arrangement"], earnings_conflict=";".join(hits),
                    status=final, note="OVERLAPS_DEAL_EVENT" if c["candidate_id"] in ("N03", "N04") else ""))
w = csv.DictWriter(open(ROOT / "data/events/news_days.csv", "w", newline=""), fieldnames=list(out[0]))
w.writeheader(); w.writerows(out)
for o in out: print(o["candidate_id"], o["news_day"], o["status"], o["earnings_conflict"], o["note"])
