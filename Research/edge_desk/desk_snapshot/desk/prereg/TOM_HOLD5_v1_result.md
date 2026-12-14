# TOM_HOLD5_v1 result (stage 1, historical)

Run 2026-10-08 19:45 UK, once, exactly as desk/prereg/TOM_HOLD5_v1.md says. Rule text sha256 96f5dd746d2a643fce4f5905ba28919a2eacad75a4e63d9f126e03a5f2e5562b (matches the prereg file). Research only, no orders.

## Verdict: STAGE 1 PASS, NOT YET PROMOTED

gates 1 to 5 pass and the last 2 years are not negative; promotion also needs the 24 event forward net mean above zero, which is stage 2 and not yet possible.

Stage 2 (forward events from Fri 30 Oct 2026, judged at 24 events) has not started. Whatever stage 1 says, the rule cannot be PROMOTED before stage 2.

## Data

SPY daily close, dividend adjusted (harness load_daily series). 405 month ends, entry 1993-01-29 to 2026-09-30 (last exit Wed 7 Oct 2026). Dropped for a missing SPY price: 0.
Trade: buy at the close of the last NYSE session of the month, sell at the close of the 5th session after. Costs 1 bp per side headline (2 bp round trip), 5 bp per side stress.

## Gates

| gate | statistic | result |
|---|---|---|
| 1 net mean at 1 bp per side above zero | +41.31 bp per trade (gross +43.31), sd 238.9 bp, hit rate 62.2% | PASS |
| 2 both halves above zero | first half +40.06 bp, second half +42.54 bp | PASS |
| 3 Holm adjusted one sided p at most 0.05 (calendar and seasonal family, m = 9) | t by month 3.48 (by year 2.93), raw one sided p 0.0002, Holm p 0.0016 | PASS |
| 4 placebo p at most 0.10 | p 0.0438, placebo mean +21.49 bp (10000 draws of 405 random 5 session windows from 8475 possible, seed 20261008) | PASS |
| 5 stress: net mean at 5 bp per side above zero | +33.31 bp per trade | PASS |
| 6 last 2 years not negative (caps at KEEP TESTING) | 24 month ends 2024-10-31 to 2026-09-30: mean +12.19 bp, hit rate 62.5%, worst -985.4 bp (full sample worst -1378.0 bp) | PASS |

Other numbers: deflated Sharpe 0.974, family variants 9. The placebo reads "10,000 random 5 session windows" as 10,000 placebo means of 405 random windows each (the harness method), compared with the rule's mean.

## Caveats from the prereg, unchanged

The turn of month idea is published, so the history is not a clean out of sample test. Days 1 to 3 of this trade are the same returns as TURN_OF_MONTH, so this is not independent evidence of that rule. With one trade a month the 24 event forward test has almost no power: it can kill the rule or fail to confirm it, it cannot prove it. Nothing here changes the rule; a different hold, filter or instrument is a new pre registration.
