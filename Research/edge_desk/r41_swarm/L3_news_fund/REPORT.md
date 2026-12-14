# L3: earnings, news reaction, drift and fundamentals

Research and paper only. No orders, no broker calls. Times are ET with UK in brackets (UK is ET plus 5 hours).
Spec (34 variants, written and hashed before any test): spec_L3.json
sha256 058d65e3a59dfc3566448553ec389b5fcc7d79d24cf577511a435fc473cd43ab

## 1. Data and method

* NQ 1 minute from the desk loader (data39.build, roll weeks and bad days removed): 2,311 usable RTH sessions, 2016 to 11 Dec 2026.
* Desk book rebuilt from r38 trades (N2 BASE and signal c BASE). Check: N2 net 15,911 pts, signal c net 12,448 pts, same as r38.
  Book daily P&L is N2 plus signal c (they correlate 0.48 day by day). Book mean 11.8 pts a day, worst 20% of days are those at or below -41.4 pts (464 days).
* Earnings: yfinance get_earnings_dates (limit 60). 2,150 reaction events 2016 to now for 49 stocks (10 mega caps plus 39 S&P 100 names; I used 39 not 40).
  Mega caps: 44 reports each, 440 total, 293 distinct NQ reaction days. 28 reports had an unclear time (10:00 to 15:00) and use the ticker's usual class.
  Nearly every mega cap report is after the close (only 2 days were before the open), so the reaction day is the next RTH session. Dates and times in earnings_dates.csv (ET and UK).
* QQQ weights are fixed approximations (NVDA 9, MSFT 8.5, AAPL 8, AMZN 5.5, GOOGL 5.5, META 3.5, TSLA 3, AVGO 5, NFLX 2.5, AMD 1.5 percent), not historical. Weighted gap is the sum of weight times each stock's open versus prior close gap.
* Costs: NQ 0.25 slippage and 0.305 commission a side, plus 0.25 on stop exits. Stocks 5 bp a side (10 bp round trip). Double cost test uses twice that.
* Design 2016 to 2021, holdout 2022 on, last 2 years from 13 Dec 2024. t uses weekly clusters for daily and event data, plain t for monthly. Holm over all 34 variants. Placebo (2,000 random draws, 1,000 for the monthly sleeve) on the top 5 by absolute t.
* Verdict rule fixed before running: EDGE needs Holm below 0.10, design and holdout same sign, last 2 years same sign as the whole sample, double cost still positive, and placebo p below 0.05. WATCH needs raw p below 0.05 with design and holdout agreeing. Else DEAD. Below I also give a practical call where the rule is too generous.

## 2. Task 1: mega cap earnings and NQ

### 1a Reaction days against other days (descriptive, desc.csv)
| group | days | abs gap % | abs open to close % | range % | trend day rate | N2 pts/day | signal c pts/day | book pts/day |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| other days | 2018 | 0.57 | 0.79 | 1.52 | 25.8% | 6.5 | 4.5 | 11.0 |
| reaction days | 293 | 0.73 | 0.93 | 1.74 | 35.8% | 9.7 | 7.4 | 17.2 |
| big (weighted gap 0.2% or more) | 161 | 0.95 | 1.01 | 1.82 | 41.0% | 14.9 | 17.0 | 31.9 |
| 2 or more reports same day | 80 | 0.93 | 0.91 | 1.77 | 41.3% | 10.9 | 3.8 | 14.6 |

Trend day rate (r35 definition: body at least 0.6 of range, range at least 0.8 of 14 day average) is 10 points higher on reaction days (t 3.4, Holm 0.025, placebo 0.000).
The edge is mostly holdout: design 2016 to 2021 gap is only +1.9 points (t 0.5), holdout +18.3 points (t 4.1), last 2 years +9.1 (t 1.4).
Up trend and down trend are about equal on reaction days (17.4% and 18.4%), against 15.4% and 10.4% on other days, so the extra trend days are mostly down trends.

N2 and signal c on reaction days (net points per day, all days including no trade days):
| test | diff vs other days | t | design / holdout / last 2y | double cost diff | Holm | verdict |
|---|--:|--:|---|--:|--:|---|
| N2, reaction days | +3.3 | 0.67 | +2.2 / +4.1 / -11.8 | +3.0 | 1.0 | DEAD |
| signal c, reaction days | +2.9 | 0.59 | +2.6 / +2.9 / -6.0 | +2.9 | 1.0 | DEAD |
| N2, big days | +8.6 | 1.36 | +0.1 / +15.2 / -7.9 | +8.5 | 1.0 | DEAD |
| signal c, big days | +13.1 | 1.80 | +5.7 / +19.0 / +20.3 | +13.1 | 1.0 | DEAD (raw p 0.07) |

