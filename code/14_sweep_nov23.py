"""Sweep pass 1 for 14-22 Nov 2026 (run 23 Nov 2026), plus the Anthropic IPO placement of 10 Nov 2026
missed by the 13 Nov sweep. No price data.
Usage: python code/14_sweep_nov23.py
"""
import csv, pathlib
P = pathlib.Path("data/deals/deals.csv"); LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8"))); cols = list(rows[0].keys())
byid = {r["event_id"]: r for r in rows}; log = []
SRC_PP = "Anthropic Form S-1/A (Amendment No. 2) filed Tue 10 Nov 2026: $26.0B concurrent private placement of Class N stock at the IPO price (Google $10.0B, Nvidia $10.0B, AMD $2.5B, Broadcom, Micron and Microsoft $1.0B each, TSMC $0.5B); Reuters reported the filing the same day"
base = dict(status="verified", announce_date="2026-11-10", buyer="Anthropic", buyer_ticker="",
            financing_direction="supplier_finances_buyer")
new = [
 dict(base, event_id="E53", **{"class": "circular"}, first_report_date="2026-09-11", report_timing="after_close",
      first_report_source="Reuters Fri 11 Sep 2026 (23:35 UTC, 19:35 ET): Nvidia in talks to invest up to $10B in Anthropic's IPO as an anchor investor; Bloomberg Government same evening. Confirmed by the S-1/A of 10 Nov 2026 ($10.0B in the concurrent placement)",
      supplier="Nvidia", supplier_ticker="NVDA", financing_leg="$10B of Anthropic Class N stock at the IPO price (new; in addition to the up-to-$10B investment of Nov 2025, E17)",
      financing_usd_bn="10", commercial_leg="Anthropic commitment to up to 1 GW of compute on Nvidia systems (E17, Nov 2025; within 24 months)", commercial_usd_bn="", largest_leg_usd_bn="10",
      flags="ADDED_SWEEP_NOV23;MISSED_EARLIER;TALKS_WITH_TERMS;FOLLOW_ON;R15_CHECK",
      coder_notes="Day 0 = first report of talks with an amount (R6/R11). Commercial leg as coded in E17 (no stated dollar amount with Nvidia itself; Anthropic's other Nvidia-based compute is bought from providers): robustness without it. NVDA earnings 26 Aug and 17 Nov: outside the window. Anthropic not listed on day 0 (R14)."),
 dict(base, event_id="E54", **{"class": "circular"}, first_report_date="2026-11-10", report_timing="unknown", first_report_source=SRC_PP,
      supplier="Broadcom", supplier_ticker="AVGO", financing_leg="$1.0B of Anthropic Class N stock at the IPO price (new equity; in addition to the convertible notes of E41)",
      financing_usd_bn="1", commercial_leg="five-year TPU equipment leases with Broadcom and financing entities (E29, E34, E41; rent about $161.2B per the S-1)", commercial_usd_bn="", largest_leg_usd_bn="1",
      flags="ADDED_SWEEP_NOV23;MISSED_EARLIER;FOLLOW_ON;S1_DISCLOSURE",
      coder_notes="New financing leg on an existing commercial relationship (as E07). Size coded as the new $1B (as E07). Filing time on 10 Nov not yet confirmed: timing unknown. AVGO earnings in Dec: outside the window. Anthropic not listed on day 0 (R14)."),
 dict(base, event_id="E55", **{"class": "circular"}, first_report_date="2026-11-10", report_timing="unknown", first_report_source=SRC_PP,
      supplier="Microsoft (Azure)", supplier_ticker="MSFT", financing_leg="$1.0B of Anthropic Class N stock at the IPO price",
      financing_usd_bn="1", commercial_leg="Azure commitment of at least $47.2B (up to $49.2B), Nov 2026-Jun 2033 (E17, E51)", commercial_usd_bn="", largest_leg_usd_bn="1",
      flags="ADDED_SWEEP_NOV23;MISSED_EARLIER;FOLLOW_ON;S1_DISCLOSURE;ACCELERATION_UNCLEAR",
      coder_notes="Secondary sources call the $1B new, but it may count against Microsoft's existing up-to-$5B commitment (E17), as Google's and AMD's purchases do; if so it is not a new event. For author confirmation. MSFT earnings 28 Oct: outside the window."),
 dict(base, event_id="K49", **{"class": "ambiguous"}, first_report_date="2026-11-10", report_timing="unknown", first_report_source=SRC_PP,
      supplier="Micron Technology", supplier_ticker="MU", financing_leg="$1.0B of Anthropic Class N stock at the IPO price", financing_usd_bn="1",
      commercial_leg="none stated (no buy, lease or rent between Micron and Anthropic in the filing)", commercial_usd_bn="", largest_leg_usd_bn="1",
      financing_direction="supplier_finances_buyer", flags="ADDED_SWEEP_NOV23;NO_CLEAR_COMMERCIAL_LEG",
      coder_notes="R15: no stated commercial leg. Micron's memory reaches Anthropic through chip and system vendors."),
 dict(base, event_id="K50", **{"class": "ambiguous"}, first_report_date="2026-11-10", report_timing="unknown",
      first_report_source=SRC_PP + "; TSMC board approval announced the same day (up to $500M each in Anthropic and OpenAI)",
      supplier="TSMC", supplier_ticker="TSM", financing_leg="$0.5B of Anthropic Class N stock at the IPO price", financing_usd_bn="0.5",
      commercial_leg="none stated (TSMC makes chips for Anthropic's suppliers, not for Anthropic)", commercial_usd_bn="", largest_leg_usd_bn="0.5",
      flags="ADDED_SWEEP_NOV23;NO_CLEAR_COMMERCIAL_LEG;FOREIGN_FILER",
      coder_notes="R15: no stated commercial leg. Was 'seen, not coded' in the 13 Nov sweep; now coded ambiguous for consistency with K49. TSMC files results on Form 6-K (mid-Oct, mid-Jan): outside the window."),
]
for n in new:
    assert set(n) == set(cols), set(n) ^ set(cols); assert n["event_id"] not in byid
    rows.append(n); log.append([n["event_id"], "NEW_ROW", "", n["class"]])
