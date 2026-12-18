# R13 Macro intraday edges: Treasury, FX, energy (research only)

Run date 2026-09-29. No orders, no accounts, no credentials. Scripts: lib.py, t1.py to t5.py, t78.py in this folder.

## Bottom line
Zero survivors that Topstep allows. About 175 strategy cases were run (roughly 90 independent, since fade and continue are mirror images). At the gate used (P(mean>0) after 50% haircut >= 0.85, which is about t >= 2.07) chance alone would pass about 2 of them. None of the Topstep legal ones passed. The only cases that passed the gate hold positions overnight, which Topstep bans.

## Data limits (plain)
- Yahoo hourly futures bars cover 2024-05-07 to 2026-09-29 (about 29 months, roughly 590 sessions). Hourly bars CANNOT test minute level timing. A news release at 10:30 ET sits inside the 10:00 bar together with 30 minutes of pre-release noise, so "hour after" tests are approximate.
- Yahoo =F series are stitched front months with unadjusted roll jumps. I skipped Feb/May/Aug/Nov month ends for Treasuries (roll months) and dropped 30 minute half day bars. Roll jumps in crude and gas could still add noise. I report t after removing the 5 biggest winners (t_ex5) as a guard.
- Daily data since 2000 was used where the mechanism is daily (month end, auctions). Yahoo daily "open to close" spans the whole Globex day and includes the 16:00 to 17:00 ET hour, so it slightly overstates what Topstep lets you trade.
- Only 26 to 29 events per month end or auction test on hourly data. Those are underpowered.

## Topstep facts checked (help.topstep.com, fetched today)
- All positions flat by 3:10 PM CT (21:10 UK). Trading day restarts 5:00 PM CT (23:00 UK). No swing trading, no holding across sessions. Asia and London hours are allowed.
- Permitted: ZN, ZB, ZT, ZF, TN, UB, 6E, M6E, 6B, M6B, 6J, 6C, CL, MCL, NG, MNG, QM, QG, NQ, ES and more. Micros exist on Topstep for 6E (M6E), 6B (M6B), CL (MCL), NG (MNG) only. There is NO micro for ZN, ZB or 6J, and micro Treasury yield futures are not on the list. Some micros carry an asterisk pointing to a Prohibited Conduct page that I did not read.
- Round turn fees (commission + exchange + NFA): ZN $2.62, ZB $2.76, 6E/6B/6J $4.22, M6E/M6B $1.00, CL $4.02, MCL $1.52 (rises to $1.72 on 1 Oct 2026), NG $4.22, MNG $1.72 (rises to $1.92). I used the October figures. The $0.74 and $2.80 guesses in the brief were close for micro and ZN.
- My cost per round trip including 1 tick each side: ZN $33.87, ZB $65.26, 6E/6B/6J $16.72, CL $24.02, NG $24.22; micros M6E $3.50, M6B $2.25, MCL $3.72, MNG $3.92 (micro tick on M6E/M6B is 0.0001, twice the full size tick in price terms).
- Consequence: month end multi day holds (test 1, part of test 2 and 3) are ILLEGAL on Topstep. The API report at 21:30 UK falls after the 21:10 UK flat time and inside the 22:00 to 23:00 UK CME break, so it cannot be traded live; I tested continuation from the 23:00 UK reopen instead.

## Results (net of costs, full size $ per trade unless stated)
Columns: n trades, gross, net, t (clustered by week, net), P50 = P(mean>0) after 50% haircut, placebo p (share of random entry sets with the same holding window that did as well gross; low is good), halves = net in first and second half.

