# Stop management on the NQ style setups: breakeven and trailing

Spec file: spec_stops.json, sha256 ba9dd6f9e10e4ef9be6c6945a24e173194ac86c6e9269ec8e15e5c5ddd386316 (written before any run, not changed).
Raw numbers: stops_results.csv (every setup and variant, all splits). Code: stops.py, stops_n2.py, stops_combine.py.

## What was tested

Entries are exactly the E0 entries of the earlier study. The S0 run reproduces the old E0 trade counts and mean points to three decimals for all 11 setups, so the pairing is clean. Only the stop handling changes.

Variants. S0 is the original stop and target. BE1 and BE05 move the stop to the entry price once the bar high (low for shorts) touches +1R or +0.5R. TR_R trails 1R behind the best price after +1R. TR_SW trails the latest confirmed 5 minute swing low (fractal 2 each side, minus 0.25) after +1R. TR_BAR trails the low of the last completed 5 minute bar after +1R. The three trailing styles run with the original target (_T) and with no target (_N). C2 has no target, so only one version is shown.

Rules that keep it honest. A stop that moves after a bar closes only works from the next bar. If a bar hits both stop and target, the stop counts first. Gaps fill at the open if worse. Costs are 0.25 slip and 0.305 commission per side, plus one extra tick on every stop exit, including breakeven and trailing exits. R is the original stop distance. Swings and 5 minute bars must start after the entry.

Setups: A2 k0.75, A3 k0.75 with 2R target (the best k by mean with a 2R target; T1R versions left out because the +1R trigger is the target), B2 OR5 and OR10, B3 OR5, B4 OR5 and OR10, C2, C3, D fractal 2 and fractal 3 first pullback (2R). Same windows and time exits as before.

Statistics. The paired difference is the variant minus S0 on the same trade, in points after costs. t is clustered by week. Holm adjustment covers all 90 non baseline variants, N2 included. Splits: design 2016 to 2021, holdout 2022 on, last two years from 10 Dec 2024.

## Best and worst variant per setup (mean points per trade, paired diff vs S0)

| setup | S0 mean (t) | best variant | mean | diff (t) | worst variant | mean | diff (t) |
|:--|:--|:--|--:|:--|:--|--:|:--|
| A2 k0.75 | -3.59 (-3.59) | TR_SW_N | -2.49 | +1.11 (1.63) | TR_SW_T | -3.33 | +0.27 (0.76) |
| A3 k0.75 2R | -0.57 (-0.63) | TR_SW_N | -0.29 | +0.28 (0.36) | TR_BAR_N | -1.34 | -0.77 (-1.16) |
| B2 OR5 | -2.09 (-1.66) | BE05 | -1.88 | +0.20 (0.33) | TR_BAR_T | -2.41 | -0.32 (-0.66) |
| B2 OR10 | -2.97 (-2.25) | BE05 | -2.82 | +0.15 (0.38) | TR_SW_N | -3.10 | -0.14 (-0.82) |
| B3 OR5 | 1.10 (1.37) | TR_BAR_N | 1.17 | +0.07 (0.10) | BE05 | 0.47 | -0.63 (-1.44) |
| B4 OR5 | -1.52 (-0.92) | TR_SW_N | -0.05 | +1.47 (3.01) | BE05 | -1.82 | -0.29 (-0.45) |
| B4 OR10 | -1.91 (-1.14) | TR_BAR_N | -0.59 | +1.32 (1.21) | BE05 | -2.46 | -0.55 (-0.96) |
| C2 | 0.53 (0.45) | TR_BAR_T | 0.82 | +0.30 (0.95) | BE05 | 0.30 | -0.22 (-0.57) |
| C3 | 1.59 (0.91) | BE1 | 1.64 | +0.05 (0.11) | BE05 | 0.95 | -0.64 (-0.88) |
| D f2 first 2R | -0.85 (-1.65) | TR_SW_N | -0.62 | +0.23 (0.61) | TR_BAR_N | -1.08 | -0.23 (-0.73) |
| D f3 first 2R | -0.50 (-0.84) | BE1 | -0.59 | -0.10 (-0.36) | BE05 | -0.75 | -0.25 (-0.61) |
| N2 (per trade) | 6.65 (4.57) | BE1 | 5.53 | -0.51 (-1.18) | TR_BAR | 2.73 | -1.89 (-2.54) |

"Best" and "worst" are by mean points, so they are picked after the fact and flatter the best column. The only raw diff with t above 3 is B4 OR5 TR_SW_N (diff +1.47, t 3.01, design t 1.98, holdout t 2.28). After Holm across 90 tests its p is 0.23, and its mean is still slightly negative at -0.05. Only one diff survives Holm at 5 percent: N2 TR_SW, and it is a loss versus S0.

## Does breakeven help?

No. It is roughly neutral to slightly harmful. Average paired diff across the 12 setups is -0.08 points for BE1 and -0.22 for BE05. Positive diff in 3 of 12 setups for BE1 and 4 of 12 for BE05. The biggest positive is A2 BE05 (+0.85, t 1.43) and the biggest negative is C3 BE05 (-0.64) and N2 BE05 (-0.84, t -1.67). None is significant after Holm.

