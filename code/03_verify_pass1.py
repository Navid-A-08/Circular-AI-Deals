"""Verification pass 1 (2 Nov 2026): apply dated, sourced corrections to data/deals/deals.csv.

No price data is used. Every change is listed here with its source, so the pass can be audited and re-run.
Usage: python code/03_verify_pass1.py   (run from the project folder; writes deals.csv in place and a log)
"""
import csv, datetime, pathlib

P = pathlib.Path("data/deals/deals.csv")
LOG = pathlib.Path("data/deals/verification_log.csv")

# event_id -> fields to set. "flags" replaces the flag list; "add_flags"/"drop_flags" edit it.
U = {
 "E04": dict(status="verified", first_report_date="2024-03-27", report_timing="intraday",
             first_report_source="Amazon release 27 Mar 2024; Dow Jones 13:32 ET; Bloomberg 27 Mar 2024",
             announce_date="2024-03-27",
             coder_notes="Amazon completes $4B commitment with $2.75B tranche (convertible-note option exercised before end of March)."),
 "E15": dict(status="verified", report_timing="pre_market",
             first_report_source="Microsoft/OpenAI joint statement 28 Oct 2025 (Tuesday morning, GeekWire); MSFT 10-Q Note 17",
             announce_date="2025-10-28", financing_usd_bn="135", largest_leg_usd_bn="250",
             coder_notes="Sep 2025 non-binding MOU had no terms, so day 0 is 28 Oct under R6. MSFT earnings 29 Oct after close: first trading day after is 30 Oct (day +2), outside [-1,+1]."),
 "E18": dict(status="verified", report_timing="pre_market", financing_direction="buyer_to_supplier",
             first_report_source="Nvidia/Synopsys joint release 1 Dec 2025 (Monday, before open); Bloomberg 16:44 UTC",
             announce_date="2025-12-01", largest_leg_usd_bn="2", add_flags=["BUYER_INVESTS_IN_SUPPLIER"],
             coder_notes="Nvidia (customer of Synopsys) buys $2B SNPS stock at $414.79 with multi-year engineering partnership."),
 "E30": dict(status="verified", first_report_date="2026-07-22", report_timing="pre_market",
             first_report_source="WSJ exclusive 22 Jul 2026 (morning ET); AMD IR release 22 Jul 2026; Reuters 22 Jul",
             announce_date="2026-07-22", commercial_usd_bn="10", largest_leg_usd_bn="10",
             flags=["VALUE_EST", "CONFOUND_AMD_EVENT_DAY_PLUS1"],
             coder_notes="Up to 2 GW MI450 from H1 2027; Reuters: servers worth 'tens of billions' (coded 10, R3). AMD equity up to $5B tied to deployment milestones, no warrants. AMD Advancing AI keynote 23 Jul (day +1). AMD Q2 earnings 4 Aug (outside window)."),
 "E36": dict(status="verified", first_report_date="2025-01-21", report_timing="intraday",
             first_report_source="CBS News report 21 Jan 2025 (during trading); White House announcement same afternoon",
             announce_date="2025-01-21"),
 "E38": dict(status="verified", first_report_date="2025-05-15", report_timing="unknown",
             first_report_source="CoreWeave 10-Q filed 15 May 2025 names OpenAI (Reuters/Bloomberg 15 May); unnamed $4B expansion on earnings call 14 May after close",
             announce_date="2025-05-15", financing_leg="OpenAI holds CoreWeave stock (about $350M received March 2025, pre-IPO)",
             commercial_usd_bn="4", largest_leg_usd_bn="4", flags=["FOLLOW_ON", "EARNINGS_IN_WINDOW"],
             coder_notes="R6: the pair is first identified on 15 May. CRWV earnings 14 May after close, so the first trading day after earnings (15 May) is day 0: excluded from the main sample by Section 5."),
 "E39": dict(status="verified", first_report_date="2025-10-30", report_timing="intraday",
             first_report_source="Bloomberg 30 Oct 2025 19:22 UTC (15:22 ET); TechCrunch 30 Oct",
             announce_date="", financing_leg="Nvidia equity $0.5B rising to up to $1B in Poolside's $2B round",
             financing_usd_bn="1", commercial_leg="part of the round funds Poolside purchases of Nvidia GB300 systems",
             largest_leg_usd_bn="1", flags=["VALUE_EST", "AT_THRESHOLD"],
             coder_notes="Earlier coded 2026-08 in error. Specific terms (amount, valuation) reported, so day 0 under R6. Largest leg exactly $1B (R3 boundary): drop in a robustness check."),
 "E40": dict(status="verified", first_report_date="2026-07-26", report_timing="weekend",
             first_report_source="Naver disclosure Mon 27 Jul 2026 08:23 KST (= Sun 26 Jul 19:23 ET); Korea Times, Financial News 27 Jul",
             announce_date="2026-07-27", buyer_ticker="035420.KS",
             financing_leg="Nvidia buys 7,241,564 new Naver shares (4.5%) for about $1B",
             financing_usd_bn="1",
             commercial_leg="Naver AI factory: about 100,000 Nvidia Blackwell/Vera Rubin GPUs, 200 MW by 2028 (Brookfield up to $9B financing)",
             largest_leg_usd_bn="1", flags=["SAME_DAY_NVDA", "NON_US_COUNTERPARTY"],
             coder_notes="Agreement signed Fri 24 Jul in Santa Clara but first made public in Naver's Monday disclosure. NVDA day 0 = Mon 27 Jul 2026, same as E31/E32: merged into one NVDA firm-event under R7. Naver is not US-listed (KOSPI)."),
 "E41": dict(status="verified", first_report_date="2026-10-01", report_timing="pre_market",
             first_report_source="Reuters 1 Oct 2026 (Echo Wang, Milana Vinn, Max Cherney), from Anthropic IPO prospectus",
             announce_date="", financing_leg="up to $42B convertible notes from Broadcom; proceeds only for TPU lease obligations",
             financing_usd_bn="42", commercial_leg="Anthropic five-year TPU capacity lease commitment (Broadcom-built TPUs)",
             commercial_usd_bn="125.2", largest_leg_usd_bn="125.2", flags=["FOLLOW_ON", "PARTIAL_DISCLOSURE_EARLIER"],
             coder_notes="Broadcom 10-Q (10 Sep 2026) described the facility without naming the customer, so it is not day 0 under R6. AVGO Q3 earnings 2 Sep (outside window)."),
 # Controls
 "K03": dict(status="verified", first_report_source="CoreWeave 8-K filed 30 Sep 2025 (agreement dated 25 Sep)",
             announce_date="2025-09-30"),
 "K04": dict(status="verified", report_timing="pre_market",
             first_report_source="OpenAI/Broadcom GlobeNewswire 13 Oct 2025 09:00 ET",
             announce_date="2025-10-13", commercial_usd_bn="1", largest_leg_usd_bn="1",
             flags=["VALUE_EST"],
             coder_notes="10 GW of OpenAI-designed accelerators and racks (term sheet signed). No dollar value disclosed; WSJ called it 'multibillion' (coded 1, R3)."),
 "K05": dict(status="verified", **{"class": "excluded"}, report_timing="unknown",
             first_report_source="Oracle/AMD release 14 Oct 2025 (Oracle AI World)",
             announce_date="2025-10-14", flags=["R3_SIZE_UNDISCLOSED"],
             coder_notes="50,000 MI450 GPUs from Q3 2026. No dollar value disclosed or reported, so the R3 size test cannot be met: excluded."),
 "K06": dict(status="verified", report_timing="pre_market",
             first_report_source="AWS/OpenAI release 3 Nov 2025 (Monday morning; CNBC 09:23 ET)",
             announce_date="2025-11-03", add_flags=["SAME_DAY_AMZN"],
             coder_notes="Seven-year $38B. AMZN earnings 30 Oct after close: first trading day after (31 Oct) is day -1, so AMZN firm-event is earnings-excluded."),
 "K07": dict(status="verified", first_report_source="IREN 8-K filed 3 Nov 2025 (ex. 99.1 release)",
             announce_date="2025-11-03",
             coder_notes="IREN now files 8-K (not 6-K). IREN Q1 FY26 results 6 Nov (outside window)."),
 "K08": dict(status="verified", first_report_source="Cipher Mining 8-K filed 3 Nov 2025 (business update with Q3 earnings release)",
             announce_date="2025-11-03", add_flags=["SAME_DAY_AMZN", "EARNINGS_SAME_RELEASE"],
             coder_notes="CIFR announced the AWS lease in the same release as its Q3 results: CIFR firm-event earnings-excluded. AMZN side merges with K06 (R7) and is earnings-excluded."),
 "K09": dict(status="verified", report_timing="intraday",
             first_report_source="The Information 21 Aug 2025; Reuters confirmation same day (Thursday)",
             announce_date=""),
 "K10": dict(status="verified", first_report_source="Applied Digital 8-K filed 2 Jun 2025 (lease agreements as exhibits)",
             announce_date="2025-06-02"),
 "K11": dict(status="verified", first_report_date="2025-09-19", report_timing="after_close",
             first_report_source="Bloomberg 19 Sep 2025 20:19 UTC (16:19 ET); Reuters same evening",
             announce_date="", flags=["TALKS_WITH_TERMS", "NOT_CONFIRMED_LATER"],
             coder_notes="'In talks' on a deal of about $20B; terms 'could still change'. Coded as day 0 because a specific amount was reported (R6), so day 0 = Mon 22 Sep. No later confirmation found. Navid to confirm this reading in the hand-check."),
 "K12": dict(status="verified", **{"class": "ambiguous"}, supplier="AMD", supplier_ticker="AMD",
             report_timing="intraday",
             first_report_source="AMD release 13 May 2025 (Saudi-US Investment Forum); Dow Jones 12:56 ET",
             commercial_leg="AMD and Humain: up to $10B to deploy 500 MW of AI compute over five years",
             commercial_usd_bn="10", largest_leg_usd_bn="10", flags=["JV_STRUCTURE", "MACRO_CONFOUND"],
             coder_notes="Reported as a joint $10B collaboration in which both parties invest: R4 (robustness only). The Nvidia-Humain leg (18,000 GB300 first phase) has no disclosed value, so it fails R3 and is dropped. 13 May 2025 = first day of the Trump Gulf trip, the day after the US-China tariff truce."),
 "K13": dict(status="verified", report_timing="after_close",
             first_report_source="Nvidia and Meta press releases after close, Tue 17 Feb 2026 (Sherwood, Invezz)",
             announce_date="2026-02-17", commercial_usd_bn="10", largest_leg_usd_bn="10",
             flags=["VALUE_EST"],
             coder_notes="Day 0 = Wed 18 Feb 2026. 'Tens of billions' per people familiar (coded 10, R3). NVDA earnings 25 Feb (outside window). Becomes a circular pair on 26 Oct 2026 (E35); control status uses only information public on 17 Feb (R2)."),
 "K17": dict(status="verified", **{"class": "excluded"}, supplier_ticker="",
             first_report_date="2026-05-06", report_timing="unknown",
             first_report_source="SpaceX/Anthropic compute partnership announced early May 2026; price ($1.25B/month to May 2029) in SpaceX S-1, 20 May 2026",
             flags=["NO_LISTED_PARTY"],
             coder_notes="Neither party was US-listed on the event date (SpaceX IPO June 2026; Anthropic private), so R1 fails. Exact May announcement date not needed. Excluded."),
}

rows = list(csv.DictReader(open(P, encoding="utf-8")))
cols = list(rows[0].keys())
log = []
for r in rows:
    u = U.get(r["event_id"])
    if not u: continue
    u = dict(u)
    flags = [f for f in r["flags"].split(";") if f]
    if "flags" in u: flags = u.pop("flags")
    for f in u.pop("add_flags", []):
        if f not in flags: flags.append(f)
    flags = [f for f in flags if f not in ("DATE_TO_FIX", "VALUE_TO_FIX", "LISTING_TO_CHECK", "TALKS_ONLY")] \
        if r["event_id"] in ("E39","E40","E41","K05","K11","K17") else flags
    u["flags"] = ";".join(flags)
    for k, v in u.items():
        assert k in cols, k
        if r[k] != v:
            log.append([r["event_id"], k, r[k], v])
            r[k] = v

w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)
new = not LOG.exists()
with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    if new: lw.writerow(["date", "pass", "event_id", "field", "old", "new"])
    for x in log: lw.writerow(["2026-11-02", "verify_pass1"] + x)
print(len(log), "field changes logged")
