# W1B timeframe sweep on NQ: verdict, no rule near Sharpe 3

spec_W1B.json sha256: 55584674ee51d59c8e3cef520ac5a1c29e986649d7c0ee4756adb983aabf5d12 (printed before any results were run)
Files: spec_gen.py, run.py, spec_W1B.json, results.csv (all 137 variants), summary.json

## Setup
- Data: NQ 1 minute, US cash session only (09:30 to 16:00 ET = 14:30 to 21:00 UK), 2,572 valid days, 2016-06-09 to 2026-12-09. Half days and gappy days dropped.
- UK times are mapped as UK minus 5 hours on the ET clock, so "14:30 UK" is always the cash open (this avoids the 3 weeks a year when UK and US clocks differ).
- Costs: 0.555 points a side (1.11 round trip), plus 1 tick on stop exits. Double cost = x2.
- Split: design 2016 to 2021, holdout 2022 onward, last 2 years from 2024-12-11. Sharpe is the annualised daily Sharpe (sqrt 252), flat days count as zero.
- 137 variants in total (this is N for the deflated Sharpe):
  - F1 and F2: momentum and reversal, 7 bar sizes, signal times 15:00, 16:00, 18:00, 20:00 UK, 30 minute lookback, hold 1 bar (56), plus hold to 20:55 for 5, 15, 30 minute bars (24).
  - F3: prior close or open to 20:30, trade 20:30 to 21:00. Size thresholds 0, 1x, 1.5x of the 20 day range, reversal, day of week, month end (13).
  - F4: opening drive N = 1, 3, 5, 10, 15, 30 minutes, exit 15:30 or 20:55, stop at the other side of the window plus 1 tick, with and without a "big window" filter (24).
  - F5: volatility breakout, bar sizes 1, 3, 5, 10, 15, k = 2 or 3, hold 1 or 3 bars, first signal per day (20).
- Deflated Sharpe: Bailey and Lopez de Prado, on design days, with the variance of design Sharpes across all 137. The benchmark SR0 (best Sharpe expected from luck alone) is an annual Sharpe of 2.6.
- Placebo: 400 circular shifts of the daily signal, scored on design days, for the top 5.

## Top 15 by design Sharpe (after costs)
| rule | design | holdout | last 2y | DSR prob | trades/yr | net pts/trade | holdout at 2x cost | placebo p |
|---|---|---|---|---|---|---|---|---|
| F5 b5 k3 m3 | 0.64 | 0.24 | 0.51 | 0.00 | 62 | 2.19 | 0.11 | 0.04 |
| F4 N1 exit 20:55 | 0.62 | 0.39 | 0.45 | 0.00 | 242 | 2.15 | 0.23 | 0.02 |
| F5 b10 k3 m1 | 0.59 | 0.46 | 0.88 | 0.00 | 42 | 3.28 | 0.36 | 0.04 |
| F4 N1 exit 20:55 big | 0.57 | 0.26 | 0.44 | 0.00 | 124 | 2.89 | 0.17 | 0.07 |
| F12 b15 t15 mom to close | 0.57 | 0.42 | 0.37 | 0.00 | 244 | 3.98 | 0.33 | 0.05 |
| F12 b5 and b30 t15 mom to close | 0.57 | 0.42 | 0.37 | 0.00 | 244 | 3.98 | 0.33 | same trade |
| F4 N5 exit 20:55 | 0.55 | 0.54 | 0.45 | 0.00 | 243 | 3.13 | 0.41 | n/a |
| F4 N3 exit 20:55 big | 0.53 | 0.58 | 0.52 | 0.00 | 125 | 5.23 | 0.50 | n/a |
| F4 N3 exit 20:55 | 0.52 | 0.77 | 0.80 | 0.00 | 244 | 3.78 | 0.63 | n/a |
| F5 b10 k2 m1 | 0.38 | 0.09 | -0.06 | 0.00 | 115 | 0.53 | -0.20 | n/a |
| F4 N30 exit 20:55 | 0.36 | 0.84 | 0.65 | 0.00 | 244 | 4.35 | 0.72 | n/a |
| F4 N5 exit 20:55 big | 0.33 | 0.04 | -0.10 | 0.00 | 124 | 1.31 | -0.04 | n/a |
| F5 b5 k2 m3 | 0.30 | 0.70 | 1.37 | 0.00 | 148 | 1.69 | 0.42 | n/a |
| F5 b5 k3 m1 | 0.29 | 0.44 | 1.24 | 0.00 | 62 | 1.42 | 0.24 | n/a |
Note: the three "F12 t15 mom to close" rows are one identical trade (30 minute lookback ends at the same minute), so the effective variant count is a little under 137.

## Key counts
- Design Sharpe above 0: 27 of 137. Above 1: none. Highest design Sharpe is 0.64.
- Holdout Sharpe above 1: none. Above 2: none. Above 3: none. Best holdout is 0.85 (F5 b10 k3 m3, design 0.21) and 0.84 (F4 N30 to 20:55, design 0.36), neither chosen on design.
- Deflated Sharpe probability is 0.00 for every rule: the luck benchmark (2.6) is far above anything found.
- Placebo p of 0.02 to 0.07 on the top 5 looks mildly "significant" alone, but with 137 tries that is expected, and the effect sizes are small.
- Positive across design, holdout and last 2 years: the opening drive held to 20:55 (F4, N = 1 to 30) is the most consistent, Sharpe roughly 0.4 to 0.8, positive at double cost. It is a drift in the direction of the first minutes, not a tradable 3.

## Desk book correlation and blend
- Book rebuilt from r38_news BASE trades (N2 and signal c), points = side x (exit - entry) less my costs, then equal risk. Book Sharpe design -0.35, holdout -0.17, last 2y -0.15. This is below what the r38 report may show, so treat the book series as approximate (unit and leg handling not verified).
- Correlation of the top rules with the book on design days is between -0.28 and 0.05, so they are essentially uncorrelated.
- Equal risk blend of book plus the best 3 uncorrelated rules (chosen on design: F5 b5 k3 m3, F4 N1 to 20:55, F5 b10 k3 m1): design 0.69, holdout 0.37, last 2y 0.63.
- Those 3 rules alone, equal risk: design 0.93, holdout 0.57, last 2y 0.93.

## Verdict
No rule comes close to Sharpe 3, and none reaches 1 in design or holdout after costs. After deflating for 137 tries nothing is distinguishable from luck. The only hint worth keeping is opening drive persistence held to near the close, which is stable across eras at Sharpe 0.4 to 0.8 and survives double cost. Timeframe (1 to 60 minutes) did not change the picture; shorter bars lose to cost, longer bars are flat. Caveats: single contract, equal weight days, one fixed lookback per bar size, F5 first signal only, the book series is approximate, no regime or news conditioning (other lanes).
