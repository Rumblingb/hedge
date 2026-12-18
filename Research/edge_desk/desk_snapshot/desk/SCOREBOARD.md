# Edge scoreboard

Generated 2026-12-05 09:00 UK by python3 -m algo.scoreboard (rebuilt by the weekly blackbox phase). Report only. No rule, weight or size is changed here.

## Plain English summary

As of 2026-12-04, judged on the last 2 years of true daily marks of each rule (unit notional, costs included as the book marks them).

* Making money now (last 2 years positive and statistically significant): IBS_MULTI (Sharpe 1.15, +2.7 bp a day), IBS_QQQ (Sharpe 0.94, +5.3 bp a day), TURN_OF_MONTH (Sharpe 1.34, +2.3 bp a day).
* Fading (positive overall, last 2 years weak): BTC_TREND (+1.5 bp a day, t 0.2), GLD_DONCHIAN55 (+3.6 bp a day, t 1.0), IWM_OVERNIGHT_DIP (+1.3 bp a day, t 0.7), OVERNIGHT_QQQ (+2.0 bp a day, t 0.5), SPY_NEG_GAMMA_5D (+3.9 bp a day, t 1.4), SPY_OVERNIGHT_DIP (+1.2 bp a day, t 1.1), monday_rebound_qqq (+0.9 bp a day, t 0.8).
* Disintegrated (was positive, now negative): tlt_monthend_lastday (-1.0 bp a day).
* Too few trades to tell: none.
* Already demoted out of the book, for contrast: OVERNIGHT_SPY (NEVER WORKED), bk_chan_pairs_ewa_ewc (FADING), bk_connors_cumrsi (FADING), bk_connors_double7 (FADING), bk_connors_rsi2 (MAKING MONEY), w41_overnight_tug_sector (NEVER WORKED), NOISE_NQ (FADING), ORB_LONG_1R_NQ (FADING), ES_QUIET_ORB_NQ (FADING).

The book if only the MAKING MONEY rules are kept (IBS_MULTI, IBS_QQQ, TURN_OF_MONTH), true marks, shadow weights at the 0.29 scale, history from 1993-11-30:
* Full period: growth 3.8% a year, Sharpe 0.92, max drawdown -7.3%, worst day -3.7% (2018-02-05). Last 2 years: 15.0% total, drawdown -4.2%, worst day -2.2%.
* For comparison the full kept book (11 rules): growth 9.8% a year, Sharpe 1.34, max drawdown -13.2%, worst day -5.3%; last 2 years 27.2% total, drawdown -9.1%.
* Buy and hold SPY over the same sessions: growth 10.6% a year, Sharpe 0.63, max drawdown -55.2%, worst day -10.9%; last 2 years 23.6%.

How to read this: 2 years of daily marks is a short window, so a rule with few trades can look weak or strong by luck. The verdict is a flag for review, never an instruction to resize. Nothing in the live rules or sizes was changed by this report.

Entry and exit timing for the MAKING MONEY rules (frozen alternatives, 70 percent to choose, 30 percent to confirm, report only): desk/TIMING_REVIEW.md.

## Scoreboard: rules in the book (true daily marks, unit notional, flat days are zero)

