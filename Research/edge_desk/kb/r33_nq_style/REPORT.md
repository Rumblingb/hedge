# NQ style study: Asia, open, close, lower highs, invalidation exits
Spec sha256: c7972cd996b3206bae8dbae042abbed59fccdee0c772ae5f08203f326dc31ec5 (spec.json, 34 variants, never changed after the first results)
Data: NQ 1 minute, 2016-05-29 to 2026-12-10 (New York time), 2647 Asia sessions, 2682 open windows, 2600 close windows. 36 evening sessions dropped for contract roll jumps. Costs: 0.555 pts per side, plus 0.25 on stop exits. All numbers are NQ points per trade after costs. One contract, price only, research only.
Gates for EDGE: mean above zero with clustered t above 2, Holm p below 0.05 across all 34 variants, positive in 2016 to 2021, 2022 on, and the last two years.

## A1 Asia descriptive: does price move away and come back to the open?
By final size of the biggest move away from the Asia open (as a multiple of the 14 day average), chance price touches the open again AFTER that peak:
| bucket | sessions | back by 03:00 | back by 09:30 |
|:--|:--|:--|:--|
| <0.5x | 407 | 65% | 87% |
| 0.5-1x | 1181 | 34% | 70% |
| 1-1.5x | 574 | 17% | 50% |
| >1.5x | 485 | 8% | 32% |

Once the move first reaches a size, chance of a return to the open (events, no hindsight):
| reached | sessions | back by 03:00 | back by 09:30 | median bars left |
|:--|:--|:--|:--|:--|
| 0.5x | 2240 | 39% | 65% | 83 |
| 1.0x | 1059 | 16% | 44% | 64 |
| 1.5x | 485 | 10% | 33% | 57 |

Fair test against a random anchor. Same 6 hour horizon, real Asia open vs a random bar in the first 3 hours used as the "open" (5 draws per session). Chance of touching the anchor after the peak:
| bucket | real n | real back | random n | random back |
|:--|:--|:--|:--|:--|
| <0.5x | 789 | 56% | 4155 | 56% |
| 0.5-1x | 1340 | 29% | 5584 | 29% |
| 1-1.5x | 524 | 12% | 2013 | 12% |
| >1.5x | 364 | 7% | 1113 | 5% |
In plain words: overall price gets back to the Asia open after its peak 31% of the time inside 6 hours, versus 33% for a random anchor. The Asia open is not special; any level in this range bound session gets revisited about as often.

## B1 First 5 and 10 minutes after 09:30
| window | days | mean abs move | continues to 10:30 | continues to 16:00 | high holds to 10:30 | low holds to 10:30 |
|:--|:--|:--|:--|:--|:--|:--|
| 5 min | 2589 | 23.7 | 51% | 52% | 25% | 27% |
| 10 min | 2589 | 31.4 | 51% | 52% | 34% | 36% |
A coin flip for continuation is about 50%. Holding of the high or low is measured against all later bars to 10:30.

## C1 The close
| days | day direction continues 15:00 to 16:00 | last hour range above 1x its 14 day average | mean last hour move vs average range |
|:--|:--|:--|:--|
| 2581 | 51% | 40% | 0.53 |

## A2 Fade back to the Asia open
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| A2_k0.5_E0 | 2203 | 47% | 25.8 | -27.8 | 0.82 | -2.60 | -0.10 | -3.37 | 0.02 | -1.04 | -4.31 | -10.50 | -2.51 | -3.81 | DEAD |
| A2_k0.5_E1 | 2203 | 27% | 27.2 | -11.7 | 0.84 | -1.38 | -0.09 | -2.93 | 0.11 | -1.39 | -1.36 | -2.44 | -1.23 | -2.49 | DEAD |
| A2_k0.75_E0 | 1533 | 42% | 29.5 | -27.2 | 0.77 | -3.59 | -0.13 | -3.59 | 0.01 | -1.59 | -5.80 | -10.44 | -3.65 | -4.81 | DEAD |
| A2_k0.75_E1 | 1533 | 24% | 31.6 | -12.7 | 0.79 | -2.01 | -0.10 | -2.89 | 0.12 | -1.78 | -2.26 | -5.13 | -2.10 | -3.13 | DEAD |
| A2_k1.0_E0 | 1025 | 44% | 32.3 | -28.3 | 0.91 | -1.50 | -0.07 | -1.14 | 1.00 | -1.18 | -1.85 | -2.25 | -1.54 | -2.71 | DEAD |
| A2_k1.0_E1 | 1025 | 26% | 32.4 | -14.1 | 0.81 | -1.94 | -0.07 | -1.99 | 1.00 | -0.65 | -3.34 | -6.41 | -2.28 | -3.06 | DEAD |
| A2_k0.75_E2_3 | 1533 | 40% | 13.4 | -11.1 | 0.80 | -1.31 | -0.08 | -2.19 | 0.81 | -1.20 | -1.42 | -1.76 | -1.47 | -2.44 | DEAD |
| A2_k0.75_E2_6 | 1533 | 39% | 19.0 | -15.3 | 0.81 | -1.76 | -0.09 | -2.48 | 0.39 | -1.21 | -2.36 | -3.11 | -1.45 | -2.91 | DEAD |

