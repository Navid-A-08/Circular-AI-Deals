# Preregistration: Paying for Your Own Demand?

**Circular AI deals and stock prices**

Author: Navid Abdollahzadeh

Version: 1.1, 13 November 2026. Version 1.0 was approved by the author and published on Zenodo on 2 November 2026 (DOI 10.5281/zenodo.23888502); version 1.1 adds Amendments 1 to 3, all written before any price data was downloaded. The text of Sections 1 to 8 is unchanged.

**Status when this document was made public (2 November 2026).**

- A first pass of the deal database has been built from news, press releases and SEC filings (59 events), without any price data. It is not yet frozen.
- No stock price has been downloaded for this project.
- The only computation so far is a power simulation that uses assumed volatilities, not real returns (Section 4).
- No stock return, abnormal return or regression has been computed.
- The main analysis will be run once, after the data freeze on 30 November 2026.

## Status of the data when this plan was written

- The author has seen news coverage of several price moves. These are raw returns reported in the press, not abnormal returns, and none was used to choose the hypotheses:
  - AMD rose about 24% on 6 October 2025, the day of its OpenAI chip deal with warrants.
  - Oracle rose about 36% on 10 September 2025. This followed its earnings release, so the earnings rule (Section 5) excludes it.
  - Nvidia fell about 4% in late February 2026, after its earnings release on 25 February, around the announcement of its $30 billion investment in OpenAI. The earnings rule excludes that move. Under the event-date rule (Section 4), this deal's day 0 is the 19–20 February report, which the author has not seen returns for.
  - Nvidia fell about 4.5% on 27 July 2026, after reports that it might guarantee financing for an OpenAI data center.
  - On 8 October 2026, after a report that OpenAI's revenue was lower than earlier figures suggested, CoreWeave fell about 7.8%, Oracle 5.5% and Nvidia 2.9%.
  - On 27 October 2026, the day Nvidia's $3 billion investment in Meta's share sale was reported, Nvidia rose about 0.9% and Meta fell about 1.6%.
  - The Nasdaq Composite closed at a record on 6 October 2026 and fell 7.8% over the rest of the month. Alphabet fell 12.6% on 29 October 2026 after its earnings report, which the earnings rule excludes.

## 1. Research questions

- **RQ1.** When an AI supplier also finances its customer (a "circular" deal), does the stock market reward the supplier differently from an ordinary AI supply deal?
- **RQ2.** Did that difference change once "circular financing" became a widely discussed concern in October 2025?
- **RQ3.** Did the firms most involved in circular deals fall more when the market turned against AI spending in October 2026, and on days of negative news about AI financing?
- **RQ4.** Do the rivals of a firm that signs a circular deal lose value?

## 2. Data

| Source | What | Use |
|---|---|---|
| Company press releases, SEC 8-K filings (EDGAR full-text search) | Deal parties, terms, values and announcement times | Deal database |
| BIS Bulletin No 137, FTSE Russell map of AI financing (August 2026), Wikipedia "AI build-out financing", Bloomberg's public deal graphic | Candidate deals | Starting list only; every deal is checked against a primary source |
| GDELT and outlet search (Reuters, Bloomberg, WSJ, FT, CNBC, The Information, NYT) | Time of the first credible report | Event dates |
| SEC EDGAR 8-K filings (Item 2.02) | Earnings release dates and times | Exclusions |
| Yahoo Finance chart API | Daily prices (from January 2022), hourly bars (last 730 days) | Stock returns; hourly bars only to check event timing |
| Kenneth French data library | Daily factors | Robustness only |

**Sample period:** deals first reported from 1 January 2023 to 30 November 2026. The data are frozen on 30 November 2026, and returns are computed only after the freeze.

