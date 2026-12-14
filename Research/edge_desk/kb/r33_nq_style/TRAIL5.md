# 5 minute candle trailing stop and re entries on the profitable NQ rules

Spec: spec_trail5.json, sha256 27e73b83cf8fbeb16ffc2bfcea4aab12ca9f2d69a0c42d6c40901f840217b737 (written before the run, not changed).
Numbers: trail5_results.csv (152 rows, every strategy and variant, all splits). Code: trail5.py, trail5_combine.py. Research only, no broker calls.

## What was run

Strategies: N2 (noise breakout with the 0.5 band width stop), C30 (same rule, no stop), ORB15 (rebuilt from the frozen text of nq_orb15.py, read only), and the leads B3 OR5, C2 and C3. Everything runs on 1 minute bars with the study costs (0.25 slip and 0.305 commission a side, one extra tick on stop and touch trail exits).

Trail variants. T5: from the first completed 5 minute bar after entry the stop sits at that bar low (high for shorts), only tightens, the original stop stays as a floor, and it is hit on a touch. T5C: same levels but only a 1 minute close beyond the level exits, at the next open, with no extra tick. T5_05R: T5 switched on after +0.5R. T5_2: the lower low of the last two completed 5 minute bars. All keep the strategy own exits (band, VWAP, 15:55, targets).

Re entry. Same direction only, only after a stop or trail exit, never after a thesis exit. Caps 0 to 3 a day. Noise rules have two triggers: chk (the next 30 minute check still beyond the band) and fast (first 5 minute close beyond the exited trade high or low while still beyond the band). The other rules re enter on a 5 minute close back beyond the stop out level, using the original stop and target.

Reference for every paired diff: BASE_pub (N2, C30: the published rule, unlimited re entry at checks) and BASE with cap 0 (the others, which is the published rule). Daily points are summed over a common calendar of 2,304 sessions with zero on no trade days. Holm covers 135 tests (identical zero diff rows excluded). Topstep figures use 3 MNQ at 6 dollars a point.

Notes. BASE rows differ a little from the earlier study for B3, C2 and C3 because this run uses 1 minute bars and the calendar drops contract roll weeks. N2 BASE_pub matches the earlier S0 exactly (2,392 trades, +6.65). ORB15 re entries stop at 11:25 (its own signal window), not 10:25. ORB15 is not itself a proven edge here (t 1.2 a day), nor are B3, C2 or C3.

## Reference rules (BASE)

| rule | trades a day | win | points a trade | points a day | Sharpe | t (day) | design / holdout / last 2y a day | $150 day share | worst day | worst 10 days |
|:--|--:|--:|--:|--:|--:|--:|:--|--:|--:|--:|
| N2 | 1.04 | 34% | 6.65 | 6.91 | 1.42 | 4.64 | 3.21 / 10.99 / 12.39 | 29% | -$2,471 | -$2,994 |
| C30 | 0.91 | 40% | 6.73 | 6.12 | 1.18 | 3.88 | 2.97 / 9.60 / 10.48 | 30% | -$2,646 | -$4,621 |
| ORB15 | 0.97 | 43% | 2.55 | 2.48 | 0.38 | 1.23 | 1.10 / 4.00 / 2.85 | 34% | -$2,042 | -$7,522 |
| B3 OR5 | 0.77 | 44% | 0.89 | 0.69 | 0.34 | 0.99 | 0.90 / 0.46 / -0.63 | 23% | -$1,238 | -$2,417 |
| C2 | 0.60 | 46% | -0.54 | -0.32 | -0.14 | -0.44 | 1.02 / -1.81 / -6.43 | 19% | -$1,979 | -$3,096 |
| C3 | 0.09 | 42% | 2.09 | 0.19 | 0.36 | 1.10 | -0.03 / 0.44 / 0.36 | 15% | -$623 | -$703 |

## Trailing on the 5 minute candle, no re entry (T5 cap 0) and the best trail variant