### 1. Treasury month end extension
| Case | n | gross | net | t | P50 | placebo p | halves | Verdict |
|---|---|---|---|---|---|---|---|---|
| ZN long close T-3 to close T, daily since 2000 (overnight) | 209 | 164 | 130 | 2.72 | 0.91 | 0.00 | 143 / 118 | Real seasonal, ILLEGAL on Topstep. t_ex5 2.0 |
| ZN same, close T-2 | 209 | 130 | 96 | 2.48 | 0.89 | 0.00 | 161 / 31 | Illegal; second half thin |
| ZB T-3 to T | 209 | 276 | 211 | 2.29 | 0.87 | 0.002 | 227 / 195 | Illegal. Worst day -$4,565 |
| ZB T-2 to T | 209 | 218 | 153 | 2.11 | 0.85 | 0.002 | 271 / 35 | Illegal |
| ZN T-3 to T, since 2015 only | 94 | 163 | 129 | 2.03 | 0.85 | 0.003 | 222 / 35 | Decaying; fails gate after the halves rule |
| ZN last day session only (open to close, daily) | 209 | 75 | 41 | 1.45 | 0.77 | 0.003 | 64 / 19 | Fails. Since 2015 net 24, t 0.86 |
| ZB last day session only | 209 | 158 | 92 | 1.75 | 0.81 | 0.001 | 139 / 46 | Fails. Since 2015 net 62, t 0.98 |
| ZN / ZB last day hourly, last 2.4 years | 26 | -38 to +23 | -11 to -279 | negative | <0.5 | >0.37 | mixed | Dead recently |

Day by day: the whole month end drift sits on the last day (ZN +$90 per day, t 3.15 since 2000; ZB +$163, t 3.0), with the day before adding a little. Since 2015 the last day is t 1.8 and the within session part has faded. Mechanism is real in old data, but the tradable within day version does not clear costs (ZN cost $34 a round trip against $58 to $75 gross).

### 2. Treasury auction cycle (Treasury auction dates fetched from treasurydirect.gov: 274 ten year and 225 thirty year auctions since 2000)
- Daily event study, ZN around 10y auctions: T-2 -$32, T-1 -$16, T+0 +$17, T+1 +$16 (all t below 1.3 against a base of -$8 a day). ZB around 30y auctions: T-4 to T-2 about -$65 a day (t about -1), no recovery. A concession exists in sign but is not significant.
- Short into the auction (T-3 to T-1) ZN net $15, t 0.42; ZB net $12, t 0.14. Long recovery T to T+2 ZN net $5, ZB net -$21. All fail (and are overnight anyway).
- Within day at 13:00 ET (18:00 UK): ZN short 08:00 to 13:00 ET into 10y auctions net $26 (t 0.68, n 29); short from 03:00 ET net $78 (t 1.73, placebo p 0.02, second half net $16), fails; post auction long ZN/ZB net about 0 to $35 (t up to 0.33). ZB versions on 30y auctions are negative. Verdict: dead.

### 3. FX month end rebalancing (direction from SPY month to date vs DAX / FTSE / Nikkei; long the foreign currency when the US outperformed)
- Daily since 2000 (n 311 month ends): 6E last day session net $24 (t 0.5); 6B -$50 (t -1.8, inverted +$16, t 0.6); 6J +$34 (t 0.72). Overnight T-2 to T: 6E +$72 (t 1.06), 6J +$90 (t 1.48). Since 2015 all negative. Halves flip sign in every case. Hourly, last 27 month ends: nothing (best 6E into the London fix +$90, t 1.47, t_ex5 -0.4). Verdict: dead.

### 4. London 4pm fix and Tokyo fix (hourly, about 585 days)
- Hour of day profile: no hour is significant after costs. Best single hour: 6E 13:00 to 14:00 UK, +$23 gross (t 2.6 before costs, one of 63 cells scanned) but net +$6.5 (t 0.74), micro net -$1.18. Not a finding.
- Signal of the 15:00 UK bar (or 13:00 to 16:00) then trade the 16:00 UK fix hour, fade or continue: gross is about $0 (between -$7.5 and +$7.5) in every case, so net is minus the cost ($9 to $24 a trade). Tokyo fix (bar 09:00 JST) on 6J: gross about $0, net -$14 to -$19. Verdict: dead. At hourly resolution there is no drift and reversal.