## A3 Follow the Asia move
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| A3_k0.75_T1R | 1315 | 49% | 15.9 | -17.7 | 0.86 | -1.24 | -0.15 | -2.07 | 1.00 | -2.03 | -0.54 | 1.86 | -1.37 | -2.47 | DEAD |
| A3_k0.75_T2R | 1315 | 35% | 30.2 | -17.3 | 0.95 | -0.57 | -0.13 | -0.63 | 1.00 | -2.15 | 0.82 | 3.57 | -0.69 | -1.83 | DEAD |
| A3_k1.0_T1R | 871 | 50% | 17.7 | -18.1 | 0.97 | -0.25 | -0.11 | -0.28 | 1.00 | -1.42 | 0.78 | 5.09 | -0.83 | -1.47 | DEAD |
| A3_k1.0_T2R | 871 | 34% | 30.7 | -18.6 | 0.83 | -2.09 | -0.16 | -1.93 | 1.00 | -2.31 | -1.90 | 0.08 | -3.11 | -3.35 | DEAD |

## B2 Opening range breakout
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| B2_OR5_E0 | 2616 | 44% | 49.4 | -41.8 | 0.91 | -2.09 | -0.04 | -1.66 | 1.00 | -2.45 | -1.68 | -1.76 | -2.64 | -3.30 | DEAD |
| B2_OR5_E1 | 2616 | 25% | 57.2 | -20.3 | 0.94 | -0.93 | -0.03 | -0.96 | 1.00 | -1.08 | -0.77 | 1.19 | -1.53 | -2.05 | DEAD |
| B2_OR10_E0 | 2554 | 46% | 43.0 | -41.7 | 0.87 | -2.97 | -0.04 | -2.25 | 0.71 | -2.50 | -3.48 | -4.12 | -2.93 | -4.14 | DEAD |
| B2_OR10_E1 | 2554 | 25% | 51.0 | -18.6 | 0.92 | -1.06 | -0.03 | -1.18 | 1.00 | -1.13 | -0.98 | -1.49 | -1.05 | -2.17 | DEAD |

## B3 Opening range failed break fade
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| B3_OR5 | 2040 | 44% | 32.4 | -23.4 | 1.08 | 1.10 | 0.00 | 1.37 | 1.00 | 1.28 | 0.92 | -0.34 | 0.72 | -0.14 | DEAD |
| B3_OR10 | 1949 | 35% | 38.8 | -21.3 | 0.99 | -0.16 | -0.09 | -0.19 | 1.00 | -0.24 | -0.09 | -0.04 | -0.46 | -1.42 | DEAD |

## B4 First pullback after the break
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| B4_OR5_E0 | 594 | 40% | 29.1 | -22.1 | 0.88 | -1.52 | -0.09 | -0.92 | 1.00 | -2.20 | -0.64 | -0.84 | -2.08 | -2.75 | DEAD |
| B4_OR5_E1 | 594 | 40% | 29.1 | -22.1 | 0.88 | -1.52 | -0.09 | -0.92 | 1.00 | -2.20 | -0.64 | -0.84 | -2.08 | -2.75 | DEAD |
| B4_OR10_E0 | 476 | 39% | 27.4 | -20.9 | 0.85 | -1.91 | -0.09 | -1.14 | 1.00 | -3.10 | -0.63 | -0.70 | -1.86 | -3.13 | DEAD |
| B4_OR10_E1 | 476 | 39% | 27.4 | -20.9 | 0.85 | -1.91 | -0.09 | -1.14 | 1.00 | -3.10 | -0.63 | -0.70 | -1.86 | -3.13 | DEAD |

## C2 Trend into the close
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| C2 | 1573 | 46% | 33.3 | -27.8 | 1.04 | 0.53 | -0.04 | 0.45 | 1.00 | 1.74 | -0.79 | -6.79 | -0.45 | -0.64 | DEAD |