### 1b Gap continuation against fade (trade 09:35 ET open [14:35 UK], stop at the other side of F5, hold to 15:55 ET [20:55 UK])
| variant | n | net pts/trade | t | design / holdout / last 2y | double cost | corr book | worst20 pts/day | Holm | verdict |
|---|--:|--:|--:|---|--:|--:|--:|--:|---|
| cont, gap 0.1% | 224 | +5.1 | 0.96 | +0.4 / +9.7 / -16.0 | +3.8 | 0.13 | -3.0 | 1.0 | DEAD |
| cont, gap 0.2% | 161 | +12.2 | 1.75 | +3.3 / +20.0 / -2.9 | +10.9 | 0.12 | -1.5 | 1.0 | DEAD |
| cont, gap 0.3% | 105 | +18.8 | 1.99 | -2.1 / +35.7 / +4.6 | +17.5 | 0.10 | -0.8 | 1.0 | DEAD |
| cont, gap 0.5% | 55 | +31.8 | 2.27 | -7.2 / +54.1 / +30.1 | +30.5 | 0.05 | 0.0 | 0.58 | DEAD |
| fade, gap 0.1% | 224 | +0.1 | 0.02 | +4.0 / -3.6 / +13.2 | -1.2 | 0.12 | -2.6 | 1.0 | DEAD |
| fade, gap 0.2% | 161 | +1.6 | 0.24 | +4.3 / -0.8 / +17.7 | +0.3 | 0.11 | -1.8 | 1.0 | DEAD |
| fade, gap 0.3% | 105 | +5.2 | 0.56 | +5.8 / +4.7 / +25.7 | +3.9 | 0.11 | -1.6 | 1.0 | DEAD |
| fade, gap 0.5% | 55 | +0.6 | 0.04 | +6.5 / -2.8 / +22.7 | -0.7 | 0.09 | -0.7 | 1.0 | DEAD |

Continuation gets better as the gap grows, but the design half is flat to negative (cont 0.5% is -7.2, t -2.5, in 2016 to 2021) and all the gain sits in 2022 on. Fade is zero. Not separable from luck after 34 tests (the best, cont 0.5%, has Holm 0.58 and only 55 trades).
Low correlation to the book (0.05 to 0.13) and tiny worst-day effect, but the sleeve is only 5 to 20 trades a year.

### 1c Earnings season clustering
Pre-registered peak window is 12 Jan to 2 Feb and the same 21 days in Apr, Jul, Oct. It captures only 66% of mega cap reports, so it is a rough test.
Trend rate in the window 28.7% against 26.5% outside (diff +2.2 points, t 1.0, flips sign between halves). N2 -1.8 pts/day (t -0.6), signal c -1.3 pts/day (t -0.4). No clustering effect. DEAD.

Key insight on earnings days for N2 and signal c: reaction days are genuinely more trendy (36% against 26%) and the book earns more on them in the full sample (17.2 against 11.0 pts a day), but the extra is not significant, it is not stable (last 2 years N2 is worse by 12 pts a day on those days) and it comes with no extra edge once you test it. Do not size up or skip on mega cap earnings days. The one useful point is that big weighted gap days (161 of them) carry the biggest pay, +32 pts a day for the book, mostly in 2022 on. That is a WATCH for a filter, not a rule.

## 3. Task 2: post earnings announcement drift (broker account)
Signal: absolute earnings move 5% or more, held from the reaction day close, 5 bp a side. The 10, 20 in the ids are days held. "gap" = open versus prior close, "cc" = close to close.
| variant | n | net %/trade | t | design / holdout / last 2y | double cost | corr book | worst20 %/day | Holm | placebo p | verdict |
|---|--:|--:|--:|---|--:|--:|--:|--:|--:|---|
| gap, 5d, drift | 543 | +0.41 | 1.88 | +0.26 / +0.52 / +0.67 | +0.31 | 0.03 | +0.07 | 1.0 | | DEAD |
| gap, 10d, drift | 542 | +0.44 | 1.63 | +0.63 / +0.30 / +0.36 | +0.34 | -0.02 | +0.06 | 1.0 | | DEAD |
| gap, 20d, drift | 542 | +1.35 | 3.23 | +1.67 / +1.09 / +1.63 | +1.25 | -0.04 | +0.29 | 0.038 | 0.004 | EDGE by rule |
| cc, 5d, drift | 666 | +0.30 | 1.51 | +0.10 / +0.46 / +0.72 | +0.20 | 0.07 | -0.05 | 1.0 | | DEAD |
| cc, 10d, drift | 666 | +0.33 | 1.38 | +0.46 / +0.23 / +0.27 | +0.23 | 0.02 | +0.05 | 1.0 | | DEAD |
| cc, 20d, drift | 665 | +0.91 | 2.54 | +0.73 / +1.06 / +1.44 | +0.81 | -0.01 | +0.32 | 0.31 | | WATCH |
Fade versions are the mirror and lose: gap 20d fade -1.55% a trade (t -3.7), cc 20d fade -1.11% (t -3.1).

Post hoc diagnostics (posthoc.csv, not in Holm). Gap 20d drift: long leg +2.94% (t 4.3), short leg -0.51% (t -0.8). Against the equal weight universe over the same 20 days the full signal still gives +0.85% (t 2.5), mega caps +1.75% (t 2.7), non mega +0.29% (t 0.8). So the drift is real in this sample but sits in long positions after big up gaps, and mostly in the 10 mega caps.
Survivorship bias: the list is today's S&P 100 and mega caps. They are stocks that grew into the list, so post-gap long returns are biased up (a name that gapped up and then faded out of the index is not here). Shorts after bad news on names that later recovered are also pulled up. Expect the true number to be lower. Also 20 day holds overlap, only 2,150 events, and costs ignore borrow and real spreads on gaps.