### 5. Crude
- EIA Wednesday: continue the 10:00 ET bar in the 11:00 ET hour: gross +$102, net +$78 (t 1.52), placebo p 0.024, both halves positive (59, 95), t_ex5 0.5, P50 0.78. Fade is the mirror image (t -2.5). CLOSEST to a lead, fails the gate. Micro net only $6.44 a trade, 4 trades a month. Holding longer (to 14:00 or 16:00 ET) loses it.
- API Tuesday (continue the 16:00 ET bar into the next session 18:00 to 09:00 ET): gross +$282, net +$258, t 1.34, t_ex5 -0.34, worst day -$4,574 (full size). Driven by a few outliers. Fails.
- Settlement window (14:30 ET = 19:30 UK): momentum into settlement is negative (continue: net -$67, t -3.5). The reverse (fade the 12:00 to 14:00 ET move in the 14:00 ET bar) has gross +$43, net +$19 (t 0.98), placebo p 0.013, halves +17 / +21. Fails gate.
- Day of week (full session, US day, London): no cell has |t| above 1.9 (NG Wednesday full session +$279, t 1.9). Dead, consistent with the known EIA result.

### 6. Natural gas Thursday storage 10:30 ET
- Continue: net -$76 (t -1.7). Fade (11:00 ET hour): gross +$52, net +$28, t 0.61, halves -46 / +100. Fails. Longer holds also fail. No usable edge.

### 7. Cross asset lead lag at 1 hour (lead bar predicts next hour; sign from theory)
ZN to 6J/6E/6B, NQ and ES to ZN and 6J, CL to 6E and 6C, all hours and top 20% of lead moves. Gross is -$4 to +$3 per trade in every pair (net equals minus cost, t between -3 and -32). No hour level lead lag is left after costs. (Minute level could differ; I cannot test it.)

### 8. My own idea: overnight move then US day (liquidity mechanism, thin Asia/London prices revert when US liquidity arrives), plus Gao style intraday momentum
- 8a: fade or continue the 18:00 to 09:00 ET move, trade 09:00 to 16:00 ET, seven markets. Gross within +/- $9 for Treasuries and FX, so nothing. CL continue gross +$89, net +$65 (t 1.06, t_ex5 -0.03), fails.
- 8a2: only the biggest quarter of overnight moves, trade 09:00 to 13:00 ET. 6E fade gross +$44, net +$28 (t 1.05, placebo p 0.047, halves +21 / +34, t_ex5 0.04); micro net $0.94 a trade. Fails.
- 8b: US morning move (08 to 10 ET) continues into the last hour: gross about $0 everywhere.
- Extra settlement fade with a size filter (only bigger 12:00 to 14:00 ET moves, fade in the 14:00 ET bar): NG top 50%: n 298, gross +$61, net +$36.5 (t 1.69), placebo p 0.001, P50 0.80, halves +8 / +65, t_ex5 0.44. NG top 30%: gross +$70, net +$46 (t 1.39). CL top 50%: gross +$51, net +$27 (t 0.84). Best of all cases, but P50 0.80 is below the 0.85 gate and it was found after looking (extra tests), so it needs fresh data.

## Survivors
None pass. So there are no live rules to hand over. Closest, for a paper watch list only:
1. NG settlement fade: after a large 12:00 to 14:00 ET move (top half by size), trade the opposite way at 14:00 ET, exit at 15:00 ET (20:00 UK), well inside flat by 15:10 CT (16:10 ET). Use MNG (micro). Net about $2 per micro trade (full size $36), about 10 trades a month, so under $25 a month per micro; worst full size trade in the sample -$1,224 (-$122 per micro), correlation with QQQ about -0.06. No stop tested. Not tradeable as is.
2. CL EIA Wednesday continuation in the 11:00 ET hour (16:00 UK), MCL: net about $6 per trade, 4 trades a month; worst trade -$1,394 full size (-$139 per MCL).
Full size only products (ZN, ZB, 6J) showed nothing worth risking: a ZN one point stop is $1,000 which alone equals the whole $1,000 loss room; a 10 tick ZN stop is $156, a ZB 10 tick stop is $312.

## What would help next
Minute level data (Databento or CME) for the 08:30 and 10:30 ET releases and the 14:30 ET settlement window; that is the only place the two near misses could become real. Treasury month end drift is genuine on daily data but only works held overnight, which Topstep does not allow.
