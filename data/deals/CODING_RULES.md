# Deal database: coding rules and status

First pass built on 2 November 2026, without any price data for this project.

## Files

- `deals.csv`: one row per event (circular, control, excluded or ambiguous).
- `sources/wiki_ai_buildout_financing.wikitext`: raw copy of the Wikipedia table that was used as a starting list (saved 2 Nov 2026).
- `../../code/01_edgar_search.py`: SEC EDGAR full-text search, used to date events that have an 8-K.

## Rules

- **R1. Unit.** An event is the first public report of a new leg (commercial or financing) between two parties, where at least one party is US-listed on that date.
- **R2. Classification.** Classification uses only what was public on the event date.
  - An event is **circular** if the same pair already had, or announced at the same time, a leg of the other kind.
  - An event is **control** if the pair had no financing leg at that time.
  - Example: AWS–OpenAI on 3 November 2025 is a control event. Amazon's investment in OpenAI on 27 February 2026 is a circular event.
- **R3. Size.** The largest disclosed leg is at least $1 billion.
  - "Tens of billions" is coded as 10.
  - "Multibillion" is coded as 1.
  - Estimates carry the flag `VALUE_EST`.
- **R4. Joint ventures.** A financing leg that runs only through a joint venture (Stargate) is coded `ambiguous`. It is used in robustness checks only.
- **R5. Third-party backstops.** A financing leg and a commercial leg that sit with different pairs are `excluded`. Example: Google backstops Fluidstack's lease from TeraWulf. These are kept for description only.
- **R6. Talks versus announcement (decided by Navid on 2 November 2026, before any price data).**
  - Day 0 is the first credible report that the parties have agreed, or are close to agreeing, on specific terms. A report that they are only "in talks", with no terms, does not count.
  - The official announcement date is used as a robustness check.
  - This affects E01, E06, E14 and E21. Their day-0 dates are re-coded under this rule in the verification pass.
- **R7. Same firm, same day.** Events for the same firm on the same day are merged into one firm-event (Section 5 of the preregistration). Flags: `SAME_DAY_NVDA`, `SAME_DAY_AVGO`.

## Clarifications from the verification pass (recorded as Amendment 2 in the preregistration)

