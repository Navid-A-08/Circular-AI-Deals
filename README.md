# Paying for Your Own Demand?

**Circular AI deals and stock prices: a preregistered event study**

Navid Abdollahzadeh · Working paper, December 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24745416.svg)](https://doi.org/10.5281/zenodo.24745416)

**[Read the paper (PDF)](paper/Circular_AI_Deals.pdf)** · Preregistration: [v1.0](https://doi.org/10.5281/zenodo.23888502), [v1.1 with Amendments 1–3](https://doi.org/10.5281/zenodo.24189221)

---

## In one paragraph

Between 2023 and 2026, the firms that sell the inputs of AI (chips, cloud capacity and data-center space)
increasingly financed their own customers through equity stakes, warrants, loans, guarantees and
residual-value support. This project asks whether the stock market priced these "circular" deals differently
from ordinary AI supply deals of similar size. It builds a database of 106 AI deals from company releases,
SEC filings and reports by major outlets, classifies and dates every deal **before any price was downloaded**,
and runs a preregistered set of tests once, after the data freeze of 30 November 2026.

## Key findings

| | Finding |
|---|---|
| Main test (H1) | Around circular deals, suppliers' three-day abnormal return is **−3.32 percentage points** lower than around control deals (50 circular, 20 control; randomization p = 0.283). |
| What it rules out | 95% interval **−8.8 to +2.8 pp**: no circular premium above about 3 points; a moderate discount cannot be ruled out. |
| What drives the gap | Dropping five controls in which the **buyer** financed the supplier (Core Scientific–CoreWeave, IREN–Microsoft) moves the estimate to −0.16 pp (p = 0.95). |
| Narrative shift (H2) | Circular minus control was −7.5 pp before 8 October 2025 and +3.2 pp after; the interaction (+10.7 pp) has p = 0.075, Holm-adjusted 0.30. |
| Drawdown (H3) | In the AI drawdown of 7–30 October 2026, firms with more circular deals did not fall more (p = 0.43). |
| Bad-news days (H4) | On seven days of negative news about specific AI financing arrangements, circular exposure does not predict returns (p = 0.45). |
| Rivals (H5) | Rivals' returns do not differ between circular and control deals (p = 0.88). |
| Checks | No pre-announcement leak (p = 0.57) and a null placebo (p = 0.90); the main result is not flagged as fragile. |

### Deals by half-year and class

![Deals](assets/fig_deals.png)

### Suppliers' abnormal returns around circular and control deals

![CARs](assets/fig_cars.png)

### The October 2026 drawdown and circular exposure

![H3](assets/fig_h3.png)

## Repository structure

```
paper/
  Circular_AI_Deals.pdf              the paper
  source/                            LaTeX source, tables and figures (build_parts.py writes them from results/)
PREREGISTRATION.md                   the preregistration, with Amendments 1-3
preregistration/                     the PDFs posted to Zenodo (v1.0 and v1.1)
data/deals/
  deals.csv                          the frozen deal database (see CODEBOOK.md)
  CODING_RULES.md                    classification and dating rules R1-R16, status history and the freeze
  verification_log.csv               every change to the database, with its pass and reason
  deals_before_*.csv                 snapshots before each coding pass
  blind_input*.csv, blind_map*.csv   inputs and key for the blind second coding pass
  second_pass/                       the blind second coders' output
  second_pass_comparison.csv         agreement of the two codings, event by event
  handcheck_*.csv                    random hand-check samples and results
  press_price_mentions.md            price moves seen in the press while dating deals (none used for coding)
  edgar/                             EDGAR full-text search queries and hits for control deals
data/events/
  firm_events.csv                    one row per listed party of each deal, with day 0 and the earnings rule
  earnings_8k.csv, earnings_6k_*.csv earnings release dates (8-K Item 2.02; 6-K by hand)
  news_days_candidates.csv           every H4 news-day candidate, with the decision and reason
  news_days.csv                      the news days after the earnings rule
data/prices/
  download_log.csv                   timestamped log of every price, factor and share download
  shares_outstanding.csv             shares outstanding from SEC XBRL (for the dollar effect)
code/
  00_power_simulation.py             power simulation in the preregistration
  01_edgar_search.py                 EDGAR full-text search for candidate deals
  02_earnings_dates.py               earnings release dates from EDGAR
  03-16_*.py                         the coding passes, sweeps and patches, in order (each one logged)
  05_firm_events.py                  firm-events, day 0 (16:00 New York rule) and the earnings rule
  06_news_days.py                    the earnings rule for H4 news days
  08_checks_and_sample.py            consistency checks and the random hand-check samples
  17_download_prices.py              daily prices from the Yahoo Finance chart API (after the freeze)
  18_download_factors_shares.py      Fama-French factors and SEC shares outstanding
  es_lib.py                          market model, CARs, randomization tests, wild cluster bootstrap, Holm
  19_event_study.py                  H1-H5 and all Section 7 checks
  20_write_results.py                results/RESULTS.md from results/results.json
results/
  RESULTS.md                         all results, checks and implementation choices
  results.json                       every number in the paper
  *.csv                              the samples behind each test
CODEBOOK.md                          what every column means
```

## Reproducing the results

```bash
pip install -r requirements.txt
python code/17_download_prices.py            # daily prices (not redistributed here)
python code/18_download_factors_shares.py    # factors and shares outstanding
python code/19_event_study.py                # all tests; writes results/
python code/20_write_results.py              # results/RESULTS.md
cd paper/source && python build_parts.py && latexmk -pdf circular_deals_paper.tex
```

The randomization tests and bootstraps use 9,999 draws with a fixed seed and run in seconds. Prices
downloaded on a later date can differ slightly from those used in the paper, because Yahoo revises adjusted
prices after dividends and splits; the download log records when the paper's data were taken. Raw Yahoo
Finance data and the Fama-French factor files are not redistributed.

## How the database was built

1. A starting list of deals from public deal maps and graphics, each checked against a company release, an
   SEC filing or a report by Reuters, Bloomberg, the *Wall Street Journal*, the *Financial Times*, CNBC,
   *The Information* or the *New York Times*.
2. Classification by the rules in `data/deals/CODING_RULES.md`: circular (a commercial leg and a financing
   leg between the same two parties within 24 months), control (commercial leg only), ambiguous or excluded.
3. Dating: the first credible report of specific terms; day 0 by the 16:00 New York rule.
4. A random 20% hand check, a completeness sweep, a blind second coding of every event, and sweeps of later
   news up to the freeze on 30 November 2026. Every change is in `verification_log.csv`.
5. Prices were downloaded only on 2 December 2026, after the freeze.

The database records the source and date of each deal's first report (`first_report_source`), not URLs.

## Deviations from the preregistration

Disclosed in the amendments and in the paper: the deal database, the hand check and the blind second coding
were done by an AI assistant and by separate instances of the same kind of model, not by independent human
coders. Implementation choices that the preregistration left open are listed in `results/RESULTS.md` and in
the paper's appendix.

## Use of AI tools

The author used the assistance of AI (Claude, by Anthropic) while preparing this paper, its data and its code,
and takes full responsibility for the content.

## Citation

> Abdollahzadeh, N. (2026). *Paying for Your Own Demand? Circular AI Deals and Stock Prices*. Working paper.
> https://doi.org/10.5281/zenodo.24745416

## License

Code: [MIT License](LICENSE). Paper text, figures, deal database and results: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
