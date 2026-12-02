"""Resolve disagreements from the blind second coding pass (13 Nov 2026). No price data used.

Inputs: data/deals/second_pass_comparison.csv (code/11). Each change below cites the source that
settled it; every field change is logged in verification_log.csv (pass = second_pass).
Usage: python code/12_patch_second_pass.py
"""
import csv, pathlib
P = pathlib.Path("data/deals/deals.csv"); LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8"))); cols = list(rows[0].keys())
byid = {r["event_id"]: r for r in rows}; log = []

def setf(eid, add_flags=(), drop_flags=(), note=None, **kw):
    r = byid[eid]
    for k, v in kw.items():
        if r[k] != v: log.append([eid, k, r[k], v]); r[k] = v
    fl = [f for f in r["flags"].split(";") if f and f not in drop_flags]
    for f in add_flags:
        if f not in fl: fl.append(f)
    nf = ";".join(fl)
    if nf != r["flags"]: log.append([eid, "flags", r["flags"], nf]); r["flags"] = nf
    if note:
        nn = (r["coder_notes"] + " | " if r["coder_notes"] else "") + "Second pass: " + note
        log.append([eid, "coder_notes", r["coder_notes"], nn]); r["coder_notes"] = nn

# --- Day-0 changes (earlier report with the pair and an amount; R6/R11) ---
setf("E29", first_report_date="2026-05-28", report_timing="after_close",
     first_report_source="Bloomberg Thu 28 May 2026 21:00 UTC (17:00 ET): Apollo/Blackstone ~$36B debt to buy TPUs leased to Anthropic, Broadcom backstopping the largest portions; Reuters same evening. Official release 9 Jun 2026",
     announce_date="2026-06-09", drop_flags=("GUARANTEE_DISCLOSED_LATER",), add_flags=("TALKS_WITH_TERMS", "SECOND_PASS_RECODED"),
     note="the 28 May Bloomberg report already named Broadcom's backstop and the amount, so it is day 0 (R11); the earlier note that the May reports gave Broadcom no role referred to the 8 May report only.")
setf("E34", first_report_date="2026-08-20", report_timing="unknown",
     first_report_source="Bloomberg Thu 20 Aug 2026: Broadcom in talks with lenders to raise more than $60B for an AI chip financing benefiting Anthropic, Broadcom to guarantee part of the senior tranche; Reuters same day. Lead Financial Partners release ($63B) 26 Oct 2026",
     announce_date="2026-10-26", drop_flags=("SAME_DAY_AVGO",), add_flags=("TALKS_WITH_TERMS", "SECOND_PASS_RECODED"),
     note="talks report naming the pair, Broadcom's guarantee and an amount counts as day 0 (R11); 26 Oct is the robustness date. No longer the same AVGO day as E35.")
setf("K02", first_report_date="2025-07-02", report_timing="intraday",
     first_report_source="Bloomberg Wed 2 Jul 2025 (during trading): OpenAI to rent ~4.5 GW from Oracle, at least part of Oracle's undisclosed $30B-a-year contract (8-K 30 Jun 2025, customer unnamed); FT same day. WSJ $300B report 10 Sep 2025; OpenAI/Oracle announcement 22 Jul 2025",
     announce_date="2025-07-22", drop_flags=("EARNINGS_NEARBY",), add_flags=("SECOND_PASS_RECODED", "VALUE_EST"),
     note="first report naming the pair with terms is Bloomberg 2 Jul 2025, not the 10 Sep WSJ report. Class stays control: Section 3 of the preregistration names this deal as its control example (no financing link between Oracle and OpenAI outside the Stargate JV).")
setf("E42", first_report_date="2025-08-29", report_timing="pre_market",
     first_report_source="Applied Digital 8-K (Items 1.01, 3.02) accepted 29 Aug 2025 08:00 ET; release same morning",
     add_flags=("SECOND_PASS_RECODED",), note="EDGAR acceptance time 12:00:29 UTC on 29 Aug 2025.")