- **R8. Prepayments and buyer-funded capex.** A customer prepayment, or site capex paid by the buyer and repaid through credits against fees, is part of the commercial leg. It is not a loan, so it does not make a deal circular. Flags: `BUYER_PREPAYMENT`, `BUYER_FUNDED_CAPEX` (dropped in a robustness check).
- **R9. Undisclosed size.** A deal with no disclosed or reported value fails R3 but keeps its class, with flag `R3_SIZE_UNDISCLOSED`. It enters only robustness measure (b).
- **R10. 24-month window.** A financing leg counts only if it was reported within 24 months of the commercial leg (Section 3 of the preregistration). Example: Google–SpaceX (E43) is a control deal.
- **R11. Talks with terms.** A report of talks that names a specific amount counts as day 0 under R6. Flag: `TALKS_WITH_TERMS`.
- **R12. Unnamed counterparty.** If one party is confidential ("an investment-grade tenant", "an AI lab"), a financing leg between the pair cannot be ruled out, so the event is `ambiguous` (flag `UNNAMED_COUNTERPARTY`). If a later credible report names the counterparty, the event is re-coded with that name. Example: Hut 8 Beacon Point (K40, K41).
- **R13. Scope of the commercial leg.** The commercial leg must be for AI compute infrastructure: chips, memory, servers, networking and optics, cloud capacity, or data-center space. Power and energy supply (generators, turbines, power purchase agreements) is outside the scope even when the buyer is an AI firm. Flag: `OUT_OF_SCOPE_POWER` (excluded). This writes down how passes 1–2 were already coded.
- **R14. Listing status.** Whether a party is US-listed is judged on day 0. SpaceX (listed 12 Jun 2026) and Cerebras (listed May 2026) count only for events after their listing; with fewer than 120 estimation days, beta = 1 and alpha = 0 (Section 4).
- **R15. What counts as a commercial leg.** A partnership counts only if it states that one party will buy, lease or rent the other's products or capacity (with or without an amount). Technology collaboration, integration, "access to a platform" or a deployment target with no such statement is not a commercial leg: the event is `ambiguous` (flag `NO_CLEAR_COMMERCIAL_LEG`; robustness: code as circular). A deployment commitment on the supplier's systems ("deploys 5 GW of Nvidia systems") counts.
- **R16. Bank credit support.** Bank letters of credit and ordinary project debt are not a third-party backstop under R5. R5 applies to guarantees or backstops by a non-bank firm (for example Google backstopping Fluidstack's leases). If the provider of credit support is not named on day 0, the event is `ambiguous` (flag `CREDIT_SUPPORT_PROVIDER_UNNAMED`).
- Event ids are never reused or renamed. A reclassified event keeps its id (K10 is circular; E43 is a control deal).

## Status history: 2 November 2026, end of verification pass 1

**Events:** 75, all verified against a dated primary or wire source (change log: `verification_log.csv`).

| Class | Count |
|---|---|
| Circular | 41 |
| Control | 28 |
| Excluded | 4 |
| Ambiguous | 2 |

**Firm-events** (`../events/firm_events.csv`, built by `code/05_firm_events.py`): 101 listed firm-events. 9 are excluded by the earnings rule. After merging same-firm, same-day events (R7), the usable firm-events are:

| | Supplier side | Buyer side |
|---|---|---|
| Circular | 39 | 13 |
| Control | 20 (19 pass the size test) | 13 |

**Done in pass 1:** verified the 21 open events; searched for control deals (13 usable before, 20 now on the supplier side); earnings dates for all 25 listed firms (8-K Item 2.02, plus a hand check of 6-K filers around their events); H4 news-day list (Amendment 1); consistency checks (`code/08_checks_and_sample.py`, no problems).

**Hand-check (2 November 2026):** done by the AI assistant at Navid's instruction (not independent of the coding; recorded as a deviation in Amendment 2). 15 events, seed 20261102: class agreed 14/15, date 14/15. Corrections: E16 (Nvidia is the supplier), E21 (R6 day 0 = 20 Feb 2026), E26 (no commercial leg between the pair, now ambiguous). Results: `handcheck_results.csv`. While doing it, the R6 re-coding promised above was completed: E01 moves to 10 Jan 2023, E21 to 20 Feb 2026, E22 to 29 Jan 2026 (R11); E06 and E14 are unchanged.

**Confirmed by Navid (2 November 2026):** K11-type day 0 (talks with a specific amount, R11), rule R8 (prepayments and capex credits are not financing legs), and the exclusion of news-day candidate X06.

**Classes after the hand-check:** 40 circular, 28 control, 4 excluded, 3 ambiguous. Usable supplier-side firm-events: 39 circular, 19 control (20 with the deal of undisclosed size).

**Still to do before the freeze (30 November 2026):**

1. Independent second coding pass of all 75 events, with disagreements logged. This includes checking every other event for an earlier report with specific terms (R6/R11), because the re-coding so far covered only the five events named in R6 and E22.
2. Final news sweep for 1–30 November 2026 (new deals and news days), then freeze.
3. Date the pending WSJ report on the Oracle loan syndication (news-day candidate X09) or drop it.
4. Post Amendments 1 and 2 to Zenodo as version 1.1 of the preregistration before any price data is downloaded.

**Note on power.** Supplier-side usable firm-events are now 39 circular and 19 control (size test passed). This is still below the 50/50 in the power simulation, so the minimum detectable difference will be about 5 percentage points. The paper reports the confidence interval as preregistered (Section 8).

## Status (13 November 2026, after the completeness sweep and the second coding pass)

**Pass 3, completeness sweep (8 Nov):** 23 events added (`code/10_add_events_sweep.py`, flag `ADDED_PASS3`), including Amazon–Anthropic and Google–Anthropic (April 2026), which the first passes had missed. Rules R12–R14 added. November news sweep: no new news days (candidates X10–X14 excluded). Top-up hand-check sample of the new rows: `handcheck_sample_pass3.csv` (seed 20261108; still to check).

**Second coding pass (12–13 Nov):** all 98 events then in the database coded blind by four separate AI agents from `blind_input.csv` and `blind_input_pass3.csv` (they never saw this database). Output: `second_pass/batch1-4.csv`; comparison: `second_pass_comparison.csv` (`code/11_compare_second_pass.py`).
- Class agreement: 89/98 (91%).
- Day 0 on the same trading day: 83/98; within [−1, +1]: 9; different: 6.
- Resolutions (`code/12_patch_second_pass.py`, pass `second_pass` in the log):
  - Day 0 earlier for E29, E34 and K02; E42 moved to the 8-K date.
  - E16, E18, E32 and K38 now ambiguous (R15, R16).
  - E46's Broadcom side split off as control event K48 (R2).
  - K10, E42, E07, E13, E22, E14 and E33 kept, with the reason logged.
- Rules R15 and R16 added.

**November sweep part 2 (13 Nov, `code/13_sweep_nov13.py`):** E52 Nvidia–SpaceX added (circular via Nvidia's xAI stakes, now SpaceX equity; flag `MERGED_ENTITY_STAKE`). X09 dropped (same facts as X06). X15 pending (to date), X16–X17 excluded. Pass-3 top-up hand-check done: 5/5 agree (`handcheck_results_pass3.csv`, checked by the assistant against the blind second pass). Also seen and not coded: TSMC's up to $0.5B each in OpenAI and Anthropic (no direct commercial leg, below $1B); Naver's ~$1.5B contract with an unnamed US AI firm (Naver not US-listed); CoreWeave's $9B of customer prepayments (R8). Nvidia's CEO resigned 11 Nov 2026 (8-K 12 Nov): firm-specific confound, no event that week.

**Sweep pass 1 for 14–22 November (23 Nov, `code/14_sweep_nov23.py`, pass `sweep_nov23` in the log).** Found a miss from before the window: Anthropic's S-1/A of 10 November 2026 set out a $26.0B placement of Class N stock at the IPO price by seven suppliers. Coded: E53 Nvidia ($10B; new; day 0 from the Reuters talks report of 11 Sep 2026, R6/R11), E54 Broadcom ($1B; new), E55 Microsoft ($1B; flag `ACCELERATION_UNCLEAR`: may count against its up-to-$5B commitment, for author confirmation); K49 Micron and K50 TSMC ambiguous (R15: no stated commercial leg; K50 replaces the 13 Nov 'seen, not coded' note). Google's $10B and AMD's $2.5B count against existing commitments (E45, E30): not new events, noted in those rows. News days: X18 (Bloomberg, 16 Nov, Epoch Digital $488M loan delayed) kept; X19 (Bloomberg, 17 Nov, Aolani $480M loan paused) dropped by the earnings rule (NVDA release 17 Nov); both borderline (non-US, tied to the 16 Nov US chip-licence rule), for author confirmation. X20 and X21 excluded. Seen, not coded: Nvidia's new $9.5B credit support for power and systems (counterparty not named, R12); Nvidia's investments in suppliers SPIL and Kinsus (buyer-funded capacity, not a financing leg); ChronoScale–STN deal (unnamed lab and backer). Anthropic listed on Nasdaq (ANT) from 19 Nov 2026 (R14). `code/02_earnings_dates.py` re-run (now includes MU; NVDA 17 Nov added). Hand-check of the new rows: `handcheck_results_nov23.csv` (assistant, not blind).

**Sweep pass 2 for 23–30 November (applied 2 Dec, `code/15_sweep_nov30.py`, pass `sweep_nov30` in the log).** No new circular or control events. K51 TensorWave–OpenAI (457 MW, 16 Nov, missed by pass 1) added as excluded (no listed party). Timing of the 10 Nov placement rows (E54, E55, K49, K50) set to pre_or_intraday: the S-1/A was public by 09:53 ET; day 0 unchanged. E55: the S-1/A cover page uses 'previously committed investment obligations' for Google only, so Microsoft's $1B is kept as new money. E30: the cover page does not confirm that AMD's $2.5B counts against its $5B commitment (secondary source only). News-day candidates X22 (Bloomberg 24 Nov, banks offloading AI data-center loans), X23 (Bloomberg 25 Nov, Asian loans paused across many deals) and X24 (CoreWeave $4.3B loan launch, 30 Nov) excluded. Seen, not coded: Amazon's acquisition of Decart's technology (23 Nov; not a supplier–buyer deal); Oracle's 30 Nov confirmation that its OpenAI project is fully financed (not doubt). Confound: Nvidia reinstated Jensen Huang as CEO on Mon 23 Nov 2026 (8-K, event date 22 Nov); no deal event or news day that day. TSM (K50, ambiguous) has no 8-K earnings data; TSMC reports on Form 6-K in mid-October and mid-January, outside K50's window.

**Classes now:** 106 events: 49 circular, 35 control, 11 excluded, 11 ambiguous.

**Usable firm-events** (after the earnings rule and R7 merges):

| | Supplier side | Buyer side |
|---|---|---|
| Circular | 50 | 13 |
| Control | 26 (24 pass the size test) | 16 |

## Data freeze: 30 November 2026

The deal database and the news-day list are frozen as of 30 November 2026 (the last sweep covered news to the US close on 30 November; applied on 2 December 2026, before any price data was downloaded). No stock price has been downloaded and no return computed.

- **Events:** 106 (49 circular, 35 control, 11 excluded, 11 ambiguous).
- **Usable firm-events** (after the earnings rule and R7 merges): supplier side 50 circular, 26 control (24 pass the size test); buyer side 13 circular, 16 control; ambiguous 10 supplier, 3 buyer (robustness only).
- **News days for H4:** 7 (N01–N06, X18); N07, N08 and X19 dropped by the earnings rule.
- **Files at the freeze (md5, after the author's calls of 2 December):**
  - `data/deals/deals.csv` 97ef2bfcc9231edfd3efa38595880410
  - `data/events/news_days_candidates.csv` ce723d6027fc662387686a5e2bdd58b5
  - `data/events/news_days.csv` 5c1349fe29ad81f5b89f9f193a3c85e8
  - `data/events/firm_events.csv` 207886f33eca3bc021043d68576987c8
  - `data/events/earnings_8k.csv` 32f06897311b6aa88dc6ab685f81b0a6
- **Author's calls (2 December 2026, `code/16_author_calls.py`, pass `author_calls` in the log):** E55 Microsoft kept as a new circular event; E53 Nvidia kept, commercial leg via E17 accepted; E30 AMD's $2.5B placement kept as part of its earlier commitment (robustness: add it as a new event dated 10 November); X18 kept as a news day and X19 kept on subject (dropped by the earnings rule); X15 excluded.

Done 13 November: v1.1 posted to Zenodo (DOI 10.5281/zenodo.24189221).
