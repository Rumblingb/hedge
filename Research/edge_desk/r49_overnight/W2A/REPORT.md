# W2A: can sizing and ensembles lift the NQ book Sharpe?

Research only. 40 variants pre-registered in spec_W2A.json.
sha256 7f1b88182bd2fb3095face8dc254276c6381b5e7894afe1db13b740c6f6b4218

## Reference check
My rebuilt N2 BASE and signal c (ex FOMC) daily series match r41 components_daily exactly (N2 total 31,823, signal c 26,899, max daily difference 0.0000). My 1 minute simulation of signal c also reproduces the r38 trade file to 0.0000 points on 1,188 trades, so the add, cut and time slice rows use the same engine.

## Method
- Fit only on 2016-07 to 2021-12. Holdout is 2022-01 onward. Last 2 years starts 2024-12-18.
- Sharpe is daily, annualised by sqrt 252, over all days with zeros on no trade days.
- Dollars are per 1 MNQ equivalent. Drawdown and worst day are risk matched: each variant is scaled so its design daily volatility equals the base design volatility, so these are comparable across variants.
- Share of positive days is out of days with a trade. It looks low (about 37 percent) because the book wins on a few big trend days and loses small on stop days.
- Double cost means one more copy of the per trade cost.
- Votes for agreement sizing: signal c direction, C2 open drive, 30 minute opening drive, with gap direction at 1.5 percent or more. N2 and the signal c add or cut decisions are made at 10:00 ET (15:00 UK) only, so nothing uses later information than its entry.
- Simplification: the with gap rule is used as a direction vote only, not as its own trade.
- Trend score: ridge (alpha 10) on design trades, target is pnl divided by stop distance. Features: premarket move, overnight range, F5 size, prior day direction, gap in ATR, plus C2 for N2. Buckets are design terciles.

## Results (Sharpe, des / hold / last2y; hold at double cost; risk matched dd and worst day, holdout)
| variant | des | hold | l2y | hold 2x | pos mo hold | dd hold $ | worst $ |
|---|---|---|---|---|---|---|---|
| B0 base book | 1.26 | 1.61 | 1.43 | 1.45 | 0.73 | -2921 | -1101 |
| 1 CR both cap3 | 0.97 | 1.69 | 1.65 | 1.50 | 0.70 | -1410 | -410 |
| 1 CR sigc cap3 | 1.29 | 1.74 | 1.55 | 1.56 | 0.73 | -2022 | -1066 |
| 1 IV atr p1 cap2 | 1.16 | 1.84 | 1.64 | 1.65 | 0.72 | -1359 | -376 |
| 1 IV atr p0.5 cap2 | 1.25 | 1.81 | 1.61 | 1.63 | 0.72 | -1972 | -624 |
| 2 AG n2 2x half k2 | 1.35 | 1.49 | 1.42 | 1.35 | 0.70 | -2332 | -890 |
| 2 AG sigc add | 1.22 | 1.56 | 1.48 | 1.44 | 0.75 | -2705 | -777 |
| 2 AG all 2x half | 1.22 | 1.51 | 1.47 | 1.38 | 0.70 | -2747 | -657 |
| 3 CL n2 agree 2x opp 1 | 1.29 | 1.69 | 1.51 | 1.54 | 0.72 | -2610 | -979 |
| 3 CL sigc pyramid | 1.09 | 1.56 | 1.50 | 1.44 | 0.75 | -2588 | -890 |
| 4 TD split3 uncond | 1.19 | 1.66 | 1.46 | 1.52 | 0.80 | -2404 | -992 |
| 4 TD split2 noadverse | 1.28 | 1.66 | 1.51 | 1.51 | 0.77 | -2300 | -1010 |
| 5 VT w20 0.5 to 2 | 1.28 | 1.87 | 1.67 | 1.70 | 0.73 | -1730 | -485 |
| 5 VT w20 0.25 to 3 | 1.23 | 1.88 | 1.69 | 1.71 | 0.73 | -1565 | -308 |
| 5 VT w60 | 1.29 | 1.70 | 1.51 | 1.54 | 0.73 | -1678 | -512 |
| 6 TS tert 0.5/1/1.5 | 1.42 | 1.51 | 1.35 | 1.37 | 0.72 | -2858 | -1312 |
| 6 TS tert N2 only | 1.52 | 1.66 | 1.45 | 1.49 | 0.75 | -2805 | -1444 |
| 6 TS continuous | 1.46 | 1.39 | 1.24 | 1.26 | 0.72 | -2722 | -1314 |
| X1 CR3 + VT20 | 0.96 | 1.75 | 1.88 | 1.56 | 0.70 | -1907 | -322 |
| X4 CR3 + TS + VT | 1.18 | 1.67 | 1.74 | 1.47 | 0.67 | -1827 | -292 |
| X6 CL + TD + VT | 1.08 | 1.87 | 1.64 | 1.72 | 0.78 | -1456 | -574 |
| X7 IV + AG n2 + VT | 0.92 | 1.81 | 1.71 | 1.64 | 0.73 | -1717 | -430 |

