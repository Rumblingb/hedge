# Entry and exit timing review

Generated 2026-12-05 09:00 UK by python3 -m algo.timing_review (weekly blackbox phase). Report only: no live rule is changed.

Rules reviewed: the scoreboard's MAKING MONEY rules that are in the book: IBS_MULTI, IBS_QQQ, TURN_OF_MONTH.

Not reviewed (open based or overnight fills, so a close versus next open question does not apply): IBS_MULTI.

Frozen alternatives (decided before looking): entry at the close (live) or the next open; exit by the live rule, a 5 session time exit, a 3 ATR chandelier trailing stop (at most 20 sessions), or signal reversal (first close above the 5 day average, at most 20 sessions). Same costs and slippage as the live shadow book for every variant. The first 70 percent of each rule's sessions picks the variant with the best Sharpe; only that pick and the live rule are scored on the last 30 percent. A winner needs a better out of sample Sharpe AND a paired per trade improvement of t 1.65 or more. With about seven alternatives tried per rule, treat any flag as a lead for a pre registered test.

## IBS_QQQ (QQQ)

Sessions from 1999-03-23; split at 2018-08-10 (70 percent before, 30 percent after). Replica check: the live variant's daily marks correlate 1.000 with the scoreboard's true marks (total return gap 0.0%).

First 70 percent, all variants:

| Entry + exit | Sharpe | Mean bp per trade | Trades | Hit rate | Max DD |
|---|---|---|---|---|---|
| close + sma5 (CHOSEN) | 0.76 | 118.8 | 201 | 76% | -25.4% |
| next_open + sma5 | 0.76 | 115.1 | 201 | 77% | -25.4% |
| close + live (live) | 0.69 | 92.4 | 201 | 74% | -19.5% |
| next_open + live | 0.68 | 88.7 | 201 | 74% | -19.5% |
| close + time5 | 0.58 | 90.5 | 201 | 60% | -33.6% |
| next_open + time5 | 0.57 | 86.8 | 201 | 62% | -28.3% |
| close + atr3 | 0.26 | 86.5 | 201 | 59% | -94.7% |
| next_open + atr3 | 0.25 | 82.8 | 201 | 59% | -93.8% |

Last 30 percent (the chosen variant and live only):

| Variant | Sharpe | Mean bp per trade | Trades | Hit rate | Max DD |
|---|---|---|---|---|---|
| live (close + live) | 0.92 | 102.8 | 79 | 78% | -10.7% |
| chosen (close + sma5) | 0.68 | 97.2 | 79 | 72% | -17.1% |

Result: **does not confirm out of sample**. Paired per trade improvement -5.6 bp over 79 trades, t -0.5. Live rule NOT changed.

## TURN_OF_MONTH (SPY)

Sessions from 1993-11-30; split at 2017-01-05 (70 percent before, 30 percent after). Replica check: the live variant's daily marks correlate 1.000 with the scoreboard's true marks (total return gap 0.0%).

First 70 percent, all variants:

| Entry + exit | Sharpe | Mean bp per trade | Trades | Hit rate | Max DD |
|---|---|---|---|---|---|
| close + time5 (CHOSEN) | 0.86 | 58.7 | 210 | 65% | -14.9% |
| close + sma5 | 0.84 | 44.4 | 210 | 72% | -15.8% |
| close + live (live) | 0.76 | 39.4 | 210 | 64% | -8.7% |
| close + atr3 | 0.63 | 75.7 | 210 | 61% | -19.3% |
| next_open + time5 | 0.62 | 40.3 | 210 | 61% | -17.4% |
| next_open + sma5 | 0.53 | 26.1 | 210 | 66% | -17.2% |
| next_open + atr3 | 0.49 | 57.3 | 210 | 61% | -21.3% |
| next_open + live | 0.44 | 21.1 | 210 | 59% | -8.8% |

Last 30 percent (the chosen variant and live only):

| Variant | Sharpe | Mean bp per trade | Trades | Hit rate | Max DD |
|---|---|---|---|---|---|
| live (close + live) | 0.41 | 21.3 | 99 | 60% | -12.5% |
| chosen (close + time5) | 0.58 | 38.2 | 98 | 63% | -10.5% |

Result: **does not confirm out of sample**. Paired per trade improvement 17.5 bp over 98 trades, t 1.5. Live rule NOT changed.

