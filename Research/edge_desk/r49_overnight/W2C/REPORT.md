# W2C: NQ 1 minute microstructure, 2016 to 2026

spec_W2C.json sha256: f8001bbf714f6f1e026b028ea4476dbd4250feed8976da5ebd7209042ed9538f (printed and fixed before any run)

## Setup
- 59 pre-registered variants, 5 families. RTH (09:30 to 16:00 NY, 14:30 to 21:00 UK) and London (03:00 to 09:25 NY, 08:00 to 14:25 UK). F3 round numbers RTH only. Total 220 rows (variant, session, fill model).
- Fit 2016 to 2021 only. Holdout 2022 onward. Last 2 years shown separately.
- MARKET model: market entry (0.25 slip), 0.305 a side, stops pay 0.25 slip plus 1 extra tick. For F2 and F3 break, the entry is a stop order with slip.
- LIMIT model: limit entry, commission only, no fill unless later bars trade at least 1 tick through the price. Targets also need a 1 tick through in both models. Time stop exits are market and still pay 0.25 slip in both models. If a stop and target are hit in one bar, stop wins.
- One position at a time per variant and model. All results in NQ points per 1 contract; Sharpe is on daily P&L over all session days, annualised.
- No volume in the data, so "VWAP" in F4 is an equal weighted typical price average from session start. Treat F4 as a mean reversion test, not a true VWAP test.

## Result: nothing survives
- Best holdout Sharpe of all 220 rows is 0.35. Zero rows have holdout Sharpe above 1. Only 20 of 220 have a positive holdout mean per trade.
- Mean holdout net per trade across variants: MARKET -1.7 points, LIMIT -3.6 points. The LIMIT average is worse because of adverse selection (below), not better.
- Deflated Sharpe on holdout is 0.0 for the top 5, and Holm adjusted p is 1.0 for every row. Expected best Sharpe from 220 trials by luck alone is above what any row achieved.

## Top 5 by fit Sharpe (fit trades at least 200)
| variant | sess | model | fit trades | fit Sh | hold trades/yr | hold mean/trade | hold Sh | last 2y mean | last 2y Sh | DSR | Holm p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F2 continuation k6 T5 | LON | MARKET | 211 | 0.25 | 46 | +2.31 | 0.34 | +2.83 | 0.36 | 0.0 | 1.0 |
| F2 continuation k4 T10 | RTH | LIMIT | 325 | 0.13 | 59 | -0.91 | -0.13 | +2.32 | 0.27 | 0.0 | 1.0 |
| F2 continuation k6 T3 | LON | MARKET | 211 | -0.01 | 46 | +0.52 | 0.08 | +1.52 | 0.19 | 0.0 | 1.0 |
| F5 run 9 continue T5 | RTH | LIMIT | 431 | -0.09 | 116 | -2.71 | -1.04 | -4.43 | -1.35 | 0.0 | 1.0 |
| F5 run 9 continue T5 | RTH | MARKET | 452 | -0.15 | 120 | -2.69 | -1.06 | -4.03 | -1.26 | 0.0 | 1.0 |

The fit period had almost no positive Sharpe either, so the top 5 is just the least bad. Only the F2 London k6 cluster is positive in fit, holdout and the last 2 years (MARKET 0.25 / 0.34 / 0.36, LIMIT 0.38 / 0.35 / 0.43 at T5). It is about 46 trades a year, roughly 2 to 3 points a trade, Sharpe near 0.35: positive but far too thin, small sample (about 200 fit trades) and it did not hold at T10 or T3 in fit.

## Best holdout row per family
- F1 shock fade: best RTH k6 mid target T5 MARKET, Sh 0.27, 22 trades/yr, +2.36. Median variant -2.3 per trade. Fit Sharpe of that variant was -0.52, so it is a holdout fluke.
- F2 shock continuation: only family with a real hint, London k6 as above. k3 and k4 are negative in fit under MARKET (mean -1 to -1.7 per trade).
- F3 round numbers: every variant negative, best hold Sh -2.57. Median -6 per trade.
- F4 equal weight VWAP z: thousands of trades a year, all negative, best hold Sh -3.98. Costs dominate the tiny reversion.
- F5 bar runs: best fade n9 T5 MARKET, Sh -0.00 (about 120 trades/yr, mean -0.01). Continuation after 9 bars loses 2.7 a trade.

## How much depends on the LIMIT fill rule
- Where there is any hint (F2 London k6), LIMIT gives roughly +0.1 to +0.15 points a trade over MARKET (hold +2.46 vs +2.31 at T5). That is the entire fill model benefit; the edge itself is not created by it.
- Across all variants LIMIT is worse than MARKET on average (-3.6 vs -1.7), driven by F4 (limit fades filled only into trending moves) and F3.
- Share of limit orders filled (mean by family): F1 49%, F2 52%, F3 94%, F4 98%, F5 94%. F1 and F2 are the only families where the through rule removes many signals.
- Adverse selection, average move after a fill vs after an unfilled signal (points, in trade direction, over the time stop horizon, mean across variants):
  - F1 filled -1.5, unfilled +19.5. The orders that fill are the ones where the shock keeps running; the ones that do not fill are where the reversal worked. This is the textbook trap: the fade edge sits exactly in fills you do not get. The unfilled mean is heavy tailed, treat the size as indicative only.
  - F2 filled +1.3, unfilled -20.3. Mirror image: continuation fills when it works.
  - F3 -0.2 vs -2.9, F4 -24 vs +1.3 (equal weight VWAP, deep z fills catch falling knives), F5 -0.4 vs +6.7.

## Placebo (top 5, holdout)
25 reps of random bars with random side, same exits. Placebo mean per trade was -1.1 to -2.4, below every real row, so placebo p is 0.0 to 1.0 depending on the row. This null is weak: random bars on this geometry simply lose costs, and it does not condition on a shock. It is reported, but the Holm and DSR results are the binding tests and they reject everything.

## Verdict
- No Sharpe above 3 here at retail costs. Nothing near it: the maximum of 220 rows is 0.35 and nothing survives multiple testing correction.
- High trade count families (F3, F4, F5) lose roughly the round trip cost (1.1 points market, 0.6 limit plus time stop slip) or more per trade. 1 minute NQ moves are too small relative to a 1 to 2 point cost.
- The only lead is F2 shock continuation on the London session at k at least 6, about 46 trades a year, Sharpe about 0.35. Worth a separate check with more thresholds and the London news calendar, but not tradable on its own and not a Sharpe 3 source.
- Limits: no volume so no real VWAP; fills use bar OHLC with a conservative through rule, no queue model; first bar of entry stop check is conservative; one position at a time; session DST edge weeks use NY clock.

Files: results.csv (220 rows), spec_W2C.json, run.py, run.log.
