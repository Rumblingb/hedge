# CME bitcoin futures (MBT, MET) edge hunt for Topstep. Run 2026-09-29. Research only.

Code and data in this folder: lib.py (stats, simulator), t1.py (gap fill), t4*.py (Sunday reopen), t236.py (tests 2, 3, 5, 6), t3b.py (US open deep dive).

## Bottom line
No clean survivor. One conditional candidate, one regime dependent near miss, everything else dead.
* Candidate A (test 4): the weekend move keeps going after the Sunday 17:00 CT CME reopen. Passes the 0.85 gate in both halves on 5 years of spot. Only weakly confirmed on 2.3 years of real CME prices, and it needs a fill in the thinnest liquidity of the week. Paper trade first.
* Near miss B (test 3): BTC fades a big QQQ opening gap in the first hour after 08:30 CT. Full sample 0.93 but the older half is 0.76, and the edge died in 2022 and 2023. Only alive in the ETF era.
* CME gap fill (test 1) loses money. The gap does not fill on day one, it continues. The famous "gaps fill within the week" number (71 to 82 percent) is just a random walk crossing a 1 percent gap over a 2 to 5 percent weekly range.
* MET (micro ether) is dead on cost. 0.1 ETH is about $269 of notional (ETH $2,688), so $3 round trip is about 112 bp. Gross edge in ETH was about $1 per contract. MBT: 0.1 BTC is about $8,350 notional, $3.50 round trip is 4.2 bp.

## Product facts checked
* Topstep permits MBT and MET (announced 2026-01-14, topstepbrokerage.com/blog/new-permitted-products-offered-at-topstep). The page's only platform caveat is that micro E-mini contracts are not on the T4 platform; it says nothing on crypto platform support, so confirm in your platform.
* MBT: 0.1 BTC, tick $5 per BTC = $0.50 per contract. MET: 0.1 ETH, tick $0.50 per ETH = $0.05 per contract.
* Each micro counts as one contract against the account max (50K account with 5 contract max = 5 micros).
* All positions flat by 15:10 CT. Reopen 17:00 CT weekdays and Sundays (intercom.help topstep article 8284206).
* Topstep micro commission $0.25 per side, NFA $0.01 per side, exchange fee varies (not found). I used your $2.50 round trip plus 1 tick each side ($1.00) = $3.50 per MBT round trip. Stress cases $6 and $9. MET used $3.00.
* MLL on a 50K account is $2,000 per Topstep help page, you said about $1,000 room; sizing below uses $1,000.
* A Sunday 17:00 CT entry closed by 23:00 CT the same evening is inside one Topstep session and obeys the 15:10 rule.

## Data
* Coinbase spot 15 minute candles, 5 years (2021-09 to 2026-09), BTC and ETH, 262 weekends. Coinbase 1m 364 days from the earlier folder (not needed).
* Real CME hourly from Yahoo BTC=F, ETH=F, NQ=F from 2024-05-07 (about 111 weekends). CME weekend junk bars and the 16:00 CT break bars removed. QQQ daily for cash gap and daily returns.
* Basis: CME hourly close minus spot averages +32 bp (sd 24 bp). CME Sunday first print minus spot: mean 35 bp, sd 45 bp (noisy, thin). Weekend gap on CME vs weekend spot move: correlation 0.94. Spot is a good proxy for direction, poor for the exact first print.
* Yahoo CME volume in the hour after the reopen is 60 to 130 lots (Sunday first hour about 30), versus 1,000 to 2,000 in the US open hour. Real fills will be worse than my 1 tick assumption at the reopen.

## Protocol
Two halves by time (H1 older, H2 newer). t clustered by week. P(mean>0) after 50 percent haircut = Phi(0.5 x mean / clustered se), gate 0.85, per half and full. Placebo = random entries with random direction and the same hold. Daily PnL (zero filled) correlated with QQQ daily returns. Net $ is per one micro after cost. About 200 variants were looked at across all tests, so a full sample 0.9 is not a clean 0.9. Read halves and placebo, not just the best row.

## Test 1: gap fill (Friday 16:00 CT to Sunday 17:00 CT), spot 5y and real CME
Filled by Monday 15:10 CT: 53% (gap 0.2%+), 45% (0.5%+), 36% (1%+), 26% (2%+). Filled by Friday: 82, 77, 71, 58%.
Trade toward the gap from the Sunday open, exit by Monday 15:10 CT or stop or target, 24 variants (threshold 0.3 to 1.5%, stop 0.5x, 1x, none, target 1x or 0.5x gap). Every variant loses. Examples: gap 1%+, stop 0.5x gap, target 1x: net -$14.5 per trade, P 0.26. No stop: net -$40, P 0.13. Fade of gap loses in both halves. Real CME hourly: positive but tiny sample, P 0.60 to 0.61, H1 -$20, H2 +$47, not usable.
Verdict: dead. The opposite (test 4) is what pays.