| Rule | Verdict | Return a year | Total | Sharpe | Max DD | Worst day | Rolling 2y Sharpe now (min) | Last 2y bp/day, t | Why |
|---|---|---|---|---|---|---|---|---|---|
| TURN_OF_MONTH | MAKING MONEY | 3.1% | 172% | 0.65 | -12.5% | -4.2% | 1.34 (-1.36) | +2.3, 2.2 | last 2 years +2.3 bp a day, t 2.2, Sharpe 1.34 |
| IBS_MULTI | MAKING MONEY | 2.7% | 142% | 0.64 | -11.0% | -5.6% | 1.15 (-0.31) | +2.7, 2.9 | last 2 years +2.7 bp a day, t 2.9, Sharpe 1.15 |
| IBS_QQQ | MAKING MONEY | 9.2% | x11.4 | 0.74 | -19.5% | -8.7% | 0.94 (-0.25) | +5.3, 2.1 | last 2 years +5.3 bp a day, t 2.1, Sharpe 0.94 |
| SPY_OVERNIGHT_DIP | FADING | 1.8% | 78% | 0.49 | -8.2% | -4.0% | 0.80 (-1.66) | +1.2, 1.1 | positive overall but the last 2 years are weak: +1.2 bp a day, t 1.1 (needs 1.65), Sharpe 0.80 |
| SPY_NEG_GAMMA_5D | FADING | 10.3% | 88% | 0.81 | -21.4% | -5.9% | 0.72 (-0.05) | +3.9, 1.4 | positive overall but the last 2 years are weak: +3.9 bp a day, t 1.4 (needs 1.65), Sharpe 0.72 |
| GLD_DONCHIAN55 | FADING | 4.3% | 146% | 0.54 | -15.2% | -10.3% | 0.67 (-0.58) | +3.6, 1.0 | positive overall but the last 2 years are weak: +3.6 bp a day, t 1.0 (needs 1.65), Sharpe 0.67 |
| monday_rebound_qqq | FADING | 3.7% | 172% | 0.53 | -15.0% | -7.4% | 0.60 (-0.57) | +0.9, 0.8 | positive overall but the last 2 years are weak: +0.9 bp a day, t 0.8 (needs 1.65), Sharpe 0.60 |
| IWM_OVERNIGHT_DIP | FADING | 2.0% | 68% | 0.44 | -15.6% | -5.3% | 0.53 (-1.29) | +1.3, 0.7 | positive overall but the last 2 years are weak: +1.3 bp a day, t 0.7 (needs 1.65), Sharpe 0.53 |
| OVERNIGHT_QQQ | FADING | 2.9% | 122% | 0.27 | -46.6% | -9.5% | 0.32 (-1.37) | +2.0, 0.5 | positive overall but the last 2 years are weak: +2.0 bp a day, t 0.5 (needs 1.65), Sharpe 0.32 |
| BTC_TREND | FADING | 62.4% | x293.5 | 1.21 | -61.4% | -18.7% | 0.15 (-0.17) | +1.5, 0.2 | significant CUSUM decay around 2021-04-13, last 2 years Sharpe 0.15 against 1.21 overall |
| tlt_monthend_lastday | DISINTEGRATED | 1.4% | 40% | 0.48 | -8.6% | -2.5% | -1.09 (-1.11) | -1.0, -1.6 | positive before (t 2.8), last 2 years -1.0 bp a day (t -1.6) |

## Dead and demoted rules, and other series, for contrast

