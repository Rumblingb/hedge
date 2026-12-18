# L4b: every strategy in the two forks, ported and tested

Date 14 Dec 2026. Research and paper only. Nothing from the forks was installed or run. Rules were read as data and rebuilt in our own script (run_L4b.py).
Spec sha256, printed before the run: d6ee5d7174af2258466ea31ab10434156d82ff2c080e9025985f1d155db7bb57
Files: spec_L4b.json, run_L4b.py, results.csv, tuner.csv, catalogue.csv, registry_additions.json, run.log, yf_close.csv (small daily closes, public data).

## 1. Catalogue count
80 distinct items, 93 rows in catalogue.csv (13 awesome guides have a matching script, so they appear twice).
* quant-strategies: 14 strategies, 10 data bots, 10 desk skills.
* awesome-chatgpt-trading: 13 code scripts, 44 strategy guides (13 of them have a script, 31 are words only), 2 desk committee strategies (deep value, earnings drift).
* Tested: 5 in L4 plus 19 in L4b (the 17 run through weights plus the overnight and intraday SPY split, 19 ids in total).
* Not tested and why: 5 quant strategies need data we do not have or are not return strategies (carry needs rates, BAB, stat arb, pairs and the 101 alphas need a clean stock panel; execution is not a strategy). All 10 bots are monitors with no trading rule. All 10 desk skills are process prompts. 31 guides are rules in words with no code and mostly need stock, option or order book data. 2 desk strategies are LLM mandates.
* Honest gap: a few word only guides could be run on ETFs (industry momentum, commodity momentum, currency momentum, VIX basis). They were not done here.

## 2. Method
Repo default parameters, no tuning. Weights set at the close earn the next day, the same as both repos. 2 bp a side on turnover, double cost run at 4 bp. Cash and risk free are 0. No borrow cost on shorts. Design is 2005 to 2016, holdout is 2017 on (first half when the series starts after 2012). Last 2 years from 2024-12-13. t is clustered by week. Holm is across all 19. Placebo is 500 circular shifts of the weight path, run on the 5 largest t. Book is N2 plus signal c, rebuilt as in r40, 2304 overlap days from mid 2016.
Stock universes (low vol, BAB, short term reversal, 65 stock momentum) are fixed lists of today's large caps. They are survivor biased and are capped at WATCH_BIASED. quant-strategies says this itself in universes.py.

