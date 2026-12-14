# L6 Aggressive path to $1M: what is survivable and what is not

Research and paper only. No orders, no credentials. Run 13 Dec 2026. Pre-registered rules: spec_L6.json, sha256 d4c139b213e5bb09df724490c7ada1d275341bfbb13c81a2803fbf3177194c08.
Method: 5,000 paths, joint daily block bootstrap (20 day blocks, seed 6) of the L1 history 2016 to 2026. Files: engine.py, run_l6.py, results.csv, meta.json.

## 0. Read this first
* Every number marked "no haircut" uses the backtest edge as it stands. That edge was selected on the same history, and the broker book leans on BTC trend through a 2016 to 2026 bull run. Treat "no haircut" as an upper bound, not a forecast.
* "40% haircut" removes 40% of every sleeve's mean. It is the planning case.
* The plans are leveraged bets. At the leverage that makes $1M quick, the edge has to be real. If it is 40% smaller, the same plan has roughly a one in three chance of losing 80% of the money.

## 1. Assumptions added while building (not all in the spec text)
* Combine and XFA rules as given. 100K price ($99 a month, $149 on pass) and 150K activation ($149) are my assumptions. Monthly fee billed every 21 trading days while a Combine is open. Combines never expire.
* Not modelled: the Combine 50% consistency rule and minimum trading days. A single huge day (the book has had +$3,400 per MNQ) could breach it, so passes may be slower than shown.
* Payout minimum $250 (assumed). No XFA monthly fee. Copy trading means identical P&L on every XFA at k MNQ.
* Task 1 lets cash go negative until the first payout (that deficit is the cash needed up front) and caps purchases at 6 before the first payout. After the first payout, a new Combine needs cash in hand. The cap was added in code, not in the spec.
* IBS basket is the L1 five ETF basket (SPY QQQ IWM EFA EEM). The L5 four ETF basket was not available to me, so the broker numbers are a proxy.
* Broker financing is 5% a year on exposure above 1x equity, daily rebalanced to target vol.
* The plan "all in at haircut Kelly" (broker 60%) was added after I saw the Kelly results. It is labelled as such.

## 2. Prop fleet (task 1), no haircut, last 250 day NQ vol (1.59x history)
Up to 5 XFAs, same k MNQ on each, payouts taken as soon as allowed. Months are 21 trading days. "Cash up front" is the 90th percentile of the worst fee deficit before the first payout.
| size | k | cash up front | months to first payout p10 / p50 / p90 | net payouts 12m | net payouts 24m (median) | fees 24m | return on cash 24m | no payout in 24m | net loss at 24m |
|---|---|---|---|---|---|---|---|---|---|
| 50K | 1 | $986 | 2.7 / 6.1 / 13.3 | $1,563 | $5,834 | $1,925 | 3.8x | 2% | 27% |
| 50K | 2 | $839 | 1.6 / 4.0 / beyond 24 | $4,796 | $13,763 | $2,960 | 12.6x | 14% | 29% |
| 50K | 3 | $790 | 1.5 / 3.7 / beyond 24 | $5,406 | $15,870 | $3,752 | 14.4x | 31% | 39% |
| 50K | N2 only x2 | $1,033 | 2.6 / 5.9 / 15.3 | $1,937 | $6,520 | $2,117 | 4.1x | 7% | 29% |
| 100K | 1 | $2,376 | 4.7 / 10.1 / 19.5 | $385 | $2,386 | $2,674 | zero | 4% | 51% |
| 100K | 2 | $1,783 | 2.5 / 5.9 / 14.2 | $2,244 | $7,054 | $3,269 | 2.0x | 5% | 35% |
| 100K | 3 | $1,437 | 1.9 / 4.6 / beyond 24 | $4,650 | $12,381 | $4,013 | 5.6x | 14% | 35% |
| 150K | 1 | $4,881 | 7.0 / 14.0 / beyond 24 | $0 | $1,352 | $5,124 | below zero | 11% | 77% |
| 150K | 2 | $4,083 | 3.4 / 7.7 / 15.6 | $1,194 | $4,441 | $5,124 | zero | 2% | 51% |
| 150K | 3 | $3,283 | 2.4 / 5.8 / 13.7 | $2,947 | $8,120 | $5,770 | 0.6x | 4% | 42% |
"Net payouts" are after the 90% split and before fees. Return on cash is median (payouts minus fees) over the cash up front. "Net loss" is the share of paths where payouts did not cover fees by month 24, which is the nearest honest reading of "lose all the cash put in". The share with no payout at all is in the next column to the left.
* Mixed best choice: the best size is 50K for every k (cheapest ticket, lowest MLL per dollar of fee). A 50K probe followed by the best size is therefore the same fleet as plain 50K. Larger accounts only help if the Combine price is lower per dollar of MLL than I assumed.
* 90th percentile of 24 month payouts, 50K: k=1 $25.9k, k=2 $62.4k, k=3 $103.8k. These are the lucky tail, not the plan.
* Vol scaling check, 50K k=1: history vol median 24m net payouts $3.1k, 250 day vol $5.8k, 60 day vol $7.8k. More vol means faster passes and bigger payouts because the mean scales with it in this model. It also means faster blow ups.
* Sensitivities, 50K (median net 24m after fees, net loss share):
| case | k=1 | k=2 | k=3 | N2 x2 |
|---|---|---|---|---|
| base (no haircut) | $3,771, 27% | $10,568, 29% | $11,381, 39% | $4,252, 29% |
| 40% haircut | minus $55, 55% | minus $29, 53% | minus $392, 62% | minus $49, 55% |
| one XFA blow up wipes all | $2,575, 27% | $3,451, 36% | minus $34, 52% | $2,488, 32% |
| first XFA to 5th payout goes Live, others close | $3,684, 27% | $9,234, 29% | $10,557, 39% | $4,223, 29% |
| haircut and correlated blow up | minus $66, 56% | minus $116, 60% | minus $492, 73% | minus $76, 57% |
* With a 40% haircut the fleet is about break even after fees at the median, with a 53% to 62% chance of ending behind. It stays cheap (about $750 to $1,300 up front) but it stops being a money machine. The upside is a lottery tail (a few paths pay $10k plus), not an income.
* Correlated blow up hurts most at k=3, because the extra size is exactly what stacks losses across the five accounts.
* The Live case costs roughly 7% to 16% of 24 month payouts in this model because I assumed the Live account keeps paying like an XFA. If Live pays less, it costs more.

