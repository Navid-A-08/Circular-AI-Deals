"""Control-deal search and reclassification, pass 1 (2 Nov 2026). No price data used.

Adds new events to data/deals/deals.csv, reclassifies K10, and adds flags, logging each change to
data/deals/verification_log.csv. Sources are in first_report_source.
Usage: python code/04_add_events_pass1.py
"""
import csv, pathlib

P = pathlib.Path("data/deals/deals.csv")
LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8")))
cols = list(rows[0].keys())
byid = {r["event_id"]: r for r in rows}
log = []

def new(eid, cls, date, timing, source, announce, sup, supt, buy, buyt, fin, findir, finbn,
        com, combn, largest, flags, notes):
    assert eid not in byid, eid
    r = dict(event_id=eid, **{"class": cls}, status="verified", first_report_date=date, report_timing=timing,
             first_report_source=source, announce_date=announce, supplier=sup, supplier_ticker=supt,
             buyer=buy, buyer_ticker=buyt, financing_leg=fin, financing_direction=findir,
             financing_usd_bn=finbn, commercial_leg=com, commercial_usd_bn=combn,
             largest_leg_usd_bn=largest, flags=";".join(flags), coder_notes=notes)
    assert set(r) == set(cols), set(r) ^ set(cols)
    rows.append(r); byid[eid] = r; log.append([eid, "NEW_ROW", "", cls])

def setf(eid, **kw):
    r = byid[eid]
    for k, v in kw.items():
        if k == "add_flags":
            fl = [f for f in r["flags"].split(";") if f]
            for f in v:
                if f not in fl: fl.append(f)
            v, k = ";".join(fl), "flags"
        if r[k] != v:
            log.append([eid, k, r[k], v]); r[k] = v

CAPEX = "CoreWeave funds the site modifications and is repaid through capex credits against hosting fees; not a financing leg under R2 as written (equity, warrants, loans, guarantees, residual-value support), flagged for a robustness check."

# --- New control events ---
new("K20", "control", "2025-10-15", "unknown",
    "Nscale/Microsoft announcement 15 Oct 2025; FT ($14B), CNBC (up to $24B); SiliconANGLE 15 Oct",
    "2025-10-15", "Nscale", "", "Microsoft", "MSFT", "none", "", "",
    "about 200,000 Nvidia GB300 GPUs across Texas, Portugal, UK and Norway", "14", "14",
    ["VALUE_EST", "SUPPLIER_PRIVATE"],
    "Value not disclosed by the companies; FT put it at $14B (coded 14), CNBC at up to $24B. Nvidia holds Nscale equity, but there is no financing leg between Microsoft and Nscale. Buyer-side firm-event only.")
new("K21", "control", "2025-11-03", "pre_market",
    "Lambda Business Wire release 3 Nov 2025; TechCrunch, CNBC 3 Nov", "2025-11-03",
    "Lambda", "", "Microsoft", "MSFT", "none", "", "",
    "multi-year deployment of tens of thousands of Nvidia GPUs incl. GB300 NVL72", "1", "1",
    ["VALUE_EST", "SUPPLIER_PRIVATE", "SAME_DAY_MSFT"],
    "'Multibillion-dollar', no figure (coded 1, R3). Same MSFT day as K07 (merged under R7). Buyer-side firm-event only.")
new("K22", "control", "2025-02-14", "intraday",
    "Bloomberg 14 Feb 2025 (Friday, during trading); Reuters, Dow Jones same day", "",
    "Dell Technologies", "DELL", "xAI", "", "none", "", "",
    "more than $5B of AI servers with Nvidia GB200, delivery in 2025", "5", "5",
    ["TALKS_WITH_TERMS", "BUYER_PRIVATE"],
    "'Advanced stages', details may change; amount and product specified, so day 0 under R6. DELL earnings 27 Feb 2025 (outside window).")
new("K23", "control", "2025-01-10", "intraday",
    "Bloomberg 10 Jan 2025; Reuters same day (HPE shares moving in afternoon trade)", "",
    "Hewlett Packard Enterprise", "HPE", "X Corp (xAI)", "", "none", "", "",
    "more than $1B of AI-optimised servers; agreement reached late 2024", "1", "1",
    ["BUYER_PRIVATE"], "Dell and Supermicro also bid (rival-side information for H5).")
new("K24", "control", "2025-05-13", "intraday",
    "DataVolt statement 13 May 2025 (Tuesday); Supermicro MOU release 16 May 2025 09:05 ET", "2025-05-16",
    "Super Micro Computer", "SMCI", "DataVolt", "", "none", "", "",
    "GPU platforms and rack systems for AI campuses in Saudi Arabia and the US; minimum value $20B (MOU)", "20", "20",
    ["MACRO_CONFOUND", "MOU", "BUYER_PRIVATE"],
    "MOU subject to definitive agreements; amount stated, so day 0 under R6. Same day as the Riyadh forum announcements (K12). SMCI earnings 6 May (outside window).")
new("K25", "control", "2024-06-04", "pre_market",
    "Core Scientific 8-K and release 4 Jun 2024 (~00:35 ET; contracts signed 3 Jun)", "2024-06-04",
    "Core Scientific", "CORZ", "CoreWeave", "", "none", "", "",
    "about 200 MW of HPC hosting, 12-year terms, over $3.5B cumulative revenue", "3.5", "3.5",
    ["BUYER_FUNDED_CAPEX", "CONFOUND_TAKEOVER_BID", "BUYER_PRIVATE"],
    "Bloomberg reported CoreWeave's $5.75/share takeover offer for CORZ on 4 Jun 2024, the same day: confounded, drop in a robustness check. " + CAPEX)
