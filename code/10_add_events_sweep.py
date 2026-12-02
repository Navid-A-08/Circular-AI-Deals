"""Completeness sweep and November sweep, pass 3 (8 Nov 2026). No price data used.

A re-check of 2026 against deal trackers, company releases and 8-Ks found large deals that the
earlier passes had missed (most importantly Amazon-Anthropic and Google-Anthropic in April 2026).
This script adds them, plus excluded and ambiguous rows for the audit trail, and logs every row
in data/deals/verification_log.csv. Sources are in first_report_source.
Usage: python code/10_add_events_sweep.py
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

# ---------------- circular ----------------
new("E44", "circular", "2026-04-20", "after_close",
    "Amazon and Anthropic announcements Mon 20 Apr 2026 (Reuters: AMZN moved in extended trading); GeekWire 20 Apr", "2026-04-20",
    "Amazon (AWS)", "AMZN", "Anthropic", "",
    "up to $25B equity: $5B now + up to $20B tied to commercial milestones", "supplier_finances_buyer", "25",
    "Anthropic commits more than $100B to AWS over 10 years; up to 5 GW of Trainium capacity", "100", "100",
    ["FOLLOW_ON", "ADDED_PASS3"],
    "Missed in passes 1-2. Financing and commercial legs announced together. Buyer private: supplier-side firm-event only.")
new("E45", "circular", "2026-04-24", "intraday",
    "Bloomberg 24 Apr 2026 15:50 UTC (11:50 ET, Friday) citing an Anthropic statement; Reuters same day", "2026-04-24",
    "Alphabet (Google Cloud)", "GOOGL", "Anthropic", "",
    "up to $40B equity: $10B now in cash + up to $30B on performance targets", "supplier_finances_buyer", "40",
    "Google to provide 5 GW of next-generation TPU capacity from 2027 (S-1: at least $114.5B to Google, Apr 2026-Jul 2033)", "", "40",
    ["FOLLOW_ON", "ADDED_PASS3", "VALUE_EST"],
    "Missed in passes 1-2. Commercial value not stated on day 0 (later S-1 figure $114.5B covers all Google cloud commitments); largest disclosed leg is the $40B equity.")
new("E46", "circular", "2026-04-06", "after_close",
    "Broadcom 8-K (Item 8.01) filed Mon 6 Apr 2026; Anthropic post 6 Apr; Reuters: AVGO up in extended trading", "2026-04-06",
    "Alphabet (Google); Broadcom", "GOOGL;AVGO", "Anthropic", "",
    "Google: existing equity (E07 Jan 2025, E14 Oct 2025, within 24 months). Broadcom: deficiency guarantee on the TPU leasing SPV (E29, reported Jun 2026) and convertible notes (E41)",
    "supplier_finances_buyer", "",
    "Anthropic to access about 3.5 GW of next-generation TPU capacity through Broadcom from 2027 (multiple GW committed)", "10", "10",
    ["ADDED_PASS3", "VALUE_EST", "LATER_FINANCING_LEG_AVGO", "SAME_DAY_AVGO"],
    "Missed in passes 1-2. Value not disclosed ('multiple gigawatts'); coded 10 as in E14 (R3). GOOGL is circular through its existing stake; AVGO only through the later guarantee (E29), which Section 3 counts because it was reported within 24 months - flag allows dropping it. Same AVGO day as K33 (R7 merge).")
new("E47", "circular", "2026-04-15", "pre_or_intraday",
    "CoreWeave 8-K ex. 99.1 and release Wed 15 Apr 2026 (Livingston NJ / New York)", "2026-04-15",
    "CoreWeave", "CRWV", "Jane Street", "",
    "$1B purchase of new CoreWeave Class A shares at $109", "buyer_finances_supplier", "1",
    "about $6B commitment to CoreWeave's AI cloud (multiple facilities, Nvidia Vera Rubin)", "6", "6",
    ["ADDED_PASS3", "NON_AI_BUYER", "BUYER_PRIVATE"],
    "Missed in passes 1-2. Buyer is a trading firm, not an AI firm; in scope because CoreWeave is an AI firm (Section 3). Robustness: drop.")
new("E48", "circular", "2026-08-19", "pre_market",
    "Marvell 8-K filed Wed 19 Aug 2026 before the open; Reuters 19 Aug (premarket)", "2026-08-19",
    "Marvell Technology", "MRVL", "Alphabet (Google)", "GOOGL",
    "warrant for up to 58,970,907 MRVL shares at $206.58 (about $12.2B), vesting with purchases", "supplier_to_buyer", "12.2",
    "custom silicon for Google's TPU ecosystem (agreement dated 29 Jul 2026, first disclosed 19 Aug)", "", "12.2",
    ["ADDED_PASS3", "VALUE_EST"],
    "Missed in passes 1-2. Commercial value not disclosed (vesting ceiling implies up to $120B of revenue; not a commitment). Same structure as E12/E20.")
new("E49", "circular", "2026-09-08", "pre_market",
    "Qualcomm release and 8-K (Item 3.02) Tue 8 Sep 2026; Reuters 8 Sep (premarket move)", "2026-09-08",
    "Qualcomm", "QCOM", "Amazon (AWS)", "AMZN",
    "warrant for up to 25M QCOM shares at $161.26 (about $4B), vesting with purchases", "supplier_to_buyer", "4",
    "multi-generation custom AI inference silicon and optical connectivity for AWS; up to $60B of purchases through 2036 (vesting ceiling)", "60", "60",
    ["ADDED_PASS3", "VALUE_CEILING"],
    "Missed in passes 1-2. Warrant issued 3 Sep, first public 8 Sep. $60B is the full-vesting threshold, not a committed spend.")
new("E50", "circular", "2026-09-24", "after_close",
    "Akamai release and 8-K Thu 24 Sep 2026 after the close (Reuters: AKAM moved in extended trading)", "2026-09-24",
    "Akamai Technologies", "AKAM", "Anthropic", "",
    "warrant for up to about 5% of Akamai (7.7M shares as converted, $111.33), 2% vesting with this commitment", "supplier_to_buyer", "0.86",
    "$11.6B of cloud services over seven years (up to about $20B with expansion)", "11.6", "11.6",
    ["ADDED_PASS3"],
    "Missed in passes 1-2. Supplier issues equity to the buyer, as in E12.")
new("E51", "circular", "2026-10-26", "unknown",
    "Anthropic Form S-1 filed Mon 26 Oct 2026 (Microsoft commitment at least $44.9B, Nov 2026-May 2033); Reuters had reported $31.4B from the draft on 29 Sep", "",
    "Microsoft (Azure)", "MSFT", "Anthropic", "",
    "Microsoft up to $5B equity (E17, Nov 2025)", "supplier_finances_buyer", "5",
    "Azure commitment raised from $31.4B to at least $44.9B (increase about $13.5B)", "13.5", "13.5",
    ["ADDED_PASS3", "FOLLOW_ON", "S1_DISCLOSURE", "SAME_DAY_AVGO_E34"],
    "Expansion first public in the S-1. Increment coded as the commercial value. Many other S-1 facts came out the same day: robustness drop.")

# ---------------- control ----------------
new("K33", "control", "2026-04-06", "after_close",
    "Broadcom 8-K (Item 8.01) filed Mon 6 Apr 2026; Reuters: AVGO up in extended trading", "2026-04-06",
    "Broadcom", "AVGO", "Alphabet (Google)", "GOOGL", "none", "none", "",
    "Long Term Agreement to develop and supply future TPU generations + Supply Assurance Agreement for AI rack components through 2031", "", "",
    ["ADDED_PASS3", "R3_SIZE_UNDISCLOSED", "SAME_DAY_AVGO"],
    "No value disclosed (R9). Same 8-K as E46: the AVGO firm-event merges with E46 under R7 and is circular; GOOGL is the buyer here.")
new("K34", "control", "2026-01-27", "pre_market",
    "CNBC first (Tue 27 Jan 2026, before the open); Corning and Meta releases; Reuters premarket", "2026-01-27",
    "Corning", "GLW", "Meta Platforms", "META", "none", "none", "",
    "up to $6B of optical fiber, cable and connectivity through 2030; Meta anchor customer of Hickory NC expansion", "6", "6",
    ["ADDED_PASS3"],
    "Missed in passes 1-2. Both firms reported results on 28 Jan, so both firm-events should fall to the earnings rule.")
new("K35", "control", "2026-06-22", "intraday",
    "CNBC Mon 22 Jun 2026 (midday ET); Bloomberg, Reuters same day", "",
    "SpaceX (SpaceXAI)", "SPCX", "Reflection AI", "",
    "none", "none", "",
    "$150M per month from 1 Jul 2026 through 2029 for Nvidia GB300 capacity at Colossus 2 (up to $6.3B)", "6.3", "6.3",
    ["ADDED_PASS3", "BUYER_PRIVATE", "RECENT_LISTING"],
    "SpaceX listed 12 Jun 2026: fewer than 120 estimation days, so beta = 1 and alpha = 0 (Section 4).")
new("K36", "control", "2026-06-24", "unknown",
    "Qualcomm Investor Day, New York, Wed 24 Jun 2026; Meta (Zuckerberg video) confirmed a multi-generation C1000 CPU agreement", "2026-06-24",
    "Qualcomm", "QCOM", "Meta Platforms", "META", "none", "none", "",
    "multi-year, multi-generation supply of Dragonfly C1000 server CPUs from H2 2028", "", "",
    ["ADDED_PASS3", "R3_SIZE_UNDISCLOSED", "CONFOUND_INVESTOR_DAY"],
    "No value (R9). Same day: guidance raise and $3.9B Modular acquisition, so the QCOM firm-event is confounded; robustness drop.")
new("K37", "control", "2026-10-26", "unknown",
    "Anthropic Form S-1 filed Mon 26 Oct 2026 (SpaceXAI up to $120.5B through 2029)", "",
    "SpaceX (SpaceXAI)", "SPCX", "Anthropic", "", "none", "none", "",
    "SpaceXAI compute raised from about $1.25B/month (May 2026, ~$45B) to up to $120.5B through 2029", "75", "75",
    ["ADDED_PASS3", "S1_DISCLOSURE", "VALUE_EST"],
    "Expansion first public in the S-1 (increment about $75B, cancellable on 90 days' notice). The May 2026 original is K17 (excluded, SpaceX not yet listed).")

# ---------------- excluded / ambiguous (audit trail) ----------------
new("K38", "excluded", "2026-07-06", "pre_market",
    "TeraWulf 8-K and release Mon 6 Jul 2026; Google credit support announced 4 Nov 2026", "2026-07-06",
    "TeraWulf", "WULF", "Anthropic", "", "Google credit support for Anthropic's lease (third party)", "third_party", "",
    "20-year lease of about 401 MW at Justified Data campus (KY), about $19B", "19", "19",
    ["ADDED_PASS3", "THIRD_PARTY_BACKSTOP"],
    "Excluded for consistency with K18/K19 (lease to a tenant whose obligations a third party, Google, backstops). Credit support was expected at announcement and signed 4 Nov. Decision to confirm with the author.")
new("K39", "excluded", "2025-12-17", "pre_market",
    "Hut 8 release (PR Newswire 06:15 ET) and 8-K, Wed 17 Dec 2025; Reuters same day", "2025-12-17",
    "Hut 8", "HUT", "Fluidstack", "", "Google backstop of Fluidstack's lease (third party)", "third_party", "",
    "15-year lease of 245 MW at River Bend (LA), $7.0B", "7", "7",
    ["ADDED_PASS3", "THIRD_PARTY_BACKSTOP"],
    "Same structure as K18/K19.")
new("K40", "ambiguous", "2026-05-06", "pre_market",
    "Hut 8 release with Q1 2026 results, Wed 6 May 2026 (premarket)", "2026-05-06",
    "Hut 8", "HUT", "unnamed high-investment-grade tenant", "", "unknown", "", "",
    "15-year lease of 352 MW at Beacon Point (TX), $9.8B", "9.8", "9.8",
    ["ADDED_PASS3", "UNNAMED_COUNTERPARTY", "EARNINGS_SAME_RELEASE"],
    "Counterparty confidential, so a financing leg cannot be ruled out (R12).")
new("K41", "ambiguous", "2026-07-20", "pre_or_intraday",
    "Hut 8 release Mon 20 Jul 2026", "2026-07-20",
    "Hut 8", "HUT", "unnamed high-investment-grade tenant (same as K40)", "", "unknown", "", "",
    "second 15-year lease of 352 MW at Beacon Point (TX), $9.8B", "9.8", "9.8",
    ["ADDED_PASS3", "UNNAMED_COUNTERPARTY"], "As K40 (R12).")
new("K42", "excluded", "2026-01-14", "unknown",
    "OpenAI and Cerebras announcements Wed 14 Jan 2026; WSJ (> $10B)", "2026-01-14",
    "Cerebras Systems", "", "OpenAI", "", "none at the time", "", "",
    "up to 750 MW of compute over three years, > $10B", "10", "10",
    ["ADDED_PASS3", "NO_LISTED_PARTY"], "Cerebras listed on Nasdaq (CBRS) only in May 2026.")
new("K43", "excluded", "2026-04-16", "after_close",
    "The Information Thu 16 Apr 2026 (evening); Cerebras S-1 17 Apr", "",
    "Cerebras Systems", "", "OpenAI", "", "warrants for 33.4M Cerebras shares + $1B OpenAI loan to Cerebras", "buyer_finances_supplier", "1",
    "> $20B over three years", "20", "20",
    ["ADDED_PASS3", "NO_LISTED_PARTY"], "Would be circular, but neither party was listed on the event date.")
new("K44", "excluded", "2026-08-26", "unknown",
    "Bloomberg Wed 26 Aug 2026 (first); Reuters same day (Nscale Monarch campus, West Virginia)", "",
    "Nscale", "", "Anthropic", "", "none", "", "", "about $45B of compute rental", "45", "45",
    ["ADDED_PASS3", "NO_LISTED_PARTY"], "Nscale not listed on the event date.")
new("K45", "excluded", "2026-08-04", "pre_market",
    "Volta Business Wire release Tue 4 Aug 2026 (unnamed AI lab); Bloomberg identified the client as Anthropic", "2026-08-04",
    "Volta Infra", "", "Anthropic (per Bloomberg)", "", "none", "", "", "six-year compute deal, about $10B", "10", "10",
    ["ADDED_PASS3", "NO_LISTED_PARTY"], "Neither party listed. The site lease is K47 (Bitdeer-Volta).")
new("K46", "excluded", "2026-11-08", "weekend",
    "Financial Times Sun 8 Nov 2026", "",
    "Caterpillar (with OnePWR)", "CAT", "Anthropic", "", "none", "", "", "gas generators for Anthropic data centers, about $3.4B", "3.4", "3.4",
    ["ADDED_PASS3", "OUT_OF_SCOPE_POWER"], "Power equipment, not AI compute infrastructure (R13).")

new("K47", "control", "2026-08-04", "pre_market",
    "Bitdeer release (GlobeNewswire) Tue 4 Aug 2026 before the open", "2026-08-04",
    "Bitdeer Technologies (Tydal Data Center)", "BTDR", "Volta (Volta Tydal AS)", "", "none", "none", "",
    "16-year colocation lease of 121 IT MW at Tydal, Norway: about $4.7B (up to $8B with renewal)", "4.7", "4.7",
    ["ADDED_PASS3", "BUYER_PRIVATE"],
    "Volta's end customer is reported to be Anthropic (K45). No financing leg between Bitdeer and Volta. BTDR results 10 Aug (6-K, hand-checked): outside the window.")

w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    for x in log: lw.writerow(["2026-11-08", "add_events_pass3"] + x)
print(len(log), "changes logged;", len(rows), "rows")
