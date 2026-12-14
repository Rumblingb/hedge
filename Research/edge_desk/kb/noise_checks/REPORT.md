# Noise area breakout on NQ: does the check interval matter, and where does it work

Research only, paper only, no orders. Written 12 Oct 2026. Rule: Zarattini, Aziz and Barbon noise area (code reused from mf/legends.py, copied line for line, only the list of check times changed). Costs: 1.11 points per round turn (micro cost plus a tick each side), sized in NQ points. Times are New York time (UK is 5 hours ahead, so 10:00 is 15:00 UK and 15:30 is 20:30 UK; for about three weeks in March and October it is 4 hours).

Data: London Strategic Edge NQ.F one minute bars, 2016 to 9 Oct 2026 (main file plus the desktop extension), raw front month, quarterly roll windows skipped as in the published run. Design 2016 to 2021, holdout 2022 to Oct 2026. Variants: C30 (published baseline, checks 10:00 to 15:30 every 30 minutes), C30_off (same grid shifted to 10:15, 10:45 up to 15:45, the control), C15, C10, C5 (checks every 15, 10, 5 minutes from 10:00 to 15:30). Everything else is identical: band, entries, exit when price is back inside the band or crosses VWAP, flat at 15:55.

## Reproduction check

On the same data the published run used (main file only), C30 gives 2139 trades against 2139 published, holdout 983 trades against 983, holdout mean 7.78 against 7.78 points, and the total points differ by 0.0. It reproduces exactly. The tables below use the data extended to Oct 2026, so the C30 holdout is slightly bigger (1,012 trades, +8.12 per trade).

## Step 1: check interval study

**Holdout 2022 to Oct 2026, after costs**

| Variant | trades | per week | win rate | gross pts/trade | net pts/trade | total net pts | net pts/week | profit factor | max drawdown pts |
|---|---|---|---|---|---|---|---|---|---|
| C30 | 1012 | 4.08 | 41.6% | +9.23 | +8.12 | 8218 | +33.1 | 1.28 | -1202 |
| C30_off | 984 | 3.96 | 40.3% | +6.08 | +4.97 | 4894 | +19.7 | 1.17 | -1645 |
| C15 | 1349 | 5.43 | 36.0% | +5.95 | +4.84 | 6529 | +26.3 | 1.19 | -1288 |
| C10 | 1640 | 6.61 | 34.9% | +4.97 | +3.86 | 6331 | +25.5 | 1.17 | -1185 |
| C5 | 2360 | 9.51 | 31.8% | +3.90 | +2.79 | 6583 | +26.5 | 1.17 | -1411 |

**Holdout robustness**

| Variant | net/trade, double costs | long net/trade (n) | short net/trade | chance score (2,000 flips) | Holm adjusted | net/trade without best 5% of days | days removed |
|---|---|---|---|---|---|---|---|
| C30 | +7.01 | +12.88 (461) | +4.14 | 0.0020 | 0.0100 | -3.34 | 33 |
| C30_off | +3.86 | +12.49 (448) | -1.31 | 0.0455 | 0.0455 | -6.60 | 32 |
| C15 | +3.73 | +9.85 (599) | +0.84 | 0.0135 | 0.0405 | -4.25 | 35 |
| C10 | +2.75 | +7.83 (701) | +0.90 | 0.0145 | 0.0405 | -3.95 | 35 |
| C5 | +1.68 | +6.16 (973) | +0.43 | 0.0030 | 0.0120 | -2.74 | 37 |

Chance score is the share of 2,000 random direction flips (each trade keeps its entry and exit, direction flipped at random) that did as well as the real result. Holm adjustment is across the 5 variants (floored at 1 in 2,001). Net means after costs, gross before.

**Design, holdout and last 2 years side by side** (trades / net points per trade / chance score)

| Variant | design 2016 to 2021: n / net per trade / chance score | holdout 2022 to Oct 2026 | last 2 years (Oct 2024 to Oct 2026) |
|---|---|---|---|
| C30 | 1156 / +3.43 / 0.0005 | 1012 / +8.12 / 0.0020 | 415 / +7.79 / 0.1060 |
| C30_off | 1148 / +2.02 / 0.0100 | 984 / +4.97 / 0.0455 | 396 / +3.86 / 0.2740 |
| C15 | 1591 / +1.54 / 0.0065 | 1349 / +4.84 / 0.0135 | 579 / +2.08 / 0.2740 |
| C10 | 1953 / +1.12 / 0.0035 | 1640 / +3.86 / 0.0145 | 719 / +2.14 / 0.2455 |
| C5 | 2892 / +0.25 / 0.0060 | 2360 / +2.79 / 0.0030 | 1053 / +1.52 / 0.1995 |

**Full sample 2016 to Oct 2026**

| Variant | trades | per week | win rate | gross pts/trade | net pts/trade | total net pts | net pts/week | profit factor | max drawdown pts |
|---|---|---|---|---|---|---|---|---|---|
| C30 | 2168 | 4.04 | 39.4% | +6.73 | +5.62 | 12188 | +22.7 | 1.28 | -1202 |
| C30_off | 2132 | 3.98 | 39.1% | +4.49 | +3.38 | 7215 | +13.5 | 1.16 | -1645 |
| C15 | 2940 | 5.48 | 34.4% | +4.16 | +3.05 | 8973 | +16.7 | 1.18 | -1288 |
| C10 | 3593 | 6.70 | 32.6% | +3.48 | +2.37 | 8518 | +15.9 | 1.16 | -1185 |
| C5 | 5252 | 9.79 | 28.6% | +2.50 | +1.39 | 7300 | +13.6 | 1.12 | -1445 |