for eid, note in [("E45", "Google's $10.0B in the IPO placement (S-1/A 10 Nov 2026) exercises the IPO acceleration option under this agreement and counts against the $30B still to be drawn: not a new event."),
                  ("E30", "AMD's $2.5B in the IPO placement (S-1/A 10 Nov 2026) counts against the existing $5.0B equity commitment: not a new event.")]:
    r = byid[eid]; old = r["coder_notes"]; r["coder_notes"] = (old + " | " if old else "") + "Sweep 23 Nov: " + note
    log.append([eid, "coder_notes", "", "IPO placement noted as acceleration"])
w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)

NP = pathlib.Path("data/events/news_days_candidates.csv")
nr = list(csv.DictReader(open(NP, encoding="utf-8"))); nc = list(nr[0].keys()); ids = {r["candidate_id"] for r in nr}
add = [
 ["X18", "2026-11-16", "pre_market", "2026-11-16", "Bloomberg (10:04 CET = 04:04 ET)", "$488M syndicated loan for Epoch Digital's Malaysian data center (Actis-backed; capacity for ByteDance)",
  "Loan syndication delayed: lender presentation and site visit planned for early November did not take place", "include_if_no_earnings",
  "Main subject is doubt about a named financing arrangement. Borderline: non-US borrower, small, and tied to the US chip-licence rule announced 16 Nov; for author confirmation"],
 ["X19", "2026-11-17", "intraday", "2026-11-17", "Bloomberg (before 12:03 ET)", "$480M loan for Aolani Cloud (Singapore) to buy Nvidia GPUs for a Malaysian data center serving ByteDance",
  "Five banks (DBS lead arranger) paused or declined the loan after the 16 Nov US licence rule", "include_if_no_earnings",
  "Main subject is failure of a named financing arrangement; same borderline as X18. Nvidia released Q3 results on 17 Nov after the close, so the earnings rule drops it"],
 ["X20", "2026-11-18", "unknown", "", "CNBC", "none (Nvidia neocloud commitments in general)",
  "Nvidia's new 10-Q wording on neocloud commitments seen as trouble for CoreWeave and other neoclouds", "exclude",
  "Main subject is Nvidia's general policy across many arrangements (as X08); 18 Nov follows Nvidia's earnings release in any case"],
 ["X21", "2026-11-20", "after_close", "", "Oracle (post on X, 21:01 GMT)", "Oracle-OpenAI cloud contract",
  "Oracle says its OpenAI contract is fully funded, pre-empting media reports", "exclude",
  "A company statement, not a report of doubt or failure by a listed outlet; no such report found for 14-22 Nov"],
]
for a in add:
    assert a[0] not in ids; nr.append(dict(zip(nc, a))); log.append([a[0], "news_candidate", "", a[7]])
w = csv.DictWriter(open(NP, "w", newline="", encoding="utf-8"), fieldnames=nc); w.writeheader(); w.writerows(nr)

with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    for x in log: lw.writerow(["2026-11-23", "sweep_nov23"] + x)
print(len(log), "changes;", len(rows), "rows")