## Test 4: Monday CME open drift vs weekend move (candidate A)
Signal: gap = Sunday 17:00 CT first price minus Friday 16:00 CT price. Trade in the direction of the gap (continuation).
Spot 5y, hold from Sunday 17:00 CT, cost $3.50:
| hold | gap | n | net $ | t | P full | H1 | H2 |
|---|---|---|---|---|---|---|---|
| 1h | 1%+ | 120 | 10.1 | 1.96 | 0.84 | 0.71 | 0.80 |
| 3h | 1%+ | 120 | 19.5 | 2.31 | 0.88 | 0.75 | 0.83 |
| 4h | 1%+ | 120 | 22.8 | 2.67 | 0.91 | 0.84 | 0.83 |
| 6h (to 23:00 CT) | 0.5%+ | 173 | 27.3 | 3.45 | 0.96 | 0.89 | 0.90 |
| 6h | 1%+ | 120 | 29.6 | 3.05 | 0.94 | 0.87 | 0.87 |
| 7h | 1%+ | 120 | 32.3 | 3.18 | 0.94 | 0.91 | 0.86 |
| to Mon 15:00 CT | 1%+ | 120 | 43.3 | 2.35 | 0.88 | 0.82 | 0.79 |
Smooth across thresholds (0.3 to 1%) and holds (4 to 7 hours). Positive every calendar year (net per trade 2021 $30, 2022 $18, 2023 $21, 2024 $27, 2025 $40, 2026 $28). Placebo random Sun to Thu 17:00 entries with the same 6h hold: p = 0.000 (placebo mean -$0.2, sd $7.5). Trailing 49 hour momentum at other times (Mon to Thu reopen, every hour) is zero, so it is specific to the weekend reopen: signed 6h forward move 43 bp on Sundays vs -2 bp Mon to Thu.
Fragility:
* Entry delay kills it. Enter 15 min late: P 0.91 (0.86/0.83). 30 min late: 0.87 (0.78/0.81). Much of the move happens in the first hour when the book is thinnest.
* Cost stress (0.5% gap, 6h): $6 round trip P 0.94, $9 P 0.92 (H1 0.81).
* Real CME hourly (2024-05 on, 75 weekends at 0.5%): net $18, P 0.71, H1 0.82, H2 0.39 (negative). At 1%+ (52 weekends): net $37, P 0.83, H2 0.59. Enter at 18:00 instead of 17:00 on CME: about zero. Spot over the same window is stronger ($38, P 0.91), so either the CME first print noise (sd 45 bp vs spot) costs the edge or the sample is just small. Standard error on CME is about $17 per trade, so it cannot tell $0 from $27.
* Stops (6h hold, 0.5%+): 0.5% stop P 0.92 (H2 0.79), 1.0% P 0.92 (H2 0.80), 1.5% stop net $25.6, P 0.95, H1 0.91, H2 0.88, worst trade -$167 incl. costs. 1.5% stop is the one that keeps both halves above 0.85.
* QQQ correlation of daily PnL: -0.05. Up gaps and down gaps both work (up net $29, down net $31 at 1%+ and 6h).
Verdict: conditional. Passes the gate on spot, fails independent confirmation on real CME data and on execution realism. Paper trade 15 to 20 weekends before any money.

## Test 2: CME reopen, first hours after 17:00 CT, Mon to Thu (1,045 sessions)
Signals: spot move during the break (16:00 to 17:00), and the hour before the close. Hold 1h and 2h.
Follow the break move: loses (2h net -$8, P 0.00). Fade the break move, top third by size, 2h hold: gross $9.1, net $5.6, t 1.84, P 0.82 (H1 0.74, H2 0.77), placebo p 0.001. All fade 2h: net $1.1. 1h fade: net $0 to -$2. Pre-close hour signal: dead. Unconditional first hour drift: dead.
Verdict: near miss, below gate, and the reopen hour has the worst spreads so the real cost is higher than $3.50.