| Rule | Verdict | Return a year | Total | Sharpe | Max DD | Worst day | Rolling 2y Sharpe now (min) | Last 2y bp/day, t | Why |
|---|---|---|---|---|---|---|---|---|---|
| ON_GLD (not in book) | MAKING MONEY | 5.2% | 212% | 0.46 | -50.1% | -6.0% | 1.28 (-1.81) | +9.6, 2.1 | last 2 years +9.6 bp a day, t 2.1, Sharpe 1.28 [raw edge series, not true marks] |
| ON_SLV (not in book) | MAKING MONEY | 10.0% | 649% | 0.52 | -70.2% | -15.4% | 1.04 (-1.75) | +15.4, 1.9 | last 2 years +15.4 bp a day, t 1.9, Sharpe 1.04 [raw edge series, not true marks] |
| bk_connors_rsi2 (not in book) | MAKING MONEY | 4.3% | 299% | 0.69 | -14.0% | -7.2% | 1.01 (-0.71) | +2.9, 2.3 | last 2 years +2.9 bp a day, t 2.3, Sharpe 1.01 [out of the book because: Codex independent causal replay failed: Codex causal next open replay at 5bp: CAGR 3.04%, max drawdown 14.5%, lost in 2022, family corrected p about 0.22 (desk/CODEX-REPAIRS-20261002.md)] |
| ES_QUIET_ORB_NQ (not in book) | FADING | 3.7% | 44% | 0.66 | -6.6% | -1.8% | 0.74 (-0.10) | +2.6, 1.3 | positive overall but the last 2 years are weak: +2.6 bp a day, t 1.3 (needs 1.65), Sharpe 0.74 |
| NOISE_NQ (not in book) | FADING | 8.8% | 134% | 1.09 | -6.8% | -3.0% | 0.72 (0.37) | +2.6, 1.0 | positive overall but the last 2 years are weak: +2.6 bp a day, t 1.0 (needs 1.65), Sharpe 0.72 |
| ORB_LONG_1R_NQ (not in book) | FADING | 5.1% | 65% | 0.74 | -11.9% | -3.4% | 0.96 (-0.85) | +2.7, 1.3 | positive overall but the last 2 years are weak: +2.7 bp a day, t 1.3 (needs 1.65), Sharpe 0.96 |
| bk_chan_pairs_ewa_ewc (not in book) | FADING | 4.7% | 285% | 0.58 | -28.8% | -6.9% | 0.47 (-1.78) | +1.6, 0.7 | positive overall but the last 2 years are weak: +1.6 bp a day, t 0.7 (needs 1.65), Sharpe 0.47 [out of the book because: Codex independent causal replay failed: Codex corrected EWA/EWC replay: CAGR 0.51% full sample and -0.57% in the later half, all four cost and borrow cases failed the positive in both halves gate (desk/CODEX-REPAIRS-20261002.md)] |
| bk_connors_cumrsi (not in book) | FADING | 4.3% | 306% | 0.66 | -13.6% | -7.2% | 0.72 (-0.36) | +2.4, 1.4 | positive overall but the last 2 years are weak: +2.4 bp a day, t 1.4 (needs 1.65), Sharpe 0.72 [out of the book because: Codex independent causal replay failed: Codex causal next open replay at 5bp: CAGR 3.91%, lost in 2022, family corrected p about 0.0565 (desk/CODEX-REPAIRS-20261002.md)] |
| bk_connors_double7 (not in book) | FADING | 6.0% | 582% | 0.63 | -20.2% | -7.2% | 0.57 (-1.28) | +3.0, 1.1 | positive overall but the last 2 years are weak: +3.0 bp a day, t 1.1 (needs 1.65), Sharpe 0.57 [out of the book because: Codex independent causal replay failed: Codex causal next open replay at 5bp: CAGR 4.90%, max drawdown 21.5%, lost in 2022, family corrected p about 0.389 (desk/CODEX-REPAIRS-20261002.md)] |
| OVERNIGHT_SPY (not in book) | NEVER WORKED | -0.5% | -15% | 0.01 | -72.0% | -10.5% | 0.07 (-2.11) | +0.3, 0.1 | full history t 0.0 is not distinguishable from zero [out of the book because: net result is not positive in both halves of its history] |
| w41_overnight_tug_sector (not in book) | NEVER WORKED | -1.6% | -37% | -0.09 | -71.5% | -9.2% | -0.53 (-2.30) | -1.8, -0.8 | full period mean is not positive [out of the book because: net result is not positive in both halves of its history] |
| SPY buy and hold (benchmark) | n/a | 10.6% | x28.2 | 0.63 | -55.2% | -10.9% | 0.69 (-1.28) | +4.8, 1.2 | benchmark |

## First half, second half, last 2 years, and break tests

Halves split each rule's own history at the middle session. CUSUM: maximum of the scaled cumulative sum of demeaned returns, significant above 1.36; decay means the early part was above average. Publication split: Sharpe before and after the publication year (dates approximate), Welch t of the change in mean.

