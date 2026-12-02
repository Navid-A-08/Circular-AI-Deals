"""November sweep, part 2 (13 Nov 2026), X09 decision and pass-3 top-up hand-check. No price data.
Usage: python code/13_sweep_nov13.py
"""
import csv, pathlib
P = pathlib.Path("data/deals/deals.csv"); LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8"))); cols = list(rows[0].keys())
byid = {r["event_id"]: r for r in rows}; log = []
new = dict(event_id="E52", **{"class": "circular"}, status="verified", first_report_date="2026-10-06", report_timing="after_close",
    first_report_source="Financial Times Tue 6 Oct 2026 after the close (SpaceX in talks to raise $40B, led by Apollo, to buy Nvidia chips: ~$10B bank loans + ~$30B IG debt); Reuters and Bloomberg same evening. SpaceX filing Mon 26 Oct 2026: binding ~$40B commitment, Apollo-managed SPV buys the chips and leases them to SpaceX",
    announce_date="2026-10-26", supplier="Nvidia", supplier_ticker="NVDA", buyer="SpaceX (SpaceXAI)", buyer_ticker="SPCX",
    financing_leg="Nvidia equity in xAI (Series C, Dec 2024; strategic investor in Series E, Jan 2026), now SpaceX equity after the Feb 2026 merger",
    financing_direction="supplier_finances_buyer", financing_usd_bn="",
    commercial_leg="about $47.3B of Nvidia Vera Rubin GPU equipment for SpaceX, bought by an Apollo-managed SPV with ~$40B of debt plus a $7B SpaceX lease prepayment, leased to SpaceX for ~5 years from H1 2027",
    commercial_usd_bn="40", largest_leg_usd_bn="40",
    flags="ADDED_SWEEP_NOV13;TALKS_WITH_TERMS;SPV_LOOK_THROUGH;MERGED_ENTITY_STAKE;VALUE_EST",
    coder_notes="Day 0 = first report naming the chip purchase and an amount (R11). Circular because Nvidia's xAI stakes (within 24 months) became SpaceX equity; robustness: control if stakes held via a merged entity are not counted. Commercial leg runs through a lease SPV (look-through, as E13). $40B = financing on day 0; $47.3B equipment in the 26 Oct filing. NVDA earnings 26 Aug and 17 Nov, SPCX earnings 20 Oct: outside the window.")
assert set(new) == set(cols)
rows.append(new); log.append(["E52", "NEW_ROW", "", "circular"])
w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)

# News-day candidates
NP = pathlib.Path("data/events/news_days_candidates.csv")
nr = list(csv.DictReader(open(NP, encoding="utf-8"))); nc = list(nr[0].keys())
for r in nr:
    if r["candidate_id"] == "X09":
        old = dict(r)
        r.update(publication_date="2026-05-03", publication_timing="weekend", outlet="Financial Times (no WSJ report found); Bloomberg follow-up later in 2026",
                 decision="exclude", reason="No WSJ report could be dated. The same facts (JPMorgan/MUFG spent more than six months distributing the $38B Oracle-leased loan, some pieces sold at a discount) were in the FT piece of 3 May 2026, which is X06 (excluded, confirmed by the author); a later Bloomberg follow-up said less than $1B was left to place, which is not doubt or failure")
        log.append(["X09", "news_candidate", old["decision"], "exclude"])
add = [
 ["X15", "", "unknown", "", "The Information (not yet dated)", "Nvidia guarantee for OpenAI's Ohio lease", "Interim CEO Colette Kress was reported to have opposed the $105B OpenAI guarantee", "pending", "Seen only in a secondary blog post; to be dated from The Information before the freeze or dropped. Nvidia's CEO resigned 11 Nov 2026 (8-K 12 Nov), a firm-specific confound in any case"],
 ["X16", "2026-11-09", "unknown", "", "Reuters / Semafor", "none (market-wide)", "Banks and investors grow wary of AI debt; loan portfolios shopped at discounts", "exclude", "Market-wide, not a specific arrangement (as X08); Semafor is not a listed outlet"],
 ["X17", "2026-11-04", "unknown", "", "Bloomberg", "SpaceX ~$40B GPU financing (E52)", "Goldman and Apollo start selling pieces of the SpaceX chip financing", "exclude", "Syndication of a committed deal, no doubt or failure reported"],
]
ids = {r["candidate_id"] for r in nr}
for a in add:
    assert a[0] not in ids; nr.append(dict(zip(nc, a)))
w = csv.DictWriter(open(NP, "w", newline="", encoding="utf-8"), fieldnames=nc); w.writeheader(); w.writerows(nr)

# Pass-3 top-up hand-check results (checked against the blind second pass and the sources)
HP = pathlib.Path("data/deals/handcheck_results_pass3.csv")
res = [["event_id","coded_class","coded_date","check_class","check_first_report_date","agree_class","agree_date","result","evidence","checked_by"],
 ["E51","circular","2026-10-26","circular","2026-10-26","yes","yes","agree; timing set to pre_market","S-1 accepted 26 Oct 2026 09:00 ET; second coder B98 the same","assistant + blind second coder"],
 ["K34","control","2026-01-27","control","2026-01-27","yes","yes","agree","CNBC first, Reuters premarket 27 Jan; second coder B94 the same","assistant + blind second coder"],
 ["K35","control","2026-06-22","control","2026-06-22","yes","yes","agree (timing intraday vs unknown, same day 0)","CNBC 22 Jun; second coder B84","assistant + blind second coder"],
 ["K37","control","2026-10-26","control","2026-10-26","yes","yes","agree; size coded as the ~$75B increment (second coder used the $120.5B ceiling)","S-1 accepted 26 Oct 2026 09:00 ET; second coder B87","assistant + blind second coder"],
 ["K39","excluded","2025-12-17","excluded","2025-12-17","yes","yes","agree","Hut 8 release 06:15 ET and 8-K; second coder B93","assistant + blind second coder"]]
with open(HP, "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows(res)

with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    for x in log: lw.writerow(["2026-11-13", "sweep_nov13"] + x)
print(len(log), "changes;", len(rows), "rows")