**Firms.** Every US-listed firm (including ADRs) that is a party to a deal in the database. The expected set includes Nvidia, AMD, Broadcom, Oracle, Microsoft, Alphabet, Amazon, Meta, CoreWeave, Nebius, IREN, Corning and Micron. OpenAI, Anthropic and xAI are private, so only the listed side of their deals can be measured. Market benchmark: QQQ (main), SMH for semiconductor firms (robustness).

**Blind construction.** The deal database, with every classification, event date and exclusion flag, is built and frozen before any price data for this project is downloaded. Every deal is coded twice from primary sources. Disagreements are logged with how they were resolved, and the author checks a random 20% of deals by hand.

## 3. Measure of circular deals

An **AI deal** is a publicly reported agreement in which at least one party is an AI firm (chips, memory, networking, data centers, cloud or models) and at least one party is listed in the United States. It enters the sample if its largest disclosed leg is at least $1 billion.

- **Commercial leg:** a purchase, supply, lease or cloud-capacity agreement between the two parties.
- **Financing leg:** between the same two parties, in either direction: an equity investment, warrants or options, a loan or convertible, a guarantee, a backstop or residual-value support, or the purchase of new shares.
- **Circular deal:** a commercial leg and a financing leg between the same two parties, the second reported within 24 months of the first. This follows BIS Bulletin No 137 (Frost et al., 2026), except that guarantees and loans also count as financing here.
- **Control deal:** a commercial leg with no financing leg between the two parties. For example, Oracle's cloud contract with OpenAI is a control deal, because Oracle has no financing link with OpenAI.

**Roles.** The *supplier side* is the party whose revenue the commercial leg promises (the seller of chips, cloud capacity or data-center space). The *buyer side* is the other party.

**Robustness measures:**

- (a) The strict BIS definition, with equity as the only financing leg.
- (b) All deals, with no size threshold.
- (c) Only vendor-financed deals, in which the supplier finances the buyer.

## 4. Main design: announcement returns (RQ1)

**Event date.** Use the first credible report that the parties have agreed, or are close to agreeing, on specific terms. This can be a company announcement, an 8-K or a report by a listed outlet. A report that the parties are only "in talks", with no terms, does not count. Day 0 is the same trading day if the report came before 16:00 New York time, otherwise the next trading day. The official announcement date is used as a robustness check (Section 7).

- **Return:** r_t = ln(adjusted close_t / adjusted close_{t−1}).
- **Abnormal return:** AR_t = r_t − (α + β r_QQQ,t), with α and β from a market model over trading days [−250, −31]. If fewer than 120 days are available, as for recent listings such as CoreWeave, β = 1 and α = 0.
- **Main window:** CAR[−1, +1]. The window also covers uncertainty about the time of the first report.

**Regression:** for supplier-side firm-events, CAR_i = a + b · Circular_i + c · log(deal value_i) + e_i.

**H1 (primary).** b ≠ 0, tested two-sided at α = 0.05. The test is two-sided because theory points both ways:

- Allen and Phillips (2000) find that equity stakes combined with product market relationships raise stock prices, which would make b positive.
- The telecom vendor financing of the late 1990s suggests that markets may discount self-financed revenue, which would make b negative.

**Inference.**

- The p-value comes from a randomization test that permutes the circular label across firm-events within the periods before and after 8 October 2025 (9,999 draws).
- A power simulation with assumed volatilities (`code/00_power_simulation.py`) found that standard errors clustered by date reject 8% of the time at a nominal 5% when events share dates. They are therefore reported only alongside.
- The same simulation gives a minimum detectable difference in CAR[−1, +1] of about 4 percentage points at 80% power, with 50 circular and 50 control events.
- The effect is reported in percent and in dollars of market value.

## 5. Exclusions (fixed in advance)

1. **Earnings.** Drop a firm-event if the first trading day after that firm's quarterly results falls anywhere inside the window [−1, +1]. The release dates come from the companies' 8-K filings.
2. **Overlapping deals.** If one firm has two deals within three trading days, merge them into one firm-event, classified as circular if either deal is circular.
3. **Missing data.** Drop the firm-event if the stock has no price on any day of the window.
4. Nothing else is dropped. Outliers stay in. The robustness section adds a version that winsorises CARs at the 1st and 99th percentiles.

