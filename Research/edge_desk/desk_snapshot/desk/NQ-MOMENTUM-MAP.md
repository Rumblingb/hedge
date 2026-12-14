# NQ 5 minute momentum map (10 Dec 2026, Claude, research only)

Rajiv asked: on NQ, after a 5 minute momentum move, where does it carry on, where does it fade, what is a good entry and exit, with news and other factors, for a style of about 36% winners at 2:1 or better, 3 MNQ then add to 5 MNQ when the first target hits. Not a fitted strategy: a map.

Script `run_nq_momentum_map.py`, spec frozen before the first run (sha256 c9c13893...). Data: LSE vault NQ 1m bars, 9 Jun 2016 to 9 Dec 2026 (topped up today by `pull_nq_ext2.py`, budget checked), 2,589 full sessions, regular hours only. Calendar: vault US economic calendar. One clock bug found and fixed before reading results: the vault's bulk backfill rows (created 10 Dec 2025 23:xx) are stamped one hour ahead of UTC; corrected, all 08:30, 10:00 and 14:00 releases now line up.

Definitions (frozen): an impulse is a 5m bar whose body is at least 1.5x the average 5m range of the last ~5 sessions (median average range 18.9 NQ points). Entry at the next minute's open plus 0.25 pt. Reference trade: stop 1 average range, target 2x the stop, out after 60 minutes or at 16:00 NY. Costs: MNQ 1.22 USD round trip (0.61 pt), 0.25 pt entry slip, 0.25 pt more on stops. A 2:1 trade on a coin flip wins 33.3% of the time; that is the bar to beat. 8,879 impulses, about 3.4 a day.

## 1. What happens after a strong 5 minute bar

| move size | n | avg pts +5 min | +15 | +30 | +60 | best average point |
|---|---|---|---|---|---|---|
| any bar (random 60k) | 60,000 | -0.2 | -0.3 | -0.2 | -0.3 | none |
| 1.5 to 2x range | 5,334 | -0.2 | -0.5 | -0.1 | +0.7 | +0.7 at 59 min |
| 2 to 3x range | 2,796 | +0.5 | +1.4 | +1.0 | +2.7 | +3.0 at 52 min |
| 3x range and up | 749 | +2.7 | +0.9 | -0.7 | +3.6 | +4.5 at 54 min |

None of these is different from zero (t between -1.4 and -0.2). In the next 60 minutes the median best run in the move's direction is 31.5 points and the median worst run against it is 29.0 points, and the best point comes after 22 minutes (median). The move after an impulse is close to a coin flip in both size and direction. The only hint: the bigger the bar, the less it fades in the first 5 minutes.

## 2. The 2:1 trade and the grid

| stop | target | win % | avg win / avg loss | profit factor | R a trade after costs | first half / second half |
|---|---|---|---|---|---|---|
| 0.5 range (~9 pts) | 2:1 | 31.4 | 1.80 | 0.82 | -0.20 | -0.32 / -0.08 |
| 1 range (~19 pts) | 2:1 | 34.4 | 1.78 | 0.93 | -0.06 | -0.13 / 0.00 |
| 1 range | 3:1 | 28.8 | 2.39 | 0.96 | -0.05 | -0.13 / +0.02 |
| impulse bar's far end | 2:1 | 42.6 | 1.34 | 1.00 | -0.01 | -0.02 / +0.01 |
| impulse bar's far end | 3:1 | 41.9 | 1.40 | 1.01 | 0.00 | -0.02 / +0.02 |

Following an impulse wins about 1 point more often than a coin flip (34.4% against 33.3%). That is worth about the cost, so the net is zero to slightly negative. Tighter stops are worse because costs and slippage are a bigger share of the risk. Average win to average loss comes out near 1.8, not 2, because many trades end on the 60 minute clock before either level. Fading every impulse is worse than following (-0.12R).

## 3. Where it fades and where it holds (reference trade, follow)

| condition | n | win % | PF | R | halves | last 12 months |
|---|---|---|---|---|---|---|
| all impulses | 8,879 | 34.4 | 0.93 | -0.06 | -0.13 / 0.00 | -0.06 |
| first impulse of the day | 2,179 | 36.7 | 1.00 | 0.00 | -0.04 / +0.04 | -0.06 |
| 3x range and up | 749 | 36.2 | 1.08 | 0.00 | -0.15 / +0.16 | +0.25 |
| FOMC afternoon | 161 | 38.5 | 1.14 | +0.03 | -0.15 / +0.17 | too few |
| 09:30 to 10:00 NY (14:30 to 15:00 UK) | 2,586 | 35.3 | 0.98 | -0.02 | -0.07 / +0.03 | -0.10 |
| gap the same way as the move | 4,128 | 35.4 | 0.96 | -0.04 | -0.09 / +0.02 | +0.01 |
| VIX 20 and up | 2,645 | 33.6 | 0.93 | -0.05 | -0.12 / +0.01 | +0.08 |
| **already over 1 daily ATR from the open** | 1,139 | 30.5 | 0.75 | **-0.19** | -0.23 / -0.11 | -0.20 |
| **within 30 min after a 10:00 or 14:00 release** | 387 | 31.3 | 0.79 | **-0.13** | -0.06 / -0.17 | -0.30 |
| **14:00 to 15:00 NY (19:00 to 20:00 UK)** | 826 | 31.7 | 0.86 | **-0.13** | -0.19 / -0.07 | -0.36 |
| **move crosses VWAP against the bar** | 1,621 | 33.4 | 0.86 | **-0.11** | -0.18 / -0.04 | -0.23 |
| 08:30 release days (CPI, payrolls and others) | 2,027 | 34.4 | 0.96 | -0.06 | -0.19 / +0.05 | -0.10 |

Where it fades (negative in both halves): chasing once the day has already travelled more than one daily ATR from the open; chasing in the first 30 minutes after an in session release; 14:00 to 15:00 NY; impulses that go against VWAP. Fading those spots is not profitable either (about -0.1R); they are places to stand aside, not to reverse.
Where it holds best: the first impulse of the day, very large bars (3x range and up), and after the FOMC statement. None of these is positive in both halves, and none clears costs reliably.

By year (follow, R): 2016 to 2021 all negative (worst 2017, -0.26); 2022 +0.04, 2023 +0.11 (t 2.0), 2024 -0.03, 2025 -0.05, 2026 -0.04.

## 4. Adding size when the first target hits (3 MNQ to 5 MNQ)

2,771 first targets hit. Adding at the target with a stop back at +1 stop and a target at +4 stops (2:1 on the add): 35.7% winners against a 34.1% coin flip, PF 1.02, -0.05R per add after costs (first half -0.15, second +0.04, last 12 months +0.11). Hitting the first target does not make the next leg more likely than chance. Adding raises size, not edge.

## What this means for the stated style

- At exactly 2:1, a 36% win rate gives PF 1.13, not 1.5. PF 1.5 at 36% needs winners 2.7x the losers.
- A mechanical 5 minute momentum entry on NQ gives about 34% at 2:1 before the clock, and PF about 0.93 after costs. So if Rajiv's results are real, the edge comes from how he picks trades (context, levels, reading the tape), not from the 5 minute momentum itself.
- The fastest honest test is his own trade log: entry and exit times, side, size and price for every trade (Topstep export). desk/topstep/trades.csv is empty today. With that log each trade can be tagged with the conditions above and compared with the same conditions at random.

Verdict: no edge in following or fading 5 minute NQ momentum, in any condition tested, after costs. The map is still useful for where not to chase. Added to the evidence; DEAD-ENDS already covers 1 to 5 minute momentum.