**Design 2016 to 2021**

| Variant | trades | per week | win rate | gross pts/trade | net pts/trade | total net pts | net pts/week | profit factor | max drawdown pts |
|---|---|---|---|---|---|---|---|---|---|
| C30 | 1156 | 4.03 | 37.5% | +4.54 | +3.43 | 3969 | +13.8 | 1.28 | -602 |
| C30_off | 1148 | 4.00 | 38.1% | +3.13 | +2.02 | 2321 | +8.1 | 1.16 | -862 |
| C15 | 1591 | 5.54 | 33.1% | +2.65 | +1.54 | 2444 | +8.5 | 1.14 | -756 |
| C10 | 1953 | 6.80 | 30.6% | +2.23 | +1.12 | 2187 | +7.6 | 1.12 | -938 |
| C5 | 2892 | 10.07 | 26.0% | +1.36 | +0.25 | 716 | +2.5 | 1.03 | -1259 |

### What step 1 says in plain words

1. Faster checks do not help. Net points per trade in the holdout fall as the checks speed up: C30 +8.1, C15 +4.8, C10 +3.9, C5 +2.8. Trades a week rise from 4.1 to 5.4, 6.6 and 9.5, but the total does not rise: C30 earns about 33 net points a week, the faster ones about 25 to 26.
2. The loss is mostly not cost. Gross points per trade drop from +9.2 (C30) to +3.9 (C5), while costs are a flat 1.1. Win rate falls from 42% to 32%. Quicker checks pull the exit on small flickers back inside the band, which cuts the trades that later turn into the big winners.
3. Cost sensitivity: at double costs the holdout still positive for all variants (C30 +7.0, C15 +3.7, C10 +2.8, C5 +1.7), but in the design years C10 is flat (+0.01) and C5 is negative (-0.86) at double costs. C5 also needs about 10 trades a week.
4. The :15/:45 control (C30_off) is weaker, +5.0 against +8.1 in the holdout (chance score 0.046 against 0.002), as published. It was positive in both periods, so the rule is not destroyed by shifting the grid. Part of the C30 holdout number is still the luck of its exact clock times.
5. All five variants pass Holm in the holdout and the design years (adjusted p between 0.01 and 0.05; C30 and C5 clearest). In the last 2 years none of them passes: chance scores are 0.11 (C30), 0.27 (C30_off), 0.27 (C15), 0.25 (C10), 0.20 (C5). C30 still made +7.8 per trade on 415 trades there, but the evidence over two years alone is thin.
6. Every variant turns negative when the best 5% of days are removed (C30 -3.3 per trade, C15 -4.3, C10 -4.0, C5 -2.7). That is how a breakout rule on trend days looks, and it means the whole result sits on a few days. One day, 9 April 2025 (+1,568 points on C30), is 19% of the C30 holdout total. Without that single day C30 holdout is about +6.6 per trade.
7. Shorts carry little. C30 holdout long +12.9, short +4.1. For C15, C10 and C5 the short side is about +0.4 to +0.9. In the last 2 years shorts lose for C30_off, C15, C10 and C5.
8. Verdict: C30 stays the best version. Nothing here justifies moving to faster checks. C15 is the best of the faster ones (best per trade, best profit factor, best at double costs), so it was used as the comparison in step 2.

## Step 2: where and how it works

Sets shown: C30 and C15, holdout (2022 to Oct 2026) and full sample. Each cell is: trades / net points per trade / win rate / share of that set's total net points (shares can pass 100% or go negative because some groups lose). None of these cuts is corrected for multiple testing. Conditions that were not known at the entry (day type, holding time, whether the day closed with the trade) describe how the profit arrives, they are not filters.

**Entry time (30 minute window, ET; UK is 5 hours ahead)**  (cell = trades / net pts per trade / win rate / share of total net points)

| Entry time | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| 10:00 | 282 / +7.8 / 44% / 27% | 598 / +6.6 / 40% / 33% | 384 / +6.2 / 37% / 36% | 811 / +4.9 / 35% / 44% |
| 10:30 | 126 / +8.3 / 37% / 13% | 261 / +6.5 / 34% / 14% | 150 / +0.4 / 31% / 1% | 313 / -1.9 / 28% / -7% |
| 11:00 | 93 / +9.2 / 33% / 10% | 183 / +6.2 / 38% / 9% | 124 / -0.7 / 32% / -1% | 262 / +2.0 / 36% / 6% |
| 11:30 | 80 / -5.2 / 39% / -5% | 176 / +0.5 / 41% / 1% | 98 / +1.8 / 32% / 3% | 239 / +0.1 / 29% / 0% |
| 12:00 | 49 / -8.5 / 35% / -5% | 148 / -6.3 / 30% / -8% | 84 / +22.2 / 29% / 29% | 218 / +10.0 / 30% / 24% |
| 12:30 | 66 / +35.7 / 38% / 29% | 140 / +18.8 / 39% / 22% | 90 / +0.2 / 33% / 0% | 174 / -1.2 / 30% / -2% |
| 13:00 | 53 / +6.4 / 42% / 4% | 105 / +3.2 / 35% / 3% | 73 / +13.4 / 40% / 15% | 160 / +6.0 / 36% / 11% |
| 13:30 | 51 / +26.7 / 51% / 17% | 116 / +14.0 / 41% / 13% | 75 / +4.3 / 36% / 5% | 166 / +3.0 / 31% / 6% |
| 14:00 | 55 / -5.8 / 40% / -4% | 113 / -3.5 / 35% / -3% | 83 / -0.6 / 39% / -1% | 178 / -0.4 / 33% / -1% |
| 14:30 | 53 / +12.7 / 45% / 8% | 116 / +5.0 / 43% / 5% | 70 / +8.4 / 44% / 9% | 172 / +3.7 / 41% / 7% |
| 15:00 | 54 / +18.8 / 59% / 12% | 110 / +13.3 / 55% / 12% | 83 / +6.7 / 47% / 9% | 174 / +5.8 / 48% / 11% |
| 15:30 | 50 / -9.2 / 44% / -6% | 102 / +0.1 / 50% / 0% | 35 / -7.3 / 40% / -4% | 73 / +0.4 / 49% / 0% |