## 6. Secondary hypotheses (Holm correction across H2–H5, family-wise α = 0.05)

- **H2 (narrative shift, RQ2).** Add Post_i and Circular_i × Post_i to the H1 regression.
  - Post_i = 1 for deals first reported on or after 8 October 2025, the first trading day after Bloomberg's feature on circular AI deals (7 October 2025).
  - The test is two-sided on the interaction term. The p-value comes from a restricted wild bootstrap clustered by event date (Webb weights, 9,999 draws). This is one test.
- **H3 (October 2026 drawdown, RQ3).**
  - **Outcome:** each firm's cumulative abnormal return from the close of 6 October 2026 to the close of 30 October 2026. The market model is estimated on the previous 250 trading days. Each firm's own earnings days (day 0 and day +1) are set to zero.
  - **Exposure:** regress the outcome on log(1 + number of circular deals the firm is party to up to 30 September 2026).
  - **Controls:** log(1 + number of control deals), beta, log average daily dollar volume (July to September 2026), and the return from April to September 2026.
  - **Test:** two-sided on the exposure coefficient. The p-value comes from a randomization test that permutes exposure across firms (9,999 draws). This is one test.
- **H4 (negative financing news, RQ3).**
  - **News days:** the same regression on abnormal returns on news days, pooled with day fixed effects. A news day is a trading day on which a listed outlet published news whose main subject is doubt or failure in a specific AI financing arrangement, with no earnings release by Nvidia, Microsoft, Alphabet, Amazon, Meta, Oracle or AMD that day or the day before.
  - **List:** the full list is compiled from news only, before any return is computed, and recorded as an amendment. Known so far: 27 July 2026 and 8 October 2026.
  - **Test:** wild bootstrap clustered by firm. This is one test.
- **H5 (rivals, RQ4).** The mean CAR[−1, +1] of the supplier's direct rivals around circular deals, compared with control deals. Rivals are fixed in advance by industry: Nvidia, AMD, Broadcom and Intel for chips; Oracle, CoreWeave, Nebius, Microsoft, Alphabet and Amazon for cloud. This is one test.

## 7. Checks that do not count as hypothesis tests

