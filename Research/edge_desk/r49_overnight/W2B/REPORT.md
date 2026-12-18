# W2B confirmation test of the overnight leads and an event sleeve (research only, no orders)

Spec sha256 (spec_W2B.json, hashed before any result): 229267c0b3efecd41b768476d892bf7f682a0c5ac35e0a1ce98a6b5d6ca6ffd1
Files: spec_W2B.json, run.py, run.log, results.csv (long format: lead, inst, test, period, n, SR, mean_usd, total_usd).

## Setup
* No new tuning. Rules copied from W1A, W1B, W1C and r47. Costs per side NQ 0.555 pts, ES 0.372 pts. Sharpe is sqrt(252) over all days, zeros on no trade days.
* Periods: design 2016 to 2021, holdout 2022 onward, last 2 years at the data end. NQ data ends 9 Dec 2026, ES 9 Oct 2026.
* Dates: NFP, CPI, PPI, ISM and FOMC from econ_calendar_us.parquet (dates only, ET release times assumed). OPEX Monday is the Monday after the third Friday.
* W1C used ES days only as its calendar and so stopped NQ at 9 Oct. I extended the NQ day list to 9 Dec, so a few NQ numbers differ slightly from W1C.
* Lead (d) replicates W1A at design 0.73 (W1A 0.73) but holdout 0.42 (W1A 0.61) and full 0.51 (W1A 0.62), because I used the W1C data files, not the W1A december seam file. Treat (d) as slightly pessimistic.
* Selection caveat: every lead was picked after many tests, partly on holdout. All numbers here are optimistic.

## Base results, NQ after costs (Sharpe design / holdout / last 2y / full, trades)
| lead | rule | des | hold | l2y | full | n | mean $ |
|---|---|---|---|---|---|---|---|
| a15 | NFP fade 15m, exit 15:30 UK | 0.39 | 0.92 | 1.00 | 0.69 | 117 | 422 |
| a5 | NFP fade 5m, exit 15:30 UK | 0.25 | 0.74 | 0.22 | 0.54 | 116 | 336 |
| b | long Monday after OPEX | 0.33 | 0.67 | 0.33 | 0.52 | 109 | 461 |
| c | pre FOMC drift (14:00 ET to 13:55 ET) | 0.69 | 0.62 | -0.30 | 0.60 | 55 | 782 |
| d | with gap continuation, gap 1.5pct | 0.73 | 0.42 | -0.37 | 0.51 | 142 | 359 |
| e5 | opening drive N5 to 20:55 UK | 0.55 | 0.54 | 0.44 | 0.50 | 2553 | 63 |
| e1 / e3 / e30 | same, N 1, 3, 30 | 0.62 / 0.52 / 0.36 | 0.39 / 0.77 / 0.84 | 0.45 / 0.80 / 0.64 | 0.41 / 0.64 / 0.63 | | |

## Robustness (NQ full sample Sharpe unless stated)
| lead | +1 min | 2x cost | drop best trade (mean $ full / hold) | drop best 3 (mean $ hold, SR hold) | circular placebo p | ES full SR (des / hold) | years positive |
|---|---|---|---|---|---|---|---|
| a15 | 0.69 | 0.65 | 369 / 737 | 525, 0.71 | 0.008 | 0.29 (0.14 / 0.41) | 9 of 11 |
| a5 | 0.50 | 0.50 | 281 / 505 | 397, 0.51 | 0.058 | 0.36 (-0.06 / 0.65) | 8 of 11 |
| b | 0.49 | 0.49 | 361 / 558 | 271, 0.27 | 0.070 | 0.51 (0.00 / 0.88) | 9 of 11 |
| c | 0.59 | 0.59 | 610 / 703 | 151, 0.11 | 0.046 | 0.40 (0.22 / 0.55) | 8 of 11 |
| d | 0.46 | 0.46 | 292 / 184 | 15, 0.02 | 0.032 | 0.54 (0.58 / 0.52, only 67 trades) | 8 of 11 |
| e5 | 0.53 | 0.32 | 47 / 57 | not run | 0.030 | -0.67 (-0.68 / -0.71) | 8 of 11 |
Drop best 3 was an extra diagnostic, not in the pre registered verdict rules. Top 3 trades are 38 to 55 pct of the total profit in a to d.
Yearly net $ (NQ, one contract), years with trades: a15 loses only in 2016 (-1.2k) and 2022 (-0.9k), with 2023 (+14k) and 2026 (+13k) the biggest. b loses 2018 (-2.8k) and 2026 (-14.8k, 10 trades), with 2023 and 2025 (+19k, +22k) the biggest. c loses 2017, 2025, 2026 (tiny) and gains most in 2020, 2022, 2024. d loses 2017, 2018 (-4.7k) and 2026 (-22k on 20 trades) and gains most in 2020, 2021, 2022, 2024, 2025. Full table in results.csv (test = year).

