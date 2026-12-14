# r29 VWAP and EMA crosses, NQ and ES

Research only. No orders, no broker calls. Spec frozen before the run: spec.json sha256 76ecfa721bebb111b7b3e86cecd23babe8895087f9925f73dfd5ada0f6b0a13a. Code: run_r29.py (sha256 359acba4fadb97d7c8f62c9e62a39018f910be8d2c85a0246b5acaab33f1c62f). Data: NQ.F and ES.F 1 minute bars, NQ 2016-06-28 to 2026-10-09 (2354 valid sessions), ES 2016-06-20 to 2026-10-09 (2367). Holm count: 9 variants per market.

## Verdict table (NQ, ES in brackets)

| Variant | Trades a day | Win rate | Net per trade | Net per day | t (week) | Chance score | Holdout net per trade | Holm adj p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| X1 | 2.92 (2.90) | 32% (32%) | -0.65 (-0.49) | -1.89 (-1.44) | -1.00 (-3.21) | 0.276 (0.091) | -0.51 (-0.39) | 0.955 (0.005) | DEAD |
| X2 | 3.16 (3.19) | 26% (25%) | -0.70 (-0.47) | -2.21 (-1.50) | -1.26 (-3.54) | 0.287 (0.043) | -1.06 (-0.31) | 0.836 (0.002) | DEAD |
| X3 | 0.41 (0.42) | 48% (47%) | 6.33 (0.59) | 2.59 (0.25) | 2.24 (0.85) | 0.005 (0.036) | 6.04 (1.57) | 0.152 (0.448) | WATCH |
| X4 | 0.55 (0.56) | 38% (36%) | 4.97 (0.66) | 2.72 (0.37) | 2.49 (1.41) | 0.002 (0.002) | 4.37 (1.59) | 0.090 (0.448) | EDGE CANDIDATE |
| V1 | 5.95 (6.30) | 22% (20%) | -0.18 (-0.50) | -1.08 (-3.18) | -0.45 (-5.30) | 0.020 (0.008) | -0.59 (-0.31) | 1.000 (0.000) | DEAD |
| V2 | 3.19 (3.38) | 24% (21%) | 0.17 (-0.56) | 0.55 (-1.90) | 0.31 (-4.54) | 0.016 (0.068) | 0.18 (-0.45) | 1.000 (0.000) | WATCH |
| V3 | 1.46 (1.54) | 34% (33%) | -2.14 (-1.09) | -3.13 (-1.69) | -2.85 (-7.39) | 0.877 (0.884) | -3.18 (-1.35) | 0.035 (0.000) | DEAD |
| V4 | 1.08 (1.12) | 34% (32%) | -1.84 (-1.12) | -1.98 (-1.26) | -1.95 (-5.79) | 0.720 (0.864) | -2.66 (-1.42) | 0.254 (0.000) | DEAD |
| M1 | 0.83 (0.85) | 39% (36%) | 6.34 (0.54) | 5.25 (0.46) | 3.68 (1.44) | 0.000 (0.000) | 9.45 (0.67) | 0.002 (0.448) | EDGE CANDIDATE |

Net points are after costs, one contract, in index points (NQ 1 point is 20 dollars, 2 dollars for MNQ). Chance score is the share of 1,000 random per trade direction placebos that did at least as well as the real result (low is good).

## Full detail, NQ (main)