## 3. Broker book leverage (task 2): IBS basket 40% risk, BTC trend 60% risk, 3 year paths
Gross is exposure as a multiple of equity when every sleeve is on (average in brackets). Reg T and IBKR give about 2x on ETFs. Above that you need futures: MES for the ETF risk and MBT for BTC.
| vol target | gross when on (avg) | median CAGR | 10th pct CAGR | P(max drawdown over 50%) | P(over 80%) | same, 40% haircut: median CAGR, P(DD over 50%) |
|---|---|---|---|---|---|---|
| 15% | 1.0x (0.7x) | 24% | 10% | 0% | 0% | 13%, 0% |
| 25% | 1.6x (1.2x) | 40% | 14% | 0.4% | 0% | 20%, 4% |
| 40% | 2.6x (1.9x) | 62% | 17% | 10% | 0% | 26%, 33% |
| 60% | 3.9x (2.9x) | 91% | 18% | 49% | 1.6% | 31%, 77% |
| 80% | 5.2x (3.8x) | 116% | 13% | 82% | 10% | 31%, 96% |
* Growth optimal (Kelly) vol target from the bootstrap: 125% with no haircut (median CAGR 147%, 10th percentile minus 12%, P(DD over 80%) 57%). With the 40% haircut it is 60% (median 31%).
* First target with a median above 100% a year: 80% vol with no haircut. At that target 82% of paths see a drawdown over 50%, 10% see over 80%, and the 10th percentile year is still plus 13%. With the haircut no target ever reaches a median of 100%; the best median is about 31%.
* Past about 60% to 80% the 10th percentile gets worse and median stops growing under the haircut. Leverage beyond Kelly is just a worse ride.
* 40% vol is about the highest target that keeps the chance of a 50% drawdown near 10% (no haircut). It needs 2.6x when fully on, so a futures account.