## C3 First pullback in the last hour
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| C3_E0 | 241 | 41% | 25.6 | -15.2 | 1.18 | 1.59 | -0.09 | 0.91 | 1.00 | -0.84 | 3.88 | 2.46 | 3.73 | 0.37 | DEAD |
| C3_E1 | 241 | 41% | 25.6 | -15.2 | 1.18 | 1.59 | -0.09 | 0.91 | 1.00 | -0.84 | 3.88 | 2.46 | 3.73 | 0.37 | DEAD |
| C3_E2_3 | 241 | 41% | 23.7 | -15.0 | 1.08 | 0.70 | -0.11 | 0.41 | 1.00 | -0.94 | 2.24 | -0.05 | 3.59 | -0.52 | DEAD |
| C3_E2_6 | 241 | 41% | 25.6 | -15.2 | 1.18 | 1.59 | -0.09 | 0.91 | 1.00 | -0.84 | 3.88 | 2.46 | 3.73 | 0.37 | DEAD |

## D Lower highs and first pullback
| variant | n | win | avg win | avg loss | PF | mean pts | mean R | t | Holm p | design | holdout | last 2y | +1 bar | 2x cost | verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| D_f2_first_2R_E0 | 3977 | 37% | 28.2 | -18.2 | 0.93 | -0.85 | -0.11 | -1.65 | 1.00 | -1.30 | -0.43 | 1.93 | -1.37 | -2.10 | DEAD |
| D_f2_first_2R_E1 | 3977 | 33% | 29.0 | -14.7 | 0.96 | -0.42 | -0.10 | -0.87 | 1.00 | -1.13 | 0.25 | 2.77 | -0.93 | -1.59 | DEAD |
| D_f2_first_2R_E2_3 | 3977 | 33% | 20.8 | -10.5 | 0.96 | -0.26 | -0.09 | -0.63 | 1.00 | -1.08 | 0.52 | 2.37 | -0.79 | -1.43 | DEAD |
| D_f2_first_2R_E2_6 | 3977 | 34% | 25.1 | -13.5 | 0.98 | -0.20 | -0.09 | -0.46 | 1.00 | -1.02 | 0.57 | 2.82 | -0.98 | -1.40 | DEAD |
| D_f2_first_runner | 3641 | 27% | 37.0 | -14.3 | 0.95 | -0.57 | -0.10 | -0.97 | 1.00 | -1.17 | -0.00 | 1.80 | -1.03 | -1.75 | DEAD |
| D_f2_every_2R_E0 | 4019 | 37% | 28.1 | -18.3 | 0.91 | -0.99 | -0.11 | -1.94 | 1.00 | -1.31 | -0.68 | 1.67 | -1.51 | -2.23 | DEAD |
| D_f3_first_2R_E0 | 3078 | 38% | 29.9 | -19.0 | 0.96 | -0.50 | -0.10 | -0.84 | 1.00 | -2.03 | 0.97 | 4.44 | -0.70 | -1.73 | DEAD |

## E Invalidation exits vs waiting for the stop (same entries)
| exit variant |  | base | trades | change mean pts | change avg loss | change win rate | paired t |
|:--|:--|:--|:--|:--|:--|:--|:--|
| A2_k0.5_E1 | vs | A2_k0.5_E0 | 2203 | 1.22 | 16.10 | -20.5 pts | 2.11 |
| A2_k0.75_E1 | vs | A2_k0.75_E0 | 1533 | 1.58 | 14.50 | -17.5 pts | 2.29 |
| A2_k0.75_E2_3 | vs | A2_k0.75_E0 | 1533 | 2.29 | 16.12 | -1.8 pts | 2.85 |
| A2_k0.75_E2_6 | vs | A2_k0.75_E0 | 1533 | 1.83 | 11.92 | -2.2 pts | 2.71 |
| A2_k1.0_E1 | vs | A2_k1.0_E0 | 1025 | -0.44 | 14.21 | -18.0 pts | -0.45 |
| B2_OR5_E1 | vs | B2_OR5_E0 | 2616 | 1.16 | 21.49 | -18.5 pts | 1.47 |
| B2_OR10_E1 | vs | B2_OR10_E0 | 2554 | 1.91 | 23.13 | -20.6 pts | 2.11 |
| C3_E1 | vs | C3_E0 | 241 | 0.00 | 0.00 | 0.0 pts | na |
| C3_E2_3 | vs | C3_E0 | 241 | -0.89 | 0.14 | -0.4 pts | -2.05 |
| C3_E2_6 | vs | C3_E0 | 241 | 0.00 | 0.00 | 0.0 pts | na |
| D_f2_first_2R_E1 | vs | D_f2_first_2R_E0 | 3977 | 0.43 | 3.51 | -4.7 pts | 2.15 |
| D_f2_first_2R_E2_3 | vs | D_f2_first_2R_E0 | 3977 | 0.60 | 7.76 | -4.7 pts | 1.76 |
| D_f2_first_2R_E2_6 | vs | D_f2_first_2R_E0 | 3977 | 0.65 | 4.80 | -3.1 pts | 2.64 |
Leaving early beat waiting for the stop in 9 of 13 pairs on mean points per trade. B4 E1 never fires (the stop is always closer than the range edge), so it is identical to E0 and left out of this table.
Where it helps it shrinks the average loss; it also cuts the win rate because some trades that would have recovered are closed. Whether the net change is positive is shown above.

