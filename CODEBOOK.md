# Codebook

## `data/deals/deals.csv` — one row per deal (frozen 30 November 2026)

| Column | Meaning |
|---|---|
| `event_id` | Deal identifier. `E` rows were first coded as circular candidates, `K` rows as controls or others; the current class is in `class`. |
| `class` | `circular`, `control`, `ambiguous` or `excluded` (rules in `CODING_RULES.md`). |
| `status` | `verified`: checked against a primary source. |
| `first_report_date` | Date (New York) of the first credible report that the parties agreed, or were close to agreeing, on specific terms. |
| `report_timing` | `pre_market`, `intraday`, `after_close`, `weekend`, `pre_or_intraday` or `unknown`; with the date, sets day 0 by the 16:00 New York rule. |
| `first_report_source` | The outlet, release or filing of the first report, with time where known. |
| `announce_date` | Date of the official announcement or filing (robustness check). Empty when it is the same as the first report or there was none. |
| `supplier`, `supplier_ticker` | The party whose revenue the commercial leg promises, and its US ticker (several separated by `;`). Empty ticker: not listed on day 0. |
| `buyer`, `buyer_ticker` | The other party. |
| `financing_leg` | Description of the financing between the two parties (equity, warrants, loan, guarantee, residual-value support, share purchase). |
| `financing_direction` | `supplier_finances_buyer`, `supplier_to_buyer` (supplier-issued warrants), `buyer_finances_supplier`, `buyer_to_supplier`, `third_party`, `via_joint_venture` or `none`. |
| `financing_usd_bn` | Financing amount in US$ billions, where disclosed. |
| `commercial_leg` | Description of the purchase, supply, lease or capacity agreement. |
| `commercial_usd_bn` | Its value in US$ billions, where disclosed or reported. |
| `largest_leg_usd_bn` | The larger of the two legs, used for the $1 billion size test and for log(deal value). |
| `flags` | Coding flags, separated by `;` (see below). |
| `coder_notes` | Reasons for the coding, the author's decisions and later notes, separated by ` | `. |

### Main flags

| Flag | Meaning |
|---|---|
| `FOLLOW_ON` | A new financing or commercial leg of a pair that already had the other leg (a new event under R1). |
| `TALKS_WITH_TERMS` | Day 0 is a report of talks that gave a specific amount (Amendment 2). |
| `R6_RECODED`, `SECOND_PASS_RECODED` | Day 0 or class changed in a later pass (see `verification_log.csv`). |
| `VALUE_EST`, `VALUE_CEILING`, `AT_THRESHOLD` | Deal value estimated from reports, a stated maximum, or exactly at the $1 billion threshold. |
| `R3_SIZE_UNDISCLOSED` | No value disclosed or reported: fails the size test; enters only robustness measure (b). |
| `BUYER_PREPAYMENT`, `BUYER_FUNDED_CAPEX` | Buyer prepaid or funded the supplier's build-out; payment terms, not financing (Amendment 2). |
| `NO_CLEAR_COMMERCIAL_LEG` | Partnership with no stated purchase, lease or rental (R15): ambiguous. |
| `UNNAMED_COUNTERPARTY`, `CREDIT_SUPPORT_PROVIDER_UNNAMED` | R12 / R16: ambiguous. |
| `NO_LISTED_PARTY`, `OUT_OF_SCOPE_POWER` | Excluded. |
| `SAME_DAY_<TICKER>`, `CONFOUND_*`, `MACRO_CONFOUND` | Other news for the firm or the market in the window. |
| `ADDED_PASS3`, `ADDED_SECOND_PASS`, `ADDED_SWEEP_*`, `MISSED_EARLIER` | Added in a later pass or sweep. |
| `MERGED_ENTITY_STAKE`, `SPV_LOOK_THROUGH`, `JV_STRUCTURE` | Structure notes for robustness checks. |

## `data/events/firm_events.csv` — one row per listed party of each deal

`event_id`, `class`, `side` (`supplier` or `buyer`), `ticker`, `first_report_date`, `report_timing`, `day0`
(trading day), `earnings_day_in_window` and `earnings_excluded` (the firm's first trading day after results
falls in [−1, +1]), `no_earnings_data`, `r7_group` and `r7_merged` (same-day merges; the analysis merges deals
within three trading days, as Section 5 of the preregistration states), `flags`.

## `data/events/news_days_candidates.csv`

`candidate_id` (`N` kept, `X` excluded), `publication_date`, `publication_timing`, `news_day`, `outlet`,
`specific_arrangement`, `headline_summary`, `decision` (`include_if_no_earnings` or `exclude`) and `reason`.
`news_days.csv` applies the earnings rule: `status` is `news_day` or `drop_earnings`.

## `data/deals/verification_log.csv`

`date`, `pass`, `event_id`, `field`, `old`, `new`: one row per change to the database or news-day list.

## `results/`

| File | Content |
|---|---|
| `results.json` | Every estimate, p-value, interval and sample size in the paper. |
| `RESULTS.md` | The same in tables, with the implementation choices. |
| `firm_events_with_cars.csv` | Merged firm-events with CARs for every window and benchmark. |
| `h1_main_sample.csv` | The H1 sample (supplier side, size test, earnings rule). |
| `h3_firms.csv`, `h4_firm_days.csv`, `h5_rivals.csv` | The samples of H3, H4 and H5. |
| `power_*.csv` | The preregistered power simulation. |

CARs are in decimal log-return units (0.01 = 1%).