Columns: points a day, Sharpe, $150 day share, paired daily diff vs BASE (t), worst day.

| rule | BASE | T5 cap 0 | diff (t) | T5 worst day | best trail variant | pts a day | Sharpe | $150 share | diff (t) | Holm p |
|:--|--:|--:|:--|--:|:--|--:|--:|--:|:--|--:|
| N2 | 6.91 | 0.47, Sh 0.30, 14% | -6.44 (-4.61) | -$1,472 | T5_05R cap 3 chk | 2.66 | 0.92 | 25% | -4.25 (-3.80) | 0.013 |
| C30 | 6.12 | 0.69, Sh 0.40, 15% | -5.42 (-3.71) | -$1,385 | T5_05R cap 3 chk | 2.91 | 0.83 | 29% | -3.21 (-3.14) | 0.11 |
| ORB15 | 2.48 | -2.04, Sh -0.80, 13% | -4.52 (-2.38) | -$1,159 | T5_05R cap 2 | -0.80 | -0.14 | 35% | -3.29 (-3.43) | 0.046 |
| B3 OR5 | 0.69 | 0.41, Sh 0.23, 19% | -0.28 (-0.84) | -$1,040 | T5_2 cap 0 | 0.76 | 0.39 | 21% | +0.07 (0.31) | 1.00 |
| C2 | -0.32 | -0.24, Sh -0.20, 9% | +0.08 (0.13) | -$1,093 | T5_05R cap 0 | 0.15 | 0.08 | 17% | +0.48 (1.25) | 1.00 |
| C3 | 0.19 | -0.04, Sh -0.07, 11% | -0.23 (-2.08) | -$428 | T5_05R cap 0 | 0.16 | 0.30 | 14% | -0.04 (-0.70) | 1.00 |

Other trail styles behave the same. For N2 the cap 0 versions give T5C 0.85, T5_05R 0.67 and T5_2 0.50 points a day against 6.91. For C30 they give 1.02, 0.68 and 0.60 against 6.12.

How the trail changes N2 and C30: win rate stays near 35 percent but the average win collapses, because the trail takes the trade out at the low of the last 5 minute bar long before the band or VWAP exit. The rule earns its money from a few big trend days and the trail cuts exactly those. Worst day does shrink (N2 from -$2,471 to -$1,472) but the daily income falls by more than 90 percent, so risk per dollar earned is worse (Sharpe 1.42 to 0.30).

By halves, T5 cap 0 on N2 earns -0.80 a day in design and +1.87 in holdout, against 3.21 and 10.99 for BASE. The paired diff is negative with t of -3.9 and -3.4 in the two halves.

## Does the trail turn anything positive?

Positive means mean above zero with t above 2 in both design and holdout. Only the BASE rows of N2 (with re entries capped at 1 to 3) and C30 meet that, and they are the published rules. No trail variant of any rule does, and none turns C2, B3 or C3 into something with t above 2.

Statistically supported diffs (Holm p below 0.05): 61 variants, all NEGATIVE. They are nearly every N2 and C30 trail row, ORB15 T5 with cap 2 or 3, ORB15 T5_05R with caps 1 to 3, and B3 T5 and T5_05R with caps 2 to 3. There is not one positive diff that survives Holm. The best positive diffs are tiny and untested: B3 T5_2 +0.07 (t 0.31), C2 T5_05R +0.48 (t 1.25).

Average paired diff in points a day by trail style (all caps pooled):

| rule | BASE (cap only) | T5 | T5C | T5_05R | T5_2 |
|:--|--:|--:|--:|--:|--:|
| N2 | -0.96 | -6.69 | -5.86 | -5.47 | -6.03 |
| C30 | 0.00 | -5.85 | -5.12 | -4.42 | -5.19 |
| ORB15 | -0.86 | -5.73 | -5.12 | -3.71 | -5.04 |
| B3 OR5 | -0.94 | -1.01 | -0.85 | -0.87 | -0.58 |
| C2 | -0.03 | -0.74 | -0.32 | +0.07 | -0.70 |
| C3 | 0.00 | -0.23 | -0.09 | -0.04 | -0.08 |