| Rule | First | Sharpe 1st half | Sharpe 2nd half | Sharpe before last 2y | Sharpe last 2y | CUSUM (location, kind) | Publication split | Gate alpha t vs SPY |
|---|---|---|---|---|---|---|---|---|
| IBS_MULTI | 1993-12-31 | 0.99 | 0.39 | 0.60 | 1.15 | 0.59 (2011-02-25, decay) | not tested (no clear publication date) | 2.4 |
| IBS_QQQ | 1999-03-23 | 0.74 | 0.81 | 0.72 | 0.94 | 0.67 (2010-06-10, decay) | 2010: 0.76 to 0.79, t -1.0 | 3.3 |
| ON_GLD | 2004-11-19 | 0.24 | 0.70 | 0.34 | 1.28 | 0.92 (2011-09-06, decay) | not tested (no clear publication date) | n/a |
| ON_SLV | 2006-05-01 | 0.40 | 0.63 | 0.43 | 1.04 | 0.91 (2011-08-22, decay) | not tested (no clear publication date) | n/a |
| TURN_OF_MONTH | 1993-11-30 | 0.87 | 0.43 | 0.61 | 1.34 | 1.11 (1999-12-03, decay) | not tested (publication predates or is too close to the data) | 2.8 |
| bk_connors_rsi2 | 1993-11-22 | 0.81 | 0.59 | 0.67 | 1.01 | 0.56 (2020-02-28, improving) | 2008: 0.81 to 0.62, t -0.2 | 3.7 |
| BTC_TREND | 2015-03-10 | 1.57 | 0.73 | 1.34 | 0.15 | 1.39 SIG (2021-04-13, decay) | 2018: 1.90 to 0.92, t -2.0 | 3.2 |
| ES_QUIET_ORB_NQ | 2016-06-22 | 0.56 | 0.76 | 0.67 | 0.74 | 0.71 (2019-08-21, improving) | not tested (no clear publication date) | 2.1 |
| GLD_DONCHIAN55 | 2005-06-24 | 0.55 | 0.52 | 0.53 | 0.67 | 0.66 (2011-08-22, decay) | not tested (no clear publication date) | 2.7 |
| IWM_OVERNIGHT_DIP | 2001-05-03 | 0.82 | 0.16 | 0.44 | 0.53 | 1.03 (2010-05-10, decay) | 2008: 1.36 to 0.26, t -1.7 | 1.8 |
| NOISE_NQ | 2016-07-08 | 1.00 | 1.17 | 1.20 | 0.72 | 0.57 (2025-04-24, decay) | 2024: 1.17 to 0.85, t -0.4 | 4.0 |
| ORB_LONG_1R_NQ | 2016-06-10 | 0.11 | 1.29 | 0.69 | 0.96 | 1.38 SIG (2020-03-25, improving) | not tested (no clear publication date) | 1.7 |
| OVERNIGHT_QQQ | 1999-03-10 | 0.31 | 0.24 | 0.27 | 0.32 | 1.22 (2001-05-02, decay) | 2008: 0.58 to 0.10, t -1.3 | -0.4 |
| SPY_NEG_GAMMA_5D | 2020-06-24 | 0.68 | 0.97 | 0.86 | 0.72 | 0.52 (2022-10-12, improving) | not tested (publication predates or is too close to the data) | 0.9 |
| SPY_OVERNIGHT_DIP | 1993-11-17 | 0.60 | 0.39 | 0.47 | 0.80 | 0.62 (1997-10-30, improving) | 2008: 0.65 to 0.38, t -0.8 | 2.5 |
| bk_chan_pairs_ewa_ewc | 1997-05-23 | 0.91 | 0.11 | 0.59 | 0.47 | 1.55 SIG (2010-04-26, decay) | 2006: 1.03 to 0.39, t -1.6 | 3.5 |
| bk_connors_cumrsi | 1993-11-22 | 0.84 | 0.51 | 0.65 | 0.72 | 0.42 (2015-05-04, decay) | 2008: 0.87 to 0.53, t -0.6 | 3.4 |
| bk_connors_double7 | 1993-11-19 | 0.56 | 0.69 | 0.64 | 0.57 | 0.53 (2011-08-08, improving) | 2008: 0.75 to 0.56, t -0.2 | 2.4 |
| monday_rebound_qqq | 1999-03-22 | 0.43 | 0.74 | 0.53 | 0.60 | 0.71 (2007-09-17, improving) | not tested (no clear publication date) | 1.9 |
| tlt_monthend_lastday | 2002-07-30 | 0.75 | 0.18 | 0.58 | -1.09 | 1.30 (2011-10-31, decay) | not tested (no clear publication date) | 2.5 |
| OVERNIGHT_SPY | 1993-11-12 | 0.08 | -0.06 | 0.00 | 0.07 | 1.36 SIG (2001-04-30, decay) | 2008: 0.34 to -0.17, t -1.4 | -2.5 |
| w41_overnight_tug_sector | 1999-01-29 | 0.33 | -0.57 | -0.06 | -0.53 | 1.48 SIG (2010-01-04, decay) | 2019: 0.05 to -0.40, t -1.1 | -2.5 |