**First entry vs later re-entry**  (cell = trades / net pts per trade / win rate / share of total net points)

| First entry vs later re-entry | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| first entry of day | 641 / +6.5 / 40% / 50% | 1373 / +5.3 / 38% / 60% | 686 / +3.5 / 34% / 36% | 1460 / +2.9 / 33% / 47% |
| later re-entry | 371 / +11.0 / 44% / 50% | 795 / +6.1 / 42% / 40% | 663 / +6.3 / 38% / 64% | 1480 / +3.2 / 35% / 53% |

**Long vs short**  (cell = trades / net pts per trade / win rate / share of total net points)

| Long vs short | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| long | 461 / +12.9 / 46% / 72% | 1073 / +7.7 / 43% / 68% | 599 / +9.8 / 40% / 90% | 1403 / +5.4 / 38% / 85% |
| short | 551 / +4.1 / 38% / 28% | 1095 / +3.5 / 36% / 32% | 750 / +0.8 / 33% / 10% | 1537 / +0.9 / 31% / 15% |

**Gap size (open vs prior close, in band widths)**  (cell = trades / net pts per trade / win rate / share of total net points)

| Gap size | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| no gap (<0.25 bw) | 342 / +9.9 / 40% / 41% | 643 / +4.0 / 37% / 21% | 465 / +7.7 / 37% / 55% | 903 / +2.6 / 33% / 26% |
| gap lower half | 383 / +3.5 / 40% / 16% | 870 / +4.5 / 38% / 32% | 509 / +1.4 / 34% / 11% | 1180 / +1.9 / 33% / 25% |
| gap bigger | 287 / +12.1 / 45% / 42% | 655 / +8.7 / 44% / 47% | 375 / +6.0 / 38% / 34% | 857 / +5.1 / 38% / 48% |

**Gap size terciles (|gap| in band widths, cutoffs 0.35 and 0.86)**  (cell = trades / net pts per trade / win rate / share of total net points)

| Gap size terciles | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| T1 small | 419 / +9.6 / 41% / 49% | 814 / +4.6 / 37% / 31% | 572 / +6.9 / 36% / 60% | 1138 / +2.6 / 32% / 33% |
| T2 mid | 306 / +2.3 / 39% / 9% | 699 / +3.9 / 39% / 22% | 402 / +0.9 / 33% / 5% | 945 / +1.8 / 34% / 19% |
| T3 large | 287 / +12.1 / 45% / 42% | 655 / +8.7 / 44% / 47% | 375 / +6.0 / 38% / 34% | 857 / +5.1 / 38% / 48% |

**Gap direction vs trade direction**  (cell = trades / net pts per trade / win rate / share of total net points)

| Gap direction vs trade direction | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| gap with trade | 718 / +8.2 / 43% / 72% | 1541 / +6.7 / 41% / 85% | 960 / +5.7 / 38% / 84% | 2077 / +4.6 / 36% / 106% |
| gap against trade | 294 / +7.9 / 37% / 28% | 627 / +3.0 / 35% / 15% | 389 / +2.7 / 30% / 16% | 863 / -0.6 / 30% / -6% |

**Day type (|open to close| in band widths: quiet <0.5, normal 0.5 to 1.5, trend >1.5; known only at the close)**  (cell = trades / net pts per trade / win rate / share of total net points)

| Day type | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| quiet | 167 / -45.4 / 11% / -92% | 380 / -29.3 / 12% / -91% | 240 / -31.5 / 15% / -116% | 542 / -21.7 / 13% / -131% |
| normal | 497 / -15.6 / 35% / -94% | 1017 / -10.5 / 32% / -87% | 678 / -14.1 / 31% / -147% | 1402 / -9.8 / 29% / -153% |
| trend | 348 / +67.6 / 66% / 286% | 771 / +44.0 / 63% / 279% | 431 / +54.9 / 56% / 363% | 996 / +34.6 / 54% / 384% |

**Did the day end in the direction of the trade**  (cell = trades / net pts per trade / win rate / share of total net points)

| Did the day end in the direction of the trade | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| day closes with trade | 893 / +17.1 / 46% / 185% | 1883 / +12.3 / 44% / 191% | 1180 / +11.3 / 40% / 205% | 2537 / +7.9 / 38% / 224% |
| day closes against trade | 119 / -58.9 / 8% / -85% | 285 / -38.7 / 8% / -91% | 169 / -40.5 / 10% / -105% | 403 / -27.7 / 11% / -124% |