## Test 3: US equity open, 08:30 CT, QQQ cash gap vs prior close
Following the gap loses (60m gap 1%+: net -$20, P 0.03). Fading the gap works:
| gap | hold | n | net $ | t | P full | H1 | H2 |
|---|---|---|---|---|---|---|---|
| 0.5%+ | 60m | 553 | 6.9 | 2.28 | 0.87 | 0.85 | 0.79 |
| 0.75%+ | 60m | 364 | 10.1 | 2.67 | 0.91 | 0.76 | 0.88 |
| 1%+ | 60m | 226 | 13.5 | 2.98 | 0.93 | 0.76 | 0.91 |
| 1%+ | 30m | 226 | 6.1 | 1.56 | 0.78 | 0.55 | 0.79 |
| 2%+ | 60m | 39 | 35.8 | 3.67 | 0.97 | 0.84 | 0.97 |
Placebo p 0.001. Entering at 08:45 instead of 08:30 drops net to $9.8 (P 0.88); entering 09:30 gives zero. Net per trade by year at 1%+: 2021 $10 (6 trades), 2022 $3.5, 2023 $2.5, 2024 $21, 2025 $31, 2026 $14. Down gaps pay ($22 net, P 0.93), up gaps do not ($6, P 0.70). BTC own overnight move as the signal instead of QQQ: dead. Real CME hourly analog (enter 09:00, 108 days): net $12.5, P 0.81, matching spot on the same days ($11.8), so spot proxy is faithful here. Stops hurt: 1% stop net $10.6 P 0.89 (H1 0.71, H2 0.86); 0.5% stop kills it.
Cost stress: $5 P 0.91, $7 P 0.87 (H1 0.55).
Verdict: fails H1 (older half, before the US spot ETFs). Worth a small live style paper watch, not a survivor. Gross $17 per trade, 0.88 trades per week.

## Test 5: Friday 16:00 London fix (weekly options), last Friday monthly futures expiry
Drift into the fix (2 hours before), long or short: weekly n=261, best short gross $6.5, net $3.0, P 0.62. Monthly n=60, short gross $16, net $12.8, P 0.74, thin. Reversal or continuation after the fix (1h, 2h): weekly best net $1.7 P 0.59; monthly best net $5.2 P 0.63. Mon to Thu controls behave the same as Fridays. Placebo has no real edge to beat.
Verdict: dead.

## Test 6: my own idea, intraday momentum into the US ETF close (mechanism: ETF hedging and close flows)
Signal: BTC move from 08:30 CT to 14:00 CT (or first 30 min, or to 14:30) predicts the 14:00 to 15:00 CT hour, exit 15:00 CT (inside the 15:10 rule). 1,307 days. Follow: gross $0.7, net -$2.8, P 0.07. Fade: net -$4.2. Top half by size and last 30 minutes variants are all negative net. Real CME hourly check: follow net -$2.1 P 0.25, fade -$4.9.
Verdict: dead. No timing edge on the CME close hours.

## Rules for the two candidates (if you paper trade them)
Candidate A, weekend continuation (MBT only)
* When: Sunday 17:00 CT reopen. Weekend move = first CME price minus Friday CME last price, as a percent of price. Trade only if the absolute move is 0.5% or more (about 66 percent of weekends, 0.66 trades per week).
* Direction: with the move (gap up = buy, gap down = sell).
* Entry: market, in the first minutes after 17:00 CT. Expect spread of several ticks, cost each extra tick is $0.50 per micro per side.
* Stop: 1.5% from entry. At BTC $83,500 that is $1,253 per BTC = $125 per micro. Exit: 23:00 CT Sunday, time stop. Never held near 15:10.
* Size: 2 micros = $250 risk (25 percent of $1,000 room), worst historical trade incl. cost $167 per micro so $334 for two. Do not go above 3 micros.
* Expectation: spot 5y net $25.6 per micro per trade, so about $34 per week on 2 micros. Halve it for real fills and the CME data doubt: about $15 to $17 per week. Worst day in sample -$167 per micro. QQQ correlation -0.05.
Candidate B, QQQ gap fade (only if you accept the regime risk)
* Signal at 08:30 CT: QQQ cash gap of 1% or more (use QQQ pre-market indication at 08:29). Trade BTC opposite the gap, at market at 08:30:00.
* Stop 1% ($84 per micro), exit 09:30 CT. Size 3 micros = $252 risk. Expect net $10.6 per micro per trade at 0.88 trades per week, about $28 per week on 3 micros before regime haircut. Down gap days carry nearly all the edge.

## What to do next
1. Paper trade A on 15 to 20 Sundays and log the actual first 60 minutes of MBT spreads and fills against the 17:00 print. If fills cost more than $9 per round trip, drop it.
2. Watch B live for the post ETF regime and for 2022 style decay.
3. MET is not worth the commission.