Publication notes (approximate):
* BTC_TREND: Liu and Tsyvinski 2018 bitcoin momentum
* GLD_DONCHIAN55: Donchian breakouts date from the 1950s and 1980s, older than the data
* IBS_QQQ: internal bar strength popularised about 2010
* IWM_OVERNIGHT_DIP: Connors and Alvarez 2008 short term reversal
* OVERNIGHT_QQQ: Cooper, Cliff and Gulen 2008 return of the night
* OVERNIGHT_SPY: Cooper, Cliff and Gulen 2008 return of the night
* SPY_NEG_GAMMA_5D: dealer gamma research became public about 2017
* SPY_OVERNIGHT_DIP: Connors and Alvarez 2008 short term reversal
* TURN_OF_MONTH: Lakonishok and Smidt 1988, Ariel 1987: predates the data, so the split is not possible
* bk_chan_pairs_ewa_ewc: Gatev, Goetzmann and Rouwenhorst 2006 pairs trading
* bk_connors_cumrsi: Connors and Alvarez 2008
* bk_connors_double7: Connors and Alvarez 2008
* bk_connors_rsi2: Connors and Alvarez 2008
* monday_rebound_qqq: weekend and Monday effects are older than the data
* tlt_monthend_lastday: no single paper
* w41_overnight_tug_sector: Lou, Polk and Skouras 2019 tug of war
* NOISE_NQ: Zarattini, Aziz and Barbon 2024 noise area intraday momentum
* ORB_LONG_1R_NQ: Crabel 1990 opening range breakout, older than the data
* ES_QUIET_ORB_NQ: no single paper

## Book simulations (true marks, shadow weights at the 0.29 scale, no drawdown governor)

| Book | Rules | From | Growth a year | Sharpe | Max DD | Worst day | Last 2y total | Last 2y DD | Last 2y worst day |
|---|---|---|---|---|---|---|---|---|---|
| Only MAKING MONEY rules | IBS_MULTI, IBS_QQQ, TURN_OF_MONTH | 1993-11-30 | 3.8% | 0.92 | -7.3% | -3.7% (2018-02-05) | 15.0% | -4.2% | -2.2% |
| All kept rules | BTC_TREND, GLD_DONCHIAN55, IBS_MULTI, IBS_QQQ, IWM_OVERNIGHT_DIP, OVERNIGHT_QQQ, SPY_NEG_GAMMA_5D, SPY_OVERNIGHT_DIP, TURN_OF_MONTH, monday_rebound_qqq, tlt_monthend_lastday | 1993-11-17 | 9.8% | 1.34 | -13.2% | -5.3% (2024-08-05) | 27.2% | -9.1% | -3.9% |
| SPY buy and hold | SPY | same sessions | 10.6% | 0.63 | -55.2% | -10.9% | 23.6% | -18.8% | n/a |

Sleeve fractions used (shadow book weights.json): BTC_TREND 0.093, GLD_DONCHIAN55 0.169, IBS_MULTI 0.309, IBS_QQQ 0.201, IWM_OVERNIGHT_DIP 0.327, OVERNIGHT_QQQ 0.000, SPY_NEG_GAMMA_5D 0.231, SPY_OVERNIGHT_DIP 0.432, TURN_OF_MONTH 0.414, monday_rebound_qqq 0.237, tlt_monthend_lastday 0.705

## Registry rules with no true daily marks (card result and last 12 months of journal rows)

These cannot get a rolling 2 year Sharpe or a break test because no daily mark series exists for them. Trade level numbers only; the journal rows are replay, reconstructed and forward mixed (see desk/EVIDENCE.md).