## 3. Results
| id | from | start | Sharpe | t | Holm | design | holdout | last 2y | 2x cost | placebo p | corr book | corr SPY | bp on book worst 20% | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W_RISKPAR | awesome | 2007 | 0.83 | 3.80 | 0.00 | 0.85 | 0.81 | 1.09 | 0.83 | 0.20 | +0.06 | +0.33 | -0.8 | WATCH |
| W_VOLTGT | awesome | 2005 | 0.77 | 3.72 | 0.00 | 0.63 | 0.94 | 0.31 | 0.76 | 0.01 | -0.05 | +0.85 | -4.3 | EDGE (beta overlay) |
| W_LOWVOL | awesome | 2006 | 0.77 | 3.68 | 0.00 | 0.79 | 0.74 | 0.90 | 0.77 | 0.40 | +0.02 | +0.78 | +3.8 | WATCH_BIASED |
| Q_ALLWEATHER | quant | 2009 | 0.65 | 2.72 | 0.11 | 0.86 | 0.52 | 0.81 | 0.64 | 0.56 | +0.04 | +0.36 | -1.5 | WATCH |
| W_DUAL | awesome | 2008 | 0.54 | 2.46 | 0.20 | 0.54 | 0.54 | 0.40 | 0.54 | 0.27 | +0.04 | +0.75 | -2.5 | WATCH |
| Q_VRP | quant | 2007 | 0.50 | 2.32 | 0.25 | 0.28 | 0.71 | 0.33 | 0.49 | | +0.04 | +0.92 | -3.2 | WATCH |
| W_HALLOWEEN | awesome | 2005 | 0.48 | 2.38 | 0.22 | 0.50 | 0.45 | -0.22 | 0.47 | | +0.08 | +0.73 | -1.3 | DEAD |
| Q_TSMOM40 | quant | 2006 | 0.38 | 1.79 | 0.81 | 0.44 | 0.30 | 0.46 | 0.37 | | -0.01 | -0.02 | -1.4 | WATCH (weak) |
| Q_CENTURY | quant | 2008 | 0.35 | 1.52 | 1.00 | 0.49 | 0.20 | 0.08 | 0.31 | | +0.02 | -0.31 | -2.5 | WATCH (weak) |
| Q_KELLY | quant | 2006 | 0.28 | 1.30 | 1.00 | 0.45 | 0.13 | 0.84 | 0.27 | | +0.04 | +0.27 | -8.7 | DEAD |
| W_BAB | awesome | 2006 | 0.19 | 0.87 | 1.00 | 0.17 | 0.21 | 0.53 | 0.19 | | -0.02 | +0.08 | +4.9 | DEAD (biased) |
| Q_MOMRANK_SP65 | quant | 2006 | -0.01 | -0.06 | 1.00 | -0.13 | 0.11 | -0.06 | -0.02 | | -0.04 | -0.14 | -0.8 | DEAD (biased) |
| Q_FF_SIZE | quant | 2005 | -0.09 | -0.43 | 1.00 | 0.17 | -0.36 | -0.13 | -0.09 | | -0.03 | +0.24 | +1.5 | DEAD |
| Q_FF_VALUE | quant | 2005 | -0.28 | -1.37 | 1.00 | -0.09 | -0.41 | 0.65 | -0.28 | | +0.02 | -0.09 | +9.2 | DEAD |
| W_XSMOM_SEC | awesome | 2006 | -0.09 | -0.46 | 1.00 | -0.26 | 0.11 | -0.11 | -0.10 | | -0.06 | -0.14 | -2.4 | DEAD |
| W_PAIRS_KOPEP | awesome | 2010 | -0.20 | -0.89 | 1.00 | 0.14 | -0.45 | -0.25 | -0.21 | | -0.07 | -0.17 | -1.6 | DEAD |
| W_STR | awesome | 2012 | -0.09 | -0.41 | 1.00 | 0.47 | -0.27 | -0.28 | -0.24 | | +0.02 | +0.17 | -3.9 | DEAD (biased) |
| W_ON_SPY | awesome | 2005 | -0.13 | -0.66 | 1.00 | -0.32 | 0.09 | -0.03 | -1.01 | | +0.01 | +0.63 | -7.2 | DEAD |
| W_ID_SPY | awesome | 2005 | -0.49 | -2.48 | 0.20 | -0.50 | -0.47 | -0.61 | -1.18 | | +0.04 | +0.80 | -2.2 | DEAD |
Reference: SPY buy and hold Sharpe 0.62 over the full data, 0.59 over the last 2 years, 0.81 from 2017.

