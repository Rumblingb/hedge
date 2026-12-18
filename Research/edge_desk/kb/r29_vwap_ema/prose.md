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
