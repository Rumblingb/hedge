# W4: do the desk N2 and sigc rules work on US stocks and ETFs?

Research only, no orders. Spec pre-registered in spec_W4.json, sha256 52861f57f4981a6ad3b6d63491bd0b73fc4ee2bb71369908b1b4c5d1c1f343bf (written before any pull or test).

## Data and budget
- London Strategic Edge 1 minute candles, Jan 2018 to 18 Dec 2026, extended hours included (from about 04:00 ET). QQQ, SPY, NVDA, TSLA, AMD, META, all pulled in full (META also has history before 2022).
- Budget: week usage went 2.26 GB to 3.75 GB, so this lane used 1.49 GB (limit 2.5 GB). Weekly cap 8 GB, budget check ok. No 429 errors seen.
- Premarket bars exist for every symbol on about 100% of days, so the 09:25 to 09:30 candle was testable. The F5 only variant is reported as a label, not a gap fill.

## Method
- N2: band is the 14 day average absolute move from the open by minute, anchored at max/min of open and prior close. Checks every 30 minutes 10:00 to 15:30 ET, exit inside band or across VWAP, stop 0.5 band width on 1 minute close, flat 15:55, re-entry only at checks. Re-implemented from the desk's n2.py logic in share terms, because n2.py is tied to NQ data loaders.
- sigc: 09:25 and 09:30 candles must agree in direction, enter at the 09:35 open, stop at the far side of F5 on a 1 minute close, hold to 15:55. F5only ignores the premarket candle.
- Costs: 2 bp a side was the binding figure on every name (above 1 cent a share). x2 is double that. Returns are daily pnl over the day's open.
- Splits: design 2018 to 2021, holdout 2022 onward (about 1245 days), last2y is the final two years.

## Sharpe (annualised, long and short, 1 unit per day)
| Symbol | Rule | Design x1 | Holdout x1 | Holdout x2 | Last 2y x1 | Last 2y x2 | Holdout bp/day |
|---|---|---|---|---|---|---|---|
| TSLA | N2 | 0.44 | 0.92 | 0.39 | 0.48 | -0.07 | 7.6 |
| TSLA | sigc | 0.73 | 0.63 | 0.41 | 0.06 | -0.18 | 6.0 |
| AMD | sigc | 0.62 | 0.81 | 0.61 | 0.09 | -0.10 | 8.2 |
| AMD | N2 | 0.46 | 0.41 | -0.10 | 0.14 | -0.34 | 3.5 |
| QQQ | sigc | 0.25 | 0.67 | 0.16 | 0.51 | 0.03 | 2.7 |
| QQQ | N2 | 0.61 | 0.63 | -0.60 | 0.52 | -0.58 | 2.2 |
| NVDA | sigc | -0.96 | 0.56 | 0.19 | 1.08 | 0.81 | 4.6 |
| NVDA | N2 | -3.67 | -0.34 | -1.24 | -0.07 | -0.73 | -2.4 |
| SPY | sigc | 0.17 | -0.09 | -0.92 | -0.17 | -1.17 | -0.2 |
| SPY | N2 | -0.49 | -0.59 | -2.37 | -1.57 | -3.32 | -1.4 |
| META | sigc | -0.45 | -0.36 | -0.70 | -0.29 | -0.64 | -2.1 |
| META | N2 | -0.26 | -0.35 | -1.16 | -0.59 | -1.45 | -2.0 |

F5only (no premarket filter) is worse almost everywhere: holdout Sharpe TSLA 0.48, all others at or below zero. The premarket agreement filter adds most of what edge there is.

## Significance
- Holm across the 12 tests (holdout t test on daily pnl): best raw t is TSLA N2 at 2.05, Holm adjusted p 0.49. Nothing survives. AMD sigc t 1.81 (Holm 0.77), QQQ sigc t 1.48 (Holm 1.0).
- Placebo on the top 3 (random trade direction, same timing, 100 draws, holdout mean): TSLA N2 p 0.01, AMD sigc p 0.05, QQQ sigc p 0.02. So the direction is not pure noise, but 100 draws is a coarse test and these p values are not corrected for picking the top 3 out of 12.
- Costs matter: N2 on QQQ goes from 0.63 to -0.60 Sharpe at double cost. Only TSLA and AMD sigc stay positive at x2 in the holdout, and none stay positive over the last 2 years at x2 except NVDA sigc (0.81) and QQQ sigc (flat, 0.03).

## Correlation with the desk book (daily, 2018 on, x1)
| Symbol | N2 vs desk N2 | N2 vs desk SIGC | sigc vs desk N2 | sigc vs desk SIGC |
|---|---|---|---|---|
| QQQ | 0.83 | 0.40 | 0.41 | 0.83 |
| SPY | 0.57 | 0.33 | 0.24 | 0.44 |
| NVDA | 0.41 | 0.22 | 0.19 | 0.22 |
| TSLA | 0.24 | 0.15 | 0.04 | 0.10 |
| AMD | 0.43 | 0.26 | 0.26 | 0.31 |
| META | 0.39 | 0.22 | 0.11 | 0.13 |
QQQ is the same trade as NQ (0.83), so it adds nothing. TSLA and META are nearly independent of the book, but TSLA's edge is the weak one.

## Practical limits (to check with the broker, not verified here)
- US pattern day trader rule: a margin account under $25,000 is limited to 3 day trades in 5 days. These rules are day trades every day, so a 10k GBP account would hit the limit. Cash accounts avoid it but settle T+1 and cannot short. Both rules need shorts. Many UK brokers offer CFDs or spread bets instead, with different costs and financing.
- Margin and shorting for a UK client depend on the broker and account type. Not assumed.
- Share counts at 10k GBP (assuming about 1.30 USD per GBP, last prices from the catalogue): QQQ about 19, SPY 17, NVDA 63, TSLA 41, AMD 25, META 22. Whole shares only, so rounding on QQQ, SPY and META is 5 percent or more of notional.
- Data caveats: ts treated as UTC and converted to New York time; checked by the premarket start and the close volume peak at 15:59. Premarket 1 minute bars can be thin early in the sample. The 09:25 candle is built from whatever bars exist. Single stock splits are unadjusted if the feed does not adjust (not checked); that could distort NVDA and TSLA in 2020 to 2022 band widths.
- Only one cost model and no borrow fees on shorts. Real short costs would lower results.

## Verdict
No. The rules do not transfer cleanly. SPY and META lose, NVDA N2 loses, QQQ is a copy of NQ that fails at double cost. TSLA and AMD show small positive holdout results (6 to 8 bp a day), with weak significance after Holm and fading in the last 2 years at x2. Not enough to put money behind. If anything is revisited, sigc on TSLA and AMD is the only candidate, and it needs a broker that allows daily shorting without the PDT limit.

Files: results.csv (all rows), holm.csv, placebo.csv, corr.csv, run_w4.py, pull_w4.py.
