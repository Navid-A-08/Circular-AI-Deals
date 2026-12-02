"""Sweep pass 2 for 23-30 Nov 2026 (final pre-freeze sweep) and timing fixes for the 10 Nov placement rows.
No price data. Usage: python code/15_sweep_nov30.py
"""
import csv, pathlib
P = pathlib.Path("data/deals/deals.csv"); LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8"))); cols = list(rows[0].keys())
byid = {r["event_id"]: r for r in rows}; log = []

# 1. The S-1/A of 10 Nov 2026 was public before 09:53 ET (GuruFocus: MSFT quote at 09:53 ET 'as the amended filing confirmed' its purchase)
for eid in ("E54", "E55", "K49", "K50"):
    r = byid[eid]; old = r["report_timing"]; r["report_timing"] = "pre_or_intraday"
    r["coder_notes"] += " | Sweep 30 Nov: filing public by 09:53 ET on 10 Nov (GuruFocus), so timing pre_or_intraday; day 0 unchanged."
    log.append([eid, "report_timing", old, "pre_or_intraday"])

# 2. E55 and E30: what the filing's cover page says
r = byid["E55"]
r["coder_notes"] += (" | Sweep 30 Nov: the S-1/A cover page uses 'previously committed investment obligations' for Google only; "
                     "nothing in the cover or summary ties Microsoft's $1.0B to its up-to-$5B commitment. Kept circular; flag kept for author confirmation.")
log.append(["E55", "coder_notes", "", "filing wording checked"])
r = byid["E30"]
r["coder_notes"] += (" | Sweep 30 Nov: the S-1/A cover page does not itself say AMD's $2.5B counts against the $5B commitment (secondary source only); "
                     "if it is new money, this would be a new event like E54. For author confirmation.")
log.append(["E30", "coder_notes", "", "acceleration claim unconfirmed in filing cover"])

# 3. New row seen in this sweep (deal of 16 Nov missed by pass 1)
new = dict(event_id="K51", **{"class": "excluded"}, status="verified", first_report_date="2026-11-16", report_timing="unknown",
    first_report_source="TensorWave announcement Mon 16 Nov 2026: six-year agreement to provide OpenAI with 457 MW of AMD-based AI infrastructure (MI455X), first capacity H1 2027",
    announce_date="2026-11-16", supplier="TensorWave", supplier_ticker="", buyer="OpenAI", buyer_ticker="",
    financing_leg="none", financing_direction="none", financing_usd_bn="", commercial_leg="457 MW of AMD-based compute for six years",
    commercial_usd_bn="", largest_leg_usd_bn="", flags="ADDED_SWEEP_NOV30;NO_LISTED_PARTY",
    coder_notes="Neither party listed on the event date (as K44). AMD supplies the chips but is not a party to this contract.")
assert set(new) == set(cols) and new["event_id"] not in byid
rows.append(new); log.append(["K51", "NEW_ROW", "", "excluded"])
w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)

# 4. News-day candidates 23-30 Nov
NP = pathlib.Path("data/events/news_days_candidates.csv")
nr = list(csv.DictReader(open(NP, encoding="utf-8"))); nc = list(nr[0].keys()); ids = {r["candidate_id"] for r in nr}
add = [
 ["X22", "2026-11-24", "unknown", "", "Bloomberg (MUFG Americas CFO interview)", "none (AI data center loans in general)",
  "Banks offload AI data center loans at discounts as construction and power risks mount", "exclude",
  "Market-wide, not a specific arrangement (as X16)"],
 ["X23", "2026-11-25", "unknown", "", "Bloomberg", "several Asian loans (Bridge Data Centres $6.6B, Digital Halo, GMI Cloud $300M, others)",
  "Lenders pause or delay billions of Asian data center loans tied to ByteDance, Alibaba and Tencent after the US chip-licence rule", "exclude",
  "Main subject is lending across many arrangements after a regulatory change (as X06); no single arrangement is the subject"],
 ["X24", "2026-11-30", "intraday", "", "Bloomberg", "CoreWeave $4.3B delayed-draw loan backed by its Meta contract",
  "CoreWeave launches a $4.3B GPU-backed loan expected to be rated investment grade", "exclude",
  "A financing launched, no doubt or failure reported"],
]
for a in add:
    assert a[0] not in ids; nr.append(dict(zip(nc, a))); log.append([a[0], "news_candidate", "", a[7]])
w = csv.DictWriter(open(NP, "w", newline="", encoding="utf-8"), fieldnames=nc); w.writeheader(); w.writerows(nr)

with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    for x in log: lw.writerow(["2026-11-30", "sweep_nov30"] + x)
print(len(log), "changes;", len(rows), "rows")
