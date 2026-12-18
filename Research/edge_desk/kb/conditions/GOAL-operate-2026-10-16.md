# Goal: operate the book in today's conditions. Set by Rajiv, 16 Oct 2026

Run our strategies continuously in paper, read the conditions each day (VIX, news, fundamentals, global: Asia, oil,
yields), and let the conditions decide how much attention each rule gets, never the rule's size, until a rule has
forward evidence. Prop first for intraday, the brokerage for the rest. Do what is required; report what changed.

## What runs (all paper, no real money order from any agent)
| Loop | When | What | Where |
|---|---|---|---|
| Desk blackbox | 14:05, 20:50, 21:25 UK weekdays | Paper and shadow book, proof tracker | desk/BLACKBOX_STATUS.md |
| DIPDAY runner | every 10 minutes 13:00 to 23:50 UK weekdays | Alpaca paper orders for the dip day rule, fills against the model | edge_desk_kb/live/ |
| Conditions brief | 13:30 and 21:35 UK weekdays | Markets, matching conditions, how our rules did in them, book state | vault Agent-Claude/live/conditions-*.md |

## What the condition slices say (history, not rules; not pre registered)
* After a VIX jump plus a big Asia drop plus a down week (like 16 Oct): the dip day did about 3 to 4 times its normal
  (QQQ +115bp, SPY +111bp, IWM +121bp a trade, about 30 cases each). The noise breakout did worse (-0.61R a day, 22 days).
* VIX at 20 or more roughly doubles the dip day's average. Dip day entries on Fridays averaged about zero on QQQ and SPY.
* None of this changes a size. If it holds in forward paper it becomes a pre registered test.

## Weekly
Saturday: one forward row per rule, the conditions of the week, what changed. Rules with 30 forward trades get judged.