## 4. Task 3: momentum (12 to 1 month) plus earnings surprise, monthly rank
Top 5 and bottom 5 of 49 stocks, equal weight, rebalanced monthly, 10 bp a side with full turnover assumed (20 bp a month for long short). 131 months. Surprise is the latest yfinance surprise percent, stale after 120 days.
| variant | mean %/month | t | design / holdout / last 2y | double cost | EW universe | excess (t) | corr book | Holm | verdict |
|---|--:|--:|---|--:|--:|--:|--:|--:|---|
| momentum, long short | +0.51 | 0.54 | +0.08 / +1.01 / +2.46 | +0.31 | 1.63 | | -0.04 | 1.0 | DEAD |
| momentum, long only | +2.72 | 3.35 | +3.33 / +2.01 / +2.32 | +2.62 | 1.63 | +1.09 (1.7) | -0.01 | 0.025 | EDGE by rule |
| surprise, long short | -0.03 | -0.06 | +1.02 / -1.28 / -2.24 | -0.23 | 1.63 | | 0.00 | 1.0 | DEAD |
| surprise, long only | +1.53 | 2.47 | +2.49 / +0.39 / -0.19 | +1.43 | 1.63 | -0.11 (-0.3) | 0.03 | 0.34 | WATCH by rule, really DEAD |
| combo, long short | +0.61 | 0.83 | +0.95 / +0.21 / +0.23 | +0.41 | 1.63 | | -0.04 | 1.0 | DEAD |
| combo, long only | +2.60 | 3.64 | +2.85 / +2.31 / +2.09 | +2.50 | 1.63 | +0.97 (1.9) | 0.00 | 0.009 | EDGE by rule |

The long only results are mostly market and survivorship: the equal weight universe of today's winners itself made 1.63% a month. Over it, the excess is +1.0% a month at t 1.7 to 1.9, which would not pass Holm. The market neutral long short test, the clean one, is dead for all three signals. Data quality caveats: yfinance surprise history is vendor cleaned, may be revised, has no point in time guarantee, and the universe is hindsight selected. The long only "EDGE" is a beta to survivors. Practical call: DEAD as alpha.

## 5. Verdicts and where it would run
| sleeve | rule verdict | practical call | where | corr to book | worst 20% days |
|---|---|---|---|--:|---|
| Trend day rate on reaction days (filter) | EDGE | WATCH (design half only +1.9 pts, holdout driven) | prop futures, as a context flag | n/a | n/a |
| N2 and signal c on reaction or peak season days | DEAD | DEAD, no size change or skip | prop futures | n/a | n/a |
| Gap continuation, big gaps | DEAD | WATCH (cont 0.5%: t 2.3, design negative) | prop futures | 0.05 to 0.13 | about 0 to -3 pts/day |
| Gap fade | DEAD | DEAD | prop futures | 0.09 to 0.12 | about -1 to -3 pts/day |
| Season clustering | DEAD | DEAD | n/a | n/a | n/a |
| PEAD gap 20d drift, long leg | EDGE | WATCH to EDGE, long only, survivorship and mega concentration | broker | -0.04 | +0.29 %/day (positive) |
| PEAD cc 20d drift | WATCH | WATCH | broker | -0.01 | +0.32 %/day |
| PEAD short, fade, 5 and 10 day | DEAD | DEAD | broker | about 0 | about 0 |
| Momentum plus surprise, long short | DEAD | DEAD | broker | -0.04 to 0 | about 0 |
| Momentum, combo, long only | EDGE | DEAD as alpha (survivor beta) | broker | about 0 | about 0 |

The PEAD sleeve is the only one with a clean placebo pass, a stable sign in design, holdout and last 2 years, near zero correlation with the book and positive pay on the book's worst days (+0.3% a day per unit of notional, small). It cannot run on prop futures.

## 6. Honest caveats
* 34 tests, 5 passed the rule. After survivorship, mega concentration and overlap are accounted for, I would trust only a long only PEAD after big up gaps, and still as WATCH.
* Weights are static approximations. The gap combined measure ignores that the NQ moves on the overnight session before 09:30 ET.
* The reaction days sample is 293 days, 161 big. Down side detail: fewer than 25 events a year for any NQ sleeve.
* Monthly sleeve placebo used 1,000 draws. The earnings time field from yfinance is a vendor time, sometimes off by an hour.
* Out-of-sample 2022 on has higher volatility and more trend days than 2016 to 2021 (r35), which flatters continuation ideas in the holdout.

Files: spec_L3.json, spec_L3.sha, run_L3.py, fetch_L3.py, results.csv, earnings_dates.csv, desc.csv, posthoc.csv, earnings_raw.csv, px.pkl, run.log.