**Volatility regime (14 day band width terciles)**  (cell = trades / net pts per trade / win rate / share of total net points)

| Volatility regime | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| low vol | 233 / +10.1 / 44% / 29% | 791 / +3.9 / 37% / 25% | 319 / +6.2 / 39% / 30% | 1084 / +2.3 / 33% / 28% |
| mid vol | 365 / +5.3 / 40% / 23% | 697 / +3.4 / 39% / 20% | 496 / +1.9 / 34% / 15% | 962 / +0.7 / 34% / 8% |
| high vol | 414 / +9.5 / 41% / 48% | 680 / +9.9 / 43% / 55% | 534 / +6.7 / 36% / 55% | 894 / +6.5 / 36% / 65% |

**VIX regime (previous close, terciles: <14.9, 14.9 to 19.3, >19.3)**  (cell = trades / net pts per trade / win rate / share of total net points)

| VIX regime | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| VIX low | 206 / +8.4 / 44% / 21% | 708 / +2.3 / 35% / 13% | 273 / +4.8 / 38% / 20% | 970 / +1.0 / 32% / 11% |
| VIX mid | 412 / +7.5 / 42% / 38% | 697 / +6.6 / 42% / 38% | 569 / +4.4 / 36% / 39% | 962 / +3.8 / 36% / 41% |
| VIX high | 394 / +8.6 / 41% / 41% | 763 / +7.8 / 41% / 49% | 507 / +5.3 / 35% / 41% | 1008 / +4.3 / 35% / 48% |

**Day of week**  (cell = trades / net pts per trade / win rate / share of total net points)

| Day of week | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| Mon | 151 / -3.1 / 30% / -6% | 393 / +3.2 / 35% / 10% | 200 / -6.0 / 31% / -18% | 546 / +0.5 / 34% / 3% |
| Tue | 212 / +7.9 / 48% / 20% | 446 / +5.7 / 42% / 21% | 293 / +4.3 / 36% / 19% | 625 / +2.1 / 34% / 15% |
| Wed | 224 / +10.2 / 41% / 28% | 452 / +7.0 / 40% / 26% | 292 / +7.7 / 35% / 34% | 596 / +4.8 / 35% / 32% |
| Thu | 209 / +9.3 / 45% / 24% | 467 / +4.5 / 39% / 17% | 284 / +3.7 / 38% / 16% | 636 / +1.4 / 34% / 10% |
| Fri | 216 / +12.9 / 41% / 34% | 410 / +7.7 / 41% / 26% | 280 / +11.3 / 38% / 49% | 537 / +6.7 / 36% / 40% |

**Month of year**  (cell = trades / net pts per trade / win rate / share of total net points)

| Month of year | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| 1 | 104 / -3.6 / 39% / -5% | 197 / +0.5 / 40% / 1% | 152 / -4.8 / 35% / -11% | 274 / -0.5 / 37% / -1% |
| 2 | 101 / +9.3 / 38% / 11% | 175 / +5.8 / 38% / 8% | 132 / +2.4 / 33% / 5% | 241 / +1.0 / 32% / 3% |
| 3 | 74 / +12.5 / 43% / 11% | 162 / +9.2 / 43% / 12% | 96 / +7.1 / 36% / 10% | 211 / +5.7 / 35% / 13% |
| 4 | 93 / +34.0 / 49% / 38% | 176 / +19.5 / 43% / 28% | 121 / +19.7 / 41% / 37% | 243 / +10.3 / 34% / 28% |
| 5 | 89 / +7.6 / 45% / 8% | 184 / +2.6 / 37% / 4% | 115 / +6.7 / 38% / 12% | 242 / +2.5 / 34% / 7% |
| 6 | 68 / +11.1 / 38% / 9% | 152 / +11.9 / 43% / 15% | 89 / +7.0 / 31% / 10% | 196 / +8.2 / 38% / 18% |
| 7 | 100 / +0.7 / 41% / 1% | 203 / +2.4 / 37% / 4% | 138 / -0.5 / 33% / -1% | 274 / +0.8 / 32% / 2% |
| 8 | 99 / +8.8 / 40% / 11% | 215 / +4.8 / 38% / 9% | 134 / +6.3 / 37% / 13% | 285 / +3.8 / 34% / 12% |
| 9 | 62 / +5.9 / 42% / 4% | 163 / +2.4 / 39% / 3% | 81 / +5.6 / 31% / 7% | 227 / +0.6 / 32% / 2% |
| 10 | 90 / +11.5 / 42% / 13% | 208 / +9.2 / 37% / 16% | 124 / +9.2 / 38% / 18% | 288 / +5.5 / 35% / 18% |
| 11 | 74 / +9.5 / 46% / 9% | 171 / +4.7 / 45% / 7% | 93 / +8.7 / 44% / 12% | 228 / +3.2 / 40% / 8% |
| 12 | 58 / -15.7 / 33% / -11% | 162 / -4.7 / 36% / -6% | 74 / -9.6 / 35% / -11% | 231 / -3.4 / 31% / -9% |

**Year**  (cell = trades / net pts per trade / win rate / share of total net points)