- **Leaks:** CAR[−5, −2] before circular deals. Expected ≈ 0.
- **Placebo dates:** H1 re-estimated with each event moved 30 trading days earlier. Expected b ≈ 0.
- **Buyer side:** H1 estimated for listed buyer-side firms (for example CoreWeave, IREN and Meta when they receive financing).
- **Alternatives:** day 0 set to the official announcement date; the windows [0] and [0, +5]; SMH benchmark; Fama–French five factors plus momentum; market-adjusted returns (β = 1); robustness measures (a)–(c) from Section 3; dropping the three largest deals; dropping CoreWeave; and H2 with break dates of 23 September 2025 (the Nvidia–OpenAI letter of intent) and 23 October 2025 (the Wall Street Journal's analysis of 22 October 2025).

## 8. Interpretation rules (fixed in advance)

- **A significant H1** is reported with its sign (positive: the market treats circular deals as locked-in demand; negative: it discounts self-financed revenue) and its size in percent and in dollars of market value.
- **A non-significant H1** is reported as a null result together with a confidence interval. The interval shows how large an effect the data can rule out. The paper does not claim "no effect" if the interval is wide.
- **H3 and H4** are cross-sectional associations, not causal effects. Circular exposure may stand for other features of the firms, and the paper says so.
- **H2:** a significant H2 shows that the pricing of circular deals changed after the concern became public. The paper does not claim that the media coverage caused the change.
- **The leak and placebo checks:** if either is significant, the main result is reported as fragile.

## 9. Software and reproducibility

The analysis uses Python (pandas, statsmodels, numpy). All downloads are scripted and logged with timestamps. The deal database is released with a primary-source link for every leg of every deal. Raw Yahoo data are not redistributed; the download script reproduces them.

## Amendments

**Amendment 1 (2 November 2026, before any price data was downloaded): the H4 news-day list.**

- The list was compiled from news only, from the outlets named in Section 2 (Reuters, Bloomberg, WSJ, FT, CNBC, The Information, NYT). Every candidate, with the reason it was kept or dropped, is in `data/events/news_days_candidates.csv`. The earnings rule is applied by `code/06_news_days.py`.
- A news day follows the same 16:00 New York rule as the event date in Section 4.
- **News days (6):**
  - 17 December 2025: FT, Blue Owl walks away from financing Oracle's $10 billion Michigan data center for OpenAI.
  - 2 February 2026: WSJ (published after the close on Friday 30 January), Nvidia's planned $100 billion investment in OpenAI has stalled.
  - 27 July 2026: already named in Section 6.
  - 17 August 2026: WSJ (published after the close on Friday 14 August), Nvidia scales back its planned guarantee for OpenAI's Ohio campus after investor concerns.
  - 8 October 2026: already named in Section 6.
  - 19 October 2026: Bloomberg (published Sunday 18 October), investors push back on Nscale's IPO valuation.
- **Dropped by the earnings rule (2):** 29 October 2026 (banks delay the bond take-out of the $15 billion Anthropic-linked Texas loan; Alphabet and Microsoft reported on 28 October, Amazon on 29 October) and 30 October 2026 (OpenAI cuts its fundraising target; Amazon reported on 29 October).
- **Added check (not a hypothesis test):** two news days, 27 July and 17 August 2026, fall on the day 0 of deal events E31 and E33. H4 is also reported without these two days.
- **Pending:** a WSJ report that banks struggled to syndicate the $38 billion Oracle-leased loan. It is added only if its date is established from a primary source before the freeze, and the addition is recorded here.

**Amendment 2 (2 November 2026, before any price data was downloaded): coding clarifications from the verification pass.** These apply Sections 3 to 5 as written; none changes a hypothesis, test or window.

- A customer prepayment (IREN–Microsoft) and buyer-funded site capex repaid through credits against hosting fees (Core Scientific–CoreWeave) are part of the commercial leg's payment terms, not a loan, so they do not make a deal circular. These deals carry the flags `BUYER_PREPAYMENT` or `BUYER_FUNDED_CAPEX`, and H1 is also reported without them.
- A deal whose value was neither disclosed nor reported fails the $1 billion test. It stays in its class with the flag `R3_SIZE_UNDISCLOSED` and enters only robustness measure (b).
- A report of talks that gives a specific amount counts as day 0 under the event-date rule (for example Oracle–Meta, 19 September 2025, and Dell–xAI, 14 February 2025). These deals carry the flag `TALKS_WITH_TERMS`.
- The 24-month window in Section 3 is applied as written: Google–SpaceX (5 June 2026) is a control deal, because Google's SpaceX stake dates from 2015.
- Supplier-issued warrants count as a financing leg in either direction (Section 3). Applied Digital's warrants to CoreWeave therefore make its June 2025 and August 2025 leases circular.
- **Day-0 re-coding under the event-date rule.** E01 (Microsoft–OpenAI) moves to 10 January 2023 (Semafor's $10 billion report, carried by Reuters on the evening of 9 January). E21 (Nvidia–OpenAI) moves to 20 February 2026 (FT, evening of 19 February), as Section 2 already states. E22 (Amazon–OpenAI) moves to 29 January 2026 (WSJ: talks to invest up to $50 billion). E06 and E14 keep their announcement dates, because the earlier reports gave no specific terms or described early-stage talks. Announcement dates remain the robustness check (Section 7).
- **The author confirmed three borderline calls on 2 November 2026:** a report of talks with a specific amount counts as day 0 (Oracle–Meta, Amazon–OpenAI, Dell–xAI); prepayments and buyer-funded capex are not financing legs; and the FT piece of 4 May 2026 on banks offloading data-center loans is not a news day.
- **Deviation from Section 2 (the 20% hand check).** At the author's instruction, the hand check of 15 randomly drawn events (seed 20261102) was done by the author's AI assistant, which had also coded the database, re-verifying each event from primary sources. It is therefore not independent of the coding. Results are in `data/deals/handcheck_results.csv`: class agreed for 14 of 15 events and date for 14 of 15. Three corrections followed: E16 (Nvidia, not Nokia, is the supplier side), E21 (day 0, see above) and E26 (Nvidia–Marvell has no commercial leg between the pair, so it becomes ambiguous). The independent second coding pass required by Section 2 was done afterwards (Amendment 3).
- More price moves reported in the press were seen while dating deals. They are listed in `data/deals/press_price_mentions.md`. None changed a classification, date or rule.

**Amendment 3 (13 November 2026, before any price data was downloaded): completeness sweep, second coding pass and three coding clarifications.** None changes a hypothesis, test, window or exclusion rule in Sections 4 to 6.

- **Completeness sweep (8 November 2026).** A re-check of 2026 against company releases, 8-Ks, Anthropic's S-1 (26 October 2026) and deal trackers found deals that the first passes had missed. Most important are Amazon–Anthropic (20 April 2026, up to $25 billion of equity with a commitment of more than $100 billion to AWS) and Google–Anthropic (24 April 2026, up to $40 billion of equity with 5 GW of TPUs). The sweep added 23 events (`code/10_add_events_sweep.py`, flag `ADDED_PASS3`):
  - 8 circular: Amazon–Anthropic, Google–Anthropic, the Google–Anthropic TPU expansion of 6 April 2026, CoreWeave–Jane Street, Marvell–Google, Qualcomm–Amazon, Akamai–Anthropic, and the larger Azure commitment first shown in Anthropic's S-1.
  - 6 control: Broadcom–Google, Corning–Meta, SpaceX–Reflection AI, Qualcomm–Meta, the larger SpaceX–Anthropic contract, and Bitdeer–Volta.
  - 9 excluded or ambiguous, kept for the record: Cerebras–OpenAI (twice), Nscale–Anthropic and Volta–Anthropic (no listed party), Hut 8 River Bend (third-party backstop), Hut 8 Beacon Point (twice, unnamed tenant), TeraWulf–Anthropic, and Caterpillar generators for Anthropic (outside the scope).
  - The miss is reported as a limitation of the first passes. The November news sweep found no new news days. Its five candidates, all excluded under the existing rules, are in `data/events/news_days_candidates.csv`.
- **Second coding pass (Section 2).** Every event then in the database (98) was coded a second time, blind, by four separate AI coding agents. They saw only the two party names (in random order), the quarter and a topic hint with all numbers removed (`data/deals/blind_input*.csv`), and coded from primary sources under the written rules, without seeing the database. Their output is in `data/deals/second_pass/`, and the comparison (`code/11_compare_second_pass.py`) is in `data/deals/second_pass_comparison.csv`.
  - Class agreed for 89 of 98 events (91%).
  - Day 0 fell on the same trading day for 83 events, within the [−1, +1] window for 9 more, and differed for 6.
  - Every disagreement was settled from a primary or wire source, and each change is logged (`code/12_patch_second_pass.py`, pass `second_pass` in `verification_log.csv`).
  - This is a deviation from Section 2: the second coder is not a person. The agents were independent instances that did not see the first coding, but they are the same kind of model as the assistant that built the database.
- **Changes after the second pass:**
  - **Day 0 moved earlier** where an earlier report already named the pair and an amount (event-date rule, Amendment 2): Broadcom's $36 billion Anthropic financing to 28 May 2026, Broadcom's $63 billion Anthropic financing to 20 August 2026, and Oracle–OpenAI to 2 July 2025 (Bloomberg named OpenAI as the customer for 4.5 GW). Oracle–OpenAI stays a control deal, as Section 3 states; with the new date it is no longer removed by the earnings rule. Applied Digital–CoreWeave (August 2025) moves to 29 August 2025, the 8-K acceptance date.
  - **Now ambiguous.** Nvidia–Nokia, Nvidia–Synopsys and Nvidia–Safe Superintelligence become ambiguous: they state a technology partnership or platform access, not a purchase, lease or rental (rule R15 below, as for Nvidia–Marvell in Amendment 2). TeraWulf–Anthropic also becomes ambiguous, because on day 0 the provider of the lease's credit support was not named.
  - **Broadcom's side of the 6 April 2026 TPU expansion** is a control event: no financing between Broadcom and Anthropic was public that day. The classification looks only backward, as for AWS–OpenAI in November 2025. Broadcom's later guarantee and loan are separate circular events.
  - **Kept as coded, with reasons logged.** The Applied Digital warrants (8-Ks of 2 June and 29 August 2025) keep both leases circular. Nvidia–xAI stays circular: Nvidia invested directly in xAI in December 2024. Google's January 2025 investment in Anthropic stays circular, as a new financing leg of a pair that already had a cloud contract. Amazon–OpenAI keeps the 29 January 2026 WSJ report as day 0 (talks with a specific amount, confirmed by the author in Amendment 2). Google–Anthropic (October 2025) keeps the announcement date, because the earlier report described early-stage talks.
- **Coding clarifications.** These write down how deals were already being coded:
  - *Unnamed counterparty:* a deal with a confidential counterparty is ambiguous, because a financing leg cannot be ruled out.
  - *Scope:* the commercial leg must be for AI compute infrastructure (chips, memory, servers, networking and optics, cloud capacity, data-center space). Power and energy supply is outside the scope.
  - *Listing status* is judged on day 0. SpaceX (listed 12 June 2026) and Cerebras (listed May 2026) count only after their listing, with beta = 1 and alpha = 0 as Section 4 provides for recent listings.
  - *Commercial leg (R15):* a partnership counts as a commercial leg only if it states that one party will buy, lease or rent the other's products or capacity, with or without an amount. Robustness: H1 is also reported with these events coded circular.
  - *Bank credit support (R16):* bank letters of credit and ordinary project debt are not a third-party backstop.
- **November sweep, part 2 (13 November 2026).** One more event: Nvidia–SpaceX (E52). The FT reported on 6 October 2026, after the close, that SpaceX was raising $40 billion to buy Nvidia chips; the binding deal came on 26 October, with an Apollo-managed vehicle that buys the chips and leases them to SpaceX. It is circular because Nvidia's stakes in xAI (December 2024 and January 2026) became SpaceX equity after their merger; H1 is also reported with it coded as a control. The pending news-day candidate from Amendment 1 (the $38 billion Oracle-leased loan) is dropped: no WSJ report could be dated, and the same facts were in the FT piece of 3 May 2026 that the author had already excluded. A new candidate (a report that Nvidia's interim CEO opposed the $105 billion OpenAI guarantee) is pending until its source can be dated. Nvidia's CEO resigned on 11 November 2026; no Nvidia deal event falls in that week, but the paper notes it as a firm-specific shock.
- **Sample after Amendment 3:** 100 events (46 circular, 35 control, 10 excluded, 9 ambiguous). Usable supplier-side firm-events, after the earnings rule and same-day merges: 47 circular and 26 control (24 control pass the size test). This is closer to the 50/50 of the power simulation than before. The minimum detectable difference stays at about 4 to 5 percentage points.
- More press reports of price moves were seen during the sweep. They are added to the press log in `data/deals/` (`press_price_mentions.md`). None changed a classification, date or rule; event times were taken from release, filing or report times.