All 40 rows are in results.csv, with share of positive days, design and last 2 year drawdown and worst day, the double cost Sharpe for each period, DSR and Holm.

## What the numbers say
- The base book is already 1.26 in design and 1.61 in holdout. Holdout is above design by luck of regime as much as anything, so I do not read 1.6 as the true level.
- Volatility targeting (idea 5) is the only idea whose gain is not paid for in design. Design Sharpe stays at 1.23 to 1.29, holdout rises to about 1.87 and last 2 years to about 1.67. Its real benefit is risk: holdout drawdown falls from 2,921 to 1,565 to 1,730 dollars and the worst day from 1,101 to 308 to 485 dollars. Most of the Sharpe gain comes from cutting the few very bad days.
- Constant dollar risk and inverse ATR sizing (idea 1) cut the worst day by about 60 percent, but design Sharpe falls (0.97 to 1.16 for both sleeves). The holdout gain is therefore not backed by design evidence. Applying it to signal c only is the exception (1.29 design, 1.74 hold).
- Agreement sizing (idea 2) does not help. Design is slightly better for the k2 N2 version (1.35) but holdout falls to 1.49. Votes overlap heavily (C2 and the 30 minute drive are almost the same information), so agreement adds little beyond what the signals already carry.
- Confirmation layering (idea 3) and time slicing (idea 4) are roughly neutral in Sharpe (1.5 to 1.7). Time slicing gives the best share of positive months (0.77 to 0.80) and about 18 percent less drawdown, which is a smoothing benefit and not an edge.
- The trend day score (idea 6) is the clearest overfit signal. It lifts design Sharpe the most (1.42 to 1.52) because it was fitted there, then fails to lift the holdout (1.39 to 1.66, mostly below base). The N2 only score is the one to watch, not to trust.
- Combinations do not stack. Each idea trims the same few bad days, so benefits overlap. Best holdout is 1.87 to 1.88, the same as vol targeting alone.

## Best honest combination
Pick by design Sharpe, not holdout. Among variants with no design deterioration, the choice is the base book with 20 day volatility targeting (lag one day, cap 0.5x to 2x): design 1.28, holdout 1.87, last 2 years 1.67, double cost holdout 1.70, drawdown about 40 percent smaller. Adding X6 (confirmation layering and time slicing) reaches the same holdout 1.87 with the highest positive month share (0.78), but design is only 1.08, so I would not pick it.

## Statistics
- The DSR is about 1.0 for all 40 variants, but this is a weak test here. The spread of holdout Sharpes across variants is small, so the deflation benchmark is only 0.31 annualised, and every variant including the base is far above it. DSR therefore says the book itself is real, and says nothing about whether one sizing beats another.
- The test that matters is the paired test against the base book. The smallest p value is 0.17 (signal c pyramid) and every Holm adjusted p is 1.0. No sizing or ensemble idea beats the base book with statistical significance on the holdout.
- With double costs, holdout Sharpe is 1.26 to 1.72 and the base is 1.45. Design at double cost is about 0.85 for the base (0.75 with vol targeting), which is the harder number.

## Verdict
Can the NQ book reach 2 out of sample? Not on the evidence. The best honest figure is about 1.7 to 1.9 in holdout with vol targeting, 1.7 in the last 2 years, and 1.3 in design. Design is the more conservative guide. Reaching 2 would need a gain of 0.1 to 0.3 beyond what any pre-registered idea showed in a significant way. A Sharpe of 3 is not reachable by sizing: the 10 day, 20 day and 60 day volatility targets, constant risk and the score all gave 0.9 to 1.9, and no variant crosses 1.9 in any period.
What sizing does buy is a smoother book: worst day and drawdown fall by 40 to 70 percent at the same Sharpe. That matters for a Topstep style drawdown limit, but it does not make 2 or 3 reachable. Higher Sharpe needs more independent edges added to the book, which is the W1 and diversifier work, not sizing.

## Caveats
- Holdout 2022 onward is one regime, so differences of 0.1 to 0.2 in Sharpe are inside noise (one standard error of an annual Sharpe over about 5 years is roughly 0.45).
- With gap is a direction vote only. The ridge score uses 5 or 6 features and about 600 to 1,200 design trades.
- Files: spec_W2A.json, run.py, gen_spec.py, results.csv, daily_series.csv (all 40 daily series, 1.2 MB) in this folder.