| Year | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| 2016 | - | 126 / -0.8 / 33% / -1% | - | 173 / -0.8 / 31% / -1% |
| 2017 | - | 213 / +0.7 / 34% / 1% | - | 300 / +0.3 / 29% / 1% |
| 2018 | - | 198 / +8.6 / 41% / 14% | - | 264 / +5.4 / 34% / 16% |
| 2019 | - | 217 / -0.4 / 32% / -1% | - | 302 / -0.5 / 33% / -2% |
| 2020 | - | 200 / +7.1 / 42% / 12% | - | 276 / +3.4 / 34% / 11% |
| 2021 | - | 202 / +4.4 / 43% / 7% | - | 276 / +1.0 / 37% / 3% |
| 2022 | 231 / +11.0 / 41% / 31% | 231 / +11.0 / 41% / 21% | 297 / +8.7 / 36% / 40% | 297 / +8.7 / 36% / 29% |
| 2023 | 203 / +7.3 / 46% / 18% | 203 / +7.3 / 46% / 12% | 276 / +3.9 / 38% / 16% | 276 / +3.9 / 38% / 12% |
| 2024 | 213 / +5.4 / 40% / 14% | 213 / +5.4 / 40% / 10% | 269 / +6.3 / 36% / 26% | 269 / +6.3 / 36% / 19% |
| 2025 | 206 / +13.0 / 40% / 33% | 206 / +13.0 / 40% / 22% | 285 / +3.9 / 36% / 17% | 285 / +3.9 / 36% / 12% |
| 2026 | 159 / +2.2 / 40% / 4% | 159 / +2.2 / 40% / 3% | 222 / +0.3 / 34% / 1% | 222 / +0.3 / 34% / 1% |

**Distance from VWAP at entry, in band widths in the trade direction (terciles)**  (cell = trades / net pts per trade / win rate / share of total net points)

| Distance from VWAP at entry, in band widths in the trade direction | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| near VWAP | 314 / +8.8 / 41% / 34% | 723 / +6.1 / 40% / 36% | 422 / -4.0 / 36% / -26% | 980 / -0.3 / 34% / -4% |
| mid | 362 / +4.5 / 44% / 20% | 722 / +4.3 / 41% / 26% | 474 / +10.8 / 38% / 79% | 980 / +6.5 / 36% / 71% |
| far from VWAP | 336 / +11.4 / 40% / 46% | 723 / +6.5 / 38% / 39% | 453 / +6.7 / 34% / 47% | 980 / +3.0 / 33% / 33% |

**Holding time**  (cell = trades / net pts per trade / win rate / share of total net points)

| Holding time | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| <=15m | - | - | 486 / -33.9 / 13% / -252% | 1101 / -23.0 / 12% / -282% |
| 16-30m | 405 / -43.8 / 16% / -216% | 878 / -29.5 / 14% / -212% | 199 / -32.2 / 15% / -98% | 426 / -21.2 / 17% / -101% |
| 31-60m | 156 / -21.3 / 29% / -40% | 334 / -14.5 / 26% / -40% | 198 / -17.9 / 26% / -54% | 418 / -11.8 / 26% / -55% |
| 1-2h | 146 / -4.9 / 40% / -9% | 321 / -4.0 / 39% / -10% | 164 / +5.7 / 49% / 14% | 361 / +3.8 / 45% / 15% |
| 2-4h | 152 / +55.4 / 70% / 102% | 297 / +40.4 / 69% / 98% | 148 / +68.6 / 79% / 155% | 303 / +46.8 / 75% / 158% |
| >4h | 153 / +140.9 / 95% / 262% | 338 / +95.1 / 93% / 264% | 154 / +141.8 / 94% / 335% | 331 / +98.7 / 94% / 364% |

**US release days (calendar: cache/lse/econ_calendar_us.parquet, to 31 Jul 2026)**  (cell = trades / net pts per trade / win rate / share of total net points)

| US release days | C30 hold | C30 full | C15 hold | C15 full |
|---|---|---|---|---|
| FOMC | 25 / +10.1 / 56% / 3% | 56 / -4.3 / 38% / -2% | 34 / -3.1 / 35% / -2% | 78 / -5.3 / 32% / -5% |
| CPI | 35 / +29.9 / 54% / 13% | 75 / +11.4 / 40% / 7% | 49 / +8.2 / 41% / 6% | 100 / -0.4 / 33% / -0% |
| NFP | 48 / +45.4 / 50% / 27% | 108 / +26.3 / 53% / 23% | 63 / +35.8 / 51% / 35% | 135 / +21.8 / 50% / 33% |
| no big release | 883 / +4.3 / 40% / 46% | 1908 / +4.1 / 39% / 64% | 1173 / +2.8 / 35% / 51% | 2597 / +2.3 / 34% / 65% |
| after calendar | 21 / +44.6 / 57% / 11% | 21 / +44.6 / 57% / 8% | 30 / +21.2 / 40% / 10% | 30 / +21.2 / 40% / 7% |

**How often each day type occurs (all days with a band, share of days)**

| Day type | holdout 2022-26 | full 2016-26 |
|---|---|---|
| quiet | 32% of 1093 days | 33% of 2354 days |
| normal | 45% of 1093 days | 43% of 2354 days |
| trend | 24% of 1093 days | 24% of 2354 days |

**Concentration: how much of the profit comes from the best days**

| Set | days traded | net total pts | best 5% of days (count) share of total | best 10 days share | days with a profit | median day pts |
|---|---|---|---|---|---|---|
| C30 hold | 641 | 8218 | 139% (33) | 66% | 46% | -9.5 |
| C30 full | 1373 | 12188 | 155% (69) | 46% | 43% | -5.2 |
| C15 hold | 686 | 6529 | 184% (35) | 82% | 43% | -14.1 |
| C15 full | 1460 | 8973 | 221% (73) | 61% | 41% | -7.5 |