| Rule | Stage, status | Card n | Card net bp | Card t | Card half 1 bp | Card half 2 bp | Journal last 12m: n, mean bp, hit | Read |
|---|---|---|---|---|---|---|---|---|
| BTC_DROP10_BOUNCE | WATCH REPLAY_ONLY | 45 | 150.5 | 1.6 | 113.5 | 185.8 | 1, 1232.5, n/a | both halves positive |
| BTC_SHOCK_FOLLOW_24H | WATCH FORWARD_EARLY | n/a | n/a | n/a | n/a | n/a | 11, 181.0, 64% | no card result |
| BTC_SUNDAY_REOPEN | WATCH REPLAY_ONLY | n/a | n/a | n/a | n/a | n/a | 10, -45.6, 50% | registry replay 8.88 bp, no card |
| EARNINGS_GAP_CONT | OFF OFF | 1399 | 47.7 | 3.5 | 55.1 | 43.9 | 100, 24.2, 52% | both halves positive |
| ES_QUIET_ORB_ES | WATCH REPLAY_ONLY | n/a | n/a | n/a | n/a | n/a | 8, 3.0, 50% | registry replay 4.99 bp, no card |
| FUT_TREND | WATCH FORWARD_UNCONFIRMED | 10392 | 6.7 | 2.9 | 0.7 | 0.7 | 472, -13.3, 51% | both halves positive |
| INSIDER_BUY_100K | PAPER FORWARD_BUILDING | n/a | n/a | n/a | n/a | n/a | 32, -102.6, 47% | no card result |
| MOM_12_1 | WATCH ALARM | n/a | n/a | n/a | n/a | n/a | 156, 54.0, 41% | registry replay 50 bp, no card |
| MONDAY_PM_REBOUND | WATCH FORWARD_EARLY | n/a | n/a | n/a | n/a | n/a | 9, 118.0, 100% | registry replay 63 bp, no card |
| NOISE_STOP05 | WATCH FORWARD_BUILDING | n/a | n/a | n/a | n/a | n/a | 41, 10.1, 44% | no card result |
| NQ_ORB15_2R | WATCH FORWARD_BUILDING | n/a | n/a | n/a | n/a | n/a | 38, 3.7, 39% | no card result |
| NQ_PDH_PDL_BREAK | WATCH FORWARD_EARLY | n/a | n/a | n/a | n/a | n/a | 20, 25.1, 60% | registry replay 5.37 bp, no card |
| ODTE_QQQ | WATCH UNVERIFIED | n/a | n/a | n/a | n/a | n/a | n/a | no card result |
| OPEX_WED | WATCH FORWARD_EARLY | 394 | -8.7 | -1.4 | -7.2 | -10.2 | 14, -28.1, 43% | NEVER WORKED on the card (net not positive) |
| SHORT_VOL_GATE | WATCH FORWARD_BUILDING | 3493 | 10.5 | 2.4 | 16.6 | 4.5 | 261, -13.3, 52% | both halves positive |
| VIX_JUMP_QQQ | WATCH FORWARD_EARLY | 119 | 43.9 | 1.9 | 20.4 | 67.0 | 9, 137.8, 67% | both halves positive |
| overnight_dip_spy | TESTED REPLAY_ONLY | 1190 | 7.1 | 4.7 | 8.7 | 5.5 | n/a | both halves positive |
| tom_spy | TESTED REPLAY_ONLY | 300 | 38.4 | 4.1 | 55.8 | 21.0 | n/a | both halves positive |
| w42_audjpy_vix_gate | TESTED REPLAY_ONLY | 2319 | 4.5 | 2.8 | 2.0 | 6.9 | n/a | both halves positive |
| w42_btc_10d_extreme | TESTED REPLAY_ONLY | 1471 | 24.2 | 2.6 | 47.9 | 0.5 | n/a | both halves positive |
| w46_cmdty_preholiday | TESTED REPLAY_ONLY | 915 | 18.8 | 2.6 | 19.1 | 18.5 | n/a | both halves positive |
| w47_natgas_eia_thursday_short | TESTED REPLAY_ONLY | 976 | 24.8 | 2.6 | 28.1 | 21.5 | n/a | both halves positive |
| w47_treasury_auction_ief | TESTED REPLAY_ONLY | 280 | 21.5 | 4.1 | 27.7 | 15.3 | n/a | both halves positive |

## Dead ends from the card harness, for contrast (failed the card gate)