setf("K10", report_timing="pre_market", note="8-K accepted 2 Jun 2025 08:00 ET (EDGAR). Class stays circular: the 8-K discloses the warrant to CoreWeave (ex. 4.1), which the second coder did not find.")
setf("E43", report_timing="intraday", note="Reuters story on the SpaceX filing at 14:53 ET per the second coder (earlier than the Bloomberg 16:02 ET time used before); day 0 becomes 5 Jun.")
setf("E51", report_timing="pre_market", note="S-1 accepted by EDGAR 26 Oct 2026 09:00 ET.")
setf("K37", report_timing="pre_market", note="S-1 accepted by EDGAR 26 Oct 2026 09:00 ET.")
setf("K36", report_timing="intraday", note="Qualcomm/Meta Business Wire release during the afternoon Investor Day session (~15:03 ET).")

# --- Class changes ---
for e in ("E16", "E18", "E32"):
    setf(e, **{"class": "ambiguous"}, add_flags=("NO_CLEAR_COMMERCIAL_LEG", "SECOND_PASS_RECODED"),
         note="R15: the announcement states a technology partnership or platform access, not that one party will buy, lease or rent the other's products or capacity; same treatment as E26. Robustness: code as circular.")
setf("K38", **{"class": "ambiguous"}, drop_flags=("THIRD_PARTY_BACKSTOP",), add_flags=("CREDIT_SUPPORT_PROVIDER_UNNAMED", "SECOND_PASS_RECODED"),
     note="on day 0 the release said only that the lease would get investment-grade credit support, without naming the provider; under R2 the R5 exclusion cannot be applied on day-0 information, so the event is ambiguous (R12 logic). Google was named on 4 Nov 2026.")
setf("E13", add_flags=("SPV_LOOK_THROUGH",), note="kept circular: Nvidia invested directly in xAI (Series C, announced 23 Dec 2024, within 24 months); the chips reach xAI through a lease SPV, treated by look-through as in E29.")
setf("E07", note="kept circular under R1/R2: the event is a new financing leg and the pair already had a commercial leg (Google Cloud contract, 2023, within 24 months).")
setf("E28", add_flags=("TWO_WAY_COMMERCIAL",), note="second coder made IREN the supplier (Nvidia buys ~$3.4B of IREN cloud capacity). Kept Nvidia as supplier (IREN deploys Nvidia DSX systems, as E19/E25); the IREN firm-event is earnings-excluded either way.")
setf("K47", add_flags=("BANK_LC_CREDIT_SUPPORT",), note="Volta's obligations carry ~$1.3B of bank letters of credit; ordinary bank credit support is not a backstop leg under R16, so the class stays control.")

# E46: Broadcom side is control under R2 (no Broadcom-Anthropic financing public on 6 Apr 2026; compare K06)
r = byid["E46"]
setf("E46", supplier="Alphabet (Google)", supplier_ticker="GOOGL",
     financing_leg="Google: existing equity in Anthropic (E07 Jan 2025, Feb 2026 round), within 24 months",
     drop_flags=("LATER_FINANCING_LEG_AVGO", "SAME_DAY_AVGO"), add_flags=("SECOND_PASS_RECODED",),
     note="split: the Broadcom-Anthropic pair had no financing leg public on 6 Apr 2026, so under R2 (backward-looking, as K06) it is a control event, now K48. The later Broadcom legs (E29, E41) are their own circular events.")
new = dict(byid["K33"]); new.update(event_id="K48", **{"class": "control"}, status="verified",
    first_report_date="2026-04-06", report_timing="after_close",
    first_report_source=r["first_report_source"], announce_date="2026-04-06",
    supplier="Broadcom", supplier_ticker="AVGO", buyer="Anthropic", buyer_ticker="",
    financing_leg="none at the time", financing_direction="none", financing_usd_bn="",
    commercial_leg="Anthropic to access about 3.5 GW of next-generation TPU capacity through Broadcom from 2027",
    commercial_usd_bn="10", largest_leg_usd_bn="10",
    flags="ADDED_SECOND_PASS;VALUE_EST;SAME_DAY_AVGO;LATER_FINANCING_LEG",
    coder_notes="Split from E46 after the second pass. Broadcom's guarantee (E29, May-Jun 2026) and loan (E41, Oct 2026) came later, so on 6 Apr this pair is control under R2. Same AVGO day as K33 (R7 merge: AVGO firm-event control). Robustness: count as circular under the two-sided 24-month reading of Section 3.")
rows.append(new); byid["K48"] = new; log.append(["K48", "NEW_ROW", "", "control"])

w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    for x in log: lw.writerow(["2026-11-13", "second_pass"] + x)
print(len(log), "changes logged;", len(rows), "rows")
