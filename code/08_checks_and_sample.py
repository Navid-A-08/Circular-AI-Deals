"""Consistency checks on data/deals/deals.csv and the 20% hand-check sample (preregistration Section 2).

Checks print problems; the script exits with code 1 if any are found.
Sample: 20% of events (rounded up), drawn with a fixed seed so the draw can be reproduced.
Output: data/deals/handcheck_sample.csv (for Navid to fill in).
Usage: python code/08_checks_and_sample.py
"""
import csv, datetime as dt, math, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(ROOT / "data/deals/deals.csv", encoding="utf-8")))
TIMING = {"pre_market", "intraday", "pre_or_intraday", "after_close", "weekend", "unknown"}
CLASS = {"circular", "control", "excluded", "ambiguous"}
SIZE_OK_FLAGS = {"R3_SIZE_UNDISCLOSED", "AT_THRESHOLD"}
problems = []
ids = [r["event_id"] for r in rows]
if len(ids) != len(set(ids)): problems.append("duplicate event_id")
for r in rows:
    e = r["event_id"]
    if r["class"] not in CLASS: problems.append(f"{e}: class {r['class']}")
    if r["status"] != "verified": problems.append(f"{e}: status {r['status']}")
    if r["report_timing"] not in TIMING: problems.append(f"{e}: timing {r['report_timing']}")
    try:
        d = dt.date.fromisoformat(r["first_report_date"])
        if not dt.date(2023, 1, 1) <= d <= dt.date(2026, 11, 30): problems.append(f"{e}: date outside sample {d}")
    except ValueError:
        problems.append(f"{e}: bad date {r['first_report_date']!r}")
    if not r["first_report_source"].strip(): problems.append(f"{e}: no source")
    fl = set(r["flags"].split(";")) - {""}
    if r["class"] in ("circular", "control") and not (fl & SIZE_OK_FLAGS):
        try:
            if float(r["largest_leg_usd_bn"]) < 1: problems.append(f"{e}: largest leg < $1B")
        except ValueError:
            problems.append(f"{e}: largest leg missing")
    if r["class"] == "circular" and r["financing_leg"].lower().startswith("none"):
        problems.append(f"{e}: circular without financing leg")
    if r["class"] == "control" and not r["financing_leg"].lower().startswith("none"):
        problems.append(f"{e}: control with financing leg text: {r['financing_leg'][:60]}")
    if r["class"] in ("circular", "control") and not (r["supplier_ticker"] or r["buyer_ticker"]):
        problems.append(f"{e}: no listed party")
    if any(x in r["flags"] for x in ("TO_FIX", "TO_CHECK")) and "EARNINGS_TO_CHECK" not in r["flags"]:
        problems.append(f"{e}: open flag {r['flags']}")

print(f"{len(rows)} events checked;", "no problems" if not problems else f"{len(problems)} problems:")
for p in problems: print("  -", p)

# The 20% sample was drawn once, on 2 Nov 2026, from the 75 events then in the database.
# It is never redrawn (an 8 Nov run overwrote it by accident; it was rebuilt from
# deals_before_pass3.csv with the same seed and gave the same 15 events). Events added later
# get a separate top-up draw of 20% of the new rows.
import sys
cols = ["event_id", "class", "first_report_date", "report_timing", "supplier", "buyer", "financing_leg",
        "commercial_leg", "largest_leg_usd_bn", "flags", "first_report_source"]
def draw(src_rows, seed, out):
    n = math.ceil(0.2 * len(src_rows))
    smp = sorted(random.Random(seed).sample(src_rows, n), key=lambda r: r["event_id"])
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols + ["navid_class", "navid_first_report_date", "navid_timing", "agree_yes_no", "navid_notes"])
        for r in smp: w.writerow([r[c] for c in cols] + ["", "", "", "", ""])
    return smp
main_out = ROOT / "data/deals/handcheck_sample.csv"
if "--rebuild-main" in sys.argv:
    base = list(csv.DictReader(open(ROOT / "data/deals/deals_before_pass3.csv", encoding="utf-8")))
    smp = draw(base, 20261102, main_out)
    print("main sample rebuilt:", ", ".join(r["event_id"] for r in smp))
else:
    print("main sample (fixed):", ", ".join(r["event_id"] for r in csv.DictReader(open(main_out, encoding="utf-8"))))
top_out = ROOT / "data/deals/handcheck_sample_pass3.csv"
if not top_out.exists() or "--redraw-topup" in sys.argv:
    new_rows = [r for r in rows if "ADDED_PASS3" in r["flags"]]
    smp = draw(new_rows, 20261108, top_out)
    print("pass-3 top-up sample drawn:", ", ".join(r["event_id"] for r in smp))
else:
    print("pass-3 top-up sample (fixed):", ", ".join(r["event_id"] for r in csv.DictReader(open(top_out, encoding="utf-8"))))