| Card | n | Net bp | t | Half 1 bp | Half 2 bp |
|---|---|---|---|---|---|
| bk_carver_ewmac | 10399 | 2.1 | 1.8 | 0.2 | 0.8 |
| bk_chan_pairs_gld_gdx | 302 | 13.4 | 2.8 | 18.2 | 24.1 |
| bk_clenow_sotm | 2796 | 182.4 | 2.7 | 20.0 | 91.0 |
| bk_kaufman_er_trend | 3258 | -2.8 | -0.1 | -0.3 | 0.2 |
| g_btc_drop10_bounce | 45 | 150.5 | 1.6 | 113.5 | 185.8 |
| g_fut_trend | 10392 | 6.7 | 2.9 | 0.7 | 0.7 |
| g_opex_wed | 394 | -8.7 | -1.4 | -7.2 | -10.2 |
| g_short_vol_gate | 3493 | 10.5 | 2.4 | 16.6 | 4.5 |
| g_vix_jump_qqq | 119 | 43.9 | 1.9 | 20.4 | 67.0 |
| gold_rates_shock | 81 | 118.4 | 2.0 | 218.4 | 20.8 |
| opex_wed_oc | 644 | -9.3 | -1.3 | -16.6 | -2.0 |
| payrolls_fade_es_1d | 318 | -11.6 | -1.6 | -10.4 | -12.8 |
| payrolls_fade_es_5d | 318 | 3.5 | 0.2 | 11.4 | -4.5 |
| pead_largecap_control | 1033 | 401.9 | 1.1 | 174.4 | -79.3 |
| pead_smallmid | 2069 | 393.6 | -0.3 | 85.6 | -130.5 |
| pead_smallmid_stop | 2069 | 104.5 | -5.5 | -333.9 | -289.2 |
| qqq_after_30y_high_20d | 33 | 154.5 | 1.9 | 199.2 | 112.5 |
| qqq_after_30y_high_5d | 59 | 10.2 | 0.2 | -1.6 | 21.5 |
| sector_mom_9m | 966 | -1.0 | -0.1 | -7.2 | 5.2 |
| tlt_monthend | 288 | 12.9 | 0.6 | 37.6 | -11.8 |
| w41_curve_carry_tlt | 273 | 23.6 | 1.0 | 58.7 | -11.3 |
| w41_iwm_preholiday | 237 | 12.1 | 0.3 | -5.8 | 7.8 |
| w41_vrp_spy | 179 | 126.8 | 3.6 | 87.7 | 165.6 |
| w41_xasset_bond_equity_mom | 164 | 81.6 | 3.1 | 65.1 | 98.0 |
| w42_fx_xs_mom_1m | 1572 | -8.2 | -1.3 | 2.1 | -18.6 |
| w42_sector_52wh_spread | 1932 | -4.3 | -0.4 | -2.5 | -6.2 |
| w42_stockbond_rebal | 3444 | 1.2 | 0.9 | 2.6 | -0.1 |
| w43_commodity_xs_mom_etf | 1284 | 32.1 | 1.2 | 53.4 | 10.8 |
| w43_crypto_xs_mom_1w | 2658 | 22.1 | 1.0 | 34.1 | 10.0 |
| w43_halloween_sector_rotation | 2640 | 15.8 | 1.1 | 29.9 | 1.8 |
| w43_lunar_new_moon_spy | 407 | 58.1 | 3.7 | 53.3 | 63.0 |
| w43_size_leadlag_iwm | 822 | -7.8 | -0.9 | 1.9 | -6.2 |
| w44_country_xs_mom_11m | 2832 | -3.2 | -0.3 | 2.0 | -8.4 |
| w44_fomc_even_weeks_spy | 414 | 31.5 | 3.1 | 53.2 | 9.8 |
| w44_fx_value_5y | 1290 | -2.8 | -0.5 | 1.1 | -6.8 |
| w44_macro_announce_spy | 516 | 1.7 | 0.3 | 4.5 | -1.1 |
| w44_sector_same_month_season | 1656 | -20.1 | -2.2 | -18.7 | -21.5 |
| w45_cmdty_skew_xs | 1284 | 38.1 | 1.5 | 35.6 | 40.6 |
| w45_cmdty_weekly_tsmom | 13178 | -1.0 | -0.2 | 2.1 | -4.1 |
| w45_copper_gold_tlt | 2005 | -0.7 | -0.2 | 2.5 | -3.8 |
| w45_oil_lag_spy | 311 | 4.8 | 0.2 | -11.7 | 21.2 |
| w45_utilities_lead | 2808 | -1.6 | -0.5 | 2.4 | -5.6 |
| w46_sector_breadth_thrust | 145 | 72.4 | 1.9 | 30.8 | 113.4 |
| w46_vix_cyc_def_rotation | 8424 | -0.0 | -0.0 | 0.7 | -0.8 |
| w46_vix_rel_spike_spy | 373 | 15.5 | 1.5 | 29.9 | 1.2 |
| w46_vol_managed_spy | 323 | 73.4 | 3.9 | 48.7 | 115.3 |
| w47_cmdty_season_frontrun | 908 | 39.9 | 1.8 | 69.5 | 10.3 |
| w47_fomc_day_usd_weak | 402 | -5.4 | -1.2 | 1.0 | -11.8 |
| w48_country_spy_spread_rev | 2454 | -1.2 | -0.3 | 7.3 | -9.8 |
| w48_inflation_regime_gld_ief | 132 | 63.6 | 1.7 | 1.5 | 125.7 |
| w48_payday_spy | 395 | 11.4 | 1.8 | 20.0 | 2.8 |