| Var | Trades | Win | Avg win | Avg loss | Net/trade | Net/day | Total | PF | Max DD | t |
|---|---|---|---|---|---|---|---|---|---|---|
| X1 | 6874 | 32% | 54.3 | -26.9 | -0.65 | -1.89 | -4457 | 0.96 | -7037 | -1.00 |
| X2 | 7430 | 26% | 55.6 | -20.6 | -0.70 | -2.21 | -5212 | 0.95 | -7938 | -1.26 |
| X3 | 964 | 48% | 68.3 | -51.9 | 6.33 | 2.59 | 6100 | 1.24 | -2912 | 2.24 |
| X4 | 1286 | 38% | 63.3 | -31.2 | 4.97 | 2.72 | 6392 | 1.26 | -2246 | 2.49 |
| V1 | 13996 | 22% | 60.8 | -16.9 | -0.18 | -1.08 | -2548 | 0.99 | -6836 | -0.45 |
| V2 | 7518 | 24% | 57.9 | -18.1 | 0.17 | 0.55 | 1293 | 1.01 | -3603 | 0.31 |
| V3 | 3446 | 34% | 43.3 | -25.5 | -2.14 | -3.13 | -7365 | 0.87 | -7445 | -2.85 |
| V4 | 2533 | 34% | 48.5 | -27.9 | -1.84 | -1.98 | -4652 | 0.90 | -4688 | -1.95 |
| M1 | 1949 | 39% | 69.6 | -34.0 | 6.34 | 5.25 | 12363 | 1.31 | -1246 | 3.68 |
| C30 | 2168 | 39% | 65.9 | -33.6 | 5.62 | 5.18 | 12188 | 1.28 | -1202 | 3.55 |

| Var | Design 16 to 21 net/trade (t) | Holdout 22 to 26 net/trade (t) | Last 2y net/day | Long net/trade | Short net/trade | +1 min latency net/trade | Double cost net/trade |
|---|---|---|---|---|---|---|---|
| X1 | -0.76 (-1.42) | -0.51 (-0.40) | -8.73 | -0.72 | -0.58 | -0.70 | -1.76 |
| X2 | -0.39 (-0.77) | -1.06 (-1.01) | -11.51 | -0.66 | -0.74 | -0.88 | -1.81 |
| X3 | 6.58 (2.70) | 6.04 (1.13) | -1.21 | 6.10 | 6.56 | 5.21 | 5.22 |
| X4 | 5.52 (3.18) | 4.37 (1.17) | -1.48 | 6.15 | 3.88 | 3.85 | 3.86 |
| V1 | 0.17 (0.49) | -0.59 (-0.77) | -6.67 | 0.11 | -0.48 | -0.56 | -1.29 |
| V2 | 0.16 (0.36) | 0.18 (0.17) | -2.32 | 0.48 | -0.26 | -0.24 | -0.94 |
| V3 | -1.23 (-1.96) | -3.18 (-2.21) | -4.73 | -1.46 | -2.97 | -1.53 | -3.41 |
| V4 | -1.11 (-1.47) | -2.66 (-1.47) | -2.45 | -0.61 | -3.41 | -1.07 | -3.11 |
| M1 | 3.59 (2.63) | 9.45 (2.84) | 7.42 | 7.92 | 4.64 | n/a | 5.23 |
| C30 | 3.43 (2.88) | 8.12 (2.62) | 6.85 | 7.74 | 3.55 | n/a | 4.51 |

## Full detail, ES (replication)

| Var | Trades | Win | Avg win | Avg loss | Net/trade | Net/day | Total | PF | Max DD | t |
|---|---|---|---|---|---|---|---|---|---|---|
| X1 | 6866 | 32% | 12.8 | -6.6 | -0.49 | -1.44 | -3397 | 0.89 | -3404 | -3.21 |
| X2 | 7555 | 25% | 13.2 | -5.0 | -0.47 | -1.50 | -3556 | 0.88 | -3574 | -3.54 |
| X3 | 994 | 47% | 15.6 | -12.7 | 0.59 | 0.25 | 583 | 1.09 | -591 | 0.85 |
| X4 | 1331 | 36% | 15.2 | -7.4 | 0.66 | 0.37 | 881 | 1.14 | -501 | 1.41 |
| V1 | 14918 | 20% | 14.4 | -4.1 | -0.50 | -3.18 | -7515 | 0.85 | -7553 | -5.30 |
| V2 | 7994 | 21% | 13.6 | -4.4 | -0.56 | -1.90 | -4501 | 0.84 | -4529 | -4.54 |
| V3 | 3655 | 33% | 9.4 | -6.2 | -1.09 | -1.69 | -3990 | 0.74 | -4041 | -7.39 |
| V4 | 2652 | 32% | 10.3 | -6.6 | -1.12 | -1.26 | -2981 | 0.75 | -3047 | -5.79 |
| M1 | 2007 | 36% | 15.6 | -8.1 | 0.54 | 0.46 | 1087 | 1.10 | -652 | 1.44 |
| C30 | 2232 | 37% | 15.2 | -8.2 | 0.39 | 0.37 | 874 | 1.08 | -703 | 1.14 |