**MFE and MAE per trade, in band widths (bw = band width at entry, sigma x open)**

| Set | group | n | median MFE | mean MFE | 75th pct MFE | median MAE | mean MAE | 75th pct MAE | MFE>=1bw | MFE>=2bw |
|---|---|---|---|---|---|---|---|---|---|---|
| C30 hold | winners | 421 | 1.36 | 1.81 | 2.47 | 0.18 | 0.29 | 0.39 | 61% | 32% |
| C30 hold | losers | 591 | 0.28 | 0.49 | 0.59 | 0.68 | 0.88 | 1.19 | 13% | 3% |
| C30 hold | all | 1012 | 0.52 | 1.04 | 1.38 | 0.41 | 0.63 | 0.86 | 33% | 15% |
| C30 full | winners | 855 | 1.42 | 1.99 | 2.69 | 0.18 | 0.28 | 0.37 | 62% | 35% |
| C30 full | losers | 1313 | 0.28 | 0.51 | 0.65 | 0.67 | 0.88 | 1.14 | 14% | 4% |
| C30 full | all | 2168 | 0.53 | 1.09 | 1.39 | 0.42 | 0.64 | 0.86 | 33% | 16% |
| C15 hold | winners | 486 | 1.24 | 1.68 | 2.26 | 0.14 | 0.21 | 0.28 | 56% | 30% |
| C15 hold | losers | 863 | 0.22 | 0.40 | 0.49 | 0.47 | 0.65 | 0.87 | 9% | 2% |
| C15 hold | all | 1349 | 0.40 | 0.86 | 1.04 | 0.32 | 0.49 | 0.67 | 26% | 12% |
| C15 full | winners | 1012 | 1.23 | 1.83 | 2.57 | 0.14 | 0.22 | 0.29 | 55% | 32% |
| C15 full | losers | 1928 | 0.23 | 0.41 | 0.50 | 0.46 | 0.64 | 0.83 | 10% | 2% |
| C15 full | all | 2940 | 0.39 | 0.90 | 1.02 | 0.33 | 0.50 | 0.67 | 26% | 13% |

**POST HOC LEADS ONLY (not tested out of sample, chosen after seeing MFE/MAE): exit ideas, net pts per trade after costs**

| Set | baseline (published exit) | trail 1 bw from best price | fixed target 2 bw | trail 1 bw + target 2 bw | baseline total | trail total | target total | both total |
|---|---|---|---|---|---|---|---|---|
| C30 hold | +8.12 (win 42%) | +5.34 (win 41%) | +7.03 (win 43%) | +5.57 (win 41%) | 8218 | 5409 | 7112 | 5641 |
| C30 full | +5.62 (win 39%) | +3.44 (win 40%) | +4.79 (win 42%) | +3.61 (win 40%) | 12188 | 7451 | 10395 | 7826 |
| C15 hold | +4.84 (win 36%) | +3.51 (win 37%) | +4.84 (win 38%) | +3.28 (win 37%) | 6529 | 4729 | 6535 | 4423 |
| C15 full | +3.05 (win 34%) | +1.78 (win 35%) | +2.81 (win 36%) | +1.73 (win 35%) | 8973 | 5222 | 8257 | 5074 |


### Which conditions carry the profit, in plain words

1. **Trend days, and nothing else.** About 24% of days end more than 1.5 band widths from the open. On those days C30 made +67.6 points per trade in the holdout (win rate 66%). Quiet days (32% of days) lost -45 per trade and normal days (45%) lost -16. The trend days made 286% of the total, the rest gave a lot of it back. The best 5% of traded days equal 139% of the C30 holdout total. This is hindsight, but it is the clearest finding: the rule pays for many small losses with a few very large winners.
2. **The long winners.** Trades held over 2 hours: +55 (2 to 4 hours) and +141 (over 4 hours) points per trade, winning 70% and 95% of the time, together about 360% of the total. Trades closed within an hour lose 21 to 44 points on average. Winners reach a median 1.4 band widths in favour and only 0.18 against; losers reach 0.28 in favour and 0.68 against. A third of winners run past 2 band widths.
3. **Long side.** Longs make 72% of C30 holdout profit (+12.9 per trade) and 90% for C15, shorts +4.1 and +0.8. NQ rose strongly over this time, so this may be market drift, not skill on the short side.
4. **Big gaps and high volatility.** Entries on days with a large gap (over 0.86 band widths) made +12.1 per trade (holdout) and +8.7 (full), with 42% to 47% of profit for 28% of trades. Gaps in the trade's direction carry 72% (holdout) to 85% (full) of C30 profit. Top tercile of 14 day band width gave 48% (holdout) and 55% (full) of profit, +9.5 and +9.9 per trade against +3.4 for the middle tercile in the full sample. VIX tells the same story in the full sample (low +2.3, mid +6.6, high +7.8) but is flat in the holdout (+8.4, +7.5, +8.6). The middle gap tercile is weak, so the gap pattern is not smooth and should be treated with care.
5. **Release days.** Non farm payroll days: +45 per trade in the holdout (48 trades) and +26 in the full sample (108 trades), win rate about 50%. CPI days: +30 holdout, +11 full. FOMC days: no edge (+10 holdout, -4 full, and C15 negative). Payroll, CPI and FOMC days together are about 11% of trades and 28% of full sample net points. The calendar ends 31 Jul 2026, so the last 21 trades are left as a separate row. Source: the desk calendar cache/lse/econ_calendar_us.parquet (event names for payrolls, core CPI m/m and Fed rate decision).
6. **When and which day.** Entries at 10:00 carry 27% (holdout) to 33% (full) of profit at +7.8 and +6.6 per trade, and 15:00 entries are good (+18.8 holdout, +13.3 full, win rate 55% to 59%). The other time slots flip sign between C30 and C15 (for example 12:30 is +35.7 for C30 and +0.2 for C15), so they look like noise from a few big days, not structure. Fridays are the best day (C30 +12.9 holdout, +7.7 full; C15 +11.3 and +6.7), Mondays the worst (-3.1 holdout). April is strong (+34 holdout, +19.5 full) and December is weak (-15.7, -4.7). By year the rule was close to zero in 2016, 2017 and 2019, strongest in 2022 and 2025, and weak in 2026 so far (+2.2).
7. **Re-entries.** Second and later entries in a day earn as much as first entries (holdout +11.0 against +6.5, full +6.1 against +5.3). Distance from VWAP at entry shows no stable pattern.