## Out of family checks for (a), same rule a15, NQ
* ISM PMI days (10:00 ET, exit 12:00 ET, 240 events): Sharpe design -0.16, holdout -0.32, full -0.25, mean -86 $. No edge.
* PPI MoM days (08:30 ET, exit 10:30 ET, 114 events): design -0.77, holdout 0.08, full -0.23. No edge.
* CPI days (121 events): design 0.41, holdout 0.22, last 2y -0.22, full 0.27. Weak, same sign.
So the fade works at best on NFP and mildly on CPI, not on a general news reaction. That is consistent with one real mechanism on the biggest release, or with chance on 117 trades. The placebo (p 0.008) argues against pure chance for a15, but this is one of many tests.

## Event sleeve: a15 + b + c at equal risk (each stream scaled by 1 / design daily std), NQ
* Sleeve Sharpe: design 0.82, holdout 1.25, last 2y 0.74, full 1.04. The legs have zero correlation on all days (events rarely coincide).
* Correlation with desk book legs (common days): N2 0.09 (event days only 0.25), signal c ex FOMC 0.03 (event days 0.14). Essentially uncorrelated.
* Book (my reconstruction, N2 and SIGC_exFOMC equal risk on design std): design 1.26, holdout 1.61, last 2y 1.47, full 1.36.
* Book plus sleeve at 50 / 50 risk: 1.51 / 1.96 / 1.56 / 1.67. At 80 / 20: 1.44 / 1.77 / 1.53 / 1.51.
* Honest read: the sleeve lifts book Sharpe by about 0.15 to 0.3 mainly through diversification, not because it is strong alone. The sleeve legs were chosen partly on holdout, so the holdout 1.25 is inflated. It trades about 28 days a year. In the last 2 years, c is negative and b negative in 2026, so the sleeve last 2y of 0.74 rests on a15.

## Verdicts (strict, by the pre registered rules)
* (a) NFP fade, a15 (15 minute window): PROMOTE to paper. Positive in 9 of 11 years, survives +1 minute, 2x cost, drop best 1 and best 3 (holdout Sharpe 0.71), placebo 0.008, ES same sign though weak (0.29). Fails on ISM and PPI, so only run it on NFP days. Size small: about 11 trades a year.
* (a) NFP fade, a5 (5 minute window): WATCH in practice. Rule gate passes but last 2y Sharpe is 0.22, drop best 3 holdout 0.51, placebo 0.058. It is the same trades family as a15, so no independent evidence.
* (b) Monday after OPEX long: PROMOTE under the rules (ES agrees, 0.51 full, 0.88 holdout, placebo 0.07) but fragile: design only 0.33, drop best 3 holdout Sharpe 0.27, 2026 so far -14.8k. Paper at minimum size, I would call it the weakest promotion.
* (c) Pre FOMC drift: WATCH. Positive design, holdout and full, passes drop best trade, but last 2y is negative (-0.30), drop best 3 holdout Sharpe 0.11, 55 events, Holm 0.21 in r47. Not enough events to decide; keep logging.
* (d) With gap continuation: WATCH, leaning DEAD. Last 2y -0.37 (2026 -22k on 20 trades), drop best 3 holdout Sharpe 0.02, holdout fell from design 0.73 to 0.42. ES works (0.54) but on 67 trades. Does not meet the bar for paper.
* (e) Opening drive persistence to 20:55 UK: DEAD as a general rule. It is positive on NQ at every N tried but negative on ES at every N (Sharpe -0.19 to -1.22, both periods), which points to NQ long drift and not drive persistence. Costs also halve it (2x cost Sharpe 0.32 for N5). Keep only as a known NQ long bias, not an edge.

## Limits
* 6 to 11 trades a year for a to c means single years are very noisy; the strict year rule is blunt.
* Sleeve and verdict thresholds were set before running, but the choice of which variants to confirm was already influenced by holdout results.
* ES sister uses ES data to 9 Oct 2026 only. Lead (d) ES has 67 trades.
* The book is rebuilt from components_daily.csv, not the official portfolio file.
