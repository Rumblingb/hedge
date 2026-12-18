# r30 new strategy families on NQ and ES (research only, no orders)

Date 6 Nov 2026. Spec frozen before any run: spec.json, sha256 32a775fb4bf4ce47a26e24bde9e222652960eab7dda45be0bb2f1c0c7ab828dd. No variant was added after results. Holm count: 15 variants a market (F1a, F1b, F2a, F2b, F3a, F3b, F4, F5a, F5b, F6a, F6b, F7, F8a, F8b, F9). F10 is a portfolio and is not in the count. Data: NQ.F and ES.F 1 minute bars with volume, 2016 to 9 Oct 2026 (full plus ext), universe 2354 NQ sessions (1261 design 2016 to 2021, 1093 holdout 2022 to 2026), same filters as r29 and noise_stop05. Costs per side NQ 0.25 + 0.305, ES 0.25 + 0.122, plus 1 tick on stop exits. All "net a day" numbers are in points for one contract, averaged over every session including days with no trade.

## Answer in short

* Target is 40 to 50 NQ points a day. The best new family result is F9 (early trend day classifier) at +1.61 points a day on NQ. That is about one thirtieth of the target. The noise breakout C30 earns +5.18 a day over the full period and +7.52 in the holdout.
* Edge candidates by the frozen rule: none. Watch: F9. The other 14 variants are dead.
* Nothing passes Holm. The lowest Holm adjusted p among the positive variants is 0.97.
* 40 to 50 points a day is mostly a sizing question, not an edge question. See the sizing section.

## Verdict table, NQ with ES in brackets

| Variant | Trades a day | Win rate | Net per trade | NET PTS PER DAY | Share of days at least +40 | t (week) | Chance score | Holdout net a day | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| F1a | 0.22 [0.23] | 54% [54%] | -5.95 [-0.78] | -1.33 [-0.18] | 4.0% [0.4%] | -1.99 [-1.08] | 0.910 [0.463] | -1.41 [-0.19] | DEAD |
| F1b | 0.32 [0.31] | 53% [52%] | +2.66 [-0.81] | +0.86 [-0.26] | 8.2% [0.7%] | +1.09 [-1.22] | 0.082 [0.501] | +3.47 [-0.37] | DEAD |
| F2a | 0.91 [0.94] | 48% [46%] | +0.78 [-0.12] | +0.71 [-0.11] | 24.1% [1.7%] | +0.46 [-0.35] | 0.116 [0.022] | +0.45 [+0.39] | DEAD |
| F2b | 0.34 [0.36] | 46% [46%] | +0.55 [+0.13] | +0.19 [+0.05] | 8.2% [0.1%] | +0.27 [+0.32] | 0.186 [0.005] | +0.25 [+0.28] | DEAD |
| F3a | 0.48 [0.50] | 51% [49%] | -0.03 [-1.12] | -0.01 [-0.56] | 12.4% [0.5%] | -0.02 [-2.33] | 0.246 [0.713] | -0.85 [-0.70] | DEAD |
| F3b | 0.24 [0.22] | 49% [46%] | -0.11 [-1.54] | -0.03 [-0.33] | 5.9% [0.1%] | -0.05 [-2.37] | 0.329 [0.845] | +0.45 [-0.50] | DEAD |
| F4 | 0.35 [0.35] | 50% [50%] | -2.69 [-1.11] | -0.94 [-0.39] | 3.1% [0.3%] | -1.94 [-1.99] | 0.302 [0.318] | -0.45 [-0.18] | DEAD |
| F5a | 0.99 [0.97] | 47% [46%] | -0.36 [-0.32] | -0.35 [-0.31] | 9.9% [0.8%] | -0.41 [-1.39] | 0.202 [0.032] | -0.73 [-0.43] | DEAD |
| F5b | 0.54 [0.54] | 49% [46%] | +1.50 [-0.00] | +0.82 [-0.00] | 6.8% [0.7%] | +1.11 [-0.00] | 0.038 [0.019] | +0.87 [+0.09] | DEAD |
| F6a | 0.42 [0.41] | 48% [46%] | +0.06 [-0.65] | +0.02 [-0.26] | 7.1% [0.5%] | +0.03 [-1.25] | 0.236 [0.407] | +0.11 [-0.40] | DEAD |
| F6b | 0.42 [0.41] | 49% [47%] | -2.28 [-0.84] | -0.95 [-0.34] | 6.9% [0.4%] | -1.16 [-1.62] | 0.764 [0.593] | -1.04 [-0.24] | DEAD |
| F7 | 0.03 [0.03] | 15% [25%] | -3.30 [-1.12] | -0.09 [-0.03] | 0.1% [0.0%] | -0.92 [-1.26] | 0.721 [0.563] | +0.06 [+0.01] | DEAD |
| F8a | 23.12 [23.10] | 46% [42%] | -1.26 [-0.78] | -29.16 [-18.05] | 20.5% [3.0%] | -10.95 [-30.21] | 0.896 [0.906] | -34.79 [-19.41] | DEAD |
| F8b | 1.24 [1.24] | 48% [44%] | -1.20 [-0.79] | -1.48 [-0.98] | 8.1% [0.4%] | -1.70 [-5.16] | 0.538 [0.609] | -2.20 [-1.05] | DEAD |
| F9 | 0.13 [0.11] | 56% [51%] | +12.84 [+1.20] | +1.61 [+0.13] | 5.1% [1.0%] | +1.75 [+0.63] | 0.026 [0.125] | +1.96 [+0.24] | WATCH |
| C30 | 0.92 [0.94] | 39% [37%] | +5.62 [+0.39] | +5.18 [+0.37] | 14.1% [2.6%] | +3.55 [+1.14] | 0.000 [0.001] | +7.52 [+0.36] | reference, the working edge |