### MFE, MAE and exit ideas

Winners (about 40% of trades) usually run a long way with little pain: median MFE 1.4 band widths, median MAE 0.18. Losers go median 0.68 band widths against and only 0.28 in favour, so most losers never show a profit. The two POST HOC exit ideas, a trailing stop at 1 band width from the best price and a fixed target at 2 band widths, are leads only, chosen after looking at these numbers and not tested out of sample. Neither helped. The trailing stop cuts C30 holdout from +8.1 to +5.3 per trade. The 2 band width target gives +7.0 for C30 and the same +4.84 for C15, so it only matches the baseline in one case. Capping or trailing the winners removes the long runs that pay for the whole book. No exit change is worth pursuing from this evidence.

## Honest limits

* Many cuts, no multiple testing correction. Only patterns seen in C30 and C15, and in holdout and full sample together, are worth a follow up: long side, large gap, high volatility, payroll and CPI days, Friday.
* Day type, holding time and trade direction versus the close are known only after the fact. They show where the profit comes from, not what to filter on.
* Everything rests on a few big trend days (best 5% of days exceed 100% of net profit). One day, 9 April 2025, is a fifth of the C30 holdout.
* Roll windows are skipped as in the published run. VIX uses the previous close from yfinance.
* The last 2 years alone do not pass the chance test for any variant.

## Files

Folder: /Users/brain/data/research/edge_desk_kb/noise_checks/

* REPORT.md (this file), where_tables.md (step 2 tables)
* trades_C30.csv, trades_C30_off.csv, trades_C15.csv, trades_C10.csv, trades_C5.csv (every trade: date, side, entry and exit price, check minutes, band width, net and gross points, MFE and MAE in points)
* vix_daily.csv (VIX close used for the terciles)
* Scripts: core.py, step1.py, step1b.py, step2.py, step3.py, step4.py, step5.py
* Charts (holdout days, C30 and C5 on the same chart): 2025-04-09_best_C30+1568.png, 2025-10-10_best_C30+764.png, 2026-06-05_best_C30+643.png, 2024-09-03_best_C30+393.png, 2025-11-18_worst_C30-345.png, 2026-02-20_worst_C30-315.png, 2026-06-12_worst_C30-306.png, 2026-07-28_worst_C30-302.png, 2026-05-27_typical_C30-36.png, 2023-10-26_typical_C30-18.png, 2024-08-13_typical_C30+2.png, 2023-09-28_typical_C30+26.png
* summary_cumulative_points.png (cumulative net points by variant)

## Post hoc exit leads

POST HOC LEADS. Chosen after looking at the candle charts of the worst C30 days, so they count toward the Holm family (now 7 tests: C30, C30_off, C15, C10, C5, H1, H2) and are not a verdict. Same code path, data and costs (1.11 points per round turn). C30 is rebuilt through the new function and matches the earlier C30 trade for trade.

* **H1**: entries only at the C30 checks (:00 and :30). Exit rule unchanged (price back inside the band or across VWAP) but checked every 5 minutes. After an early exit there is no new entry until the next :00 or :30.
* **H2**: entries and exits exactly as C30, plus a protective stop tested on every 1 minute close: if the close is 0.5 band widths or more against the entry price, exit at the next minute's open. The 0.5 was fixed once and not tuned. Stop fills carry no extra tick of slippage beyond the usual costs, and a new entry is allowed at the next C30 check. 1010 of the 2477 H2 trades ended on the stop.

**Holdout row, same columns as step 1**

| Variant | trades/wk | win rate | gross/trade | net/trade | net/wk | PF | max DD pts | net/trade at double cost | chance score | Holm (7 tests) |
|---|---|---|---|---|---|---|---|---|---|---|
| C30 (holdout) | 4.08 | 41.6% | +9.23 | +8.12 | +33.1 | 1.28 | -1202 | +7.01 | 0.0020 | 0.0100 |
| H1 (holdout) | 5.20 | 34.1% | +8.07 | +6.96 | +36.2 | 1.33 | -980 | +5.85 | 0.0010 | 0.0060 |
| H2 (holdout) | 4.60 | 36.3% | +10.01 | +8.90 | +40.9 | 1.37 | -1074 | +7.79 | 0.0000 | 0.0035 |