new("K26", "control", "2024-06-25", "pre_market",
    "Core Scientific release 25 Jun 2024 07:10 ET (8-K)", "2024-06-25",
    "Core Scientific", "CORZ", "CoreWeave", "", "none", "", "",
    "additional ~70 MW of HPC hosting, 12-year, about $1.225B", "1.225", "1.225",
    ["BUYER_FUNDED_CAPEX", "FOLLOW_ON", "BUYER_PRIVATE"], CAPEX)
new("K27", "control", "2024-08-06", "pre_market",
    "Core Scientific release 6 Aug 2024 08:10 ET (8-K ex. 99.1)", "2024-08-06",
    "Core Scientific", "CORZ", "CoreWeave", "", "none", "", "",
    "additional ~112 MW of HPC hosting, 12-year, about $2.0B (total $6.7B)", "2", "2",
    ["BUYER_FUNDED_CAPEX", "FOLLOW_ON", "BUYER_PRIVATE"], CAPEX)
new("K28", "control", "2024-10-22", "pre_market",
    "Core Scientific release 22 Oct 2024 08:10 ET (8-K ex. 99.1)", "2024-10-22",
    "Core Scientific", "CORZ", "CoreWeave", "", "none", "", "",
    "final option, ~120 MW of HPC hosting, 12-year, about $2.0B (total $8.7B)", "2", "2",
    ["BUYER_FUNDED_CAPEX", "FOLLOW_ON", "BUYER_PRIVATE"], CAPEX)
new("K29", "control", "2025-02-26", "after_close",
    "Core Scientific/CoreWeave release 26 Feb 2025 16:10 ET", "2025-02-26",
    "Core Scientific", "CORZ", "CoreWeave", "", "none", "", "",
    "~70 MW expansion at Denton, TX, about $1.2B", "1.2", "1.2",
    ["BUYER_FUNDED_CAPEX", "FOLLOW_ON", "BUYER_PRIVATE", "EARNINGS_TO_CHECK"],
    "CoreWeave not yet listed (IPO 28 Mar 2025). Released at the same time of day as CORZ's Q4 2024 results: check the earnings date in the earnings pass. " + CAPEX)
new("K30", "control", "2025-11-11", "pre_market",
    "Nebius Q3 2025 shareholder letter, 11 Nov 2025; DCD", "2025-11-11",
    "Nebius Group", "NBIS", "Meta", "META", "none", "", "",
    "about $3B of AI infrastructure over five years", "3", "3",
    ["EARNINGS_SAME_RELEASE"], "Disclosed in the earnings release: NBIS firm-event earnings-excluded. META side usable.")
new("K31", "control", "2026-02-26", "unknown",
    "The Information 26 Feb 2026 (Thursday); Reuters same day", "",
    "Alphabet (Google Cloud)", "GOOGL", "Meta", "META", "none", "", "",
    "multi-year rental of Google TPUs for Meta model training", "1", "1",
    ["VALUE_EST"], "'Multibillion-dollar' (coded 1, R3); companies declined to comment. Different pair from K09 (Google Cloud, Aug 2025), so a new leg.")
new("K32", "control", "2026-07-14", "intraday",
    "Reflection statement and Bloomberg report 14 Jul 2026 (~11:00 ET); Reuters", "2026-07-14",
    "Nebius Group", "NBIS", "Reflection AI", "", "none", "", "",
    "more than $1B of Nvidia GB300 capacity through 2029", "1", "1",
    ["BUYER_PRIVATE"], "Nvidia backs both Nebius and Reflection, but there is no financing leg between the pair.")

# --- New circular events ---
new("E42", "circular", "2025-08-28", "unknown",
    "Applied Digital 8-K dated 28 Aug 2025 (Building 4 lease and warrant); release 28/29 Aug", "2025-08-28",
    "Applied Digital", "APLD", "CoreWeave", "CRWV",
    "warrant for up to 8,393,611 APLD shares issued to CoreWeave", "supplier_to_buyer", "",
    "Building 4 lease, 150 MW, ~15 years, about $4.0B", "4", "4",
    ["FOLLOW_ON"], "Supplier gives the buyer equity warrants with the lease, the same structure as AMD-OpenAI (E12).")
new("E43", "circular", "2026-06-05", "after_close",
    "SpaceX SEC filing 5 Jun 2026 (Friday); Bloomberg 20:02 UTC (16:02 ET); Reuters", "",
    "SpaceX (xAI compute)", "", "Alphabet (Google)", "GOOGL",
    "Google has held SpaceX equity since its 2015 investment", "buyer_to_supplier", "",
    "$920M per month Oct 2026 to Jun 2029 (~$30B) for about 110,000 Nvidia GPUs", "30", "30",
    ["OLD_STAKE", "BUYER_INVESTS_IN_SUPPLIER"],
    "Circular under R2 as written (the pair already had an equity link), but the stake is a 2015 venture investment unrelated to this purchase: drop in a robustness check. SpaceX was not yet listed on the event date, so only the GOOGL firm-event exists.")

# --- Reclassification and flags ---
setf("K10", **{"class": "circular"}, financing_leg="warrant for up to 13,062,521 APLD shares at $7.19 issued to CoreWeave (28 May 2025)",
     financing_direction="supplier_to_buyer", add_flags=["RECLASSIFIED_FROM_CONTROL"],
     coder_notes="The 8-K filed 2 Jun 2025 discloses a warrant issued to CoreWeave with the two leases (ex. 4.1), so the event is circular under R2. Event id kept for the audit trail.")
setf("K07", add_flags=["BUYER_PREPAYMENT", "SAME_DAY_MSFT"])
setf("K02", add_flags=["JV_LINKED_PAIR"])

w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    for x in log: lw.writerow(["2026-11-02", "add_events_pass1"] + x)
print(len(log), "changes logged;", len(rows), "rows")