Note: the card results use close fills of the card definitions, the true marks use the causal replay (decide at the close, fill at the next open where the rule says so), so a card can look better than the true marks. The true marks decide the verdicts above.

## Forward intent results (kept separate, never mixed with replay)

| Rule | Stage, status | Forward settled | Forward mean bp | Forward t | Intent rows settled | Intent mean bp | Intents waiting |
|---|---|---|---|---|---|---|---|
| BTC_DROP10_BOUNCE | WATCH REPLAY_ONLY | 0 | n/a | n/a | 0 | n/a | 1 |
| BTC_SHOCK_FOLLOW_24H | WATCH FORWARD_EARLY | 11 | 181.0 | 1.8 | 11 | 181.0 | 2 |
| BTC_TREND | PAPER FORWARD_EARLY | 26 | -42.7 | -1.2 | 26 | -42.7 | 0 |
| FUT_TREND | WATCH FORWARD_UNCONFIRMED | 64 | -57.0 | -1.3 | 64 | -57.0 | 8 |
| IBS_MULTI | PAPER FORWARD_EARLY | 19 | 47.4 | 1.0 | 19 | 47.4 | 0 |
| IBS_QQQ | PAPER FORWARD_EARLY | 6 | -78.3 | -0.9 | 6 | -78.3 | 0 |
| INSIDER_BUY_100K | PAPER FORWARD_BUILDING | 32 | -102.6 | -0.8 | 32 | -102.6 | 10 |
| MOM_12_1 | WATCH ALARM | 12 | -543.6 | -2.6 | 12 | -543.6 | 12 |
| MONDAY_PM_REBOUND | WATCH FORWARD_EARLY | 4 | 115.5 | 7.0 | 4 | 115.5 | 0 |
| NOISE_STOP05 | WATCH FORWARD_BUILDING | 41 | 10.1 | 0.8 | 41 | 10.1 | 1 |
| NQ_ORB15_2R | WATCH FORWARD_BUILDING | 33 | 13.2 | 0.8 | 33 | 13.2 | 1 |
| NQ_PDH_PDL_BREAK | WATCH FORWARD_EARLY | 20 | 25.1 | 2.5 | 20 | 25.1 | 0 |
| OPEX_WED | WATCH FORWARD_EARLY | 1 | -45.2 | n/a | 1 | -45.2 | 0 |
| SHORT_VOL_GATE | WATCH FORWARD_BUILDING | 30 | -66.3 | -1.1 | 30 | -66.3 | 1 |
| TURN_OF_MONTH | PAPER FORWARD_EARLY | 2 | 71.9 | n/a | 2 | 71.9 | 0 |
| VIX_JUMP_QQQ | WATCH FORWARD_EARLY | 3 | -44.4 | -2.6 | 3 | -44.4 | 0 |

Forward results are still tiny (a handful of settled rows at most): they prove the plumbing, not the edge. No verdict above uses them.
