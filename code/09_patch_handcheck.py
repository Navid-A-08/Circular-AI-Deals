"""Hand-check results and R6 re-coding (2 Nov 2026). No price data used.

- R6 re-coding promised in CODING_RULES (E01, E06, E14, E21), applied consistently with R11 (E22).
- Corrections from the 20% hand-check (E16 direction, E26 class, timing of E25 and K14).
Usage: python code/09_patch_handcheck.py
"""
import csv, pathlib
P = pathlib.Path("data/deals/deals.csv"); LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8"))); cols = list(rows[0]); byid = {r["event_id"]: r for r in rows}
log = []
def setf(eid, **kw):
    r = byid[eid]
    for k, v in kw.items():
        if k == "add_note":
            k, v = "coder_notes", (r["coder_notes"] + " " if r["coder_notes"] else "") + v
        if r[k] != v: log.append([eid, k, r[k], v]); r[k] = v

setf("E01", first_report_date="2023-01-09", report_timing="after_close",
     first_report_source="Semafor report carried by Reuters, Mon 9 Jan 2023 (evening ET): Microsoft in talks to invest $10B at a $29B valuation",
     flags="R6_RECODED", add_note="R6: specific terms reported on 9 Jan after the close, so day 0 = 10 Jan 2023; announcement 23 Jan 2023 is the robustness date.")
setf("E06", add_note="R6 checked: The Information (7 Nov 2024) reported talks with no amount, so day 0 stays at the 22 Nov 2024 announcement.")
setf("E14", add_note="R6 checked: Bloomberg (21 Oct 2025, after close) reported early-stage talks 'in the high tens of billions'; not close to agreement, so day 0 stays at the 23 Oct announcement (after close, day 0 = 24 Oct).")
setf("E21", first_report_date="2026-02-19", report_timing="after_close",
     first_report_source="Financial Times, Thu 19 Feb 2026 (evening ET): Nvidia close to finalising a $30B investment in OpenAI; Reuters own source 20 Feb",
     flags="R6_RECODED", add_note="R6: day 0 = Fri 20 Feb 2026 (as stated in the preregistration); OpenAI announcement 27 Feb is the robustness date. NVDA earnings 25 Feb after close fall outside [-1,+1] of the new day 0.")
setf("E22", first_report_date="2026-01-29", report_timing="unknown",
     first_report_source="Wall Street Journal, Thu 29 Jan 2026: Amazon in talks to invest up to $50B in OpenAI; Bloomberg and Reuters same day",
     flags="TALKS_WITH_TERMS;R6_RECODED", add_note="R6/R11: talks with a specific amount count as day 0 (rule confirmed by Navid on 2 Nov 2026); announcement 27 Feb 2026 is the robustness date.")
setf("E16", supplier="Nvidia", supplier_ticker="NVDA", buyer="Nokia", buyer_ticker="NOK",
     financing_direction="supplier_finances_buyer", flags="CONFOUND_NVDA_GTC",
     add_note="Hand-check: the main commercial leg is Nvidia supplying ARC-Pro AI-RAN computers for Nokia's RAN portfolio (Bloomberg: Nvidia 'plans to supply the telecom company'); Nvidia only 'explores' Nokia data-center technology. So Nvidia is the supplier side and invests in its customer. Announced at GTC Washington, with other Nvidia news the same day.")
setf("E25", report_timing="pre_market", add_note="Nebius 6-K accepted 12:15 UTC (08:15 ET).")
setf("K14", report_timing="pre_market", add_note="Nebius 6-K accepted 10:18 UTC (06:18 ET).")
setf("E26", **{"class": "ambiguous"}, flags="NO_CLEAR_COMMERCIAL_LEG",
     add_note="Hand-check: the 8-K exhibit describes an ecosystem collaboration (Marvell XPUs and networking for joint customers via NVLink Fusion) with no purchase or supply commitment between the two firms, so Section 3 finds no commercial leg between the pair. Robustness only.")

w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f); [lw.writerow(["2026-11-02", "patch_handcheck"] + x) for x in log]
print(len(log), "changes logged")