| Var | Design 16 to 21 net/trade (t) | Holdout 22 to 26 net/trade (t) | Last 2y net/day | Long net/trade | Short net/trade | +1 min latency net/trade | Double cost net/trade |
|---|---|---|---|---|---|---|---|
| X1 | -0.58 (-4.12) | -0.39 (-1.32) | -1.45 | -0.55 | -0.44 | -0.49 | -1.24 |
| X2 | -0.60 (-4.52) | -0.31 (-1.27) | -1.59 | -0.58 | -0.36 | -0.49 | -1.21 |
| X3 | -0.34 (-0.52) | 1.57 (1.27) | 0.65 | 0.54 | 0.63 | 0.39 | -0.16 |
| X4 | -0.17 (-0.42) | 1.59 (1.79) | 0.63 | 0.98 | 0.37 | 0.47 | -0.08 |
| V1 | -0.66 (-7.81) | -0.31 (-1.69) | -1.71 | -0.41 | -0.60 | -0.53 | -1.25 |
| V2 | -0.66 (-5.89) | -0.45 (-1.89) | -1.31 | -0.44 | -0.73 | -0.60 | -1.31 |
| V3 | -0.87 (-5.75) | -1.35 (-5.07) | -2.47 | -0.90 | -1.31 | -0.93 | -2.00 |
| V4 | -0.87 (-4.53) | -1.42 (-4.01) | -1.86 | -0.89 | -1.41 | -0.94 | -2.04 |
| M1 | 0.41 (1.20) | 0.67 (1.00) | -0.59 | 0.66 | 0.41 | n/a | -0.20 |
| C30 | 0.42 (1.34) | 0.36 (0.58) | -1.12 | 0.65 | 0.12 | n/a | -0.35 |

## M1 against unfiltered C30, paired on the same days

| Market | C30 net/day | M1 net/day | Paired diff per day | t (week) | Diff design | Diff holdout (t) | Trades kept / removed | Kept net/trade | Removed net/trade |
|---|---|---|---|---|---|---|---|---|---|
| NQ | 5.18 | 5.25 | 0.07 | 0.22 | -0.20 | 0.40 (0.70) | 1949 / 219 | 6.34 | -0.80 |
| ES | 0.37 | 0.46 | 0.09 | 0.89 | -0.05 | 0.25 (1.67) | 2007 / 225 | 0.54 | -0.95 |

(NQ C30 net per trade 5.62 full and 8.12 in the holdout reproduces the desk figure of 8.12 for 2022 onward.)

## Plain answer

Do VWAP and EMA crosses work? The fast ones do not. The 5 minute EMA 9/21 cross (X1, X2) and every VWAP rule (V1 to V4) lose or break even after costs on both markets. VWAP alone differs in nothing from the earlier result: the 165 killed variants stay dead, and the new V3 pullback is worse than flat (NQ minus 2.14 points a trade, t minus 2.85, and ES minus 1.09 with t minus 7.4, so it is reliably a loser, not just noise).