Chance score is the share of 1,000 random direction flips (each trade's gross sign flipped, costs kept) that did at least as well as the real result; below 0.05 is good. Verdict rules (frozen): EDGE CANDIDATE needs net a day above zero in full, design, holdout and last 2 years, weekly t at least 2.0, Holm p below 0.10, double cost still positive, chance score at most 0.05 and ES holdout positive. WATCH needs design and holdout both positive and weekly t at least 1.65. Everything else is DEAD. F4 in brackets is the same trade scaled to ES points, so it is not an independent replication.

## Full detail, NQ

| NQ | Avg win | Avg loss | Total | PF | Max DD (daily) | Share at most -40 | Design a day | Holdout a day | Last 2y a day | Long a day | Short a day | +1 min a day | Double cost a day | Holm p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1a | 39.0 | -58.5 | -3123 | 0.78 | -3175 | 4.8% | -1.26 | -1.41 | -1.39 | -0.76 | -0.57 | -1.29 | -1.58 | 0.645 |
| F1b | 52.9 | -54.9 | 2027 | 1.10 | -2228 | 7.1% | -1.40 | +3.47 | +5.33 | -0.03 | +0.90 | +0.75 | +0.48 | 1.000 |
| F2a | 60.9 | -54.9 | 1668 | 1.03 | -3066 | 25.8% | +0.94 | +0.45 | -1.74 | +1.11 | -0.40 | +0.02 | -0.40 | 1.000 |
| F2b | 49.4 | -41.2 | 445 | 1.02 | -1635 | 8.8% | +0.13 | +0.25 | -1.44 | +0.37 | -0.19 | -0.02 | -0.23 | 1.000 |
| F3a | 50.3 | -52.0 | -32 | 1.00 | -2529 | 12.1% | +0.71 | -0.85 | +1.01 | -0.42 | +0.40 | -0.53 | -0.59 | 1.000 |
| F3b | 47.6 | -46.6 | -63 | 1.00 | -1559 | 6.0% | -0.44 | +0.45 | +1.48 | +0.02 | -0.05 | -0.33 | -0.32 | 1.000 |
| F4 | 23.0 | -28.6 | -2219 | 0.81 | -2767 | 3.9% | -1.37 | -0.45 | +0.01 | -0.95 | +0.00 | -1.00 | -2.14 | 0.686 |
| F5a | 28.1 | -25.3 | -830 | 0.97 | -3317 | 10.0% | -0.02 | -0.73 | -2.83 | -0.26 | -0.09 | -0.14 | -1.45 | 1.000 |
| F5b | 32.2 | -28.1 | 1919 | 1.11 | -1886 | 5.9% | +0.77 | +0.87 | -0.62 | +0.44 | +0.38 | +0.96 | +0.21 | 1.000 |
| F6a | 40.0 | -36.9 | 57 | 1.00 | -1473 | 7.3% | -0.05 | +0.11 | +0.07 | +0.11 | -0.08 | -0.23 | -0.44 | 1.000 |
| F6b | 36.6 | -40.0 | -2243 | 0.89 | -2886 | 7.7% | -0.88 | -1.04 | -0.99 | -0.42 | -0.53 | -0.70 | -1.42 | 1.000 |
| F7 | 44.3 | -11.4 | -205 | 0.66 | -385 | 0.0% | -0.22 | +0.06 | +0.14 | +0.03 | -0.12 | -0.04 | -0.12 | 1.000 |
| F8a | 17.7 | -17.3 | -68650 | 0.87 | -68817 | 40.4% | -24.29 | -34.79 | -45.14 | -13.58 | -15.59 | -29.92 | -54.82 | 0.000 |
| F8b | 26.0 | -26.2 | -3489 | 0.91 | -4407 | 8.9% | -0.86 | -2.20 | -4.38 | -0.06 | -1.42 | -1.59 | -2.86 | 0.981 |
| F9 | 94.5 | -92.2 | 3787 | 1.32 | -1098 | 3.7% | +1.31 | +1.96 | +1.50 | +0.34 | +1.27 | +1.57 | +1.46 | 0.969 |
| C30 | 65.9 | -33.6 | 12188 | 1.28 | -1183 | 12.2% | +3.15 | +7.52 | +6.85 | +3.53 | +1.65 | +nan | +4.16 | nan |

## Full detail, ES replication

| ES | Avg win | Avg loss | Total | PF | Max DD (daily) | Share at most -40 | Design a day | Holdout a day | Last 2y a day | Long a day | Short a day | +1 min a day | Double cost a day | Holm p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1a | 9.8 | -13.4 | -424 | 0.87 | -596 | 0.7% | -0.17 | -0.19 | +0.12 | -0.26 | +0.08 | -0.14 | -0.36 | 1.000 |
| F1b | 11.8 | -14.7 | -605 | 0.88 | -709 | 1.0% | -0.16 | -0.37 | -0.18 | -0.38 | +0.12 | -0.18 | -0.51 | 1.000 |
| F2a | 13.9 | -12.2 | -270 | 0.98 | -1036 | 0.9% | -0.55 | +0.39 | +0.53 | +0.17 | -0.29 | -0.20 | -0.91 | 1.000 |
| F2b | 10.6 | -8.9 | 114 | 1.03 | -350 | 0.0% | -0.15 | +0.28 | -0.22 | +0.16 | -0.11 | +0.03 | -0.26 | 1.000 |
| F3a | 13.4 | -15.3 | -1317 | 0.85 | -1466 | 0.6% | -0.43 | -0.70 | -0.51 | -0.29 | -0.26 | -0.61 | -0.97 | 0.236 |
| F3b | 12.6 | -13.8 | -785 | 0.79 | -866 | 0.1% | -0.19 | -0.50 | -0.53 | -0.08 | -0.25 | -0.35 | -0.52 | 0.233 |
| F4 | 9.2 | -11.4 | -913 | 0.81 | -1132 | 1.0% | -0.56 | -0.18 | +0.00 | -0.38 | -0.00 | -0.41 | -0.86 | 0.507 |
| F5a | 7.4 | -6.9 | -745 | 0.91 | -900 | 0.4% | -0.22 | -0.43 | -1.13 | -0.27 | -0.04 | -0.26 | -1.04 | 1.000 |
| F5b | 8.5 | -7.4 | -2 | 1.00 | -428 | 0.3% | -0.08 | +0.09 | -0.77 | -0.04 | +0.04 | +0.04 | -0.40 | 1.000 |
| F6a | 9.6 | -9.3 | -624 | 0.87 | -840 | 0.4% | -0.15 | -0.40 | -0.37 | -0.21 | -0.05 | -0.26 | -0.57 | 1.000 |
| F6b | 9.0 | -9.7 | -809 | 0.84 | -868 | 0.5% | -0.43 | -0.24 | -0.27 | -0.27 | -0.07 | -0.34 | -0.64 | 1.000 |
| F7 | 7.6 | -4.0 | -68 | 0.63 | -99 | 0.0% | -0.07 | +0.01 | +0.03 | -0.00 | -0.02 | -0.02 | -0.05 | 1.000 |
| F8a | 3.9 | -4.1 | -42729 | 0.67 | -42750 | 15.1% | -16.88 | -19.41 | -21.89 | -8.75 | -9.31 | -18.04 | -35.24 | 0.000 |
| F8b | 5.6 | -5.9 | -2311 | 0.76 | -2381 | 0.5% | -0.92 | -1.05 | -1.53 | -0.26 | -0.71 | -0.98 | -1.90 | 0.000 |
| F9 | 23.2 | -21.7 | 300 | 1.11 | -298 | 0.6% | +0.03 | +0.24 | +0.01 | -0.04 | +0.17 | +0.11 | +0.04 | 1.000 |
| C30 | 15.2 | -8.2 | 874 | 1.08 | -703 | 1.5% | +0.38 | +0.36 | -1.12 | +0.31 | +0.06 | +nan | -0.33 | nan |

## F8 cross asset lead

No rates or dollar series exist in cache/lse. The only cross asset series are GC.F (gold) and SI.F (silver), so F8 uses GC.F. The GC 15 minute return does not predict the next 15 minutes of NQ. Design period gross correlation +0.0096 (weekly t of the signed gross +1.27), holdout correlation -0.0029 (t -0.33). The fitted sign was positive, so the rule followed gold. The rule trades 23 times a day and costs alone are about 25 points a day, so F8a loses 29.2 points a day. With the 2 standard deviation filter (F8b, 1.2 trades a day) it still loses. ES shows the same picture. The very small Holm p for F8a and F8b is the p of a significant loss, not a gain.

## F10 portfolio

Components chosen on the design period only (positive net a day 2016 to 2021): F2a, F2b, F3a, F5b, F9, plus C30 always. ES chose F9. Equal risk weights: F2a 0.64, F2b 1.44, F3a 1.01, F5b 1.15, F9 0.99, C30 0.63.

NQ

| Portfolio | Full a day | Design a day | Holdout a day | Last 2y a day | t (full) | Share +40 | Share -40 | Max DD |
|---|---|---|---|---|---|---|---|---|
| Plain sum, selected families plus C30 | +8.49 | +7.00 | +10.20 | +5.55 | +2.62 | 31.2% | 33.6% | -4462 |
| Equal risk weights, selected plus C30 | +6.51 | +5.67 | +7.49 | +2.93 | +2.46 | 29.6% | 30.5% | -3505 |
| Selected families only, no C30 | +3.31 | +3.85 | +2.68 | -1.30 | +1.34 | 29.4% | 30.8% | -4075 |
| C30 alone | +5.18 | +3.15 | +7.52 | +6.85 | +3.55 | 14.1% | 12.2% | -1183 |

ES

| Portfolio | Full a day | Design a day | Holdout a day | Last 2y a day | t (full) | Share +40 | Share -40 | Max DD |
|---|---|---|---|---|---|---|---|---|
| Plain sum, selected families plus C30 | +0.50 | +0.41 | +0.60 | -1.10 | +1.22 | 3.6% | 2.4% | -895 |
| Equal risk weights, selected plus C30 | +0.46 | +0.34 | +0.61 | -0.87 | +1.16 | 3.4% | 2.4% | -817 |
| Selected families only, no C30 | +0.13 | +0.03 | +0.24 | +0.01 | +0.63 | 1.0% | 0.6% | -298 |
| C30 alone | +0.37 | +0.38 | +0.36 | -1.12 | +1.14 | 2.6% | 1.5% | -703 |

Reading it: the plain portfolio shows +8.49 a day over the full period and +10.20 in the holdout, but C30 alone earns +7.52 in the holdout, and the selected new families on their own earn +2.68 in the holdout and -1.30 over the last 2 years with a weekly t of only +1.34 in full. The new families add little real value to C30 and add a lot of day to day swing (share of days at or below minus 40 rises from 12% to 34%). Selection used the design period, so these holdout numbers are fair, but five of fifteen variants passing a positive design mean is what chance gives.

## Sizing: 40 to 50 points a day as a sizing question

Dollar facts: one NQ point is $20, one MNQ point is $2. 40 to 50 NQ points is $800 to $1,000 a day.

Points a day needed per MNQ, to make 40 to 50 NQ points ($800 to $1,000):

| MNQ contracts | MNQ points a day each needed |
|---|---|
| 1 | 400 to 500 |
| 5 | 80 to 100 |
| 10 (one NQ) | 40 to 50 |
| 20 | 20 to 25 |
| 50 | 8 to 10 |
| 60 to 70 | about 6 to 8 |

So with the noise breakout's edge (C30 holdout 7.5 NQ points a day per NQ contract), the target needs 5.3 to 6.6 NQ contracts, that is 53 to 66 MNQ, every day.

What C30 delivers at $300 risk a trade in MNQ (risk unit = 0.5 band widths plus one tick, the H2 stop distance; C30 itself has no hard stop, so this is a nominal risk unit): median 5 MNQ a trade, average 8.3. That delivers 21.8 MNQ points a day, which is 2.18 NQ points equivalent, or $44 a day over the full period (holdout $43 a day, 2.13 NQ points equivalent). H2 (with the stop, same sizing, stop tick included) gives 1.93 NQ points equivalent, $39 a day (holdout $43). The median risk for one MNQ is $56 a trade (holdout $87), so a $300 budget buys about 3.4 MNQ in the holdout. A day of 40 NQ points equivalent happens on 9% of days at this size.

To actually average 40 to 50 NQ points a day with C30 you would hold 5.3 to 6.6 NQ contracts; risk a trade would then be about $4,641 to $5,801 (median band risk, holdout). C30's worst day on one contract was -345 points and its max drawdown -1183 points over the full period (the worst holdout day was -345), so at that size the worst day would be about -2,296 NQ points and the drawdown -7,868 points, around $157,358. The target is reachable on paper as a size question, but only by taking risk that is about 15 to 19 times the $300 plan. The edge itself (5 to 8 points a day) is unchanged by size.

## Key findings

1. No new family reaches the target and none passes Holm. F9 (trend day classifier by 10:30) is the only WATCH: +12.84 points a trade over 295 trades (about 13 per 100 days), design +1.31 and holdout +1.96 a day, chance score 0.026, but weekly t +1.75, Holm 0.97, and ES shows only +0.13 a day. Too few trades to trust.
2. Mean reversion families lose. Market Profile 80 percent rule (F1a), the NQ versus ES z score (F4), gap fill (F3) and the lunch fade (F6a) are flat or negative after costs; F6b (follow the morning trend) is also negative. F1b looks good in the holdout (+3.47 a day) but lost -1.40 a day in the design period, which is a regime flip, not an edge, and ES does not agree.
3. The 15:00 to 15:30 lead from r27 does not hold. F5a is -0.35 a day (holdout -0.73). The filtered F5b is positive (+0.82 a day, chance score 0.038) but weekly t is only +1.11 and ES shows zero, so it stays DEAD under the frozen rule. It is a thin lead at best.
4. The cross asset lead from gold is nothing (correlation near zero), and initial balance extension (F2) and the opening reversal (F7, 62 trades) do not clear costs reliably. The noise breakout stays the working edge: C30 +7.52 a day in the holdout, weekly t +3.55 over the full period, but on ES the same rule earns only +0.37 ES points a day (about $18 a day on one ES), so the edge is much weaker outside NQ.

## Method notes and limits

* Signals use completed bars, entries at the next 1 minute open, flat at the 15:55 open except F5 (exit at the 15:59 close, not shifted by the latency test), F6 (13:30 open), F7 (10:30 open), F8 (15 minutes later).
* If a stop and a target are both touched in one 1 minute bar the stop is taken. Stops fill at the stop price or the open if the bar opens through it, plus one extra tick of cost.
* Placebo flips the sign of each trade gross and keeps costs, so it tests direction only. For stop and target families this is an approximation.
* Weekly t uses weekly sums of daily net points. Holm uses the two sided p of that t, so a significant loss gets a small p as well.
* Latency +1 minute shifts entries and time exits one 1 minute bar later; resting stops and targets are not shifted.
* F1 value area uses typical price per 1 minute bar in 1 point bins, a volume at price proxy, not tick data.
* F4 is a dollar neutral NQ against ES trade sized in MNQ against MES, net in NQ points per NQ equivalent unit. It is one trade, so ES is a rescaling of the same result.
* C30 sizing for ES is not reported; the sizing section is NQ only.
* Files here: spec.json, run_r30.py, build_report.py, results_NQ.json, results_ES.json, cum_NQ.csv, cum_ES.csv, daily_NQ.csv, daily_ES.csv, cum_net_NQ.png, daily_dist_best_vs_C30.png, run.log.