## Placebo and robustness
| variant | status | real mean | placebo mean | chance score | +1 bar latency mean | double cost mean |
|:--|:--|:--|:--|:--|:--|:--|
| B3_OR5 | not a survivor, shown for context | 1.10 | -0.38 | 98% | 0.72 | -0.14 |
| C2 | not a survivor, shown for context | 0.53 | -1.69 | 97% | -0.45 | -0.64 |
| C3_E2_6 | not a survivor, shown for context | 1.59 | -1.17 | 95% | 3.73 | 0.37 |
Chance score = share of 500 random direction runs that the real result beats (95% or more would be notable).

## F Sizing and Topstep 100K approximation
Labelled: none of these variants passed the gates, these are the three best by t only. Scale in means 3 MNQ, add 2 MNQ at +1R (price touch), same exit and stop, no break even stop. 1 NQ point = $2 per MNQ. Daily results include 0 for days without trades.
| variant | size | mean $/day | 5th pct trade day $ | worst day $ | worst 10 day $ | traded days with $150+ | all days with $150+ |
|:--|:--|:--|:--|:--|:--|:--|:--|
| B3_OR5 | flat3 | 5 | -307 | -1238 | -2399 | 23% | 17.1% |
| B3_OR5 | scale | 5 | -356 | -1238 | -2838 | 24% | 18.1% |
| B3_OR5 | flat5 | 8 | -511 | -2064 | -3999 | 29% | 22.2% |
| C3_E2_6 | flat3 | 1 | -184 | -623 | -729 | 15% | 1.3% |
| C3_E2_6 | scale | 1 | -217 | -623 | -729 | 17% | 1.5% |
| C3_E2_6 | flat5 | 1 | -306 | -1039 | -1215 | 24% | 2.2% |
| C2 | flat3 | 2 | -404 | -1979 | -2543 | 20% | 11.4% |
| C2 | scale | -1 | -417 | -1979 | -2925 | 19% | 11.0% |
| C2 | flat5 | 3 | -674 | -3299 | -4239 | 26% | 15.3% |

Topstep 100K Combine, rolling start on every day from 2022 on (holdout). Combine: target $6,000, trailing MLL $3,000 on end of day balance locking at $100,000, best day under 50% of profit. Funded path: 5 days of $150+ per payout, payout min(50% of profit, $3,000), 90% split, MLL resets after a payout. First 60 days after passing.
| variant | size | starts | pass | fail | unfinished | median days to pass | payouts in 60d | net $ in 60d | blown in 60d |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| B3_OR5 | flat3 | 1275 | 5% | 80% | 15% | 428 | 1.02 | 249 | 22% |
| B3_OR5 | scale | 1275 | 11% | 80% | 9% | 330 | 0.89 | 259 | 10% |
| B3_OR5 | flat5 | 1275 | 31% | 66% | 3% | 149 | 1.32 | 437 | 30% |
| C3_E2_6 | flat3 | 1275 | 0% | 0% | 100% | na | na | na | na |
| C3_E2_6 | scale | 1275 | 0% | 0% | 100% | na | na | na | na |
| C3_E2_6 | flat5 | 1275 | 1% | 51% | 48% | 95 | 0.00 | 0 | 0% |
| C2 | flat3 | 1275 | 4% | 92% | 4% | 49 | 1.65 | 1091 | 19% |
| C2 | scale | 1275 | 3% | 94% | 3% | 41 | 2.41 | 1735 | 0% |
| C2 | flat5 | 1275 | 10% | 90% | 0% | 80 | 1.52 | 1676 | 52% |
Honest limits: end of day balance only (no intraday MLL breach), one trade type per account, no news days or contract limits, scaling rule simplified, payout rules approximated, and the variants have no proven edge so these numbers describe sizing mechanics, not expected profit.