The one thing that is different from the earlier VWAP result is the slow cross. The 15 minute EMA 20/50 cross (X3, and X4 with the VWAP side filter) makes money on NQ: X4 plus 4.97 a trade, plus 2.72 a day, 0.55 trades a day, positive in the design period (plus 5.52) and the holdout (plus 4.37), survives double costs (plus 3.86) and a one minute delay (plus 3.85), and beats the random direction placebo (chance 0.002). Under the rule frozen before the run, X4 is an EDGE CANDIDATE and X3 a WATCH (Holm adjusted p 0.15). The word candidate needs care, see below.

## Verdict rule (frozen in spec.json)

EDGE CANDIDATE: NQ net per trade positive in design and holdout, Holm adjusted p below 0.10, chance score below 0.05, positive at double costs, and ES full and holdout positive. WATCH: NQ full and holdout positive and (raw p below 0.05 or chance below 0.05) but short of the above. Otherwise DEAD. By this rule V2 prints WATCH on the chance score alone (plus 0.17 a trade, t 0.31, negative at double costs). That is economically nothing, treat it as DEAD. M1 prints EDGE CANDIDATE only because it inherits the C30 edge, see the M1 section.

## Key findings

1. Fast EMA crosses are eaten by costs. X1 trades 2.9 times a day and wins 32%. The gross edge is about plus 0.46 points a trade against 1.11 points of cost. Adding the VWAP side filter (X2) does not rescue it (NQ minus 0.70, ES minus 0.47 with t minus 3.5). ES loses with statistical weight.
2. VWAP rules are dead again. V1 (cross) minus 0.18, V2 (cross with 15 minute trend) plus 0.17, V3 pullback minus 2.14, V4 morning pullback minus 1.84, all NQ. Nothing survives double costs. The V3 stop and target path lost on both markets in design and holdout.
3. The 15 minute 20/50 cross is a trend follower of the same kind as the noise breakout. It wins about 38 to 48% of the time with winners about twice the size of losers and earns from a few big trend days. Its daily results correlate 0.31 (X3) and 0.38 (X4) with the noise breakout. So it is not a new independent source, it is closer to a second view of the same trend day edge.
4. X4 is fragile, so treat the candidate label as weak. NQ total plus 6,392 points, but 2020 to 2022 made plus 7,261 and every other year together lost 869. The last 2 years are negative (minus 1.48 a day, 2026 minus 1,600 points). Holdout t is only 1.17 and the full sample t is 2.49 after Holm over 9 tests. ES is positive but small (plus 0.66 a trade, holdout plus 1.59) and goes slightly negative at double costs (minus 0.08), with ES design negative. Only 1,286 trades in ten years.

## M1, noise breakout with a 5 minute EMA side filter

The filter does nothing useful. Paired against unfiltered C30 on the same days, NQ gains plus 0.07 points a day (t 0.22, 5.18 to 5.25 a day), ES gains plus 0.09 (t 0.89). The filter removes 219 of 2,168 NQ trades, which averaged minus 0.80 each, so it cuts a few losers but also costs a few winners, and the design period diff is slightly negative (minus 0.20). Keep C30 as it is. The M1 verdict of EDGE CANDIDATE is the C30 edge, not the filter.

## Choices and limits

All choices are in spec.json and were fixed before results. EMAs run continuously across sessions on regular hours bars (so the 15 minute EMA 50 is warm at 09:45), crosses count only between two bars of the same session. The placebo flips the sign of gross points per trade with the same timing, which is a rough control for the V3 stop and target rules. The t statistic uses weekly sums of daily net points over all valid days. Fills assume the next 1 minute open, a stop that gaps fills at the open, a stop and target in the same bar counts as the stop. Data note: the ext file overlaps the full file on 24 July 2026 and was used only after the full file ends. The NQ C30 result reproduces the desk figure (holdout plus 8.12 a trade).

## Files

spec.json, run_r29.py, build_report.py, prose.md, run.log, results_NQ.json, results_ES.json, cum_NQ.csv, cum_ES.csv, example_day_NQ.png (EMA9, EMA21, VWAP, X2 and V3 entries and exits on 6 Oct 2026), cum_net_NQ.png (cumulative net points for all NQ variants).