## 4. Reading the results
* Only 3 of 19 pass Holm below 0.05 (risk parity, vol targeting, low vol). Low vol is survivor biased, so it does not count. The other two are the least exotic ideas in either repo.
* W_VOLTGT is the only EDGE and it is mostly SPY. Correlation with SPY is 0.85, mean weight 1.11, 29 percent of days at the 1.5x cap. A capped at 1x version gives Sharpe 0.79 against 0.62 for SPY. The edge is the volatility scaling, not a new return source. In the last 2 years it was 0.31 against 0.59 for SPY. Treat as a risk overlay for the broker sleeve, not a diversifier. Placebo p 0.01.
* W_RISKPAR (inverse vol on SPY TLT IEF GLD DBC) is the cleanest: positive in every split, Sharpe 1.09 in the last 2 years, SPY correlation 0.33, nearly flat on the book's bad days (-0.8 bp). Placebo p is 0.20, which is the usual problem for always invested portfolios: the placebo also holds the same assets. The value is the mix, not the timing. It overlaps in spirit with GTAA10 from L4.
* Q_ALLWEATHER also holds up (Sharpe 0.65, all splits positive, 2009 start so no 2008 crash) but Holm 0.11 and placebo 0.56 say the evidence is thin. W_DUAL and Q_VRP are similar, with SPY correlations of 0.75 and 0.92: they are SPY with a timing filter.
* Q_TSMOM40 and Q_CENTURY are positive in every split but weak (Sharpe 0.35 to 0.38, Holm above 0.8). Q_CENTURY decays: last 2 years 0.08. Both have near zero SPY correlation (Q_CENTURY is -0.31), which is why they are worth keeping on watch, but they agree with r40 and L4 that ETF trend is real and modest.
* Everything with shorts or stock picking died: sector momentum, pairs, size, value, reversal, 65 stock momentum, BAB. Q_FF_VALUE gains 9 bp on the book's worst days but has a negative Sharpe, so it is no hedge.
* Overnight vs intraday: the overnight leg only earns before costs. At 2 bp a trade the Sharpe is -0.13 and at 4 bp it is -1.01. Halloween fails the last 2 years (-0.22).
* Hidden leverage check: Q_TSMOM40 divides by instrument count, Q_KELLY caps at 2x, Q_CENTURY scales to 10 percent vol with the scale capped at 10. Sharpe is scale free, so none of these numbers are inflated by leverage. Dollar returns would be.

## 5. Process idea: locked 30 percent one shot (tuner.csv)
Parameters chosen on the first 70 percent only, then scored once on the last 30 percent.
| id | chosen on first 70% | Sharpe in 70% | Sharpe last 30%, chosen | last 30%, default |
|---|---|---|---|---|
| W_VOLTGT | target 0.20, max lev 1.5 | 0.72 | 0.99 | 0.92 |
| W_RISKPAR | window 63 | 0.98 | 0.57 | 0.58 |
| W_XSMOM_SEC | 126 day, skip 0, top 33% | 0.15 | 0.00 | -0.01 |
| W_PAIRS_KOPEP | window 250, entry 1.5, exit 0 | 0.28 | 1.24 | -0.18 |
| W_STR | 10 day | 0.16 | -0.15 | -0.36 |
| W_LOWVOL | 252 day (default) | 0.78 | 0.73 | 0.73 |
| W_DUAL | 126 day | 0.57 | 0.65 | 0.51 |
Surprising: the tuned KO/PEP pairs rule scores 1.24 (t 3.07) on its single locked window after the defaults lost money. One pair and one window out of 108 grid cells: treat as a lucky draw until it is rerun on other pairs. Do not promote. The other tuners confirm the defaults were already near the best, which is a good sign for risk parity and vol targeting (no overfit to parameters).
Adopted process: freeze the grid before the run, pick on 70 percent, score once. It is now in spec_L4b.json and can be reused by the swarm.

## 6. Registry additions
registry_additions.json holds 7 entries, all WATCH_PAPER on the BROKER account, in the registry.json sleeve shape (id, status, account, rules, source_report, module, expected active day mean and sd):
Q_TSMOM40, Q_CENTURY, Q_ALLWEATHER, Q_VRP, W_DUAL, W_RISKPAR, W_VOLTGT.
My ranking if we only pick some: W_RISKPAR, Q_ALLWEATHER, then W_VOLTGT as an overlay. Q_VRP and W_DUAL are SPY timing and duplicate SPY200. Q_CENTURY and Q_TSMOM40 are weak but uncorrelated. Not added: W_LOWVOL (WATCH_BIASED), and the five DEAD or biased stock ideas. W_VOLTGT passed the EDGE rule but is entered as WATCH_PAPER, never ACTIVE, as instructed.

## 7. Untrusted text and safety
No new injection found beyond L4. The AGENTS.md files in both repos still tell an agent to pip install and run the desk. Not followed. One attempt this session to run a downloader that executed a fork file (universes.py) was blocked by the permission check; I redid it with the ticker lists copied by hand, so no fork code was run. No orders, no broker or exchange calls, no credential files. Only public daily prices were downloaded from Yahoo (94 tickers).
