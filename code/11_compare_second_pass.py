"""Compare the blind second coding pass (data/deals/second_pass/batch1-4.csv) with deals.csv.

The second coders saw only data/deals/blind_input*.csv; blind ids are mapped back here with
blind_map*.csv. Output: data/deals/second_pass_comparison.csv (one row per event, agreement on
class, day 0, timing and supplier ticker). No price data.
"""
import csv, pathlib, datetime as dt
ROOT = pathlib.Path(__file__).resolve().parents[1]
src = (ROOT / "code/05_firm_events.py").read_text().split("# earnings first-reaction days")[0]
ns = {"__file__": str(ROOT / "code/05_firm_events.py")}; exec(src, ns)
day0, shift = ns["day0"], ns["shift"]
R = pathlib.Path(__file__).resolve().parents[1] / "data" / "deals"
deals = {r["event_id"]: r for r in csv.DictReader(open(R / "deals.csv", encoding="utf-8"))}
bmap = {}
for f in ("blind_map.csv", "blind_map_pass3.csv"):
    for r in csv.DictReader(open(R / f, encoding="utf-8")): bmap[r["blind_id"]] = r["event_id"]
sec = {}
for i in range(1, 5):
    for r in csv.DictReader(open(R / "second_pass" / f"batch{i}.csv", encoding="utf-8")):
        r["_batch"] = i; sec[r["blind_id"].strip()] = r
def tk(s): return ";".join(sorted(t.strip().upper() for t in (s or "").replace(",", ";").split(";") if t.strip() and t.strip().lower() not in ("none", "")))
def timing(s):
    s = (s or "").strip().lower()
    return "pre_market" if s in ("pre_market", "pre_or_intraday") and False else s
out = []
for b, e in sorted(bmap.items()):
    d, s = deals[e], sec.get(b)
    if s is None: out.append(dict(blind_id=b, event_id=e, missing="yes")); continue
    sdate = s.get("first_report_date", "").strip(); stim = (s.get("first_report_timing") or s.get("report_timing") or "").strip()
    sup1 = tk(d["supplier_ticker"]); sup2 = tk(s.get("supplier_us_ticker") or s.get("supplier_ticker"))
    out.append(dict(blind_id=b, event_id=e, batch=s["_batch"],
        class_db=d["class"], class_2nd=s["class"].strip(), agree_class="yes" if d["class"] == s["class"].strip() else "no",
        date_db=d["first_report_date"], date_2nd=sdate, agree_date="yes" if d["first_report_date"] == sdate else "no",
        timing_db=d["report_timing"], timing_2nd=stim,
        day0_db=str(day0(d["first_report_date"], d["report_timing"])) if d["first_report_date"] else "",
        day0_2nd=str(day0(sdate, stim)) if sdate else "",
        supplier_db=sup1, supplier_2nd=sup2, agree_supplier="yes" if sup1 == sup2 else "no",
        agree_day0="",
        largest_db=d["largest_leg_usd_bn"], largest_2nd=s.get("largest_leg_usd_bn", ""),
        notes_2nd=s.get("notes", "")[:600]))
for o in out:
    if o.get("day0_db") and o.get("day0_2nd"):
        a, b2 = dt.date.fromisoformat(o["day0_db"]), dt.date.fromisoformat(o["day0_2nd"])
        o["agree_day0"] = "same" if a == b2 else ("within_window" if shift(a, -1) <= b2 <= shift(a, 1) else "no")
cols = list(out[0].keys())
w = csv.DictWriter(open(R / "second_pass_comparison.csv", "w", newline="", encoding="utf-8"), fieldnames=cols, extrasaction="ignore")
w.writeheader(); w.writerows(out)
n = len(out); ac = sum(o.get("agree_class") == "yes" for o in out); ad = sum(o.get("agree_date") == "yes" for o in out)
asup = sum(o.get("agree_supplier") == "yes" for o in out)
from collections import Counter
print("day-0 trading day:", Counter(o.get("agree_day0") for o in out))
print(f"{n} events | class agree {ac}/{n} | day-0 date agree {ad}/{n} | supplier ticker agree {asup}/{n}")
for o in out:
    if o.get("agree_class") == "no" or o.get("agree_day0") not in ("same",):
        print(o["blind_id"], o["event_id"], o.get("agree_day0"), "| class", o["class_db"], "->", o["class_2nd"], "| date", o["date_db"], o["timing_db"], "->", o["date_2nd"], o["timing_2nd"], "| sup", o["supplier_db"], "->", o["supplier_2nd"])