**Design, holdout, last 2 years, full sample, long and short, best 5% of days removed**

| Variant | period | trades | net/trade | total net | PF | long net/trade | short net/trade | net/trade without best 5% of days | chance score | Holm (7 tests) |
|---|---|---|---|---|---|---|---|---|---|---|
| C30 | design 2016 to 2021 | 1156 | +3.43 | 3969 | 1.28 | +3.86 | +2.95 | -2.17 | 0.0005 | 0.0035 |
| C30 | holdout 2022 to Oct 2026 | 1012 | +8.12 | 8218 | 1.28 | +12.88 | +4.14 | -3.34 | 0.0020 | 0.0100 |
| C30 | last 2 years | 415 | +7.79 | 3231 | 1.22 | +14.90 | +2.06 | -6.72 | 0.1060 | 0.6360 |
| C30 | full sample | 2168 | +5.62 | 12188 | 1.28 | | | | | |
| H1 | design 2016 to 2021 | 1492 | +2.38 | 3554 | 1.27 | +1.90 | +2.95 | -1.50 | 0.0000 | 0.0035 |
| H1 | holdout 2022 to Oct 2026 | 1292 | +6.96 | 8994 | 1.33 | +11.27 | +3.08 | -1.85 | 0.0010 | 0.0060 |
| H1 | last 2 years | 544 | +5.17 | 2811 | 1.20 | +12.57 | -1.31 | -5.69 | 0.1235 | 0.6360 |
| H1 | full sample | 2784 | +4.51 | 12548 | 1.31 | | | | | |
| H2 | design 2016 to 2021 | 1335 | +3.06 | 4089 | 1.29 | +3.72 | +2.40 | -1.55 | 0.0000 | 0.0035 |
| H2 | holdout 2022 to Oct 2026 | 1142 | +8.90 | 10165 | 1.37 | +15.28 | +3.65 | -1.01 | 0.0000 | 0.0035 |
| H2 | last 2 years | 465 | +9.57 | 4448 | 1.33 | +18.10 | +2.78 | -3.03 | 0.0395 | 0.2765 |
| H2 | full sample | 2477 | +5.75 | 14254 | 1.34 | | | | | |

**Points on the 12 chart days** (C5 shown for reference)

| Day | type | C30 | C5 | H1 | H2 |
|---|---|---|---|---|---|
| 2025-04-09 | best | +1568.2 | +1641.5 | +1743.1 | +1625.6 |
| 2025-10-10 | best | +764.1 | +764.1 | +764.1 | +764.1 |
| 2026-06-05 | best | +643.4 | +641.2 | +478.4 | +584.7 |
| 2024-09-03 | best | +392.6 | +392.6 | +392.6 | +392.6 |
| 2025-11-18 | worst | -345.2 | -76.0 | -76.0 | -249.8 |
| 2026-02-20 | worst | -314.7 | -44.0 | -107.5 | -211.7 |
| 2026-06-12 | worst | -306.4 | -13.5 | -97.6 | -105.6 |
| 2026-07-28 | worst | -302.5 | -241.1 | -85.5 | -86.5 |
| 2026-05-27 | typical | -36.4 | -91.7 | -103.7 | -89.5 |
| 2023-10-26 | typical | -18.3 | +69.8 | +4.2 | -7.3 |
| 2024-08-13 | typical | +2.1 | +12.1 | -38.3 | +2.1 |
| 2023-09-28 | typical | +25.6 | +35.1 | +25.6 | +25.6 |
| total of the 12 days | | +2073 | +3090 | +2900 | +2644 |

Chart: H1_vs_C30_cumulative.png (C30, H1 and H2 cumulative net points). Trades: trades_H1.csv, trades_H2.csv.

### Plain reading

* H2 beats C30 on almost every line in the holdout: +8.90 against +8.12 per trade, 40.9 against 33.1 points a week, profit factor 1.37 against 1.28, drawdown -1,074 against -1,202, and +7.8 against +7.0 at double cost. Both sides improve (long +15.3, short +3.6). It also helps in the design years (+3.06 against +3.43 per trade but more total, 4,089 against 3,969, with a better profit factor) and over the last 2 years (+9.6 per trade, chance score 0.040, which does not survive Holm over 7 tests at 0.28).
* H1 does less. In the holdout it makes more total points (8,994 against 8,218) and has a smaller drawdown (-980), but each trade earns less (+6.96) and it was weaker than C30 in the design years (+2.38 per trade, 3,554 total against 3,969). Shorts are negative in the last 2 years (-1.3). So checking exits every 5 minutes helps a little in some periods and hurts in others.
* The stop idea fixes what the charts showed. On the four worst C30 days H2 loses 654 points against 1,269 for C30, and H1 loses 367. Neither helps on 2026-05-27, a typical day (C30 -36, H2 -90, H1 -104). On the best days both are close to C30 (H1 gave up some on 2026-06-05, +478 against +643).
* Both are still carried by a few big trend days. Without the best 5% of days H2 is -1.0 per trade and H1 -1.9, against -3.3 for C30, a smaller dependence but still negative.
* Honest limits: H2's stop and H1's 5 minute exit were chosen after seeing the C30 charts and the C5 result, the holdout is the same data that gave the idea, and only one stop size was tried. Treat H2 as the best lead so far and the next thing to pre register and test forward, not as proven.