T5C (exit only on a close) and T5_05R (wait for +0.5R) lose least, which says the damage is the tightness, not the fill. None of them is a gain.

## Do re entries pay?

Re entries after a stop or trail exit, taken as their own trades (pooled over all caps):

| rule | win rate of re entries | mean points a re entry | first entries for comparison |
|:--|--:|--:|--:|
| N2 | 40% | +1.12 | see below |
| C30 | 42% | +0.39 | |
| ORB15 | 35% | -0.79 | |
| B3 OR5 | 28% | -1.90 | |
| C2 | 30% | -2.28 | |
| C3 | none occur | | |

N2 is the one place they look good. With the published stop (BASE) the capped re entry rows give re entries that average +11.0 points (554 trades, 33 percent win) against +5.5 for first entries (BASE cap 3 chk). But the published rule already re enters at the next check, so the cap only trims it: BASE cap 3 chk is +6.97 a day against 6.91, diff +0.07 (t 0.87). That is no gain. The fast trigger does worse than the check trigger (BASE cap 3 fast 5.83, diff -1.07, t -1.72), averaged over all noise variants it is about 0.9 a day worse.

With a trail on, re entries do not rescue it. T5 cap 3 chk on N2 has 2,817 re entries averaging +0.07 points, and the fast trigger averages -1.21. More trades mean more costs: N2 trades a day go from 1.04 to 1.5 to 1.7.

For ORB15, B3 and C2 re entries lose on average (BASE caps 1 to 3 lower daily points, B3 cap 1 diff -0.83, t -3.2, Holm 0.09). The freak trade is not usually a freak: after a stop on those rules the move is mostly over.

More re entries are better than fewer only in the pooled diff by cap on the noise rules, because cap 0 blocks something the published rule does anyway. Going from cap 1 to 3 changes little (N2 -5.2 to -4.9 a day diff with trails).

## Topstep view (3 MNQ)

The trail does shrink bad days and the 10 day drawdown on N2 and C30 (N2 worst 10 days -$2,994 to -$2,446 with T5 cap 0). It also cuts the share of days with $150 or more from 29 percent to 14 percent and the average from $41 to $3 a day. For a combine that needs a profit target that is a worse trade than the drawdown it saves. ORB15 worst 10 days of -$7,522 is the one big risk number, but its trailing versions are negative.

## Verdict

1. Trailing on the 5 minute candle hurts overall. It cut N2 from 6.9 to 0.5 points a day and C30 from 6.1 to 0.7. Every N2 and C30 trail variant loses with t between -3 and -5.8, negative in both halves.
2. Taking profit early by trailing does not work on these rules because their edge is a fat right tail. A 5 minute bar low stop is far too close for a trend day.
3. Re entries do not add. On the noise rules the check trigger is neutral, the fast trigger costs about a point a day. On ORB15, B3 and C2 re entries lose money. With a trail they simply add costs.
4. Nothing turns a dead rule (C2, B3, C3) into a positive one with t above 2 in both halves. Diffs there are within noise.
5. Keep N2 as published: 0.5 band width stop, no trail. If re entries are wanted, BASE cap 2 or 3 at the check is harmless (about +0.1 a day) but it is not evidence of an edge.

## Caveats

1 minute bars cannot show the order of high and low inside a bar, and a trail level updated after a 5 minute bar closes works from the next minute. Fills at the exact stop price are optimistic in fast markets. Tests: 135 with Holm, so a few raw t values near 2 are chance. N2 and C30 share the same entries so they are not independent evidence. Results are before any position sizing rules and ignore the Topstep trailing drawdown mechanics.