## Verdicts
EDGE: none
WATCH: none
DEAD: A2_k0.5_E0, A2_k0.5_E1, A2_k0.75_E0, A2_k0.75_E1, A2_k1.0_E0, A2_k1.0_E1, A2_k0.75_E2_3, A2_k0.75_E2_6, A3_k0.75_T1R, A3_k0.75_T2R, A3_k1.0_T1R, A3_k1.0_T2R, B2_OR5_E0, B2_OR5_E1, B2_OR10_E0, B2_OR10_E1, B3_OR5, B3_OR10, B4_OR5_E0, B4_OR5_E1, B4_OR10_E0, B4_OR10_E1, C2, C3_E0, C3_E1, C3_E2_3, C3_E2_6, D_f2_first_2R_E0, D_f2_first_2R_E1, D_f2_first_2R_E2_3, D_f2_first_2R_E2_6, D_f2_first_runner, D_f2_every_2R_E0, D_f3_first_2R_E0

## Plain English reading
1. No variant is an edge. Nothing reaches t above 2 on the positive side, so nothing can clear Holm across 34 tests. Spec was fixed before any results.
2. Asia belief: price does move away from the Asia open and often comes back, but the open is not special. Against a random anchor in the same session the return rate is the same (31% vs 33% over six hours). It is the quiet, range like character of the session, not the open as a magnet. The bigger the move away, the less often it returns: after a move above 1.5x the usual size only 8% come back by 03:00 and 32% by 09:30.
3. Trading that belief (A2 fade to the open) loses after costs, and the loss is statistically solid for k 0.5 and 0.75 (Holm p about 0.01 to 0.02), also worse in the last two years. Gross of costs it is still negative, because the stop sits far away and the losers are larger than the wins. Following the Asia move (A3) is also not positive. Neither side of that bet works on price only rules.
4. Opening range: the first 5 or 10 minutes continue to 10:30 and to 16:00 only 51% to 52% of days, a coin flip. Breakouts (B2) lose; the failed break fade B3_OR5 is slightly positive (1.1 pts, chance score 98%) but fails t, the last two years and double costs, so treat it as a lead and not a result. First pullback after the break (B4) is negative and gets only about 600 trades.
5. The close: continuation of the day direction into the last hour is 51%. C3 is positive in the holdout and last two years but negative in the design years, only 241 trades, t 0.9. C2 is positive in the design years and negative since, so it looks like noise.
6. Lower highs with first pullback (D): small negative means. First pullback versus every pullback made almost no difference (-0.85 vs -0.99 pts), so "first" does not matter here. Fractal 3 was a little better than 2 but still not positive overall. All D variants have positive last two year means yet negative design years, which is not a stable pattern.
7. Invalidation exits: leaving early beat waiting for the stop on mean points in 9 of 13 pairs, usually by 0.4 to 2.3 points per trade with paired t around 2 to 2.9 for A2, B2 and D. The gain comes from a smaller average loss (3 to 23 points) at the price of a lower win rate (2 to 20 points lower). Part of the gain is cost: a market exit pays 0.25 slippage against 0.5 on a stop. It makes a bad strategy lose less; it does not turn any of these into a winner. The time exit after 3 bars hurt C3 slightly.
8. Your style (36% wins, wins above 2x losses) is not what these rules produce: they show 24% to 50% wins with wins about 1x to 2x losses and near zero or negative expectancy. The loss in A2 is not about the style, it is the entry rules; they lack an edge.
9. F and Topstep: the three best variants by t are shown only as a mechanics check. Scaling in at +1R changes little and adds tail risk. Pass rates are low because the expectancy is about zero or negative, so the numbers mostly show luck over short windows. Do not read them as a plan.

## Data caveats
Roll gaps: the file is unadjusted. Contract rolls show as jumps near 19:00 or 20:00 New York time on roll days, so 36 Asia sessions with those jumps were dropped. Day windows (09:30 to 10:30, 15:00 to 16:00) are not near rolls. Sessions with fewer than 90% of bars were skipped. Last day is partial (2026-12-10, to 06:12 New York). Entries use the signal bar close, no queue modelling; stops and targets are tested on bar highs and lows with the stop first when both are touched. Every variant is only about 34 tests, still a fair Holm count. Files: spec.json, results.csv, REPORT.md, load.py, core.py, gens.py, desc.py, run1.py, run2.py in this folder.