Why it does little: breakeven does turn some losers into small losses (the cost of a stop exit), but it also kills winners. Win rate falls (N2 goes from 34 percent to 24 percent with BE05) and the average loss shrinks, with the two roughly cancelling.

## Shaken out rate

Of the trades stopped at breakeven, how many then went on to reach the original target (2R where the setup has no target)? Pooled over the 11 entry setups:

| variant | breakeven exits | armed trades | price later reaches the target | S0 trade actually won |
|:--|--:|--:|--:|--:|
| BE1 | 2,624 | 6,863 | 27.4% | 18.4% |
| BE05 | 7,048 | 11,586 | 24.8% | 17.1% |

By setup (BE1, reach rate): A2 12%, A3 44%, B2 OR5 7%, B2 OR10 2%, B3 39%, B4 OR5 10%, B4 OR10 9%, C2 8%, C3 14%, D f2 34%, D f3 28%. The setups with mean reversion style targets (A3, B3, D) are the ones where breakeven gets shaken out most, which is why breakeven hurts them most. For N2 there is no target, so I used +2R on the highs: 51 percent of BE1 exits and 44 percent of BE05 exits later reached +2R before 15:55.

## Trailing stops

Paired diff positive in 6 of 11 setups for TR_R_T and TR_BAR_T, 5 of 11 for TR_SW_T, 4 or 5 of 10 for the no target versions. Typical size is a few tenths of a point, always inside noise. Removing the target helps the fade setups a little (A2, B4, D) and does not rescue them. The mean of every trailing variant in a dead setup stays at or below zero except where S0 was already positive (B3, C2, C3).

Does any trailing variant turn a dead setup positive with t above 2 in both halves? No. No variant of any entry setup has a positive mean with t above 2 in both design and holdout. The closest is B4 OR5 TR_SW_N (mean -0.05, design diff t 1.98, holdout diff t 2.28), but the level itself is not positive and Holm kills it. The flat or mildly positive setups (B3 OR5, C2, C3) stay not significant under every stop rule.

## N2, the noise area breakout (the one proven edge)

Rebuilt line for line from noise_stop05.simulate (read only, not imported, because importing it loads the whole algo package). Same band, checks, VWAP exit and flat at 15:55. S0 here is the rule with the 0.5 band width stop (the H2 version), 2,392 trades from 2016 on with roll weeks dropped. R is 0.5 band width. Stops are checked on 1 minute closes, so arming is close based too. Re entries after a stop differ between variants, so the paired diff is on points per session (6.91 for S0).

| variant | n | win | avg win | avg loss | mean pts | mean R | PF | t | diff per session (t) | design diff t | holdout diff t | last 2y diff t |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|:--|--:|--:|--:|
| S0 | 2392 | 34% | 69.2 | -26.2 | 6.65 | 0.15 | 1.39 | 4.57 | base | base | base | base |
| BE1 | 2664 | 29% | 71.5 | -20.8 | 5.53 | 0.11 | 1.37 | 4.17 | -0.51 (-1.18) | -1.91 | -0.41 | -0.37 |
| BE05 | 2968 | 24% | 73.3 | -16.9 | 4.71 | 0.09 | 1.37 | 4.01 | -0.84 (-1.67) | -2.69 | -0.50 | -0.31 |
| TR_R | 3718 | 45% | 39.1 | -26.9 | 3.09 | 0.05 | 1.21 | 4.07 | -1.93 (-2.59) | -2.77 | -1.59 | -0.85 |
| TR_SW | 3019 | 39% | 52.6 | -27.1 | 4.10 | 0.07 | 1.25 | 3.77 | -1.53 (-4.03) | -3.96 | -2.43 | -1.45 |
| TR_BAR | 4233 | 48% | 36.4 | -28.7 | 2.73 | 0.03 | 1.18 | 4.21 | -1.89 (-2.54) | -3.21 | -1.56 | -0.90 |

Every stop management rule makes N2 worse in every split. The edge stays positive (t above 4 on its own) because it comes from letting trend days run to the band or VWAP exit, and any tighter stop cuts the big winners. TR_SW is the only difference that survives Holm (Holm adjusted p 0.005, column holm_p_diff in the csv), and it is a loss. Both halves of N2 S0 are positive with t above 2 (design 3.00, holdout 3.74). Keep N2 exactly as published, with its 0.5 band width stop and no breakeven or trail.

## Caveats

Same data and cost model as the first study. Bar data cannot tell the order of high and low inside a bar, so a bar that arms the stop is treated as arming after the close, which is the cautious choice for the stop variants. N2 roll weeks are approximated (8 calendar days up to the third Friday of the quarter months), not the desk list. A3 uses one k only. 90 tests means a handful of raw t values near 2 or 3 are expected by chance. This is research only: no broker calls, no orders.