## 4. Path to $1M of total wealth (task 3)
Wealth is broker equity plus the prop cash reserve. Start cash is split: $1,500 prop reserve (or 60% of a small start), the rest broker. Payouts refill the reserve, then flow to the broker the same day. Prop is 50K at k = 1, 2, 3 (the best size). Start sums in GBP at 1.27. NQ vol: last 250 days. "Lose start" means wealth falls to 20% of the starting cash or less at any time in 5 years. Years are 252 trading days; "never" means not reached in 10 years in at least half the paths.
Without haircut (upper bound):
| plan | start | years to $1M p10 / p50 / p90 | P by 3 years | P by 5 years | lose start |
|---|---|---|---|---|---|
| careful (k=1, broker 15%) | £2k / £5k / £20k | never | 0% | 0% | 0% |
| aggressive (k=2, broker 40%) | £2k | 4.8 / 7.3 / never | 0.3% | 12% | 0% |
| | £5k | 4.6 / 6.9 / never | 0.4% | 15% | 0% |
| | £20k | 3.9 / 5.8 / 8.8 | 1.7% | 32% | 0% |
| all in (k=3, broker Kelly 125%) | £2k | 1.9 / 3.7 / 7.8 | 35% | 72% | 5.9% |
| | £5k | 1.8 / 3.3 / 6.9 | 42% | 77% | 4.1% |
| | £20k | 1.3 / 2.7 / 5.9 | 57% | 85% | 6.8% |
With the 40% haircut (planning case). The all in plan still uses the 125% broker target chosen without the haircut, because that is what you would have run:
| plan | start | P by 3 years | P by 5 years | P by 10 years | median wealth at 10 years | lose start |
|---|---|---|---|---|---|---|
| careful | £2k / £5k / £20k | 0% | 0% | 0% | $18k / $35k / $111k | 0% |
| aggressive | £2k | 0% | 0.3% | 12% | $109k | 2.0% |
| | £5k | 0% | 0.4% | 16% | $178k | 0.4% |
| | £20k | 0.1% | 2.3% | 34% | $429k | 0.2% |
| all in (125%) | £2k | 5.6% | 19% | 43% | $52k | 31% |
| | £5k | 9.0% | 24% | 48% | $95k | 30% |
| | £20k | 19% | 36% | 58% | $214k | 38% |
| all in at haircut Kelly (60%) | £2k | 0.4% | 4.9% | 29% | $160k | 8.3% |
| | £5k | 0.5% | 6.4% | 37% | $282k | 3.4% |
| | £20k | 2.4% | 16% | 55% | $695k | 3.4% |
Plain trade off:
* Careful: almost no chance of $1M in 10 years. It is the safe plan and a slow one. Median wealth at 10 years is $18k to $111k with the haircut, $200k to $430k without.
* Aggressive: 5 to 9 years if the edge is as backtested, 10 years or more if it is 40% smaller. Almost no risk of losing the start, because 40% vol is survivable.
* All in at Kelly 125%: fastest by far (median 2.7 to 3.7 years without haircut) but with the haircut roughly 30% to 38% of paths lose 80% of the start, and the median never reaches $1M. It is a coin flip on whether the backtest edge is real.
* The haircut Kelly version (broker 60%) is the sensible middle: P of $1M in 10 years of 29% to 55%, lose start 3% to 8%.
* Starting cash matters less than leverage. £20k only moves 10 year odds by 5 to 20 points.
* A prop fleet adds little to these totals. It earns roughly $5k to $16k in 24 months at the median without the haircut and nothing with it, so the broker book drives the path.

## 5. More sensitivities (starting £5k, no haircut unless stated)
| case | aggressive: p50 years, P5y, lose | all in 125%: p50 years, P5y, lose | all in 60%: p50 years, P5y, lose |
|---|---|---|---|
| base 250 day vol | 6.9, 15%, 0% | 3.3, 77%, 4% | 4.9, 51%, 0.2% |
| history vol | 7.9, 6%, 0% | 3.7, 72%, 3% | 5.5, 39%, 0.1% |
| 60 day vol | 6.5, 22%, 0% | 3.1, 79%, 5% | 4.5, 59%, 0.2% |
| one XFA blow up wipes all | 8.3, 5%, 0% | 4.2, 62%, 10% | 6.5, 26%, 0.3% |
| Live account case | 8.0, 6%, 0% | 3.7, 70%, 4% | 5.6, 39%, 0.2% |
| haircut plus correlated blow up | never, 0.1%, 0.6% | never, 16%, 45% | never, 1.8%, 6.2% |
The conclusions do not change with the NQ vol regime. The biggest swing is the haircut, then the blow up correlation.

## 6. Honest answer: can we make more than 100% a year on small capital?
* Yes on paper, once, if the edge is real: the broker book at 80% vol makes a median 116% a year (Kelly 125% makes 147%), and the prop fleet pays 3x to 15x its fees at 24 months. Both numbers vanish when you take 40% off the edge.
* Where: (a) the Topstep fleet, because the cost is capped at $750 to $1,300 up front and payouts are not leveraged against you. This is the only part where you can lose only the fee; (b) a leveraged broker book at 60% to 125% vol using futures (MES, MBT).
* Risk: the prop fleet has a 27% to 39% chance of ending behind on fees even with the full edge, and 53% to 62% with the haircut. The broker book at 80% has 82% odds of a 50% drawdown and 10% of an 80% drawdown with the full edge. With the haircut it is 96% and 33%.
* What is survivable: broker 25% to 40% vol (drawdown over 50% in 0% to 10% of paths with the full edge, 4% to 33% with the haircut) plus the 50K fleet at k=1 or 2. That path takes 5 to 9 years to $1M with the full edge and more than 10 with the haircut.
* What is not: Kelly or anything above it on a haircut-sensitive edge. Past the Kelly point you give up growth and take extra ruin. The 125% broker target is above the haircut Kelly of 60%, which is why it loses 80% in about 3 in 10 haircut paths.
* Fastest believable plan: 50K fleet at k=2, broker at 60%, with the first prop payouts all sent to the broker. Treat the first 12 months as the test of whether the edge is real. If realised results run under 60% of backtest, cut broker leverage to 25% and stop adding XFAs.

## 7. What would change this
* Combine consistency rule and minimum days make passes slower. 100K and 150K price assumptions drive why 50K wins. Real Live account rules decide the downside of case B.
* A true L5 basket and real MBT or MES margins and rolls (not modelled).
* The first six months of live results, which are more useful than another backtest.
