# NQ 5 minute structure strategies and leverage (10 Dec 2026, Claude, research only)

Rajiv asked: build trades mostly on earlier tops and bottoms, on the same side as the market; after a heavy move, find where to enter instead of chasing; test several 5 minute strategies; and how to use the leverage he has to scale.

Script `run_nq_structure_tests.py`, spec frozen before the run (sha256 dbbb1a12...). Data as in desk/NQ-MOMENTUM-MAP.md: LSE vault NQ 1m, 9 Jun 2016 to 9 Dec 2026, 2,589 sessions, regular hours. Swing top or bottom: a 5m bar higher (lower) than the 3 bars each side, known only 3 bars later. Heavy move: 3 bars covering at least 3 normal 5m ranges (about 57 points). All exits 2:1 or the stop, out after 60 minutes. Limit orders fill only when price trades 1 tick through. Costs: MNQ 1.22 USD round trip, 0.25 pt slippage on market entries and stops. Each strategy is compared with 100 runs of random entries using its own entry times and stop sizes.

## Results (all 12 fail the gate)

| strategy | trades a day | win % | avg win / avg loss | PF | R a trade | USD per MNQ a trade | halves (R) | random entries (R) |
|---|---|---|---|---|---|---|---|---|
| S1 heavy move, buy the 50% pullback | 0.39 | 42.6 | 1.25 | 0.93 | -0.04 | -3.6 | -0.06 / -0.01 | -0.03 |
| S2 heavy move breaks a swing, buy the retest | 0.13 | 33.7 | 1.61 | 0.82 | -0.08 | -5.2 | +0.01 / -0.16 | -0.06 |
| S3 any swing break, buy the retest | 4.0 | 38.6 | 1.43 | 0.90 | -0.08 | -2.6 | -0.11 / -0.05 | -0.07 |
| S4 up structure, buy at the last bottom (and the reverse) | 1.05 | 36.9 | 1.49 | 0.87 | -0.11 | -3.3 | -0.20 / -0.04 | -0.06 |
| S5 double top or bottom rejection | 6.5 | 34.4 | 1.70 | 0.89 | -0.15 | -2.1 | -0.22 / -0.08 | -0.12 |
| S6 heavy move fails past 50%, fade it | 0.85 | 47.5 | 1.07 | 0.97 | -0.03 | -1.3 | -0.03 / -0.03 | -0.03 |
| S1 same side only | 0.33 | 41.0 | 1.19 | 0.83 | -0.08 | -9.2 | -0.12 / -0.03 | -0.03 |
| S2 same side only | 0.10 | 33.1 | 1.77 | 0.87 | -0.09 | -3.7 | -0.03 / -0.13 | -0.05 |
| S3 same side only | 2.6 | 39.3 | 1.48 | 0.96 | -0.06 | -1.1 | -0.12 / -0.01 | -0.06 |
| S4 same side only | 0.67 | 37.6 | 1.52 | 0.91 | -0.07 | -2.2 | -0.15 / -0.01 | -0.07 |
| S5 same side only | 1.9 | 36.1 | 1.70 | 0.96 | -0.11 | -0.8 | -0.15 / -0.08 | -0.12 |
| S6 same side only | 0.22 | 45.3 | 1.34 | 1.11 | -0.04 | +5.5 | -0.11 / +0.02 | -0.03 |

"Same side" means the trade agrees with the day's move from the open and with the side of VWAP. Holm p is 1.0 for every cell. No strategy beats its own random entries: tops and bottoms on 5m NQ behave like any other price.
What the numbers say about entries after a heavy move: waiting for the 50% pullback (S1) or fading a failed move (S6) loses less than chasing (about -0.04R against -0.06R to -0.19R in the momentum map), because the stop is wide and costs are a smaller share. Less bad, not good.

## How each strategy is coded (the pattern to reuse)

1. Freeze the rule in a dict and print its sha256 before running.
2. Walk each session bar by bar, using only bars already closed (swings are known 3 bars after the pivot).
3. A signal writes an order: market at the next minute, or a limit at a level that lives 60 minutes, with a cancel price.
4. Fill on 1m bars only if price trades through; if the fill minute also hits the stop, it is a loss.
5. Exit on stop, target or time, with costs and stop slippage.
6. Judge against random entries with the same times and stops, both halves, and Holm across every rule tried.

## Leverage: how much to risk (simulation, 20,000 paths, 3 trades a day, 60 days)

Combine style: reach +3,000 USD before a 2,000 USD trailing drawdown (by trade, stricter than end of day). 1 MNQ at a 19 point stop risks about 38 USD.

| your real edge | risk a trade | about MNQ | pass | fail |
|---|---|---|---|---|
| none (33% at 2:1) | 120 USD | 3 | 11% | 73% |
| none | 400 USD | 10 | 22% | 78% |
| PF 1.13 (36% at 2:1) | 120 USD | 3 | 30% | 49% |
| PF 1.13 | 400 USD | 10 | 30% | 69% |
| PF 1.5 (36% at 2.67:1) | 80 USD | 2 | 80% | 3% |
| PF 1.5 | 120 USD | 3 | 85% | 12% |
| PF 1.5 | 200 USD | 5 | 70% | 30% |
| PF 1.5 | 400 USD | 10 | 51% | 49% |

Half Kelly risk on 2,000 USD of room: none 0; PF 1.13 about 40 USD (1 MNQ); PF 1.5 about 120 USD (3 MNQ). On a 1,000 USD room account, halve it.
Trades needed to prove the edge (t of 2): PF 1.5 at 36% about 120 trades; PF 1.13 at 36% about 1,300 trades.

Leverage multiplies an edge; it does not make one. With no edge, bigger size only turns the account into a coin toss. With PF 1.5, 3 MNQ is about right and 5 MNQ already raises the failure rate from 12% to 30%. The add from 3 to 5 MNQ at the first target showed no extra edge in the momentum map.

## Verdict

No edge in 5 minute NQ structure trading (swing breaks, retests, structure pullbacks, double tops and bottoms, pullbacks and fades after heavy moves) in any of the 12 frozen cells. Together with the momentum map, the evidence says a mechanical 5 minute NQ rule is not the source of an edge. If Rajiv's own results are real, they come from his trade selection, and the next test is his own trade log.
