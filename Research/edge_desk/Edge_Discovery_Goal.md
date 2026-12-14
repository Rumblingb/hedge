# Edge Discovery Goal

Sep 26, 2026 · @Rajiv

## Goal and scoreboard

Find at least two new trading edges in four weeks that pass every gate below, add them beside the NQ noise area rule, and run the combined book through a prop account fleet that turns payouts into more accounts and then a broker account. Discovery comes first: no edge, no scaling.

| Measure | Today | 4 weeks | 12 weeks |
| --- | --- | --- | --- |
| Edges that passed every gate | 1 (NQ noise area with crowd sizing) | 3 | 4 or more, in at least 2 different markets |
| Live paper trades logged | 0 | 40 | 150 |
| Live paper result vs backtest | not enough trades | inside the 2 sigma band | inside the band |
| Prop accounts running | 0 | 1 Topstep 50K | 5, across 2 or 3 firms |
| Net payouts after fees | $0 | first payout requested | $4,000 a week run rate |
| Broker account funded from payouts | no | no | yes |

We review this table every Friday after the close. An edge that falls below its 2 sigma band in live trading gets paused, not tweaked.

## Rules of evidence

An idea becomes an edge only when it clears all eight gates, in order. These are the same gates that killed 60 ideas so far and passed one.

1. **Rule written before the data is seen.** Every threshold fixed in the code first; anything vague is marked as our choice.
2. **Real costs.** Commission, one tick of slippage each side, spread for options and prediction markets, fees and funding for crypto.
3. **Design and holdout.** Positive in both halves of the history, not just overall.
4. **Beats a null.** Random direction or random dates with the same timing must do worse, and a calendar effect must beat the same window on ordinary days.
5. **Not a few lucky days.** Still positive after removing the best 5% of days, or the reason it depends on them is understood and sized for.
6. **Plateau, not a peak.** Neighbouring settings also work; walk forward re tuning does not beat fixed settings.
7. **Survives the family.** Deflated Sharpe above 80% allowing for everything we tried in that market.
8. **Live paper proof.** At least 40 live paper trades inside the 2 sigma band before any real money.

The trader side of the process sits on top: every edge needs a plain story for who is on the other side and why they keep losing to it.

## What your Mac already knows

Your own research agrees with ours: across the hedge repo, the Hermes notes and the Obsidian vault (memorybrain, about 3,500 notes), nothing had cleared promotion as of the last audit on 12 July. Three ideas were left on a watch list, and the prediction market work already has data capture running.

| Source | What it says | What we do with it |
| --- | --- | --- |
| Hermes, tradeable edge audit, 12 July | Nothing cleared. Watch list: news reversion before VWAP (profit factor 1.84 on 37 trades), NQ 3 minute opening range with a volatility filter (profit factor 3.25 on 400 trades), RTY/ES ratio fade (72.6% hit rate but only 12 to 34 independent trades) | Retest all three through our eight gates; a 3.25 profit factor is big enough to suspect a fill or look ahead problem |
| Hermes, prediction market 5 minute fade, 9 July | Fading 5 minute price shocks on Polymarket loses after the spread at every size with more than 30 trades | Keep it rejected |
| Hermes, options winners, 9 July | Put writing (cash secured, like the Cboe PUT index) is the durable options premium; 0DTE iron condors are not the same thing because of tail risk and costs | Test put writing and straddle selling on SPX and NDX data before any 0DTE work |
| Hermes, Polymarket edges, 8 May | 15 documented edge types. Arbitrage windows shrank from 12.3 seconds (2024) to 2.7 seconds (2026), with 73% of arbitrage profit going to bots under 100 milliseconds | Skip speed arbitrage; focus on cross venue gaps, favourite longshot bias and event timing |
| Research catalog, prediction market evidence card | Longshot bias, Polymarket vs Kalshi gaps (reports of 5 cent spreads), combinatorial arbitrage | Build a Kalshi and Polymarket matcher and measure real gaps after fees |
| Topstep 100K operating log and mistakes log | A TopstepX bridge with working stop and target brackets was built and tested in May; hard rules: both brackets always, never trade on stale data, never size up to recover | Reuse that bridge for the noise area desk once an API key is added |
| Hedge repo strategy audit | 110 strategy ideas triaged; every label treated as unproven until it clears out of sample and cost gates | Use it as a pool of ideas, not a list of edges |

One gap: the Mac has no historical options chains or order book data at execution grade. The Seagate drive holds Polymarket order book snapshots and NQ minute bars.

## Edge map by market

Two markets hold proven or near proven edges today: NQ futures (noise area with crowd sizing) and short dated index options (selling late day 0DTE strangles). Prediction markets, crypto MEV and the 52 week high idea did not survive costs.

| Market | Who is on the other side | Best edge idea | Evidence so far | Status |
| --- | --- | --- | --- | --- |
| NQ futures (prop) | Day traders trapped inside the normal range; late trend followers | Noise area breakout, sized by order flow, volume and gap | 36 of 36 settings positive in both halves; Sharpe 0.9 plain, 1.1 crowd sized | **Proven, live paper since 24 Sept** |
| Index options, 0DTE (broker) | Buyers of cheap lottery tickets and hedgers paying for protection into the close | Sell a 30 delta QQQ strangle at 15:00 New York, hedge delta every 30 minutes, hold to the close | Your own July study: +$21.70 per strangle, 76% win rate, 945 sessions; still positive after 2025 (+$26.70); repeats on SPY (+$11.90) | **Strong candidate: needs a live paper run and a tail plan** |
| Index options, monthly | Portfolio hedgers | Sell 1 month straddles or cash secured puts | VIX based proxy: positive in both halves (t 2.7 and 4.2) but lost 21% of spot in one month of 2008 | Real, known premium; only with defined risk |
| Polymarket and Kalshi | Fans and hopefuls buying longshots | Fade longshots, buy favourites, cross venue gaps | 5,559 resolved markets tested: longshots under 10 cents lose 54 to 78 cents per dollar, but selling them nets about zero after spread and fees; Fed market gaps average 0.6 cents | **No edge as a taker.** Maker rebates and politics favourites over 90 cents are the only leads |
| Equities, 52 week highs vs fundamentals | Investors anchored to the 52 week high | Buy stocks near their high, sell those far from it | 80 Nasdaq 100 stocks, 2005 to 2026: negative or zero; fundamentals are only a current snapshot, so no honest history | **Rejected** (screen only) |
| Recurring cycles | Calendar driven flows | FOMC even weeks, Sell in May, turn of year, pre election year | None beat the baseline after 2013; FOMC cycle came out reversed | **Rejected** |
| 19 CME futures, daily | Slow money | Near 52 week high or low, trend, carry | Sharpe 0.1 to 0.5, same as plain trend | Weak diversifier only |
| Crypto MEV and HFT | Retail swaps | Solana Jito arbitrage, sandwiches, CEX DEX arbitrage | Top 3 searchers take about 90% on Ethereum; Solana arbitrage averages $1.58 per trade, with 50 to 60% paid as tips | **Closed to a small operator.** Only thin new chain order books and maker rebates remain |

Jev, the TypeSafe decision model the Codex work picked for execution, fits as a fast gate on top of these rules: it answers typed questions in about 100 to 350 milliseconds for $0.042 per million input tokens, but it does no arithmetic and creates no edge by itself. Details are in the plan below.

## First round results (26 September)

One new idea survived this round: option premium. It showed in the VIX based proxies and, more importantly, in your own trade by trade 0DTE study. Everything else lost or matched plain buy and hold.

| Test | Data | First half | Second half | Verdict |
| --- | --- | --- | --- | --- |
| Short monthly straddle proxy | S&P 500 and VIX, 2000 to 2025 | +0.83% of spot a month, t 2.7 | +0.73% a month, t 4.2 | Pass, with a 2008 style tail |
| Short daily straddle proxy (0DTE style) | Same | t 11.3 | t 14.2 | Too good for a proxy: uses 30 day VIX for a 1 day option; trust only real option prints |
| QQQ 0DTE 30 delta strangle at 15:00, hedged | Real option prints, Nov 2022 to Jul 2026 | +$18.20 (2022 to 2024) | +$26.70 (2025 on) | Pass on your July study; SPY repeat +$11.90 |
| FOMC cycle even weeks | ES daily, 2016 to 2025 | Even weeks +0.045% a day | Odd weeks +0.094% | Reversed, rejected |
| 52 week high long short | 80 Nasdaq 100 stocks | −1.1% a month | −0.1% a month | Rejected |
| Futures near 52 week high or low | 19 CME markets | Sharpe 0.09 | Sharpe 0.56 | Same as trend, not new |
| Sell in May, turn of year, pre election year | ES, NQ, YM daily | Nothing beats the baseline | Nothing beats the baseline | Rejected |
| Buy favourites over 90 cents | Kalshi 2,948 and Polymarket 2,611 markets | +0.4% to +1.4% | −1.4% to 0% | Rejected (politics subset too small) |
| Sell longshots under 10 cents | Same | −0.2% to −2.1% after fees | Same | Rejected |
| Kalshi vs Polymarket Fed gaps | 13 meetings, 52 pairs | 0.6 cent average gap | Lockable in 7.8% of hours, 0.7 cent | Too small; an upper bound |

The 0DTE study on your Mac was written before any results were seen (lse-edge/options/PREREGISTRATION.md) and used real prints with commission and slippage. That discipline is why it counts.

### Week 1 progress (26 September)

The two edges do not move together, so running both is close to a free lunch in risk terms. One Hermes watch list idea turned out to be a coding error.

| Check | Result |
| --- | --- |
| Your July 0DTE study, cleaned | 25 sessions were counted twice because data chunks overlapped (945 rows, 920 real days). After removing them: +$18.00 a strangle in 2022 to 2024 (t 7.3), +$26.20 from 2025 (t 6.6). The edge stands |
| 0DTE strangle tail | Worst day −$417 a strangle, 1 in 100 days −$266, average of the worst 5% −$174; wins 76% of days |
| Correlation with the noise area | 0.01 on 920 shared days. Both lost on the same day only 7% of the time |
| Combined at equal risk | Worst drawdown about half of the strangle alone (5.1 vs 10.1 daily risk units); losing months 13% vs 36% for the noise area alone |
| Hermes NQ 3 minute opening range (profit factor 3.25) | **False positive.** The code fills at the breakout level but only counts the breakout if that same bar ends with high volume, which is only known at the bar's close. Reproduced as coded: profit factor 17 to 21. Fixed two honest ways: profit factor 0.70 to 1.05, no edge |
| Hermes news reversion and RTY/ES ratio fade | Still 20 to 37 trades and 12 to 34 independent trades; too few to judge, left on watch |
| 0DTE paper desk | Built and wired into the Mac daemon: sells the QQQ 30 delta strangle at 15:00 New York (20:00 UK), hedges at 15:30, settles at the close, logs to odte\_journal.csv. First paper trade Monday 28 September |

## Is the operation sound?

**Verdict, updated 26 Sep after Round 3: paper trade only, no money yet.** The noise area rule on NQ is the one candidate still standing: 0.09R a trade in both halves of ten years, the same sign on ES (weaker), and an exact rebuild by an independent audit. The QQQ 0DTE strangle is downgraded. Its profit depends on holding to the final bell, and after hours exercise by option holders can take most of it (Round 3). The prop fleet plan is withdrawn. With real intraday losses it is close to break even, so prop accounts are a small paid option and not an income engine. The table below is from Round 1. Where Round 3 disagrees, Round 3 wins.

| Test | Noise area (prop) | 0DTE strangle (broker) |
| --- | --- | --- |
| Rule fixed before testing | Pass (published rule) | Pass (pre registered H5) |
| Profit after real costs | Pass, 0.089R plain, 0.177R crowd | Pass, +$21.5 a day |
| Second half matches first half | Pass, 0.089 and 0.089 | Pass, +$18.0 then +$26.2 |
| Beats random signs | Pass, 1.9% chance of noise | Pass, t 9.7 |
| Survives worse fills | Weak, 1 to 2 minutes late loses 35 to 50% | Pass, +$11.5 at 5 cents worse per leg |
| Survives removing the best 5% | Fail by design (trend rule), big days spread over all years | Pass, +$14.7 |
| Settings not special | Pass, 36 of 36 | Pass, 10 and 30 minute hedges alike |
| Replicates elsewhere | Pass, 10 years, 2 halves | Pass, SPY +$11.9 |
| Luck from searching (deflated Sharpe) | Pass for crowd 0.88 to 0.97, plain 0.66 to 0.85 | Unclear, 0.99 or near 0 depending on the count |
| Tail risk | Pass, losses capped by the stop | Fail at large size, a 2020 week costs 19% at 1 per $30k |
| Reason it should last | Dealer hedging and order splitting | Variance premium, priced move 1.31x real |
| 40 live paper trades | 0 of 40 | 0 of 40, first on Mon 28 Sept at 20:00 UK |

**Operating rules that come out of the audit**

1. Options leg: at most 1 strangle per $30,000. Skip Fed days. Crash guards were tested on real option prices (Round 2a) and none pays for itself, so size is the guard. No size up until 40 paper trades, and never above 1 per $20,000.
2. Futures leg: the desk must send each order within 30 seconds of the check, with both brackets attached. Every prop account keeps our own $1,000 daily stop.
3. Early move filter tested and dropped (Round 2a): it caught 1 of 12 big losing days. Instead, stop the options leg if priced move divided by real move falls below 1.15 for two months running (it is 1.31 now). Stop the futures leg if the crowd drawdown passes 27R (1.5 times the typical drawdown) or the 2 sigma alarm fires twice in a month.
4. Pay for new prop evaluations only after the first 40 live noise area trades average above zero, because a fleet with no edge still wins about half its years by luck.
5. Times: checks from 15:00 to 20:30 UK, options entry 20:00 UK, expiry 21:00 UK. From 26 Oct to 31 Oct the UK changes clocks first, so each of these is one hour earlier that week.

**What would change the verdict.** A crash guard that keeps most of the premium would move the options leg to a full pass. Live fills that show the futures signal can be caught in time would move the noise area to a full pass. A run of 40 paper trades below zero on either leg sends it back to research.

## 0DTE strangle audit

The rule: sell the 30 delta QQQ call and put at 20:00 UK (15:00 New York), hedge the delta every 30 minutes, let it expire at 21:00 UK. Tested on 920 clean days from Nov 2022 to July 2026 after removing 25 days the July study had counted twice. Costs: $0.65 per leg, 1 cent slippage per leg, half a cent per share hedged.

**Step 1. Does it make money at all?** Yes. Average +$21.48 per strangle a day, 95% range $17.1 to $25.8, t 9.7. It wins on 75.9% of days. Every year is positive: 2022 +$7.5 (only 37 days), 2023 +$15.9, 2024 +$21.8, 2025 +$27.2, 2026 +$24.5. First half (2022 to 2024) +$18.0 and second half (2025 on) +$26.2, so it did not fade.

**Step 2. Does it survive worse fills?** Yes. Extra slippage per leg of 1, 2, 3 and 5 cents gives +$19.5, +$17.5, +$15.5 and +$11.5 (t 5.2 at 5 cents). Tripling the hedge cost only takes it to +$20.9.

**Step 3. Is it a few lucky days?** No. Drop the best 5% of days and it is still +$14.7 (t 7.1). Drop the best 10% and it is +$10.4 (t 5.0).

**Step 4. Is it thin quotes?** No. Days with smaller quoted size did better, not worse (+$25.4 against +$17.6).

**Step 5. Why does it work?** Option buyers pay too much for the last hour. The priced move averaged $1.42 while the real move averaged $1.08, so the market charged 1.31 times what it delivered. The real move came in under the priced move on 72.8% of days. This is the variance risk premium, the best documented premium in options, and the same thing the Hermes notes found in put writing. A second study on SPY gave the same sign (+$11.9 a day, range $5.6 to $18.0).

**Step 6. When does it lose?** Only on big moves, and it loses on all of them.

| Last hour move, in priced moves | Days | Avg per strangle | Winning days |
| --- | --- | --- | --- |
| under 0.5 | 393 | +$51 | 94% |
| 0.5 to 1 | 277 | +$37 | 88% |
| 1 to 2 | 198 | −$21 | 42% |
| over 2 | 52 (5.7%) | −$125 | 0% |

High volatility days paid the most (+$33.7 against about +$15 in calm and middle regimes). Mondays were weakest (+$11), Fed days were weak and not significant (+$7.6 over 30 days), monthly expiry Fridays were best (+$35).

**Step 7. The danger the sample never saw.** SPY data back to 2014 (3,132 days) shows last hour moves of 5.0% on 13 March 2020, 4.2% on 16 March 2020 and 3.1% on 25 August 2015. None of that happened after Nov 2022. At QQQ 600 the loss per strangle on such a day is roughly: 2% move −$1,020, 3% −$1,620, 4% −$2,260, 5% −$3,310, 6% −$4,540. One 4% day wipes out about 100 average days. A week like March 2020 (5% then 4%) costs about $5,570 per strangle.

**Step 8. How sure are we it is not luck from searching?** It depends on how many ideas we count as tried. With 40 tries that were all similar the chance it is real is 0.99. If the tries were spread widely it drops to near zero. The return shape also has a fat left tail (skew −1.8, kurtosis 11.7), which lowers confidence. The honest reading: the premium is real and well known, but the size we measured is flattered by a calm sample.

**Result:** passes cost, luck, liquidity, split sample and replication tests. Fails the tail test on its own. It is safe only with small size and a crash guard.

## Noise area audit

The rule: NQ breaks out of its normal daily range, checked every 30 minutes from 15:00 to 20:30 UK, exit on a fall back inside or a VWAP cross, flat at 20:55 UK. Tested on 2,125 trades from July 2016 to July 2026, after 1.11 points of costs per trade. R means one unit of risk (the band width).

**Step 1. Does it make money?** Yes, but thinly per trade.

| Sample | Version | Trades | Avg R | 95% range | Win rate | Profit factor | Chance it is noise |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016 to 2021 | plain | 1,142 | 0.089 | 0.009 to 0.165 | 38% | 1.22 | 2.2% |
| 2016 to 2021 | crowd | 1,014 | 0.175 | 0.052 to 0.303 | 37% | 1.33 | 0.6% |
| 2022 to 2026 | plain | 983 | 0.089 | 0.015 to 0.161 | 41% | 1.24 | 1.9% |
| 2022 to 2026 | crowd | 880 | 0.177 | 0.053 to 0.301 | 42% | 1.35 | 0.5% |

The later half matches the earlier half almost exactly, which is rare and a good sign. The ranges come from resampling whole weeks, so bad clusters are kept together.

**Step 2. Why does it work?** Big moves in the index keep going into the close because dealers who are short options must buy as price rises and sell as it falls, and big funds split orders over the day. Our own checks agree with that story. When order flow pointed the same way as the breakout the average was +0.105R, when it did not it was −0.041R. When the opening gap agreed it was +0.136R, when it did not it was −0.026R. The first three checks (15:00 to 16:00 UK) were the strongest, +0.11 to +0.18R.

**Step 3. Is it a few lucky trades?** Partly, and this needs to be understood. Like every trend rule it wins 4 times in 10 and lives on a few big days. The top 5% of trades made 465R while the whole book made 189R, so without them it loses. That is the nature of trend following, not a fluke: those big trades are spread over all 11 years (between 3 and 20 a year). The risk is a long spell with no big day. The worst losing run was 13 trades in a row and the worst drawdown was −34R plain and −42R crowd (both in 2016 to 2021).

**Step 4. Year by year.** Plain lost in 3 of 11 years (2016, 2019, 2026 so far), crowd lost in 1 (2016).

| Year | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Plain R | −11 | 13 | 62 | −7 | 31 | 13 | 19 | 20 | 39 | 14 | −2 |
| Crowd R | −3 | 29 | 89 | 2 | 69 | 14 | 21 | 39 | 93 | 5 | 17 |

**Step 5. Are the settings special?** No. All 36 lookback and band settings made money in both halves. Refitting the settings each year (walk forward) did worse than leaving them alone, so we leave them alone.

**Step 6. What breaks it?** Speed first, costs second. A fill 1 or 2 minutes late loses 35 to 50% of the edge. Costs are small by comparison: the band is now about 122 points wide (it was 64 on average), so the edge is about 11 points a trade against 1.1 points of cost. The desk must place the order within 30 seconds of each check.

**Step 7. Luck from searching.** Allowing for every idea we tried, the chance the plain rule is real is 0.66 to 0.85 and the crowd rule 0.88 to 0.97. Good, not certain.

**Step 8. What a year looks like.** From the Monte Carlo of whole years: plain has a median of +18R, a 14% chance of a losing year and a typical drawdown of −12R. Crowd has +35R, 10% and −18R.

**Result:** passes cost, split sample, null, settings and deflated Sharpe tests. Fails the remove the top 5% test by design, as all trend rules do. Watch 2025 and 2026, which were weaker (plain +14R then −2R so far).

## Whole operation simulation

How it was run: 4,000 simulated paths of 3 years each. The 0DTE days are drawn in real 5 day blocks from the 920 clean days, rescaled to QQQ at 600, with the account size rechecked every day so profits compound. On top of that we drop in crash days the sample never had: a 3 to 6% last hour move at four rates, from none to twice a year. Ruin means losing 60% of the account, when the desk would stop. The prop fleet comes from the firm simulator with our own $1,000 daily stop. The two legs are treated as independent because their daily results are almost unrelated (correlation 0.01).

**Broker account, $60,000 start, 0DTE strangle only**

| Size | Crash days | Year 1 median | Bad year (1 in 20) | Chance of a losing year | Worst drawdown (1 in 20) | 3 year median | Chance of ruin in 3 years |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 per $15k | none | +51% | +32% | 0% | −7% | 3.6x | 0% |
| 1 per $15k | 1 in 1,000 | +48% | +10% | 2% | −24% | 3.2x | 0% |
| 1 per $15k | 3 in 1,000 | +35% | −10% | 11% | −32% | 2.3x | 0% |
| 1 per $15k | 2 a year | +6% | −39% | 44% | −48% | 1.1x | 5% |
| 1 per $30k | none | +23% | +15% | 0% | −3% | 1.8x | 0% |
| 1 per $30k | 1 in 1,000 | +22% | +2% | 4% | −12% | 1.7x | 0% |
| 1 per $30k | 3 in 1,000 | +16% | −6% | 16% | −15% | 1.5x | 0% |
| 1 per $30k | 2 a year | 0% | −16% | 51% | −22% | 1.0x | 0% |
| 1 per $50k | 1 in 1,000 | +11% | +4% | 1% | −7% | 1.3x | 0% |
| 1 per $50k | 2 a year | +3% | −12% | 37% | −16% | 1.1x | 0% |

A March 2020 style week (a 5% then a 4% last hour move) would cost 37% of the account at 1 per $15k, 19% at 1 per $30k and 9% at 1 per $50k.

**What this means.** In 3,132 SPY days since 2014 the last hour moved more than 2% on 10 days and more than 3% on 4 days (six of the ten were in 2020). QQQ moves about 1.2 times as much as SPY, so a QQQ last hour move over 3% comes roughly 2 times in 1,000 days, and they cluster. The fair central case is therefore the 3 in 1,000 row, not the 1 in 1,000 row. At that rate 1 per $15k still has a median of +35% but a 1 in 20 drawdown of 32% and an 11% chance of a losing year. 1 per $30k gives a median of +16%, a 1 in 20 drawdown of 15%, a 16% chance of a losing year and 1.5x in 3 years. **Size for the crash, not the average day: 1 per $30k is the ceiling until a crash guard is tested.**

**Prop fleet, year 1, net of all fees** (every account takes the same noise area trades)

| Leg | Median | Mean | Bad year (1 in 10) | Good year (1 in 10) | Chance of profit |
| --- | --- | --- | --- | --- | --- |
| Prop fleet, real edge | +$93,956 | +$161,338 | −$13,224 | +$441,249 | 81% |
| Prop fleet, if the edge were zero | −$956 | +$37,335 | −$20,543 | +$151,338 | 49% |
| Broker 0DTE, 1 per $30k from $60k | +$12,779 | +$11,921 | +$5,544 | +$16,742 | 97% |
| Both together | +$109,394 | +$174,236 | −$1,100 | +$457,928 | 89% |

**Reading the prop numbers honestly.** The fleet line assumes up to 20 evaluations a year at each of seven plans, firm rules as written today, and payouts approved on time. It is built from the 2022 to 2026 trades only, a good stretch for this rule. The zero edge line matters: even with no edge the fleet makes money half the time, because payouts are lopsided. So a good first year on its own proves little. The real edge roughly adds $95,000 to the median year, and that is the part we must confirm with 40 live paper trades before paying for many evaluations.

**Result:** the combined book has an 89% chance of a profitable first year and a 1 in 10 bad year near break even, because the two legs rarely lose together. The main risks are a crash in the last hour (sized for above) and the noise area edge fading (watched with the 2 sigma alarm).

## Round 2a: crash guards on real option prices

The first audit priced crash days with a formula. This round uses real minute by minute option prices. The simulator rebuilt the original study to the cent (same average of $21.68 and a match of 1.000 day by day) before any guard was added. Then we pulled SPY 0DTE minute bars from the LSE vault for the crash weeks the QQQ sample never saw: Aug 2015, Dec 2018, late Feb and Mar 2020. That cost about 0.05 GB of the monthly allowance.

**The guards tested.** A stop buys back both options the minute after they cost 1.5, 2 or 3 times what we sold them for. A bad fill version adds 10% slippage on the exit. A wing buys a cheaper option $2, $3 or $5 further out on each side, which caps the loss. Every version keeps the same 30 minute hedge.

| Version | QQQ normal days, avg | Chance it is noise | SPY crash weeks, 16 days, avg | SPY 3 worst days, avg |
| --- | --- | --- | --- | --- |
| No guard | +$21.6 | tiny (t 9.7) | −$11.7 | −$284 |
| Stop at 1.5x | +$15.1 | tiny (t 7.6) | +$26.0 | −$67 |
| Stop at 2x | +$18.6 | tiny (t 8.5) | −$5.3 | −$217 |
| Stop at 3x | +$20.9 | tiny (t 9.4) | −$4.0 | −$244 |
| Stop at 2x, bad fill | +$16.0 | tiny (t 6.8) | −$18.6 | −$261 |
| Wing $2 | +$8.5 | tiny (t 5.3) | −$4.3 | +$1 |
| Wing $3 | +$11.2 | tiny (t 6.0) | +$1.0 | −$38 |
| Wing $5 | +$13.8 | tiny (t 6.5) | −$12.0 | −$155 |

**The big surprise: real crash days hurt far less than the formula said.** On 13 March 2020 SPY rose 4.95% in the last hour, yet the strangle lost only $505. That is about 1.5 times the premium collected, and about $1,200 if scaled to QQQ at 600, not the $3,300 the formula gave. The reason is simple once you see it. Before a crash, option prices are already huge, so the 30 delta strikes sit much further away and the premium is three or four times normal. Measured in priced moves, that day was only a 2 priced move day. The days that hurt most were shocks after calm days: 26 Dec 2018 (3.4 priced moves) and 2 March 2020 (2.9 priced moves). Across the four worst SPY days (including 21 Sep 2022, a Fed day) the loss was 1.5 to 1.9 times the premium each time. QQQ on the same 13 March 2020 was worse: it lost 3.9 times its premium, about $1,900 at QQQ 600, because its option prices were lower that day. See Round 2b.

**What each guard really buys.** A stop at 1.5x cut the worst days from −$284 to −$67. But it also stops out a third of normal days that would have recovered, which costs $6.50 a day, or about $1,640 a year per strangle. A stop at 2x did not protect at all on 13 March 2020, because the price jumped straight through it. The $2 wing almost erased the crash losses but cut the normal edge by 60%. Wings further out were cheaper but protected little.

**Entry filters did not help.** Skipping days that had already moved a lot by 20:00 UK raised the average per day but lost money in total, and it caught only 1 of the 12 losing days over $200. High option price days were the best days (+$36 against +$22), so skipping them would be a mistake. The proposed filter in rule 3 of the verdict is dropped.

**Result:** no guard pays for itself at the tail we can measure. Every guard costs more on normal days than it saves on crash days. The cheapest protection is size: keep each strangle small enough that a 1.5 to 2 times premium loss on a bad day, or a few in a row, is easy to carry. A stop at 1.5x is kept as an option to switch on if option prices start to look too cheap for the risk.

## Round 2b: is the tail really missing from the sample?

**The question.** The 0DTE sample starts in Nov 2022 and has no March 2020. Does that make it too calm? The fair way to judge is to measure each last hour move in priced moves, because that is what decides the P&L, and not in raw percent.

**How.** For every day we know the priced move from the real 15:00 option chain. It tracks the prior day VIX closely enough (fit strength 0.32 to 0.39, no bias on average, so single days are rough but the counts are fair) to estimate the priced move for every day back to 2014. Then each last hour move since 2014 is divided by its priced move.

| Period | Days | Moves over 2 priced | Over 3 priced | Over 4 priced | Biggest |
| --- | --- | --- | --- | --- | --- |
| QQQ 2014 to 2019 | 1,496 | 6.3% | 2.1% | 0.5% | 6.3 (5 Feb 2018) |
| QQQ 2020 | 251 | 7.2% | 3.6% | 0.8% | 5.1 (16 Mar 2020) |
| QQQ 2021 to Oct 2022 | 460 | 8.5% | 2.8% | 0.9% | 6.0 (21 Sep 2022) |
| QQQ Nov 2022 to 2026 (our sample) | 784 | 7.5% | 1.9% | 0.9% | 7.5 (1 May 2024) |

**The sample is not unusually calm once moves are measured the right way.** Our sample has the same share of big days as earlier years and a bigger worst day than 2020. March 2020 was a crash in percent, but option prices were already very high that week, so in priced moves it was a normal bad week. SPY shows the same pattern.

**Does the P&L model hold on days it never saw?** We fitted P&L against the size of the move on the 2022 to 2026 book, then checked it on the 21 real SPY crash window days from 2015, 2018, 2020 and Sep 2022. It predicted a total of −$622, and the real total was −$518. On the big days it predicted −$1,549 against a real −$1,340. So the model is a little too cautious, which is the safe direction. **One exception matters.** QQQ on 13 March 2020 (it had a same day expiry that Friday) moved 5.4% in the last hour, which was 3.2 priced moves. It lost $587, which is 3.9 times the premium and about $1,900 scaled to QQQ at 600. That is worse than the model and worse than SPY the same day, so we keep it as the stress day.

**Twelve year history, modelled.** Using the fitted model on every day from 2014 to 2025, every year is positive for QQQ. The weakest were 2022 and 2018, and the worst single month was about −$1,200 per strangle at QQQ 600.

**Broker account, $60,000 start, on the modelled 2014 to 2025 history**

| Case | Size | Year 1 median | Chance of losing year | Worst drawdown (1 in 20) | 3 year median |
| --- | --- | --- | --- | --- | --- |
| As modelled | 1 per $30k | +15% | 5% | −10% | 1.45x |
| As modelled | 1 per $20k | +23% | 5% | −17% | 1.82x |
| As modelled | 1 per $15k | +32% | 5% | −25% | 2.27x |
| Edge 30% lower plus one March 2020 QQQ day every year | 1 per $30k | +3% | 39% | −12% | 1.1x |
| Edge 50% lower plus two such days a year | 1 per $30k | −4% | 77% | −16% | 0.9x |

**Result:** the tail is in the sample, and the earlier formula stress was too harsh because real crashes arrive with expensive options. 1 per $30k stays the starting size and 1 per $20k is the ceiling. The real threat is not one crash day but the premium itself shrinking. If the edge falls by half, the leg stops paying. That is what the live 40 trade check and the monthly premium tracker (priced move divided by real move, now 1.31) must watch. If that ratio drops below 1.15 for two months, stop the leg.

## Round 2c: noise area on news days

The trader idea: a real news shock forces big money to reposition over several hours, which is what a breakout rule needs. Tested on all 2,125 trades from 2016 to 2026, split by the biggest US release that day.

| Day type | Trades | Avg R plain | 95% range | Avg R crowd |
| --- | --- | --- | --- | --- |
| Payrolls (13:30 UK release) | 108 | +0.53 | +0.20 to +0.88 | +1.04 |
| CPI | 75 | +0.13 | −0.14 to +0.42 | +0.11 |
| GDP first estimate | 35 | +0.10 | −0.48 to +0.84 | +0.38 |
| ISM factory survey | 108 | +0.03 | −0.24 to +0.32 | +0.09 |
| Retail sales | 71 | −0.15 | −0.36 to +0.08 | −0.26 |
| FOMC (19:00 UK decision) | 53 | −0.24 | −0.57 to +0.09 | −0.27 |
| No big release | 1,675 | +0.08 | +0.02 to +0.15 | +0.16 |

**Payroll days look strong and steady.** They were positive in both halves (+0.42R in 2016 to 2021, +0.66R in 2022 to 2026) and in 9 of 11 years, and they are not just a Friday effect (other Fridays averaged +0.07R). Most of the gain comes from the first two checks, 15:00 and 15:30 UK, just after the US open reacts to the number. **But it is not proven.** We tested six kinds of release, and when six random groups of days of the same sizes are drawn, the best of them beats +0.53R one time in ten. So payroll days are a lead to watch in live trading, not a reason to size up yet.

**FOMC days are not a clear signal either way.** They lost in 2016 to 2021 (−0.47R) and made a little in 2022 to 2026 (+0.09R). Trades opened before the 19:00 UK decision averaged −0.27R over only 30 trades. There is no stable pattern here, so no FOMC rule for the futures leg. The 0DTE leg still skips FOMC days, because there the result was weak in its own test.

**Bigger surprises did not help in the way the idea says.** On CPI days the biggest third of surprises did worse (−0.10R) than the rest (+0.20R). On payroll days they did better (+0.77R against +0.43R). With about 35 days in each group, neither difference means much.

**What we do with this:** no change to the rule. Tag every live trade with the day type so that after about 30 payroll days live we can test the payroll lead properly on fresh data.

## Round 3: the second opinion audit, checked

The ChatGPT (Codex) thread open on the Mac audited this program independently. It made four claims. I checked each one against the data. **Three are right and they change the verdict.**

**1. The 0DTE edge only exists if you hold to the final bell. True.** An earlier replay (21 Sep) closed the strangle at 15:55 ET (20:55 UK) at real traded option prices, and the average fell from +$22 to about $0. The whole gap is the last five minutes. I checked why. At 15:55 the options traded on average $26 per strangle above their value if exercised, while a fair model says five minutes of time value is worth about $6. So a seller buying back before the close pays roughly four times fair value. That is the ask side of retail buying at the bell, plus the one cent price floor. The edge is real only if you let the options expire.

**2. Letting QQQ options expire is not the same as settling at the 16:00 price. True, and it is the biggest new finding.** QQQ options are American and settle into shares. Holders can choose to exercise or not until about 22:30 UK (17:30 ET), using after hours prices. So the seller in effect sells one more small option on the after hours move. I priced it using NQ futures, which trade until 17:00 ET, for all 909 days:

| Holder decides by | Extra cost per strangle | Strangle average after it | Strength (t) |
| --- | --- | --- | --- |
| 16:01 ET (price noise only) | $3.9 | $17.4 | 7.1 |
| 16:15 ET | $8.0 | $13.4 | 5.0 |
| 16:30 ET | $11.5 | $10.0 | 3.4 |
| 17:00 ET | $15.9 | $5.7 | 1.7 |

This is an upper bound, because it assumes every holder acts perfectly, and most do not. The worst single day cost $1,399 (an after hours earnings move). In 2025 to 2026 the 17:00 case leaves only $2 a day. **The QQQ strangle is no longer a pass.** The clean fix is to use cash settled index options with no after hours exercise (SPX, XSP, or the Nasdaq 100 index options NDXP and XND). The LSE vault only has ETF options, so that needs a new data source.

**3. The prop firm engine made results look much better than they are. True.** The old engine let the $1,000 daily stop cap every bad day at exactly $1,000. It also only checked the firm drawdown at the close and used each trade's final result. Real accounts are stopped out by the worst open loss during the day. I rebuilt it with each trade's worst open loss from minute data. The typical trade goes 0.43R against us before it ends, 1 in 10 go 1.5R, 1 in 100 go 3.6R, and 12% end worse than minus 1R.

| Seven firm fleet, first year | Old engine | New engine |
| --- | --- | --- |
| Median | +$62,347 | −$13,197 |
| Chance of profit | 77% | 30% |
| Same fleet if the edge were zero | 41% profit | 12% profit |

**A hard stop fixes part of it.** A real stop order at 1R against the entry cuts 21% of trades early, and the edge per trade does not suffer (0.087R in 2016 to 2021, 0.100R in 2022 to 2026). With that stop, five Topstep 50K accounts risking $600 a trade gave a median of +$1,300 a year, a mean of +$7,600, and a 57% chance of profit. Smaller risk loses to fees and larger risk loses to the trailing drawdown. **Prop accounts are a small paid option, not an income engine.** The rule itself works better in an own account, where no trailing drawdown cuts it off.

**4. One NQ trade is missing and the day filter uses the whole day. True but minor.** Codex rebuilt all 2,125 trades exactly. One short from 27 Jul 2021 has no exit data. Requiring complete days changes almost nothing (+188.4R against +189.0R).

**Also tested and rejected this round:** last half hour momentum on NQ (the Gao and Baltussen idea). From 2016 to 2026, after costs, it lost 1.2 points a trade, and it stayed negative even on big move and rising VIX days. The strangle did not lose more on big move days either, which is good for it.

## What has worked elsewhere, and why

Three research agents went through papers, independent replications, practitioner podcasts, and the way professional firms make money. Here is the short version.

**The big lesson: most published edges are gone after costs.** Across hundreds of academic signals, returns fall about 58% after publication ([McLean and Pontiff](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2156623)). After realistic trading costs, the average one earns about 0.08% a month ([Chen and Velikov, Federal Reserve](https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm)). What lasts is being paid for a risk others want to shed, or standing in the way of a forced flow.

| Idea | What the evidence says now | Why it works, or why it stopped | Status for us |
| --- | --- | --- | --- |
| Trend following over weeks and months | 11% a year for over 100 years, positive in 8 of 10 crises ([AQR century study](https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing)), but it fell 20% in 2024 to 2025 | Slow reaction to news, hedging demand | The best way to catch big moves. Needs many markets, so it is capital heavy |
| Selling index option insurance (weeks to months) | Four decades positive; implied vol averaged 19.3 vs 15.1 realised ([Cboe PUT index](https://www.cboe.com/insights/posts/white-paper-shows-volatility-risk-premium-facilitated-higher-risk-adjusted-returns-for-put-index/)) | Being paid to carry crash risk | Real, but it blows up if oversized (LJM fund lost about 80% in Feb 2018) |
| Same day (0DTE) option selling | SPX: premium is real but small; unconditional results near zero after costs ([Vilkov](https://github.com/vilkovgr/0dte-strategies), [Almeida et al.](https://www.fma.org/assets/docs/Derivatives2025/Almeida.pdf)). Retail buyers lose about $241k a day, mostly to spreads | Retail pays for lottery tickets; spreads take most of it | Our QQQ version depends on settlement mechanics (Round 3). Move to cash settled index options, conditional only |
| Intraday noise area breakout | Independent futures replication with costs: Sharpe 1.25 (ES) and 1.67 (NQ) from 2010 to 2025 ([Quantitativo](https://www.quantitativo.com/p/intraday-momentum-for-es-and-nq)); critics note few days carry it and fills are optimistic | Hedging flows and slow repositioning on trend days | Our best candidate. Our own numbers agree: 0.09R a trade in both halves |
| Last half hour momentum | Dead unconditionally since 0DTE growth; alive only on dealer short gamma days in one unreviewed test | Dealers now mostly long gamma, which dampens moves | Tested on NQ: negative. Rejected |
| Overnight drift at the European open | Worked 1998 to 2020, then about zero from 2021 to 2025 ([NY Fed, July 2026](https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/)) | Better order slicing removed the imbalance | Dead |
| Pre FOMC drift, turn of month, earnings drift, 52 week high | All faded after 2015 or live only in tiny stocks | Crowded or structural change | Dead for us (our own FOMC and 52 week tests agree) |
| Opening range breakout on index | Net of real slippage, NQ earns about zero ([replication](https://www.mql5.com/en/blogs/post/776235)) | Costs | Dead, same as our Hermes ORB finding |
| Prediction market maker on favourites | Kalshi: takers lose 31%, makers lose 10% overall, but makers buying at 50 cents or more earn about +2.5% ([Whelan et al.](https://www.karlwhelan.com/Papers/Kalshi.pdf)) | Longshot bias from takers | Small but real. Paper test as maker only |

**How the professionals actually earn.**

- **Market makers** win by speed and scale. Virtu had 1 losing day in about 1,238, but it runs on colocation and microseconds. We cannot copy that.
- **Multi manager funds** (Millennium, Citadel) win by strict loss rules: cut a book in half at about 5% down and close it near 7.5%. We can copy this exactly.
- **Trend funds** (Man AHL, Winton, Dunn) win only 35 to 45% of trades but make big gains in trends such as 2008, 2020 and 2022.
- **Tail funds** (Universa, about 4,000% on its hedge in early 2020) and the short vol funds that blew up (LJM in 2018, Optionsellers in 2018) are mirror images of each other. Sell insurance small, or buy it.
- **Macro legends** (Soros 1992, Tudor Jones 1987) made a few lopsided bets with a clear trigger and added size only once price proved them right.

**What practitioners insist on.**

- Write down the economic reason before looking at data (Euan Sinclair, Cliff Asness).
- Log every backtest you try (Marcos Lopez de Prado).
- Keep costs under a third of the expected edge (Rob Carver).
- Size at half Kelly or less (Ed Thorp).
- Risk under 1% a trade (Peter Brandt).
- Cut size twice as fast as the drawdown (Jerry Parker).
- Never book theta as income (Sinclair).

Topstep's own 2025 figures: 16.8% of Combines passed, and about one in six traders ever got a payout ([Topstep](https://www.topstep.com/blog/truth-about-prop-firm-payouts)).

**How to catch a piece of the big moves, in order of evidence.**

1. Medium term trend rules across many futures.
2. The intraday noise area rule, which is built to catch trend days.
3. A small long option wing bought only when implied vol is cheap, paid for by the premium leg. This is the barbell that pairs short vol income with long convexity.
4. Add size only after price confirms, never before.

Discretionary one big bet wins such as the 2024 election whale are not repeatable skill.

## Leaderboards checked

| Leaderboard | Can the numbers be verified? | What it really shows |
| --- | --- | --- |
| Polymarket ([public data API](https://data-api.polymarket.com/)) | Yes, everything is on chain | Pulled live on 26 Sep. Top wallet: $482,845 profit on $5.36M traded, about 9% of turnover. Profit includes open positions at today's price, and the time filter currently returns the same all time list |
| Kalshi ([leaderboard](https://help.kalshi.com/en/articles/13823809-leaderboard)) | Partly, opt in only | No method or data published, so no pattern work is possible |
| World Cup Trading Championships ([results](https://tradingworldchampion.com/years/2025)) | Yes, audited real money | 2025 futures winner +256%. Andrea Unger won four times with rules based systems. One year winners on small accounts with high leverage are mostly luck, and entrants who lost are never shown |
| Prop firm payout walls | No | Only winners are shown |
| Options | No audited board exists | Any online options track record is a screenshot, not a fact |

**What the verified top traders do.** The top two Polymarket wallets each hold 500 or more open positions at the same time. Every one is a sports market (NFL spreads and totals, football exact scores, tennis), sized at $25k to $115k each. This is many similar sized bets priced a little better than the market, not one big call. That matches the Kalshi research: the money is in patient pricing across many markets. The famous 2024 election whale made $50M to $85M on one concentrated bet, which is not a repeatable method. Among audited futures champions, the repeat winners were systematic.

**What we take from it:** breadth and many small priced edges, never one big bet. For prediction markets that means a maker only paper test on favourites, first in sports or economics markets where we can price the odds ourselves.

## Working hypothesis register

Every idea gets a written reason first, then a test, then a status. Statuses: **Live candidate** (paper trade it), **Weak** (positive but not proven), **Rejected**, **Untested**.

| # | Hypothesis | Why it should work | Our test and result | Status |
| --- | --- | --- | --- | --- |
| H1 | NQ noise area breakout | Trend days driven by hedging and slow repositioning | 0.09R a trade in both halves, 36 of 36 settings positive, exact independent rebuild | **Live candidate** (own account first) |
| H1b | Same rule on ES | Same flows in S&P futures | +0.056R both halves, but t only 1.0 to 1.2 each; daily link to NQ about zero | Weak, keep as a diversifier to watch |
| H1c | Hard 1R stop on the noise area | Caps intraday loss for prop rules | Kept NQ edge (0.087 / 0.100R) but cut ES to 0.023R | Use for risk control only; it does not add edge |
| H1d | Noise area on payroll days | News forces repositioning | +0.53R over 108 trades, stable, but 1 in 10 chance by luck across 6 release types | Weak, tag live trades |
| H2 | QQQ 0DTE 30 delta strangle, hold to expiry | Variance premium in the last hour | +$21.3 at the settle price, but only $10.1 (t 3.5) if holders decide by 16:30 ET and $5.7 by 17:00 ET | Weak (settlement risk) |
| H2b | Same, close every leg at 15:59 | Avoid assignment | −$0.6 a day | Rejected |
| H2c | Same, close only near the money legs at 15:58 | Cut after hours risk cheaply | +$8.2 at $0.50 from strike, worse wider | Rejected (no better than holding) |
| H2d | Stops at 1.5x, 2x, 3x, or wings $2 to $5 | Cap crash losses | Each costs more on normal days than it saves on crash days | Rejected as an edge; size is the guard |
| H2e | Same strangle on cash settled index options (SPX, XSP, NDXP) | No after hours exercise, European style | Needs data we do not have (LSE vault has ETF options only) | **Untested, top priority** |
| H3 | Last half hour momentum | Leveraged ETF and dealer hedging flows | NQ 2016 to 2026: −1.2 points a trade after costs, even on big move and VIX up days | Rejected |
| H4 | Hermes NQ opening range breakout | Opening imbalance | Look ahead in the original; honest version profit factor 0.7 to 1.05 | Rejected |
| H5 | FOMC cycle, calendar cycles, 52 week highs | Behavioural anchors | All flat or reversed | Rejected |
| H6 | Prediction market taker bets | Mispriced odds | No edge after fees; longshots lose 54 to 78% | Rejected |
| H6b | Prediction market maker on favourites | Takers overpay for longshots | Published: about +2.5% for makers at 50 cents and up | Untested by us, paper only |
| H7 | Prop fleet copying one signal | Cheap leverage through evaluations | With intraday losses: median about break even, 57% chance of profit on Topstep with 1R stop | Weak, only as a small paid option |
| H8 | Barbell: premium leg pays for a small long wing when implied vol is cheap | Catch big moves, cap crashes | Wings bought only when implied vol ranked in its cheapest 30 to 50%: cost $2.60 to $5.50 a day and did not improve the worst day, because bad days come when vol is already high | Rejected |
| H9 | Medium term trend across many futures | A century of evidence | Earlier six sleeve test failed the luck bar and needs more capital than we have | Weak, park until capital allows |
| H10 | Jev veto on noise area signals | Fast structured second opinion | No API access yet; must beat a random veto of the same size | Untested, blocked on access |

**Next, in order.** (1) Paper trade H1 from Monday in the desk, logging fills against the check time. (2) Find a data source for cash settled index 0DTE options (H2e) and rerun the whole 0DTE audit there. (3) Build the H6b maker paper log. (4) Run H10 once Jev access exists. It needs a Cloudflare API token that you set yourself on the Mac: the Mac has an encrypted Cloudflare login but no token I can use, and TypeSafe paused new signups on 22 Sep.

## How the big firms make money, and what a small book copies

| Firm | Main money engine | What we can copy | What we cannot |
| --- | --- | --- | --- |
| Jane Street ($20.5B trading revenue 2024, about 10% of US equity volume) | Market making and relative value in ETFs and options; knows product plumbing better than anyone | Know the mechanics better than the crowd. Our QQQ settlement finding is exactly this kind of edge, and also a warning | Balance sheet, ETF creation and redemption |
| HRT (record $12.3B in 2025) | Pure quant market making, seconds to minutes | Many small bets, rules only | Speed |
| Citadel Securities | Pays about $2.6B a year for retail order flow, mostly options, because retail is easy to price against | Be on the other side of retail lottery buying, but only where fills are fair | Order flow deals |
| Renaissance Medallion | Tiny edges (right about 50.75% of the time), huge repetition, heavy leverage | Consistency and volume beat big calls. Log everything and let the law of large numbers work | 12 to 20 times leverage, private data |
| Citadel, Point72, Cubist, Millennium | Dozens of small books, each with hard stops (half size at about 5% down, closed near 7.5%) | Mechanical drawdown rules on every sleeve | Scale of teams |
| Jump Crypto (about $1.28B around Terra in 2022) | Liquidity during forced selling | Be the buyer when others must sell (our VIX 40 rule) | Balance sheet to defend a peg |
| Optiver, IMC, SIG, Akuna | Options market making, hedge delta, keep the vol edge | Hedge what you do not want, keep only the mispricing | Exchange market maker status |
| Top Polymarket wallets | Two sided sports market making at about 1% of turnover, or sharp sports pricing at about 4% | Patient maker orders in markets we can price | Their volume ($1B plus per wallet) |

**The public legal cases say something useful too.** SEBI's 2025 order against Jane Street describes a two step pattern on Indian index expiry days. The firm pushed the index up in the morning while building short option positions, then reversed into the close. US index options settle on a broad, deep basket, so there is no clean copy here, and that pattern is illegal anyway. The legal lesson is that expiry days carry flows you can study. Monthly option expiry pinning near big open interest strikes is legal and well documented.

**Where small capital is a real advantage.**

- Prediction markets are thin, so size a fund cannot use still earns there.
- Young crypto coins, where the cross sectional momentum edge lives (Round 4b).
- Small cap insider buying, where the edge sits in names trading under $250k a day (Round 4b).
- We can sit in cash for months and wait for a VIX 40 day, which a fund with monthly reporting cannot.

**Where small capital is a disadvantage:** speed, market making in liquid books, and anything needing leverage above a few times.

## Round 4a: futures edges the pros trade, tested

Our daily panel covers 19 futures from 2000 to 2025 (stock indices, metals, energy, grains, cattle, euro, yen, bonds), plus VIX. We also have 1 minute NQ, ES, gold and silver from 2016. Each rule was taken as published and then tested with costs, in three decades or two halves.

| Edge (who trades it) | Result | Verdict |
| --- | --- | --- |
| Month end pension rebalancing front run (Harvey et al. 2025; bank flow desks) | Strong 2000 to 2019 (t 2.6 and 2.8, IC −0.21) but gone 2020 to 2025 (t 0.26). The first day of the new month reverses (t −2.5) | Dead since 2020, crowded before it was published |
| Pre FOMC drift | +4.9 bp a meeting, t 0.4 (2016 to 2025); only high VIX meetings positive, n 24 | Dead |
| Turn of month | 5.5 bp on turn days vs 2.5 bp other days, t 1.6 | Weak |
| Trend across 19 futures, 3 lookbacks | Sharpe 0.10 since 2000; −12.6% in 2024 and −15.7% in 2025; 37% win rate, winners twice losers; best trades were bond shorts | Too few markets to work; keep only the idea |
| RSI(2) dip buying above the 200 day average (Connors; retail algos) | ES t 2.9, NQ t 2.7, 12% time in market. Against 1,000 random entries of the same size, NQ beat chance 98.9% of the time and ES 94.4% (2009 to 2025). Commodity versions faded after 2013 | **Real, small, cheap to run** |
| Buy after panic: VIX close above 40 (Tudor Jones, Buffett 2008 style) | 12 events since 2000. NQ held 126 days: 92% hit, +16.3% average vs +4.0% for any day. But 50 to 75% of events went 5% lower first, worst dip −39% | **The best big bet, size for the dip** |
| Buy when ES is 20% below its high | Negative: 40 to 50% hit, early in 2001 and 2008 | Rejected; price alone is not panic |
| Gold and silver overnight only (Asia and London buying) | GC overnight +5.6 bp a night, t 3.4; day session zero. SI overnight t 2.9; SI day session lost about 60% in total over ten years. Overnight only Sharpe 0.89 (GC) and 0.80 (SI) vs 0.78 and 0.52 for holding | Real but the sample is mostly a gold bull market; paper first |
| NQ noise area, risk officer checks | Longs 0.123R (t 3.7), shorts 0.064R (t 1.5). Survives 2 and 4 extra ticks (t 2.9 and 2.3). Not long beta: makes money on NQ down days too. **But dropping the best 21 trades (1%) leaves 0.021R, t 0.9** | Real, but it lives entirely on about 2 big trend days a year, so never skip a signal |

The practical meaning of the last line: the noise area rule is a trend day catcher. Its whole profit comes from roughly two days a year when NQ runs all afternoon. A desk that misses those days through downtime, late fills or nerves makes nothing.

## Round 4b: crypto, prediction market wallets and insider buying, tested

**Crypto.** Data came from Binance's public archive (953 perpetual contracts, including delisted coins) and Deribit, 2019 to Sep 2026. Costs are 0.05% a side on perps, 0.10% on spot, plus real funding.

| Idea | Result | Verdict |
| --- | --- | --- |
| BTC trend, long or flat (20, 60, 120 day), 40% vol target | Sharpe 1.28, max drawdown −24% vs −77% for holding; Sharpe 1.46 then 1.07 in the two halves | **Paper trade** (unlimited capacity) |
| ETH trend, long or flat | Sharpe 0.99, drawdown −33% vs −79% | Paper, second to BTC |
| Funding carry (long spot, short perp), coins listed a year or more, in at 10% a year, out at 0 | Sharpe 3.6 overall, but only 5.2% a year in 2023 to 2026, near T bill yield | Hold for bull funding regimes |
| Funding carry on the hot coins (20% a year trigger) | 19.6% a year to 2022, 0.1% after | Dead |
| Negative funding, hedged by borrowing the coin | 96% a year on paper, but borrow is scarce exactly when needed | Log borrow before believing it |
| Cross sectional momentum, top 30 coins, weekly, 5 long and 5 short | Sharpe 1.30 (1.14 then 1.39) but drawdown −74%; all profit from coins listed under a year; top 10 weeks carry most of it | **Small capital edge**, only at a quarter of tested size |
| BTC option selling (implied vs real vol) | Implied above real 72% of the time, but the gap shrank from 22 vol points (2021) to about 6, and is negative in 2026. March 2020 would have cost 4 times capital at full size | Rejected unless defined risk |
| BTC hour of day | 21:00 to 22:00 UTC positive in both halves, but 10 bp of taker cost wipes it out | Only with maker fills; untested |

**Prediction markets.** We pulled the Polymarket top 100 and the full histories of the top 30.

- 20 of the top 30 are one shot gambles: the 2024 election (Theo made $22M on 22 markets) or single World Cup 2026 matches. That is survivors of big bets, not skill we can copy.
- The steady earners are two kinds. First, two sided sports market makers, about 1% of turnover on over $1B each (swisstony +$18.4M, RN1 +$12.6M). Second, sharp sports pricers, about 4% of turnover with a 53% win rate over 4,030 markets (kch123).
- Copying top wallets' new entries 90 seconds later: +2.7% an entry, but the range runs from −3.3% to +8.7%, not proven. Their own fills made +6.0%, so the lag gives away half.
- Kalshi and Polymarket price calibration over the last 12 months showed no bias big enough to beat fees, except a weak one: Polymarket favourites at 80 to 95 cents one day out lost about 8%.
- Across 117 events priced on both venues, none had an arbitrage over 3 cents after fees you could actually execute.

**Verdict:** the edge in prediction markets is being the patient maker in markets you can price better than the crowd, and there is no shortcut from copying. Build our own sports or macro pricing model first, then quote as a maker.

**Insider cluster buying (SEC Form 4, 2016 to Q1 2026, 127k purchases).** The rule: 2 or more officers or directors each buy $25k or more within 10 days, company worth $50M to $2B.

- Excess return over the small cap index (IWM) after 0.5% costs: +0.96% in 1 month (t 2.4, clustered by month). At 3 and 6 months it was not significant.
- The edge sits entirely in illiquid names (price under $5 or under $250k a day): +3.1% (1 month), +6.6% (3 months), +10.6% (6 months), and it survives 2% costs. Liquid names show zero.
- Medians are negative and fewer than half the trades win, so a few big winners carry it.
- 2021 to 2025 versus the S&P 500 was about flat.
- Capacity is about $1.5M to $3M, which makes it a small capital edge by design.

**Verdict:** paper portfolio of about 25 names, hold 63 days, never pay over 2% above the prior close.

**Other public data checked in the literature.** Congress trades: the rank and file do not beat the market. 13F best ideas: about 0.4% to 1.3% a month historically, but with a 45 day lag.

## The book

Two portfolio manager agents built this from the test results. One aimed for growth, the other was the risk officer and attacked every sleeve. Where they disagreed, I took the risk officer's size to start and the growth size as the target after 12 live months. Sizes are per $100,000 of capital; scale in proportion.

| Sleeve | Status | Start size | Target size after proof | Instrument |
| --- | --- | --- | --- | --- |
| NQ noise area (trend day catcher) | Live small | 0.25% of capital per 1R, hard 1R stop | 0.6% per 1R | MNQ, server side orders on a cloud machine near Chicago |
| RSI(2) dip buy on NQ | Live small | 1 MNQ while in a trade | Same | MNQ |
| VIX 40 panic campaign (the big bet) | Written rule, ready | See playbook below | Max loss 12% a campaign | MNQ plus 5 to 6 month QQQ call spreads |
| BTC trend, long or flat | Paper 4 weeks, then live | 10% of capital at 40% vol target | 20% of capital | BTC perp or CME micro bitcoin |
| Crypto cross sectional momentum | Paper | $5k to $10k gross each side | Quarter of tested size | Perps on the top 30 |
| Gold overnight only | Paper, must pass 2008 to 2015 first | none | 8% vol target | MGC |
| Insider cluster buys | Paper portfolio, about 25 names | none | $1.5M capacity | Small cap shares |
| Prediction market maker | Build a pricing model first | none | Small | Kalshi or Polymarket limit orders |
| Cash | Rest, in T bills |  | Margin under 30% of capital |  |

**Dropped:** trend across 19 futures, month end front run, pre FOMC, turn of month, the QQQ 0DTE strangle (until we have cash settled index option data), prop fleet scaling, copying wallets, BTC option selling, and bigger size on payroll days.

**Big bet playbook (VIX 40).**

1. **Trigger:** the first VIX close above 40, one campaign per 12 months. VIX 30 and "20% off the high" do not count.
2. **Tranche 1, next open:** long MNQ worth half of capital. This is the only tested part.
3. **Tranche 2:** if NQ is 10% lower and VIX is still above 40, buy 5 to 6 month QQQ call spreads costing 2% of capital. The loss is capped at the premium.
4. **Tranche 3:** add another half of capital in MNQ only when NQ closes above its 20 day average and VIX closes below 35. Add to a winner, never average down with futures.
5. **Stops:** exit all futures on a close 18% below the tranche 1 entry. Move the stop to entry once up 15%. Time exit on day 126.
6. **Expected:** +8% to +15% of capital in a normal campaign, −10% to −12% in a 2008 style slide, about one campaign every two years.

**Kill switches, pod style.**

- **Whole book:** down 15% from peak, halve everything. Down 25%, flat and review for 30 days. Down 3% in a day, flat until tomorrow.
- **Noise sleeve:** stop if live average fill is later than 60 seconds or slippage exceeds 10% of the band. Stop if the average after 250 live trades is below minus 0.05R. Any position still open after 20:55 UK switches the sleeve off until fixed.
- **Crypto trend:** halve in a 25% drawdown.
- **Every paper sleeve:** it must match its backtest's cost assumptions for three months before real money.

**What to expect, honestly.**

- Adding up the backtests suggests over 20% a year. I cut each edge by 30% to 50% for decay, worse fills and luck.
- Middle case: about 12% to 18% a year, with a normal year anywhere from −10% to +35%.
- A 15% to 20% fall from peak is likely in any three years.
- Years above 30% will mostly be VIX 40 campaign years or crypto bull years.
- There is no tested route to a lot of money quickly without a real chance of ruin. The route that holds up is compounding a few real edges, raising size only after live proof, and being ready with cash on the rare panic day.

## What we are still not considering

1. **Cash settled index 0DTE options (SPX, XSP, NDXP).** This is the clean version of our best options idea, and we lack the data. First job: find a source (Cboe DataShop, OptionMetrics or a broker history API).
2. **Relative value spreads:** NQ against ES, gold against silver, and calendar spreads. These are how the Chicago firms trade with less direction risk. They are testable on the data we already have.
3. **CFTC positioning (COT) extremes.** The file is already on the Mac. The literature says it is a weak filter, strongest in currencies and grains.
4. **Option expiry pinning** near big open interest strikes on monthly and quarterly expiry days. The mechanism is legal and documented; we would need open interest data.
5. **Closing auction imbalance.** The NY Fed shows the imbalance killed the overnight drift. The imbalance feed itself is a data source worth pricing.
6. **Earnings events on the big Nasdaq names**, which move QQQ after the close. This ties directly to the after hours risk we found.
7. **Execution infrastructure.** A cloud server near Chicago, server side OCO orders, and fill logging. The noise rule depends on this more than on any setting.
8. **UK tax and broker setup.**
   - Keep a GBP ledger for every trade.
   - Check the capital gains versus trading income risk with an accountant.
   - Choose the broker: IBKR UK for CME micros and US options, and a regulated venue for crypto.
   - Kalshi and Polymarket access from the UK needs checking before any real money.
9. **Jev.** It stays blocked until you set a Cloudflare token on the Mac yourself.
10. **More markets for the noise rule:** RTY, DAX and a 2008 to 2015 NQ history (needs an LSE pull). This is the risk officer's out of sample request.

## Round 5: hunting 10:1 to 100:1 payoffs, and crowd behaviour on the chart

**The idea that should have worked.** The noise area rule makes all its money on about two big trend days a year. Cheap out of the money same day QQQ options pay 10x to 50x on exactly those days. So we bought a QQQ 0DTE call on every long signal and a put on every short signal, at the real traded price plus slippage, from Nov 2022 to July 2026 (about 780 signals), and compared with the opposite direction and a coin flip.

| Option bought | Our signal | Opposite direction | Coin flip |
| --- | --- | --- | --- |
| 0.25% out of the money, sold at the noise exit | −13% a trade | −23% | −19% |
| 0.5% out, held to the close | −39% | −48% | −45% |
| 1% out, held to the close | −68% | −76% | −66% |

The signal helps by about 6 to 10 points, and big days did pay: 13 to 15 times the premium on days like 9 Apr 2025 and 10 Oct 2025. But only about 1 to 2% of trades returned 10x or more, and the options are priced so richly that the book still lost. A fixed $200 per signal lost $61,000 over the period, with a losing streak of 41. **Rejected.** This is the retail 0DTE lottery the research warns about, now measured on our own signal. The noise rule already has 10:1 payoffs in futures (trades up to 9.7R against a 1R stop), and futures do not charge the lottery premium.

**Candle and crowd patterns, NQ and ES 2016 to 2026, after costs.**

| Pattern | Result |
| --- | --- |
| Stop hunt: price takes out yesterday's high or low, closes back inside, fade it | NQ −0.05R, ES −0.17R, 20% win rate. Rejected |
| Opening gap fill (gap 0.2% to 1%) | NQ +0.02R, ES −0.04R. Nothing |
| Opening drive: first 15 minutes over 0.5%, ride it to the close | NQ +0.18R (t 1.4, 323 days), ES +0.09R. Weak, and it is the same trend day effect as the noise rule |

The chart pattern folklore traded in retail circles did not hold up. The one thing crowd behaviour does reliably is overpay for lottery tickets (0DTE options, longshot prediction contracts). The money is in selling that lottery at a safe size, not buying it.

**What the failure research says** (Quantopian, day trader studies, blowups):

- In 888 Quantopian algorithms, backtest Sharpe explained only about 1 to 2% of live Sharpe. Backtest volatility and drawdown predicted live results much better, and more tuning meant a bigger live gap ([Wiecki et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2745220)).
- 97% of Brazilian futures day traders who kept going for 300 days lost money.
- Lottery like options and stocks earn less, because everyone wants them (\[Boyer and Vorkink\]; [Bali et al., MAX effect](https://pages.stern.nyu.edu/~rwhitela/papers/max%20jfe.pdf)).
- Convex bets pay mainly as insurance on something you already hold, as with Ackman's $27M hedge that became $2.6B in 2020.
- LTCM, Amaranth, XIV, Archegos and Three Arrows all failed on leverage and size, not on the idea.

**Setup fixed on the Mac this round.**

- Claude Code in the terminal was on version 2.1.143. It is now updated to 2.1.283, and a test run answered as claude-opus-5-5 with 1M context.
- Your .zshenv sets ANTHROPIC\_API\_KEY. That makes the terminal bill the API key instead of your claude.ai plan, and it turns off claude.ai connectors. Keep it or remove it, your choice.

## Round 5b: earnings options (partial, 494 events)

Data: daily option closes from the LSE vault, 17 large names, 2018 to Sep 2026. Enter at the close before the report, exit at the close after. 2% slippage each side plus commission. Script: run\_earnings.py, results in cache/earnings\_events.csv.

**Final run (27 Sep, 15:27 UK):** 552 events across 18 names. This adds the corrected PLTR data, which was a copy of MSTR before, and fills in AMZN and TSLA after 2022. The implied move averaged 7.4% against 6.9% realised, and the stock moved less than implied 60% of the time. Selling the ATM straddle averaged minus 3.8% (t minus 1.3). Buying 2x strangles averaged minus 9.2%, and 13 events paid 10x or more. The verdict below is unchanged.

**Headline.** The market overprices the move most of the time: the average implied move was 7.1% against 6.5% realised, and the stock moved less than implied in 61% of events. Even so, neither side makes money on average.

| Trade | Average return | Win rate | Notes |
| --- | --- | --- | --- |
| Sell ATM straddle | minus 2.1% of premium | 61% | Median plus 15%. A few blowups wipe out the gains (CRM Aug 2020 lost 4.7x the premium) |
| Buy strangle at 1x the implied move | minus 6.8% | 29% |  |
| Buy strangle at 1.5x | minus 10.2% | 19% | 9 events paid 10x or more |
| Buy strangle at 2x | minus 9.0% | 11% | 12 of 494 paid 10x or more (2.4%). Best was ORCL Sep 2025 at 41x |

**By year.** This is a regime trade. Buying 2x strangles made money in 2020, 2023, 2024 and 2026 (plus 32% and plus 44% in 2023 and 2024). It lost badly in 2018, 2019, 2021 and 2022. Selling was the mirror image: positive in quiet years, minus 13% to minus 17% in 2023, 2024 and 2026.

**Cheap versus rich.** Comparing the implied move with the stock's own last 8 reports did not help either side. Selling when the move was priced rich still averaged minus 4%.

**By name.** Over the full sample CRM, ORCL and META paid buyers (2x strangles averaged plus 126%, plus 101% and plus 145%). AAPL, MU and MSFT paid sellers. But the ranking did not carry over well between the two halves of the sample (rank correlation minus 0.28). The top 5 names from the first half still averaged plus 34% in the second half against plus 4% for the rest, but CRM and ORCL did almost all of that while AAPL and NFLX collapsed. That points to luck more than a lasting trait. A simpler filter did a little better: names whose recent moves beat the implied move averaged plus 3% on 2x strangles, against minus 18% for names that fell short. That is too thin to trade on its own.

**Verdict.** There is no edge here that holds up. Selling earnings straddles naked is a slow bleed of wins, then one report takes it all back. Buying far strangles is a lottery ticket: about 1 in 40 pays 10x or more, and the average ticket loses 9%. The only honest use is small, fixed size bets on names that have been moving more than implied (currently CRM, ORCL, META), sized so a year of losers costs little. If selling, only do it with bought wings so the loss is capped.

Caveats: these are daily closing prints, not bid and ask quotes. Report timing comes from Yahoo. The missing AMZN, TSLA and PLTR data will be added when the pull finishes.

## Round 6: entries, exits, sessions and chart patterns

All tests use minute data from 2016 to 2026 with real costs. Times are New York; add 5 hours for UK time most of the year.

**1. Exits for the noise area rule.** Same entries, only the exit changes. Every version keeps a hard 1R stop and is flat by 15:55.

| Exit | NQ avg R | NQ t | NQ 2016 to 21 / 2022 to 26 | NQ without best 1% | ES avg R |
| --- | --- | --- | --- | --- | --- |
| Current rule (band or VWAP, checked every 30 min) | 0.093 | 3.4 | 0.087 / 0.100 | 0.018 | 0.023 |
| **Exit on a 1 minute close through VWAP** | **0.111** | **4.1** | **0.110 / 0.112** | 0.039 | **0.047** |
| Take profit at 3R | 0.111 | 3.6 | 0.085 / 0.141 | **0.081** | −0.002 |
| Hold to the close (stop only) | 0.114 | 3.2 | 0.103 / 0.126 | 0.036 | 0.012 |
| Trail the stop 1R behind the best close | 0.090 | 3.9 | 0.090 / 0.090 | 0.048 | −0.014 |
| Hold until 1R up, then VWAP exit | 0.112 | 3.5 | 0.096 / 0.132 | 0.035 | 0.030 |
| 100 minute average exit | 0.061 | 2.9 | 0.046 / 0.077 | 0.004 | 0.015 |
| 50 minute average exit | 0.026 | 1.5 | 0.019 / 0.035 | −0.022 | −0.014 |

**Findings.**

- **VWAP exit.** A minute close through VWAP was the best exit in both NQ and ES, and it was stable across both halves. It raises NQ from 0.093R to 0.111R and the strength from t 3.4 to 4.1. This matches the published VWAP work ([Zarattini and Aziz](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4631351)).
- **3R target.** It made the rule much less dependent on the few biggest days: without the best 1% of trades, 0.081R against 0.018R. But it did nothing on ES.
- **Moving averages.** The 100 and 50 minute averages are worse exits than VWAP because they get shaken out too early.
- **Caveat.** We tried 10 exits, so the gain from the winner is partly luck. VWAP winning in both markets is what makes it believable.
- **Action.** Paper trade the VWAP exit next to the current rule from Monday, and switch only if live fills agree.

**2. Range breaks by session.** First break of the range, stop at the other side, after costs, in R.

| Rule | NQ | ES | Gold | Silver |
| --- | --- | --- | --- | --- |
| Asia range (23:00 to 07:59 UK) broken in London | −0.03 | −0.09 (t −3.9) | −0.02 | −0.05 |
| Overnight range broken in the first New York hours | +0.04 (t 1.3) | −0.04 | −0.04 | −0.11 |
| 5 minute opening range break | +0.05 (t 1.4) | −0.10 | −0.06 | −0.36 |
| 15 minute opening range break | +0.03 | −0.03 | −0.10 | −0.23 |
| 30 minute opening range break | +0.03 | −0.02 | −0.06 | −0.16 |
| 60 minute opening range break | +0.01 | −0.03 | −0.03 | −0.11 |

**Findings.**

- Plain range breaks do not pay in any session. The London breakout of the Asian range, popular in forex circles, loses in all four markets.
- Nasdaq is the only market where opening breaks lean positive, stronger since 2021 (+0.08 to +0.11R), and still not significant.
- Silver morning breakouts fail badly. Silver mean reverts in the morning, which helps explain why its day session loses and its overnight session wins (Round 4a).
- The noise area rule beats every fixed range because its band adapts to each day's normal movement and it waits for a real move.
- Adding a VWAP exit to range breaks did not help them.

**3. Head and shoulders** (detected by rule, Lo, Mamaysky and Wang style), against random trades with the same stop and target.

| Timeframe | Pattern | Trades | Avg R after costs | Random trades |
| --- | --- | --- | --- | --- |
| 15 minute bars, NQ, ES, gold, silver | Top (short) | 2,941 | −0.13 | −0.26 |
| 15 minute bars | Inverse (long) | 3,206 | −0.12 | −0.24 |
| Daily, 19 futures, 2000 to 2025 | Top (short) | 164 | +0.02 | −0.06 |
| Daily | Inverse (long) | 170 | +0.13 (t 1.9) | +0.05 |

The pattern carries some information: it always beats random trades with the same stop and target by about 0.1R. But on intraday bars the costs of tight stops swamp it. On daily bars it is small and not significant. This matches the literature: Bulkowski finds only 51% of head and shoulders reach their target, and academic tests show information content but no proven net profit. It is not a strategy on its own.

**What this round means for the book.**

- **Best entry:** keep the adaptive noise band. Fixed ranges and chart patterns do not beat it.
- **Best exit:** a 1 minute close through VWAP, with a hard 1R stop. Paper test it against the current exit.
- **Sessions:** New York cash hours for Nasdaq only. Nothing in the Asian or London breakout family is worth trading.

## Round 7: strategies popular in trading forums, tested

Reddit is blocked for my web tools, so I did not read it through your browser either. The same strategies are written up by practitioners elsewhere, so I took the two most discussed ones, found their exact published rules, and tested them on our data.

**1. IBS dip buying.** IBS is where the close sits in the day's range: 0 means the close was the low, 1 means the close was the high. The rule buys when the close is near the day's low. The versions tested are from [Alvarez Quant Trading](https://alvarezquanttrading.com/blog/internal-bar-strength-for-mean-reversion/) and [QuantifiedStrategies](https://www.quantifiedstrategies.com/ibs-internal-bar-strength-indicator-strategies/). ES and NQ sessions were built from minute data (2016 to 2026). Each rule was compared with 500 random entries of the same size.

| Rule | Market | Trades | Return per day held | t | Beats random entries |
| --- | --- | --- | --- | --- | --- |
| IBS below 0.2, hold 1 day | NQ | 408 | 28 bp | 3.3 | 100% |
| IBS below 0.2, hold 1 day | ES | 406 | 12 bp | 1.7 | 93% |
| RSI(2) below 10 and IBS below 0.25, exit RSI(2) above 50 | NQ | 81 | 36 bp | 2.8 | 100% |
| Same | ES | 80 | 27 bp | 2.3 | 100% |
| IBS below 0.2 and above the 200 day average, exit IBS above 0.8 | NQ | 220 | 17 bp | 3.2 | 99% |

**Findings.**

- **Real on Nasdaq.** Buying NQ when it closes near the day's low has worked since 2016 and beats random timing every time.
- **The combined filter is best.** RSI(2) below 10 plus IBS below 0.25 is the strongest version and works on both NQ and ES.
- **SPY check, with a caveat.** A 23 year SPY check suggests plain IBS faded after 2016 (23 bp to 2 bp) while the combined filter held (17 bp to 27 bp). But the vault's daily SPY closes include after hours prints, so treat the SPY numbers as rough.
- **Action.** Add the IBS filter to the RSI(2) dip sleeve: buy NQ at the close only when RSI(2) is below 10 and IBS is below 0.25. That doubles the return per day held. Paper first.

**2. The 0DTE breakeven iron condor.** Of the strategies with a public live record, this is the most complete: 9,100 SPX trades from 2021 to 2026, 49 of 57 months profitable, net of fees ([Theta Profits](https://www.thetaprofits.com/my-most-profitable-options-trading-strategy-0dte-breakeven-iron-condor/)).

- **Their rules:** sell 10 to 15 delta calls and puts every hour, with wings 30 SPX points away. Each short has a stop at the condor's total credit, so one stopped side is about breakeven. Take profit at 5 cents.
- **Our test:** the same rules on QQQ 0DTE with real minute prices, 4,500 condors from Nov 2022 to July 2026. Costs were 1 cent a leg and $0.65 commission.

| Version | Average per condor | t | Win rate | Both sides stopped |
| --- | --- | --- | --- | --- |
| Stops at 1x credit, as published | −$13.49 | −4.3 | 6% | 38% |
| Stops at 2x credit | −$10.03 | −3.2 | 35% | 2.5% |
| No stops, hold to the close | −$6.87 | −6.4 | 59% | 0% |

**It loses in every version on our data.** Two honest reasons, and one real lesson:

1. **Our data cannot test tight stops fairly.** It has traded prices only, not bid and ask. A short that trades at the ask for one print sets off the stop, which is why both sides stopped 38% of the time here against 8.6% in their live record.
2. **The costs are too big for the premium.** Even with no stops the condor lost, because four legs of costs eat a large share of a small premium, and the long wings are themselves overpriced lottery tickets.
3. **The lesson:** the option premium we did find is concentrated in the last hour (Round 1), not in condors sold through the day. Their SPX result may be real, but it depends on SPX pricing and execution we cannot copy on QQQ. It needs SPX quote data to verify, and until then it stays unproven.

## Prop scaling and compounding strategy

Compound by adding accounts and structures, never by raising risk per trade after a win or a loss. The two edges pull in opposite directions (noise area gains on trend days, the 0DTE strangle gains on quiet afternoons), which is what makes growth steadier than either alone.

| Stage | Trigger to enter | What runs | Risk rule | Where payouts go |
| --- | --- | --- | --- | --- |
| 1. Prove (weeks 1 to 4) | Now | Noise area on the NQ desk (paper), QQQ 0DTE strangle (paper), 1 Topstep 50K Combine | $1,200 per band width; own $1,000 daily stop | Nothing yet |
| 2. Fleet (months 2 to 4) | 40 live trades inside the 2 sigma band | Topstep 50K, MFFU Pro 50K, FundedNext Legacy 50K, adding one account a week up to 15 | Same per trade risk; at most 20 evaluations a year per firm | 50% to new evaluations while under 15 accounts, 50% to the broker account |
| 3. Broker (from about $25,000) | Broker account reaches $25,000, the US pattern day trader minimum for daily hedging | QQQ 0DTE strangle at 15:00 plus MNQ noise area | One strangle per $15,000, so a 1 in 100 day costs about 2%; noise area risks 0.5% per band width | Stays in the account; add a strangle for each $15,000 of growth |
| 4. Scale | 6 months of broker results inside band | Add SPY strangle and a third tested edge | Half Kelly at most, cut size 25% after any 10% drawdown | Reinvest |

Simulated top three prop fleet (15 accounts): 40% chance of netting $100,000 in a year and a typical year of about $70,000 after about $9,000 of fees, if the backtest edge holds. Treat that as an upper bound until stage 1 is done.

### The agentic Jev loop

Jev sits between the rules and the order, as a fast checker that can only say no or halve.

1. **Rule fires in code** (noise area check, 15:00 strangle entry). Nothing calls Jev without a rule signal, so calls stay far below its limit of 20 a second.
2. **Code builds a typed state**: numbers turned into words (band distance small or large, order flow agrees or not, news window yes or no). Jev cannot do arithmetic, so it never sees raw maths.
3. **One Jev call with three questions**: confirm, wait or skip; a toxicity score from 1 to 5; is the state contradictory, yes or no.
4. **Gate**: trade only if the rule and Jev agree and toxicity is 2 or lower. If Jev takes longer than 350 milliseconds or errors, the answer is skip. Jev never sets price, size or risk.
5. **Orders** go through the TopstepX bridge your hedge repo already built (stop and target always attached), and later through the broker.
6. **Shadow first**: log every state, answer and outcome for at least 40 signals, then compare results with and without Jev. Keep Jev only if it improves profit per trade.

News and social text never goes into the trade state directly. A separate Jev call turns it into one word (bullish, bearish, irrelevant) first, because text inside the state can steer the answer.

## Next four weeks

Week one turns the 0DTE strangle into a live paper desk beside the NQ desk; weeks two to four hunt for a third edge with the remaining data budget.

**London Strategic Edge data budget.** The vault allows about 50 GB a month and 15 GB a week; 1.9 GB is used so far this month. We cap our own pulls at 8 GB a week and 35 GB a month, which leaves 15 GB in reserve, and every pull script checks usage first and stops above the cap. The vault's history ends on 24 July 2026, so it is for backtests; live prices come from the desk feed.

- [x] Week 1: build the 0DTE strangle paper desk (15:00 New York entry, 30 minute delta hedge, close at 16:00) from your July study code; log every day (Claude)
- [x] Week 1: retest the three Hermes watch list ideas (news reversion before VWAP, NQ 3 minute opening range, RTY/ES ratio fade) through the eight gates (Claude)
- [x] Week 1: add the data budget guard to every London Strategic Edge pull (Claude)
- [ ] Week 2: replicate the 0DTE strangle on IWM options and test put only vs call only (about 1 GB of pulls) (Claude)
- [x] Week 2: measure the correlation of daily results between the noise area and the 0DTE strangle, then size the combined book (Claude)
- [ ] Week 2: wire the Jev gate in shadow mode behind both desks once a key exists (Claude)
- [ ] Week 3: prediction market maker test: quote both sides on Kalshi and Polymarket Fed and CPI markets in paper, measure fills and rebates (Claude)
- [ ] Week 3: event window tests around CPI, jobs and FOMC with the economics dataset (Claude)
- [ ] Week 4: first Friday review of the scoreboard; promote, pause or drop each edge (Rajiv and Claude)

**Decisions for you**

- [ ] Add a TopstepX API key ($14.50 a month) so the NQ desk can use real time data and your existing bracket bridge (Rajiv)
- [ ] Get Jev access: TypeSafe paused signups on 22 September; the Cloudflare Workers AI route (model typesafe/jev) needs your Cloudflare account (Rajiv)
- [ ] Choose an options broker with daily QQQ expiries and a margin account for stage 3 (Rajiv)

## Sources

- [Jev on Cloudflare Workers AI](https://developers.cloudflare.com/ai/models/typesafe/jev/) · [What is Jev](https://madewithjev.com/what-is-jev) · [Jev deep dive](https://flaviocopes.com/jev/) · [Jev prompt injection test](https://venturebeat.com/security/companies-are-putting-jev-in-charge-of-ai-agent-decisions-and-prompt-injection-can-influence-the-verdict)
- [Helius Solana MEV report](https://www.helius.dev/blog/solana-mev-report) · [Polymarket arbitrage paper](https://arxiv.org/abs/2508.03474) · [Polymarket dynamic fees](https://www.financemagnates.com/cryptocurrency/polymarket-introduces-dynamic-fees-to-curb-latency-arbitrage-in-short-term-crypto-markets)
- [Virtu one losing day](https://qz.com/186209) · [Two Sigma SEC order](https://www.sec.gov/newsroom/press-releases/2025-15) · [Optiver 2025 results](https://optiver.com/insights/news/optiver-reports-robust-financial-results-for-2025)
- Kalshi and Polymarket study: 5,559 resolved markets pulled from the public APIs on 26 September (files in the session workspace, pm\_study)
- Your Mac: lse-edge/options (0DTE study and logs), memorybrain Agent-Hermes research notes, Trading/Topstep-100K logs, hedge/docs

## Monday brief, 28 Sep 2026 (UK times)

Data to Friday 25 Sep close (Yahoo daily, 1985 onward for history). Script: run\_monday.py and run\_monday2.py.

**Where things stand**

| Market | Last | 1 week | Position | Read |
| --- | --- | --- | --- | --- |
| US 30Y yield | 5.50% | +17bp | 1 year high, RSI2 97. The 2004 peak was 5.56% | Stretched but not a reversal signal on its own |
| ZB 30Y bond future | 104.56 | down 2.8% | 7% under its 200 day line, RSI14 27 | Oversold, trend down |
| WTI crude | 92.41 | down 7.9% | Fell from 105 in 7 sessions. Under the 20 day line (95.3), above the 50 day (88) | Cooling confirmed, still above its summer base |
| NQ future | 30,889 | +4.3% | ATH 31,095 set 23 Sep. 5% over the 50 day line | 0.7% from the record |
| ES future | 7,804 | +1.9% | ATH 7,848.50 set 22 Sep | 0.6% from the record |
| VIX | 14.9 | flat | Low | Options cheap |
| Gold | 4,321 | down 2.3% | 23% under its January record | Hurt by real yields |

**What is driving it.** The Fed hiked on 16 Sep and Governor Barr says more is likely. Markets price about 71% odds of another hike in October. The 10Y at 5.17% is the highest since 2007 and the 30Y is the highest since 2004. Business surveys show the fastest US growth in five years. Japan, UK and German yields all hit highs too, so this is a global selloff, not a US only story. Oil is falling on reports that the US and Iran are exploring a phased deal to reopen the Strait of Hormuz. Stocks ignored the bond selloff and finished the week higher.

**This week.** Monday has no top tier US data (BoJ minutes only), so weekend Iran headlines and the bond open will lead. JOLTS on Tuesday 15:00. PCE inflation on Wednesday 13:30. ISM manufacturing on Thursday 15:00. The September jobs report on Friday 13:30. Futures reopen Sunday 23:00. US cash open is 14:30.

**Checking the view: ATH broken then reverse.** I tested every time the old record was traded through intraday.

- NQ, since 2000: when price broke the record and closed back under it (a failed break), the next 5 days averaged minus 0.02% and were up 56% of the time. On an ordinary day the 5 day average is plus 0.21%. So a failed break removes the usual upward drift, but it does not produce a reliable drop.
- ES, since 2000: failed breaks averaged minus 0.13% over 5 days, versus plus 0.16% on an ordinary day. That is a small edge in your direction, not a big one.
- Nasdaq 100 cash, since 1990: failed breaks were slightly positive after 10 days. No reversal edge.
- The stronger version is a stretched record: a new high with RSI14 over 70 and price more than 5% above the 50 day line. For the S&P that gave minus 0.26% over 5 days, up only 45%, and a 39% chance of a 3% drop within 20 days (25% on ordinary record days). NQ is 5.1% over its 50 day line with RSI14 at 66, so it is close to this zone but not in it yet.

Verdict: a new record on Monday or Tuesday is quite likely because we are within 0.7%. A reversal after that is roughly a coin flip on history. The case for it rests on yields, not on the chart. Stocks at records with a 5.5% long bond are fragile if Friday's jobs report is hot.

**Checking the view: 30Y in heavy signal.** The signal is real as a move and a volatility warning. It is not a direction edge. Since 1985, when the 30Y yield sat at a 1 year high with RSI2 over 90, the next 5 days averaged minus 3bp and fell 53% of the time. Big 20 day moves in either direction continued only 51 to 53% of the time. The level to watch is 5.56%, the 2004 high. A clean break there is a headline and could hit stocks.

**Checking the view: oil cooling.** Confirmed by price. But after big 20 day drops, oil has no follow through edge (next 20 days minus 0.1%, up 52%). The move is headline driven, so a failed Iran deal can reverse it fast. Note the tension in the view: cooler oil lowers inflation fear, which helps bonds and stocks. That supports the record holding, not reversing.

**How to trade it, if at all (paper first).**

1. Do not short in front of the record. Let it break.
2. Reversal trigger on NQ: price trades above 31,095, then a 30 minute bar closes back under 31,000 after 15:00 UK. Stop above the session high. First target the Friday close area (30,890), then last week's low area (29,904).
3. Size it as a normal 1R trade, not a big bet. The history says it is close to 50/50.
4. For asymmetry, the cleaner play is a defined risk put spread into Friday's jobs report, bought only after the failed break. VIX at 15 keeps it cheap. Our earlier tests showed plain 0DTE long options lose on average, so avoid those.
5. The bond long (fade the yield spike) has no historical edge. Leave it unless 5.56% breaks and then reverses.

**Reddit dataset check (Agentpay/data).** The master file has 41 posts and 214 insights, but almost all are titles and commentary. None of the strategy posts include rules or parameters, so nothing can be backtested as written. Some score and comment counts look duplicated (601 and 601, 35 and 35), and many posts carry the scrape date rather than the post date. The themes line up with what we already tested: simple mean reversion on NQ (IBS works, our Round 7), session range breaks (weak after costs), and gold swing (overnight only works). The useful takeaways are operational: reconcile fills, protect against half filled multi leg orders, and treat AI praise of a backtest (including mine) with suspicion.

## The living algo, first build (27 Sep 2026)

Design: `desk/ALGO-DESIGN.md`. Code: `algo/` on the Mac. Every number below comes from a script in that folder.

**The honest target.** With Kelly sizing, long run growth is about 3/8 of the Sharpe ratio squared at half Kelly. A real portfolio Sharpe of 1.0 compounds near Medallion's net 39% a year. So the target is concrete: at least 5 edges that do not move together, an out of sample portfolio Sharpe of 1.5, half Kelly or less.

**What the book looks like as a portfolio (algo/edges.py).**

| Edge | Sharpe | 1st half | 2nd half | Years |
| --- | --- | --- | --- | --- |
| NQ noise area | 0.90 | 0.84 | 0.98 | 10.4 |
| QQQ 0DTE strangle (after $11 exercise haircut) | 2.41 | 1.84 | 2.89 | 3.9 |
| QQQ IBS and RSI(2) | 0.74 | 0.74 | 0.81 | 28.5 |
| GLD overnight | 0.46 | 0.24 | 0.70 | 22.6 |
| SLV overnight | 0.52 | 0.40 | 0.63 | 21.1 |
| BTC trend | 1.19 | 1.21 | 1.18 | 12.5 |

Correlations between edges are close to zero, except GLD with SLV (0.77) and IBS with the S&P (0.50).

**Audit update, same day:** GLD and SLV overnight are metal beta, not an edge. GLD overnight lost 45% across gold's down years, against 48% for simply holding gold, and lost money from 2012 to 2019. Both are now out of the portfolio and off the paper sleeve. BTC trend passed its audit: nearby lookbacks all give Sharpe 1.14 to 1.37, both halves hold, and it lost 44% in 2018 against 74% for holding (20% against 64% in 2022). The IBS rule loses about a fifth of its Sharpe when decided at 15:40 ET, as it must be live (0.71 against 0.89).

**Kelly simulation (algo/sim.py, 4,000 paths, 0DTE crash days injected).**

- Sizing by the Kelly formula straight from backtest volatility ends in ruin. It wants about 56 strangles per $100k because the 2020 style crash never appears in the data. This is the most important result of the day.
- Capping each edge so its worst plausible day costs at most 6% of capital fixes it. The cap lands on about 3 strangles per $100k, the same as our old rule of 1 per $30k.
- Corrected to 4 edges (noise NQ, 0DTE, IBS, BTC trend), capped, quarter Kelly, assuming half the backtest profit is real, 5 years: median 18% a year (16% with the drawdown governor), 1 in 10 paths 3% to 5%, a 3% to 5% chance of a 5 year loss, median worst drawdown about 25%.
- If the backtests are fully right: about 50% a year. If only 30% is real: about 6%. The formula and the simulation agree, which checks the simulator.
- Conclusion: the worst day caps are what bind, so more leverage does not help. More uncorrelated edges do.

**Topstep with $1,000 of room (corrected after the stop audit).**

- **Size:** 1 MNQ only. With 2 MNQ the chance of losing the account within 60 trading days is 86%.
- **Rule stop:** a 44% chance of losing the account, with an average of +$425.
- **Hard stop of 40 NQ points**, counting realistic stop slippage:
  - 2 points of slippage: 22% chance of losing the account, average +$700;
  - 4 points: 26%, average +$590;
  - 8 points: 33%, average +$400.
- **What the tighter stop is for:** it is a risk tool for small accounts, not a better edge. With perfect fills it looked better, but over 2016 to 2026 it fails with 2 to 4 points of slippage, and on ES it fails with half a point.
- **Daily stop:** a $400 daily stop makes things worse.
- **Caveat:** the recent sample is only 2 years of trades.

**New research results.**

- Post earnings drift on 69 large stocks (2,323 reports), audited for beta and for many reports landing in the same weeks:
  - Sorting by surprise size shows nothing.
  - The long side (a beat with a jump of more than 3%) is not real: t 0.9 after clustering by week, and no better than random dates on the same stocks.
  - The short side holds up. After a miss with a day one drop of more than 3% against SPY, the stock kept falling: +2.3% to the short over 20 days, beta adjusted, after costs, t 2.7 clustered by week, both halves positive.
  - Status: WATCH. Only 122 events, and borrow cost is not included yet.
- Kalshi versus Polymarket on 24 NFL games: prices agree within about a cent, and buying both sides costs 1.4 to 7.7 cents per $1 after fees. No locked in profit. Dead.
- Market state today: stock volatility is low (VIX 14.9, 7th percentile of its year). The stress is in rates (30 year yield up 26bp in 20 days, at a 1 year high) and in oil headlines.

**Built and safe.**

- Alpaca paper runner (`algo/run_daily.py`): the open leg handles GLD and SLV sells and BTC trend; the close leg handles QQQ IBS and GLD and SLV buys at the close.
- It only manages its own positions, rebuilt from its own filled orders, so the other system sharing the paper account is never touched.
- Guards (`algo/guard.py`): paper endpoint only, allow list, 60% of equity per order, 2x gross, stop adding risk at minus 3% on the day, stale data blocks trading, and the ARMED and KILL files.
- Every step is logged with its timing to `algo/logs/`.
- News tone (`algo/news.py`): free headlines scored by the local Ollama model. It is building a history before it can be tested.

**Fixed in Rajiv's own Alpaca system.** It traded on made up prices whenever Yahoo failed, and it accepted Alpaca bars months out of date. Both now refuse and skip the symbol; backups kept.

## How the whole system works, step by step (27 Sep 2026)

&#91;embedded content: Edge Desk · research loop and daily loop\]

The top loop decides what is allowed to trade. The bottom loop runs every trading day and feeds its results back.

**Research loop (Claude Code desk, `desk/` files)**

1. **Ideas** come from books, papers, forum notes, other agents and Rajiv's own trades. Each one is written into `desk/QUEUE.md` with the reason someone should pay us for it.
2. **Pre register.** Before any result is seen, write down the exact rule, the costs, how the data is split and the pass bar. Changing these after seeing results makes the test exploratory only.
3. **Test.** Run it on real data with costs and late fills. It must work in both halves of the sample and beat a random or placebo version of the same trade.
4. **Attack.** The skeptic agent rereads the code, looks for look ahead and data errors, and tries harsher costs and nearby settings.
5. **Verdict.** Promote to `desk/BOOK.md`, keep testing with a named missing check, or kill it into `desk/DEAD-ENDS.md` so it is never retested by accident.

**Daily loop (`algo/` on the Mac)**

6. **Book edges** are the only signals the system may use. Today these are the NQ noise area trade, the QQQ dip buy (IBS and RSI(2)), BTC trend, and, on watch, the Monday afternoon rebound.
7. **Market state** (volatility, rates, oil, the week's events, news tone) is recorded as context. It only changes sizing once a test shows it helps. So far none of the filters tried has passed.
8. **85% gate** (`algo/confidence.py`). An edge may trade only if the chance its true average profit is above zero, after halving the backtest, is at least 85%. This is not a win rate: the noise trade wins only 42% of the time but passes at 93%.
9. **Sizing** (`algo/sim.py`, `algo/sizing.py`): quarter Kelly, capped so no edge can lose more than 6% on its worst plausible day, with a brake that cuts size in a drawdown.
10. **Guards** (`algo/guard.py`): paper endpoint only, an allow list of symbols, order and exposure limits, a daily loss stop, and a stale data block. The `ARMED` file must exist and the `KILL` file must not.
11. **Execute.** Alpaca paper for shares and crypto (13:55 and 20:35 UK). Topstep is traded by Rajiv by hand. Jev runs in shadow: it records what it would send until a key exists and it is approved.
12. **Logs and journal.** Every step is written with its timing to `algo/logs/`.
13. **Live versus backtest.** Paper results are compared with what the backtest expected. A result more than 2 standard errors worse over 30 trades switches the edge off. Anything surprising goes back to the research loop as a new idea.

## Round 8: the weekly cycle, trade management and key levels (27 Sep 2026)

All tests use NQ and ES 1 minute data from 2016 to July 2026, with costs, both halves and a random or placebo control. Scripts: `run_week_cycle.py`, `run_monday_rebound.py`, `run_trade_mgmt.py`, `run_levels.py`, `algo/confidence.py`.

**Monday to Friday and back to Monday**

| Question | NQ answer | Holds up? |
| --- | --- | --- |
| Best day of the week | Monday +18 bp on average (t 2.7), positive in both halves. Wednesday +14 bp. Thursday and Friday about zero. ES agrees (Monday +13 bp). | Yes, but part of it is the bull market drift |
| Does Friday predict Monday? | A slight reversal: strong Fridays lead to flat Mondays, weak Fridays to strong ones. | Too weak to trade |
| Does Monday predict the rest of the week? | Big down Mondays (below minus 1%) were followed by +59 bp and +35 bp over Tuesday to Friday in the two halves. Big up Mondays were followed by weaker weeks. | Promising, only about 30 events per half |
| Monday afternoon selloff, then buy the close and sell Wednesday's close | +63 bp after cost, t 2.9, both halves (+66 and +61), against +27 bp for any Monday to Wednesday. It works for the bottom 10%, 20% and 30% of Monday afternoons, and it is not the same trade as the IBS dip buy (only 15 of 90 overlap). | WATCH, a new candidate |
| Which day makes the weekly high and low? | The high comes on Friday 36% of the time and the low on Monday 36%, against 32% for a random walk. | Small, not tradable alone |

**Letting winners run, breakeven and trailing (noise area trades, 2,125 trades replayed minute by minute)**

| Management rule | Average per trade | Against the rule's own exit |
| --- | --- | --- |
| The rule's own exit (baseline) | +0.090R, t 3.3 |  |
| Move the stop to breakeven at +1R | +0.083R | worse |
| Move the stop to breakeven at +0.5R | +0.060R | worse (t minus 1.9) |
| Take half off at +1R | +0.058R | worse (t minus 3.0) |
| Trail 1R once at +1R | +0.067R | worse |
| Let it run to the close with a 1R trail | +0.090R, t 3.9, wins 54% | same profit, steadier |
| Let it run to the close with a 2R trail | +0.104R, t 3.7 | better since 2021 (+0.116R), not significant overall |

The human instinct to lock in a breakeven or take half off costs money on this trade, because the profit comes from a few big trend days. Letting winners run with a wide trail is the right instinct. This matches Kaminski and Lo and the trailing stop study by Clare and others.

**Key levels and the 80 to 100 point move**

- Setup tested: prior day high and low, and overnight high and low, traded both as a breakout and as a fade. Target 0.30% (about 90 NQ points today), stop 0.15%, and the same test run on placebo levels nearby.
- Result: every version lost about 1 to 2 bp per trade after cost, and the real levels did no better than the placebo ones.
- The 90 point target was hit about 35% of the time. With a 2 to 1 payoff that is exactly breakeven before costs, which is what chance gives.
- The idea that institutions reverse price at these levels (the fade) did not show up.
- A 60 minute channel breakout made +2.6 points a trade (t 1.6). It is weak, and it is a cousin of the noise trade.
- Verdict: key levels by themselves are not an edge. Kill.

**The 85% confidence gate**

| Edge | Win rate | Chance the edge is real, after halving the backtest | Passes |
| --- | --- | --- | --- |
| NQ noise area | 42% | 93% | yes |
| QQQ dip buy (IBS, RSI(2)) | 44% of days in | 98% | yes |
| BTC trend | 52% of days in | 98% | yes |
| QQQ 0DTE strangle | 69% | 99% | no, still on watch (exercise risk) |
| GLD and SLV overnight | 52% | 86% and 88% | no, switched off as metal beta |

A win rate of 85% is the wrong target: sold options win that often and still blow up. The gate asks whether we are 85% sure the edge makes money after costs. Jev is wired in shadow mode behind this gate (`algo/exec_jev.py`). It will send nothing until a key exists, the desk is armed, and you approve it.

## Round 9: every timeframe from 1 minute to 4 hours, cross market links, and news (27 Sep 2026)

NQ 1 minute data, 2016 to July 2026. Scripts: `run_mtf.py`, `run_news_events.py`. The same five entry and exit rules were run at every timeframe, fixed in advance with no tuning, with 1.1 points of cost per round trip.

**Does NQ trend or snap back at each timeframe?** (lag 1 autocorrelation of bar returns, cash session)

| Bars | Correlation with the next bar | t | 2016 to 2021 | 2021 to 2026 | Reading |
| --- | --- | --- | --- | --- | --- |
| 1 min | +0.011 | 11 | +0.015 | +0.008 | tiny drift, far below cost |
| 3 min | minus 0.007 | minus 3.8 | minus 0.009 | minus 0.005 | slight snap back |
| 5 min | minus 0.006 | minus 2.5 | minus 0.011 | minus 0.001 | slight snap back, fading |
| 15 min | +0.008 | 2.0 | +0.004 | +0.011 | weak trend |
| 30 min | +0.010 | 1.7 | minus 0.003 | +0.021 | weak trend, growing |
| 60 min | +0.039 | 4.9 | +0.028 | +0.049 | clear trend in both halves |
| 4 hours (24 hour bars) | minus 0.014 | minus 1.8 | minus 0.051 | +0.019 | nothing stable |

**Corrected 28 Sep (see Round 9 corrections below):** the table above paired bars across session seams. With only adjacent, full length bars in the same session, the 60 minute figure falls to +0.023 (t 2.4). It is negative in 2016 to 2021 (minus 0.020) and positive since 2021 (+0.056). So hourly trend is a recent effect, not a stable one. Below 15 minutes the finding stands: only noise, far smaller than the cost of trading.

**The same five rules at every timeframe, net points per trade after cost**

| Rule | 1 min | 3 min | 5 min | 15 min | 30 min | 60 min | 4 hours |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Follow the last bar | minus 1.07 | minus 1.19 | minus 1.23 | minus 1.11 | minus 1.14 | minus 0.01 | minus 0.64 |
| Fade a spike bar | minus 1.15 | minus 1.47 | minus 1.43 | minus 1.97 | minus 3.80 | minus 5.84 | +2.68 |
| 20 bar breakout, hold 5 bars | minus 1.49 | minus 1.33 | minus 1.02 | +0.19 | +2.52 | +1.29 | minus 4.88 |
| EMA 20 stop and reverse | minus 1.34 | minus 2.21 | minus 3.23 | minus 7.95 | minus 9.66 | minus 11.48 | +1.74 |
| RSI(2) extremes | minus 0.86 | minus 0.95 | minus 1.16 | minus 2.32 | minus 3.30 | minus 7.10 | minus 7.68 |

- From 1 to 5 minutes, every rule loses about the cost of the trade. The gross edges are a fraction of a point, so scalping NQ does not pay at our costs, however fast the execution.
- The only rule that is positive in both halves is the 20 bar breakout on 30 minute bars: +2.5 points a trade, t 1.3, n 1,935. It is too weak to trade alone, and it is the same family as the noise trade.
- The moving average stop and reverse loses at every intraday timeframe, and badly. Intraday RSI(2) extremes also lose; RSI(2) works on daily bars, not intraday.
- Requiring the 60 minute and 4 hour trend to agree did not improve 5 minute breakouts (minus 1.0 points either way).

**Cross market links.**

- ES and NQ move together (correlation 0.92 on every timeframe). Gold (0.12) and silver (0.24) are only loosely linked.
- No market leads another: at 1, 5, 15 and 60 minutes every lead or lag correlation is below 0.035 in size.
- So watching ES, gold or silver does not give an early signal for NQ.

**News: what NQ does after CPI, payrolls and Fed decisions** (121 CPI, 118 payrolls, 80 Fed releases, release clocks set from the official schedule)

| Release | Typical move in first minute | First hour | What happens next |
| --- | --- | --- | --- |
| CPI | 57 points (39 bp) | 74 points | The surprise is priced in the first minute (a hotter CPI means NQ falls, correlation minus 0.52). After that there is no follow through: chasing the first 5 or 15 minutes loses. |
| Payrolls | 36 points | 49 points | The surprise barely matters (correlation +0.04). The first 15 minute move tends to reverse by the close: following it lost 42 points a trade (t minus 2.2), mostly since 2021. |
| Fed decision | 29 points | 75 points | Big moves but no pattern: chasing or fading the first minutes breaks even. |

The one news idea worth watching is fading the first 15 minutes after payrolls into the close. It is recent (2021 to 2026) and needs its own pre registered test before it goes anywhere near the book.

**What this round changes**

1. No new strong signal. Short timeframes are costs, not edges. Our best edges live at 30 minutes to a few days: the noise trade, IBS and RSI(2) on daily bars, the Monday rebound, BTC trend.
2. Keep execution on the 30 minute checks. Faster checks add cost and noise.
3. Treat news days as volatility, not direction. Avoid entering in the first minutes after CPI and payrolls.
4. Next: the payrolls fade as a pre registered test; hourly momentum inside the noise trade (a 60 minute trend check as a size tilt); and a rates signal once ZN minute data is pulled.

## Round 9 corrections after the Codex audit (28 Sep 2026)

Codex audited Round 9 and the desk code and found real problems. The original scripts and logs are kept unchanged. The repaired versions write to new files: `run_news_events_v2.py` and `run_mtf_v2.py`.

**What was wrong and what changed**

| Finding | Fix | Effect on the result |
| --- | --- | --- |
| News windows were one minute late. The data time stamp is the bar's open, so v1's "first minute" was really two minutes. | Each window now uses the price actually available at release plus k minutes. Only exact bars are used, so a missing pre release bar can no longer borrow the release minute (this happened on 1 payroll date). | CPI first minute move is 55 points, not 57. The CPI surprise still sets the direction in the first minute (correlation minus 0.52). Fading that first minute now loses (t minus 2.1): the first move carries on a little. |
| Payroll fade | Rerun with the exact clocks | Fading the first 15 minutes into the close makes +50 points a trade (t 2.6), but it lost 1 point in 2016 to 2021 and made 103 points since. It is a recent effect only, so it stays a queue item and nothing more. |
| Hourly autocorrelation crossed session boundaries and used the short last bar | Only adjacent, full length bars in the same session | +0.023 (t 2.4), not +0.039 (t 4.9). Negative in the first half. My claim of "a clear trend in both halves" was wrong. |
| Cross market lead and lag used overnight gaps | Same session adjacent bars only | Still no market leads NQ (all below 0.03). The conclusion stands. |
| "Only one rule positive in both halves" | Recounted | The 30 minute breakout (+2.7 points, t 1.4) and the 4 hour breakout (+9.4 points, t 0.65, 140 trades) are both positive in both halves. Neither is strong. |
| Controls written but not enforced in the paper runner | `algo/run_daily.py` now enforces: fresh data per leg (the close leg needs today's New York bar, the open leg the last full UTC day), the 85% edge confidence gate, the drawdown governor on the desk's peak equity, and exposure that counts open orders and already accepted orders. It also blocks a second order while one is open in the same symbol. `algo/broker_alpaca.py` now reads every page of order history, not just the first 200. | The guard limits themselves are unchanged. |
| PLAN.md still said the QQQ order would be blocked | Updated to the 0.588x cap, with a backup of the old plan | Risk numbers in the plan that assumed 0.947x overstate the QQQ size by about 1.6 times. |

**Still open, and yours to decide:** the 0DTE paper trader has no Fed day skip, no event calendar gate and no after hours exercise model. It is a running process, so I have not changed it.

## Living algo operating system

Any discovery becomes a paper trade within days with no human step; only Rajiv moves money from paper to live. Set as a standing goal on 29 Sep 2026.

1. **Intake.** Sonnet agents sweep papers, podcasts, Obsidian notes and Rajiv's own trades each week. Every idea becomes a test card written before results are seen: rule, data, pass bar.
2. **Test factory.** One harness for everything: two halves, placebo dates, costs, clustered t, 50% haircut, P(edge > 0) of at least 0.85, and a count of ideas tried. Dead ideas go to DEAD-ENDS and are never retested.
3. **Promotion ladder.** Each edge climbs one rung at a time on evidence (table below). Everything below small live runs on its own.
4. **Genie.** Each day: read market state, check each edge's conditions, size at half Kelly with caps (6% worst day per edge, drawdown governor), route through guard.py only. Jev stays shadow until Rajiv arms it.
5. **Decay watch.** Every edge's paper or live record is compared to its backtest; below the 2 sigma floor it drops back to WATCH automatically. KILL stops everything.
6. **Learning.** Every trade is tagged with its regime, so the genie learns where each edge works.
7. **Rajiv's role.** Decisions only: arm, size up, new venue. Plus live trading insight.

| Rung | What happens | To move up |
| --- | --- | --- |
| IDEA | Test card written | Harness run |
| TESTED | Passed the gate | Added to the genie registry |
| WATCH | Logs the trades it would take, priced and settled | 30 settled trades or 40 trading days, mean above 0, inside the 2 sigma band |
| PAPER | Alpaca paper orders via guard; Jev shadow | 30 more trades, inside the band, slippage measured |
| SMALL LIVE | Rajiv arms it at small size | Rajiv's call |
| FULL | Kelly sized with caps | Rajiv's call |

Honest target: 6 to 10 unrelated modest edges together at a Sharpe near 1, compounding under Kelly caps. Current pipeline: NQ noise band, QQQ IBS, BTC trend, earnings gap continuation, futures trend, SPY overnight dip.

## Build log: living algo

The ladder, journals and scorecard are built and pass 10 of 10 tests; the first real end to end run on 29 Sep 2026 had no failed steps and sent nothing.

| Part | File | What it does |
| --- | --- | --- |
| Genie | algo/genie.py, algo/genie\_edges.py | Reads market state, checks 15 edges, plans paper orders only for edges at PAPER that also pass the confidence gate; Jev orders written as shadow |
| Journal | algo/journal.py | Records every would trade with regime tags, settles it at its horizon in bp after cost |
| Ladder | algo/ladder.py | Promotes WATCH to PAPER on 30 good settled trades; demotes below the 2 sigma floor (after at least 5 trades); flags small live eligible at 60 trades and t of at least 2, never arms |
| Scorecard | algo/scorecard.py | Weekly report per edge in desk/scorecards |
| Runner | algo/living.py | `python3 -m algo.living daily`: state, genie, settle, ladder, and the scorecard on Fridays |
| Overnight dip | algo/overnight\_dip.py | SPY and IWM dip log at 20:50 UK |
| Tests | tests/test\_living.py | Dedupe, settling, promotion, demotion, no small live without Rajiv's file, no ARMED |

- Scheduled tasks on the Mac: overnight dip at 20:50 UK and the living algo at 21:25 UK, weekdays.
- Starting ladder: NOISE\_NQ, IBS\_QQQ and BTC\_TREND at PAPER; 12 edges at WATCH (earnings gap, futures trend, overnight dip, short vol gate, 0DTE and others).
- Rajiv alone moves an edge to SMALL\_LIVE or OFF, by writing algo/data/ladder\_human.json.
- Real backtest stats now drive the floors (algo/bt\_stats.json): SPY dip +6.0bp (n 1,307), IWM dip +6.6bp, VIX jump +36.9bp, BTC 10% drop +174bp (n 44), turn of month +35.8bp, futures trend +4.4bp per leg per week. OPEX Wednesday did not replicate (−7.7bp), so it cannot promote. Earnings gap still uses the research figure. The 0DTE skip rules still need Rajiv's edit to live/odte\_desk.py, since changes to running desk files were blocked.

### Discovery time cut (29 Sep 2026)

An idea now goes from card to verdict in minutes and can reach paper the same day; forward evidence alone still decides small live.

- **Test cards and harness** (algo/cards, algo/harness.py): a 5 minute card runs the full protocol automatically, logs every try to tests\_ledger.csv, registers passes on the ladder and writes failures to DEAD-ENDS. First run: 19 cards, 7 pass, 12 fail.
- **Replay** (algo/replay.py): the last 252 days replayed through each edge's own conditions with no look ahead, so WATCH to PAPER no longer waits months.
- **Preopen brief** at 14:05 UK weekdays and a **weekly discovery run** on Saturdays at 10:12 UK that writes and tests up to 5 new cards.

| Card | n | Net bp per trade | P | Result |
| --- | --- | --- | --- | --- |
| Earnings gap continuation | 1,390 | +49.0 | 0.958 | Pass, now PAPER |
| Monday drop, QQQ next day | 339 | +38.3 | 0.960 | Pass, new |
| Turn of month SPY | 302 | +36.2 | 0.975 | Pass, now PAPER |
| SPY overnight dip | 1,273 | +6.1 | 0.971 | Pass, now PAPER |
| IWM overnight dip | 1,218 | +6.4 | 0.947 | Pass, now PAPER |
| Futures trend | 10,320 | +0.7 weighted | 0.932 | Fail on placebo: long bias, not timing |
| Short vol gate | 3,454 | +11.2 | 0.897 | Fail on placebo |
| Gold after a rates shock | 80 | +127 | 0.86 | Fail on placebo |
| OPEX Wednesday, payrolls fade, sector momentum, VIX jump, BTC 10% drop, QQQ after 30y high |  |  | below 0.85 | Fail |

Ladder now: 7 PAPER, 8 WATCH, 3 TESTED. Earnings gap replayed at only +1.8bp over the last year (98 trades), inside its noise but weak, so its forward record is the one to watch.

## Round 14: tails, movers, books, sizing, brokers (2 Oct 2026)

The book is one long equity bet in many forms, so size the whole book at 0.29 of half Kelly; 100x options are a hedge not an edge; Connors dip rules pass but add little new.

| Study | Result |
| --- | --- |
| 100x options (QQQ 0DTE, 921 days; 18 large caps, 551 earnings) | A QQQ 0DTE 100x happens about 1 to 2 times a year per entry time and needs a 3.5% move; 0 of 330 rules pass. Earnings 10x needs a 10% to 20% stock move. Hedge only, 0.25% per ticket, drag capped at 1% to 2% a year |
| Stocks with 5% to 20% days (503 names) | Peers move the same day (+48bp) then nothing; no information transfer to unreported peers; big moves are predicted by volatility level (AUC 0.84) but not tradable. Earnings gap continuation fails once each stock's own drift is removed: likely survivorship |
| Books (Connors, Chan, Clenow, Carver, Kaufman) | Pass: Connors RSI(2) +56bp, cumulative RSI +57bp, Double 7s +65bp, EWA/EWC pair +32bp. Fail: Clenow, Carver EWMAC, Kaufman ER, GLD/GDX pair (near) |
| Whole book risk | 16 distinct edges, no negative correlations. Half Kelly book: worst day −20.5% (5 Aug 2024), worst week −56.6% (Aug 2011), 2022 −60%. At 0.29 scale: worst day −6%, max drawdown 25%, about 23% a year expected |
| Aggression dial | Lost to fixed sizing out of sample (62.3% vs 63.1% growth, deeper drawdown), so left off |
| Brokers (UK) | IBKR paper first; TopstepX API shadow only until Topstep confirms in writing; Alpaca paper stays the test rail. Plan in desk/INTEGRATION.md, adapters in algo/brokers with 26 tests |

Open questions for Rajiv: does Topstep allow bots and remote desktop access to a machine abroad; should EARNINGS\_GAP\_CONT be switched off pending a point in time test.

## Round 15: positioning, dealer gamma, institutional footprints (3 Oct 2026)

Dealer gamma is the one useful find: it predicts tomorrow's range and gives a condor skip rule; COT, prime broker and institutional following show no edge.

| Study | Result |
| --- | --- |
| COT (12 markets, 464 rules) | 5 pass the gate where luck alone gives about 9. Best leads: NG producers 4 weeks, NQ leveraged funds contrarian 8 weeks (faded after 2021). None deployable |
| Prime broker data | Only Goldman Prime notes reach the press weekly; no clean free history. Crowding is a tail risk gauge, not a timing signal |
| Dealer gamma (SPY, QQQ, 1,630 days, volume based proxy; LSEG has no open interest or SPX options) | Positive gamma cuts next day range about 17% (t about −7). Long SPY 5 days after a negative gamma close: +0.57%, P 0.94. No OPEX pinning |
| Gamma as a filter | 0DTE condor loses in negative gamma (−7.8% of risk) and wins in positive (+3.4%): skip it when QQQ gamma is negative. NQ noise band does better in negative gamma (+0.12R vs +0.03R), not significant |
| Single stock squeezes (12 hand picked names) | Strict rule fails (P 0.74 to 0.80). Looser rule (7% up, 2x call volume, buy day 1 close, hold 3 days): +2.4%, P 0.91, but hindsight universe; retest first |
| Institutional following (13F of 27 funds, FINRA dark pool, accumulation, ETF flows, S&P adds) | All dead on a point in time universe. Dark pool share jumps predict underperformance |

Method warning: an "ever a member" universe leaked future winners into earlier tests and faked edges up to t 7.8; earlier studies using today's members must be rechecked on point in time membership.

## Corrections after the Codex review (3 Oct 2026)

Codex audited and repaired the desk on 2 Oct; Claude accepted its findings, rebuilt the daily marks and now counts only pre registered trades as forward evidence.

- **Round 14 book risk was wrong:** returns were spread over each holding period, which faked smooth series. True daily marks for all 18 sources: 25 of 153 pairs negative, worst day −4.2%, worst compounded week −8.9%, max drawdown 11.9% at the 0.29 scale (in sample, not a loss limit). The scale stays 0.29 as a ceiling.
- **Demoted to zero weight:** Connors RSI(2), cumulative RSI, Double 7s (causal replay 3% to 5% a year, all lose in 2022), EWA/EWC pair (second half negative), SPY overnight and the sector overnight card.
- **Aggression dial result withdrawn** (it was built on the smeared marks). Dial stays off.
- **Forward evidence:** the genie now writes intents with timestamps before each entry. Only those count toward small live. Today: 0 forward settled, 29 reconstructed, 10 intents waiting.
- **Topstep:** official rules prohibit API orders from a VPS, VPN or remote server and ProjectX on live funded accounts. A draft question to Topstep is in desk/TOPSTEP-QUESTIONS-20261002.md.
- **Coordination:** desk/HANDOFF.md logs every file each agent changes, with hashes.

## Codex review actions (5 Oct 2026)

The NQ noise band is not yet proven tradable: it is latency fragile, the recent two years are not significant, and the live desk reads delayed Yahoo data.

| Codex priority | Done | Result |
| --- | --- | --- |
| 1. Evidence reconciliation | desk/EVIDENCE.md rebuilt daily; rule IDs with version hashes; status read from receipts | 31 rules: 22 replay only, 6 demoted, 1 forward early, 1 off, 1 unverified. Forward settled 1, broker fills 0 |
| 2. NQ tradability | Frozen rule (hash 981a561b), replay matches live code exactly | Edge $13.66 per MNQ trade after costs; 30 second delay worst case wipes it; average stop overrun $49 ($94 last 2 years); 9 of 11 years positive but 2025 negative; last 2 years t 0.91; removing the best 5% of trades turns it negative. Verdict: keep testing |
| 3. 0DTE condor | Unverified, shadow weight 0, lifecycle fields added | LSEG has SPY/QQQ option prints only: no bid, ask, size, SPX or XSP |
| 4. Stock movers | Blocked | Needs delisted names, halts, borrow and timestamped news |
| 5. Convexity | Pre registered NFP option entry (24 fresh events) and earnings wing (40 events) | 0 events so far; no sizing |
| Multiple testing | "P after haircut" renamed haircut score; Holm and deflated Sharpe added | Flagged for review: NQ noise band, NQ ORB long, NQ quiet ORB, SPY and QQQ overnight, TLT month end |
| Vendor terms | Automated LSEG pulls now need LSEG\_AUTOMATED\_OK=1 | Gamma uses cache and goes stale after 2 days; condor skip fails closed |

Data defects found: the cached 1m file is stamped 1 minute late; there is no overlap between cached data (to 24 Jul) and Yahoo (from 30 Aug); Yahoo shows zero volume on about 67% of bars, which corrupts the flow and volume checks; 30 Sep logged entries do not reproduce.

## Breakouts on 4 hour, daily and weekly charts (6 Oct 2026)

No breakout rule is ready: prior day high or low breakout on NQ is the only intraday lead, and gold's 55 day breakout is the only multi day pass. 232 frozen tests.

| Rule family | Best result | Verdict |
| --- | --- | --- |
| Prior day high or low break, NQ, after 09:00 CT, stop at the open, trail | +$13.35 per MNQ, haircut 0.94, Holm p 0.066, last 2 years +2.3bp; ES and gold do not confirm | Keep testing |
| Prior week high or low break | +$8.0, first half negative | Kill |
| Overnight range break | +$9.4, haircut 0.83 | Kill |
| Inside day or week, NR4, NR7 (daily, weekly, 4 hour) | Best daily NR7 +$20, last 2 years negative | Kill |
| Failed breakout fade | +$0.7 | Kill |
| Donchian 20 and 55 day (SPY, QQQ) | Big returns but no better than random entries (market drift) | Kill |
| Donchian 55 day on GLD, 2 ATR trail | +1.27% a trade, Holm p 0.018, both halves positive, placebo 0.083 | Passes, but best of 6 and a gold bull run; Alpaca only |
| Weekly high break, 4 hour trend on NQ | No better than placebo | Kill |
| Noise band plus prior day or week level agreement | No improvement | Kill |

Shadow book fix: daily runs were missing each session because of a 16:30 ET cutoff; now 16:20 ET, Monday backfilled (+$141), and a health check fails loudly if any step is missed.

## VWAP, trade count, and the AI system test (6 Oct 2026)

No VWAP setup survives, more noise band signals raise dollars per day, and neither Jev nor an AI meta model beats the plain rules.

- **Added to paper:** NQ prior day high or low breakout (prop journal, first intent for 7 Oct) and GLD 55 day breakout (shadow book, weight 0.169). Both replay only, flagged by multiple testing.
- **VWAP (156 frozen tests on NQ and ES):** pullbacks, reclaims, sigma band fades, anchored VWAPs, VWAP filters and exits all fail. Best stand alone was the weekly open anchor at +$5 a trade, haircut 0.61.
- **Latency warning:** the noise band makes $14.7 per MNQ trade with instant fills, $7.4 at a 30 second delay and $0.1 at 60 seconds.
- **Trade count:** for the noise band, taking all signals lifts dollars per day about 50% with the same edge per trade (1 MNQ: $9.70 a day, 60 day ruin 11.6%, combine pass 39% vs fail 11.5% over 250 days). For the prior day breakout, extra trades only add drawdown. Noise band and breakout daily P&L correlate 0.41 to 0.60, so stacking them speeds passes but raises ruin to 28% to 34%.
- **Jev:** TypeSafe's hosted decision API (jev 1.13.0), not a price model; no saved predictions, so only a forward shadow test can judge it.
- **AI meta model (walk forward 2016 to 2026, QQQ, SPY, GLD, TLT, BTC):** best variant Sharpe 1.17 vs rules book 1.68 and always long 1.47; hit rate below guessing up every day; alpha negative in all 8 variants.
- **Always long vs rules:** on the four ETFs, always long is as good or better risk adjusted; the rules book wins mainly through BTC trend. Research default: an always long equal risk core (QQQ, SPY, GLD, BTC) plus BTC trend, Monday QQQ, IBS QQQ and GLD breakout as tilts; no AI sleeve; Jev shadow only.

## Blackbox system and long short momentum (6 Oct 2026)

The blackbox orchestrator is built on the Mac and staged but not switched on; long short equity momentum showed no edge and gets zero weight.

- **Blackbox (algo/blackbox.py):** five phases (preopen 14:05, dip 20:50, close 21:25 UK, weekly, monthly), each locked so it can never run twice, failing closed so a broken step blocks any risk planning. Status in desk/BLACKBOX\_STATUS.md, alerts in desk/BLACKBOX\_ALERT.md. 284 tests pass.
- **Total risk (algo/accounts.py):** one limit check across all accounts; Topstep capped at 2 micros, book scale 0.29, 6% worst day, unknown risk counts as a breach. Needs balances typed into algo/data/accounts.json.
- **Capital plan (algo/capital.py, draft):** each payout split 40% reserve, 20% new combine fees, 25% Alpaca core, 15% tilts; size grows one step at a time only when evidence, governor and loss streak gates allow. Payouts are typed by Rajiv in algo/data/payouts.csv.
- **Second shadow portfolio:** always long core (QQQ, SPY, GLD, BTC) plus half size tilts, targets written before each open, starts flat tonight.
- **AI use:** research and discovery agents, Codex audits, news tone only if the local model passes its check, Jev shadow only. No AI sleeve sizes positions.
- **Switch on:** load desk/ops/com.rajiv.blackbox.plist with launchctl (command in desk/BLACKBOX.md). Cloud tasks stay as backup.
- **Long short momentum (point in time S&P 500, 2013 to 2026, 32 variants):** best long short t 0.92; every Holm p 1.0; plain 12-1 long short −0.2% a year with a 54% drawdown; long only momentum is just the market (alpha t 0.1). Scale zero.

## End to end run, scoreboard, fundamentals and insiders (7 Oct 2026)

Only three rules are clearly making money now, long term fundamentals add nothing over SPY, and large insider buys in small companies are the one new paper candidate.

| Verdict (true marks, last 2 years) | Rules |
| --- | --- |
| Making money | QQQ IBS (Sharpe 0.92), turn of month (1.25), SPY after negative gamma (0.88, mostly market exposure) |
| Fading | BTC trend, GLD 55 day breakout, SPY and IWM overnight dips, Monday rebound QQQ, QQQ overnight |
| Disintegrated | TLT month end last day |
| Never worked | SPY overnight, sector overnight card |

- **Book of only the making money rules:** 3.4% a year, Sharpe 0.90, max drawdown −7.2%. Full kept book: 9.0%, Sharpe 1.33, drawdown −13.1%. SPY: 10.9%, drawdown −55%.
- **Timing review:** turn of month held 5 sessions instead of 3 beat out of sample (+0.23% a trade, t 2.0) but was one of 7 tries: a lead for a pre registered test, not a change.
- **Operations:** the 6 Oct cloud runs failed on usage limits; the close was caught up next morning and the 6 Oct dip check is lost. Loading the Mac scheduler removes this dependency.
- **Fundamentals (SEC filings, point in time, 39 variants):** quality, value, buybacks, accruals and combinations; best long short ROE +1.9% a year, every Holm p 1.0; long only versions are SPY with more drawdown. Zero weight.
- **Insider buying (Form 4, 2006 to 2026, 240 tests):** nothing in the S&P 500. In smaller names, officer or director buys of $100k or more held 5 days earn +0.27% net (t 4.3, Holm p 0.002, both halves and last 2 years positive), but break even cost is about 0.23% a side, close to real spreads. Paper candidate only.

## Round 18: FX, volatility and bonds (8 Oct 2026)

No new tradable edge. 60 frozen variants were tested (33 FX and rates, 27 volatility), with lagged signals, 2bp costs, placebo checks and Holm correction. The only edge candidate is the Treasury month end effect, and it is weak and decaying.

| Rule | Verdict | Key number | Why |
| --- | --- | --- | --- |
| TLT/IEF long, last 5 days of month | EDGE CANDIDATE (weak) | t 3.1/3.3, Holm p 0.03/0.02, deflated Sharpe 0.73 | Strong 2024 to 2025. Negative in 2026 (9 windows, mean -31bp; 24 to 30 Sep lost 337bp). Retest after 6 more windows |
| VVIX and VIX9D/VIX both in top 20%, long SPY 10 days | WATCH | +1.27% a trade, 68 trades, Holm 0.58 | Positive in both halves and the last 2 years, about 4 trades a year. Small overlay at most |
| Low sector correlation with VIX of 20 or more, SPY 10 days | WATCH | +1.34% a trade, 36 trades | Too few trades |
| SPY vol targeting at 15% | WATCH | Max drawdown -34% vs -55% | Lags rebounds: 10.5% vs 17.7% in 2025 |
| G10 carry, top 2 | WATCH | t 1.7 | Spot losses eat the accrual |
| Buy VIX spikes or a -3% day | DEAD | No better than a random day at the same VIX | A -3% day with a 20 day hold lost 0.49% a trade |
| SVXY when VIX term structure is calm | DEAD | Sharpe 0.20 since 2018 vs 0.49 for holding | Worked only before 2018 |
| FX trend, dollar trend, month end USD, JPY/CHF after shocks | DEAD | Holm p 1.00 | Fails after costs |
| TLT trend, TLT when correlation is negative, 30y high event study | DEAD | t 0.0 to 0.6 | No alpha |

Bond market now. The 30 year yield is 5.64% (6 Oct), near its 5.66% high of 5 Oct, the highest since 2002. The 10 year is 5.27%, 2s10s is 0.51, and the ACM term premium is 1.08, the highest since 2010. High yield spreads are calm at 3.03, so this is a rates and supply story, not a credit scare. TLT is down 8.4% this year. The 60 day SPY/TLT correlation is +0.46, so bonds are not hedging stocks. On down 1.5% days in 2025 to 2026, TLT rose only 42% of the time, against 80% in 2010 to 2023.

Dollar. DXY fell 9.4% in 2025 and is up 4.1% in 2026 at 102.35. Trend rules lost money in most years since 2022.

Hedges. Gold helped over weeks in April 2025 (+1.6% while SPY fell 18.8%) but fell on 13 of the 20 worst SPY days and lost 8.2% in the March 2026 episode. Neither gold nor bonds is a dependable day one hedge now.

Desk changes the same day. INSIDER\_BUY\_100K is live in paper (feed algo/insider\_feed.py, spec hash 798df554df966f92). The 7 Oct smoke run found 0 signals: BORR failed the $5 price floor, and the AGMB buys were under $100k. TOM\_HOLD5\_v1 is preregistered (hash 96f5dd746d2a643f). The test ledger now has 56 entries. 324 tests pass. The blackbox scheduler is still not loaded. Loading it was blocked for me, so it is Rajiv's one command.

## Round 19: ORB15, account switching, perps and prop firms (8 Oct 2026)

No edge. Out of 75 variants, the only one worth tracking is NQ ORB15 with the stop at the far side of the range and a 2R target, at +0.047R a trade (raw p 0.033; fails Holm). The rule "switch account after 2 wins or 1 loss" does not add an edge. It only changes which account takes the losses.

| Test | Data | Result | Verdict |
| --- | --- | --- | --- |
| NQ ORB15, stop at far side, 2R | Dukascopy NQ proxy, 2018 to Oct 2026, 2,161 trades | +0.047R; both halves, last 2 years and +1 min latency all positive; 2026 so far -0.04R | WATCH |
| NQ ORB15 1R, midpoint stop, any MR | same | -0.06R to +0.02R | DEAD |
| ES ORB15 and ES mean reversion | same | About 0R; ES MR -0.17R (t -6.3) | DEAD |
| VWAP filter on ORB | same | Does nothing: a close above the range is always above VWAP | DEAD |
| ES/NQ agreement and correlation filters | same | Barely changes the result | WATCH at best |
| Crypto perp funding fades and carry | Binance BTC/ETH/SOL 2021 to Sep 2026 | Worked in 2021 to 2023, negative in the last 2 years | DEAD |
| BTC opening range breakouts and fades, shock fades, NQ lead, Monday gap | same | Zero gross edge, so negative after 0.12% costs | DEAD |
| BTC follows a 3 sigma hourly shock for 24h | same | +0.25% a trade, but the sign was picked after looking | Post hoc lead, retest out of sample |

### Account policy simulation (NQ ORB15 2R, MNQ sized to $300 risk, 250 trading days)

| Policy | Pass chance | Days to pass | Fees | Payouts | Net a month | Chance of no payout |
| --- | --- | --- | --- | --- | --- | --- |
| One account | 91% | 40 | $861 | $1,314 | +$38 | 24% |
| Three accounts, switch after 2 wins or 1 loss | 90% | 80 | $1,087 | $958 | -$11 | 30% |
| Copy to three accounts | 91% | 40 | $2,584 | $3,943 | +$114 | 24% |
| Three different rules | 100% | 30 | $3,077 | $2,950 | -$11 | not reported |

With the average edge removed, one account makes -$16 a month, so plan on roughly break even. The switching rule's real order of trades lands at the 67th percentile of random orders, which is noise. One full NQ with the rule's own stop is unusable, because the median stop is $1,400.

### Prop firm facts

- Topstep's 2025 disclosure: 16.8% of Combines passed, 33.3% of funded traders got a payout, and 0.71% reached live capital. The business makes its money on evaluation fees.
- Topstep allows 5 Express accounts and copy trading, but bans opposite hedges. MFFU bans hedging of any kind and does not publish an account cap. Confirm in writing.
- MyFundedPerpetuals: the firm says it was built by the MFFU team (not independently confirmed). It is fully simulated: 9% target, 3% static drawdown, 3% daily loss limit, an hourly swap fee instead of funding, and a $100k lifetime payout cap. Its pages contradict each other on payout timing, and it can void gains with no appeal.
- Pre FOMC drift has mostly faded since 2015. Order flow imbalance works over seconds, not minutes. Intraday momentum fails out of sample.

## Round 20: compounding from nothing (8 Oct 2026)

Prop accounts only beat simply investing the same money when there is a real edge of about 0.07R or more per trade. With $300 a month over 24 months ($7,200 paid in), putting it all into SPY gives a median of $8,096. Under zero edge the prop plan's median is about $6,000, and fees take 74% of the money paid in.

| Edge per trade | Best risk per trade | Median at 24 months | p10 | Chance of ending below money paid in | Median vs SPY only |
| --- | --- | --- | --- | --- | --- |
| +0.04R (backtest, unproven) | $300 | $10,494 | $3,713 | 33% | +$2,397 |
| 0R (planning case) | $500 | $6,113 | $2,374 | 57% | -$1,983 |
| -0.03R (edge decays live) | $200 | $4,560 | $3,118 | 79% | -$3,537 |

Break even: about 0.02R a trade matches SPY at the median, and 0.074R beats it on 80% of paths. $750 risk never wins, even with the edge. Getting aggressive therefore means more accounts and more independent edges, not bigger risk per trade. Proving a 0.05R edge on one trade a day takes years. Five independent edges prove themselves five times faster.

## Round 21: proving edges (8 Oct 2026)

IBS is the desk's strongest edge. Applied frozen to 12 markets it was never tuned on, it was positive in all 12. ORB15 failed the same test in every market, and the insider rule is weak after costs.

| Edge | Test | Result | Verdict |
| --- | --- | --- | --- |
| IBS (RSI2 below 10 and IBS below 0.25) | 12 other ETFs and indices, 2005 on | 12 of 12 positive, pooled +0.45% a trade, t 8.3 (3.8 clustered by month), last 2 years positive in 11 | REPLICATES |
| Turn of month (desk card) | 8 other markets | 8 of 8 positive, pooled +0.22%, but t falls to 1.7 when month ends are clustered | REPLICATES, soft |
| TOM\_HOLD5\_v1 prereg | SPY 1993 to Sep 2026, 405 month ends | +41.3bp net, both halves about +40bp, Holm p 0.0016, last 2 years +12.2bp | STAGE 1 PASS; needs 24 forward month ends from 30 Oct |
| NQ ORB15, stop at far side, 2R | 7 other markets | 0 of 7 positive after spread; gross only +0.01 to +0.05R | FAILS |
| INSIDER\_BUY\_100K replay | SEC data 2010 to Oct 2026, 4,941 trades | Gross +31.8bp; net +11.8bp at 10bp a side (t 0.9); negative at the 23bp penalty; about zero since 2020; 39% of filings missing prices | REPLAY\_WEAK |

Desk changes. NQ\_ORB15\_2R (PAPER) and BTC\_SHOCK\_FOLLOW\_24H (WATCH, labelled as a post hoc lead) now write forward intents daily. The first intents are for 9 Oct. A new proof tracker (algo/proof.py, desk/PROOF.md) counts forward trades per edge and the trades still needed. 366 tests pass.

What proving takes. At about 20 trades a month, NQ ORB15 needs about 3,061 forward trades for t = 2, roughly 12 years. Since it also fails replication, it should not be scaled. IBS run across many markets gives many more trades a month and already passes out of market tests. That makes it the fastest edge to confirm forward.

Follow up the same evening. IBS\_MULTI is now a PAPER edge. It runs the same frozen IBS rule on QQQ, SPY, IWM, DIA, EFA, EWJ, EWG, EWU and EEM, with each position sized by volatility. PROOF.md expects about 5.9 trades a month and 117 forward trades for t = 2, which projects to June 2028 (NQ ORB15 would take about 12 years). NQ\_ORB15\_2R is demoted to WATCH, and its intents keep running. INSIDER\_BUY\_100K stays PAPER and is labelled REPLAY\_WEAK. 383 tests pass.

## Round 22: 2 to 3 intraday trades a day from combined signals (12 Oct 2026)

No edge. 12 atomic signals across NQ, ES, YM, RTY and gold (about 60 alphas) were combined in a walk forward test, 2019 to Oct 2026, at 2.5 trades a day. Every variant was negative after costs, and the formal Kakushadze and Yu weighting did worse than equal weights.

| Combination | Average R net (60 min exit) | t | Verdict |
| --- | --- | --- | --- |
| Equal weight | -0.017 | -1.2 | DEAD |
| Inverse volatility | -0.019 | -1.3 | DEAD |
| Kakushadze and Yu, M 40 d 20 | -0.061 | -4.3 | DEAD |
| Kakushadze and Yu, M 60 d 30 | -0.042 | -3.5 | DEAD (degenerate: 60 alphas, 59 regressors) |

Why it fails: the best books earn about +0.02R gross a trade but costs are about 0.038R. Every single alpha loses net of cost, so the regression weights end up fading their own signals. Stops mostly add cost: only 5% of trades reached a 2R target. The 10:00 ET slot and NQ were the only cells near break even. The framework needs far more alphas than days to work.

Jev. A shadow judgment layer (algo/jev\_battery.py) is built and tested, with 413 tests passing. It covers the state snapshot, a 5 question battery, a 500 ms deadline, a policy gate and a calibration report. It needs a TypeSafe key before it can be measured. Jev can only gate or filter an edge; it cannot create one.

Coordination. The Mac scheduler now runs daily (close fired on its own on 11 Oct). The cloud scheduled tasks now report after the blackbox and log to desk/runs. The duplicate dip task is off. The two Claude sessions and Codex coordinate through desk/HANDOFF.md.

## Round 23: noise area breakout, check timing and candles (12 Oct 2026)

Checking every 30 minutes is still the best way to enter. Faster checks cut the winners short. The losses come from a slow exit, and a 0.5 band width stop fixes most of that. The stop was chosen after looking at the charts, so it is a lead to preregister, not a verdict.

| Holdout 2022 to Oct 2026 | Trades a week | Net points a trade | Net points a week | Max drawdown | Chance score |
| --- | --- | --- | --- | --- | --- |
| C30 (published) | 4.1 | +8.12 | 33.1 | -1,202 | 0.002 |
| C15 | 5.4 | +4.84 | 26.3 | -1,288 | 0.014 |
| C10 | 6.6 | +3.86 | 25.5 | -1,185 | 0.015 |
| C5 | 9.5 | +2.79 | 26.5 | -1,411 | 0.003 |
| H1: enter at C30, exit checked every 5 min (post hoc) | 5.2 | +6.96 | 36.2 | -980 | 0.001 |
| H2: C30 plus a 0.5 band width stop (post hoc) | 4.6 | +8.90 | 40.9 | -1,074 | under 0.001 |

Where it works. Trend days are about 24% of days and carry all the profit (+68 points a trade). Trades held over 2 hours carry the book. Long trades give 72% of the profit. High volatility and large gap days work best, and payroll and CPI days are strong. One day, 9 Apr 2025, gave 19% of the holdout. Without the best 5% of days every variant loses.

What the candles show. On winning days price leaves the band and never returns to VWAP: one entry, held to 15:55. On losing days the 30 minute check enters at the top of a spike, price snaps back within minutes, and the exit waits up to 30 minutes (12 Jun 2026: -306 points for C30, -106 with the stop).

## Round 24: sessions, key levels, waves and the news (12 Oct 2026)

Only one thing works: the noise area breakout in the New York session. Asia and London lose for every pattern. Key levels, market structure and wave entries are coin flips before costs.

| Test | Result | Verdict |
| --- | --- | --- |
| Noise breakout, New York | +4.5 points a trade (CFD data), t 3.1, Holm p 0.017, both halves and both sides positive | EDGE CANDIDATE (same rule as before) |
| Noise breakout, Asia / London | -3.3 / -4.5 points a trade, negative even before spreads | DEAD |
| Opening range break per session | Negative in Asia and London, flat in New York | DEAD |
| Session handoffs (London breaks or fades the Asia range; New York sweeps the London range) | -3.5 to +0.5 points | DEAD |
| Key levels vs random levels | Reverse first 44.0% vs 44.4%; the overnight high reverses less than random | No effect |
| Buy confirmed higher lows, sell lower highs | -0.006R to -0.086R | DEAD |
| Wave oscillator turns with structure | -0.06R | DEAD |
| Fading failed breaks of key levels | -0.17R | DEAD |

Session shape. Only New York keeps the direction of its first hour (53.7%). It sets the day's high 64% of the time and the low 58%, in 30% of the clock. Variance ratios are slightly below 1 everywhere, so most days mean revert a little, and breakouts live on rare trend days. A confirmed swing arrives about 1.5 ATR after the turn, which is why waves look tradable on a chart but not in real time.

Volume and quick moves. Not run, because the Mac disk is full and writes fail.

Narrative this week. The Fed is hiking (3.75 to 4.00%), the 30 year yield is near 5.6%, and AI revenue worries are hitting chip stocks. Bank earnings are Tue 13 Oct and CPI is Wed 14 Oct at 13:30 UK, the likeliest trend day. PPI and retail sales follow Thu 15 Oct. FOMC is 28 Oct at 18:00 UK, with Microsoft and Meta results the same day.

## Round 25: volume, quick moves and the stop in paper (14 Oct 2026)

Market makers do keep most days slightly mean reverting, but quick moves and volume carry no tradable signal. NQ 1 minute data from 2016 to 2026 gives a 60 minute variance ratio of 0.86 on all days and 0.72 on quiet days. News days revert slightly less, and they are not reliably trending.

| Finding | Number |
| --- | --- |
| 1 minute return tails | Moves beyond 4 sigma are 113 times more common than a normal curve predicts |
| Volatility clustering | Autocorrelation of size 0.36 at 1 minute, still 0.28 a day later |
| Direction of the next minute | About zero autocorrelation |
| Quick moves (beyond 4 sigma) on high volume | No continuation or reversal at 1 to 60 minutes (t under 1.2) |
| Quick moves on low volume | +1.2bp at 5 minutes (t 1.9), not robust |
| First 10 seconds of a burst (1 second bars) | Does not predict the next minute |
| Quick moves at key levels | Happen there more often, but what follows is the same |

The two quick move rules were frozen (hash 2ae16a36) but not run, because the Mac ran out of disk and swap.

NOISE\_STOP05\_v1 is preregistered and in paper as a paired test against the published rule, from 14 Oct. Only forward trades count. Power is low: about 60 trades are needed, and a true effect could still be killed by chance about 1 time in 3.

Operations. The Mac restarted on 12 Oct and the blackbox scheduler did not come back, because it was loaded from the desk folder rather than \~/Library/LaunchAgents. The dip and close runs were missed on 13 and 14 Oct. The 13 Oct close was caught up by hand; health still flags that day until Rajiv acknowledges it.

## Round 26: partials, break even, scaling in and pyramiding (16 Oct 2026)

Taking partial profits and moving the stop to break even make both edges worse. Pyramiding the noise breakout only scales it. Averaging down helps IBS but doubles its drawdown. The 0.5 band width stop is the only method that cuts risk at no measurable cost.

| Method | Noise breakout, NQ (points a trade, per peak unit) | IBS, QQQ (% a trade, per peak unit) | Verdict |
| --- | --- | --- | --- |
| Base | +4.53 | +0.87 | reference |
| Break even after +0.5 BW | +3.87 | n/a | Hurts: noise returns to entry before the trend comes |
| Half off at +1 BW, rest at break even | +3.45 | n/a | Hurts |
| Half off at +0.5 BW | +2.51 (paired t -2.4) | n/a | Hurts most |
| Half off at first up close | n/a | +0.80 | Hurts (SPY Holm p 0.045) |
| Pyramid up to 3 units | +4.59 per peak unit, drawdown +50% | +0.73 per peak unit | Scales, does not improve |
| Pyramid with stop to entry | +4.95 per peak unit, best shape | n/a | Lead only (t 0.39 after exposure) |
| Average down, add on adverse move | +2.67 per peak unit, drawdown x2 | +1.12 per peak unit, drawdown 20% to 45% | Hurts the breakout; leverage on IBS |
| 0.5 BW protective stop | +4.31, drawdown 1,358 vs 2,183, Sharpe 1.02 | n/a | Cuts risk at no measurable cost |

Why. The breakout's median trade loses 9.5 points and the top 5% of trades earn 292% of the profit, so anything that caps winners hurts it. IBS profits from fast bounces, so adding lower raises the win rate but loads risk into the rare crash.

## Round 27: VIX day model, long term resistance, and the multi strategy book (27 Oct 2026)

Combining the desk's rules is the real win. Risk parity across 12 rules gives a Sharpe of about 1.3 with a small drawdown. The VIX intraday decision model and long term resistance trades add no edge.

| Test | Result | Verdict |
| --- | --- | --- |
| Fade a 1.0x VIX implied move in the morning | NQ +5.1 points a trade, t 1.15; last 2 years negative | DEAD |
| Follow the implied move, morning wick entry | negative | DEAD |
| Last 30 minutes in the day's direction | about 0 gross; ES t -3.3 | DEAD |
| Walk forward decision models (logit, tree) | no skill: Brier 0.2479 vs 0.2485 base rate | DEAD |
| BTC and ETH, same rules around US open and close | none positive with t of 1 or more | DEAD |
| Breakout of a daily level tested 3 or more times, held with a 3 ATR trail | +0.26% a trade over random levels, t 0.9 | DEAD |
| Same with strong close and volume | +1.29% over random levels, t 2.5, Holm p 0.26 | WATCH |
| Rejection at resistance, bounce at support | same as random levels | DEAD |

Facts. The NQ day's range is 1.28 times the VIX implied move (ES 0.93). Highs and lows cluster in the first and last 30 minutes. The morning extreme holds for the day more often than chance only because of that U shape.

| Multi strategy book (12 rules, 1995 to Oct 2026, walk forward) | CAGR | Vol | Sharpe | Max DD |
| --- | --- | --- | --- | --- |
| P2 risk parity, shrunk correlations | 3.2% | 2.5% | 1.28 | -4.1% |
| P0 equal weight | 5.8% | 4.7% | 1.22 | -8.0% |
| Risk parity scaled to about 11.5% vol (needs about 5x notional) | 16.8% | 11.5% | 1.41 | -13.9% |
| SPY | 11.2% | 18.9% | 0.66 | -55.2% |
| 60/40 | 9.0% | 11.0% | 0.84 | -29.9% |

The rules average 0.10 correlation, and P2 was up in 72% of months. TLT month end, GLD Donchian, the NQ noise breakout and BTC trend diversify the most. The three overnight dip rules drag slightly. Six equity rules move together and will lose together in a bad week. Almost all of this is backtest; only about 30 forward trades exist.

## Round 28: earnings long/short and copying prediction market traders (28 Oct 2026)

No new edge. Earnings long/short is dead on a point in time S&P 500. The long only versions mostly ride the market. Copying top Polymarket wallets nets about zero after delay and fees, and UK residents cannot open positions on Polymarket or Kalshi.

| Test | Result | Verdict |
| --- | --- | --- |
| Long stocks about to report, short the rest | Sharpe -0.48 | DEAD |
| PEAD, top vs bottom surprise decile | Sharpe 0.02 at 60 days | DEAD |
| Earnings gap continuation, long/short | Sharpe -0.28; shorts lose as weak gaps rebound | DEAD |
| Gap continuation, long only | Sharpe 0.54, but alpha t 0.65 | WATCH (beta) |
| Add a unit to winning gap trades | 119bp vs 130bp per unit of peak exposure | No help |
| Pre earnings run up, 10 days before | Sharpe 0.90, t 4.1, Holm p 0.001; alpha t 1.93; filter adds nothing | WATCH (mostly beta timing) |
| Copy top 10 to 50 Polymarket wallets, 1 min to 1 day delay | -23% to +7% per $ staked, all Holm p 1.0 | DEAD |
| Wallet skill persistence | Rank correlation 0.22 (t 5.9), not captured after delay and costs | Real but not copyable |
| Kalshi favourite longshot bias | Real before fees; buy 90 to 99c nets +0.3% (t 0.3) | DEAD after taker fees |

Access. The UK is close only on Polymarket and on Kalshi's restricted list. The only structural edge in these markets is being a fee free maker, which is a different strategy from copying. About 15% of point in time S&P 500 member days lack prices, so the equity results are still slightly optimistic.

## Round 29: VWAP and EMA crosses (6 Nov 2026)

VWAP rules are dead again. The fast EMA cross loses to costs. Only the slow 15 minute EMA 20/50 cross is positive, and all of its profit came in 2020 to 2022 (real NQ futures, 2016 to Oct 2026, net of costs).

| Rule | Trades a day | Win rate | Net points a trade | Last 2 years | Verdict |
| --- | --- | --- | --- | --- | --- |
| 5 min EMA 9/21 cross | 2.9 | 32% | -0.65 | negative | DEAD |
| Same, only on the VWAP side | 3.2 | 26% | -0.70 | negative | DEAD |
| 15 min EMA 20/50 cross | 0.41 | 48% | +6.33 (t 2.2) | negative | WATCH |
| Same, only on the VWAP side | 0.55 | 38% | +4.97 (t 2.5, Holm 0.09) | -1.5 points a day | Fragile: 2020 to 2022 made +7,261, all other years -869 |
| VWAP cross | 6.0 | 22% | -0.18 | negative | DEAD |
| VWAP cross with the 15 min trend | 3.2 | 24% | +0.17 | about zero | DEAD |
| Buy the VWAP pullback in a trend | 1.5 | 34% | -2.14 (ES t -7.4) | negative | DEAD |
| Noise breakout filtered by the EMA side | 0.83 | 39% | +0.07 points a day vs unfiltered | n/a | No help |

The slow EMA cross follows the same trends as the noise breakout (daily correlation 0.31 to 0.38), so it is not a new source of profit.

## Round 30: new intraday families for 40 to 50 points a day (6 Nov 2026)

No new family gets close. 15 new variants were tested on real NQ futures from 2016 to Oct 2026, and the best adds under 2 points a day. Reaching 40 to 50 points a day is a sizing question, and that size is too big for a 50K account.

| Family | Net NQ points a day | Verdict |
| --- | --- | --- |
| Market Profile 80% rule (back into value) | -1.3 to +0.9 (design period negative) | DEAD |
| Initial balance extension | +0.2 to +0.7 | DEAD |
| Gap fill fade | about 0 | DEAD |
| NQ vs ES relative value | -0.9 | DEAD |
| 15:00 to 15:30 ET lead into the close | -0.4 to +0.8 | DEAD (the r27 lead does not hold) |
| Lunch reversal or follow | -1.0 to 0 | DEAD |
| Opening bar reversal | -0.1 | DEAD |
| Gold leading NQ | -29 (all cost) | DEAD |
| Early trend day classifier at 10:30 ET | +1.6 (t 1.75, Holm 0.97) | WATCH |
| Noise breakout C30 (reference) | +5.2 full, +7.5 holdout | Working edge |

Portfolio. Adding the positive families to the noise breakout gives +8.5 points a day over the full period but only +5.6 over the last 2 years. It triples the days that lose 40 points or more, from 12% to 34%.

Sizing. 40 to 50 NQ points is $800 to $1,000 a day. At the edge's +7.5 points a day per NQ contract, that needs 5 to 7 NQ contracts (53 to 66 micros) on every trade, about $4,600 to $5,800 risk a trade. That is 15 to 19 times the $300 plan; the worst day would be about -$41,000 and the worst drawdown about -$140,000. At $300 risk the rule delivers about $39 to $44 a day.

## Round 31: momentum, moving averages and retracements (7 Nov 2026)

Intraday pullback trades are dead. On daily charts, momentum after a very strong day beats buying the dip after a sell off. Buying the day after a +2.5 sigma day and holding 20 days is a new edge candidate.

| Rule | Trades | Win | Net a trade | Sharpe or points a day | t | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| NQ impulse then pullback to EMA20 | 4,810 | 38% | -1.37 points | -2.5 a day | -3.8 | DEAD |
| NQ Fibonacci 38 to 62% entry | 5,352 | 62% | -0.33 points | -0.7 a day | -0.6 | DEAD |
| NQ fade a 3 ATR impulse to EMA20 | 3,466 | 43% | -2.70 points | -3.5 a day | -4.1 | DEAD (big impulses continue) |
| Daily: buy the dip to the 20 day average in an uptrend | 709 | 51% | +0.47% | Sharpe 0.35 | 2.1 | WATCH (same as random long entries) |
| Daily: after a -2.5 sigma day, buy the first up close | 809 | 55% | -0.25% | 0.15 | -0.8 | DEAD |
| Daily: after a +2.5 sigma day, buy and hold 5 days | 692 | 60% | +0.87% | 0.85 | 3.5 | EDGE CANDIDATE, fragile |
| Daily: after a +2.5 sigma day, buy and hold 20 days | 599 | 63% | +2.38% | 0.96 | 4.3 (Holm p 0.0002) | EDGE CANDIDATE |
| Daily: fade a +2.5 sigma day | 692 | 39% | -1.01% | -1.0 | -4.1 | DEAD |
| Daily: pullback after a 52 week high | 338 | 49% | +0.80% | 0.35 | 2.4 | WATCH |

Retracement facts. After a 2 ATR intraday impulse, 93% make a new extreme before retracing 50%; only 16% retrace half first. After 3 sigma daily moves, prices keep going (+0.9% over 20 days above random days). After big sell offs there is no extra bounce.

The 20 day hold is positive in all 10 markets and survives without crypto and without 2020. Random long entries earn +1.43% over 20 days, so the true excess is about +0.9% a trade, and the holds overlap. It needs replication on markets not used and a forward test before money.

## Round 32: full system backtest on London Strategic Edge data (9 Nov 2026)

The NQ noise breakout with the 0.5 band stop (N2) is the best single piece, with a Sharpe of 1.3 to 1.4 on real futures from 2016 to Oct 2026. Nothing added to it raises the Sharpe. Options lose to shares for the same signals. The prop simulation is too generous to plan on.

| Piece | Result | Verdict |
| --- | --- | --- |
| N2: noise breakout plus 0.5 band stop | +5.65 points a trade, Sharpe 1.32, holdout +9.2 points a day, Holm p 0.0001 | Core |
| Pyramiding (add up to 3 units) | +0.8 to +1.8 points a day vs N2, t 0.5 to 1.2; drawdown 2 to 3 times; worse per unit | No |
| Volatility sized N2 | +0.86 points a day vs N2, p 0.07 | WATCH |
| Event sizing (payroll, CPI, FOMC) | +0.26 points a day, t 1.3 | No |
| Stop after 2 losing trades | -2.16 points a day vs N2, t -2.3 | Harmful |
| D3a20 momentum on 17 new futures markets | +0.34% a trade, t 0.78, placebo p 0.80 | DEAD (does not replicate) |
| IBS on ES, NQ, YM, RTY futures | +0.53% a trade, Sharpe 0.57, t 3.0 | Daily sleeve |
| Options: IBS put credit spread | Sharpe 0.93, win 89%; shares do better on the same days | Standalone only |
| Options: momentum call, IBS call | No better than a call bought on a random day | DEAD |
| Tail hedge (0.10 delta SPY put) | Costs 2.43% a year; Calmar falls from 0.67 to 0.55 | No |

| Book | CAGR | Vol | Sharpe | Max DD |
| --- | --- | --- | --- | --- |
| N2 alone, scaled to about 11.5% vol | 17.1% | 11.5% | 1.44 | -12.6% |
| N2 plus IBS futures | 9.5% | 8.9% | 1.06 | -10.7% |
| Options (put spread plus TOM call) | 6.0% | 6.7% | 0.90 | -8.9% |
| All sleeves, equal risk | 7.9% | 6.1% | 1.29 | -6.3% |
| All sleeves, 10% vol target and governor | 14.0% | 11.4% | 1.21 | -14.3% |

Sizing. Quarter Kelly on a halved Sharpe is about 1.2 to 1.4 times the 10% volatility book, so about 12% volatility. Half Kelly on the backtest Sharpe implies a median drawdown of -59%.

Prop caution. The simulator makes money even with zero edge. It passes 27 to 39% of Combines against Topstep's published 16.8%, uses a one off $95 fee, and uses doubled payout caps. Its dollar figures are an upper bound. The median fleet result is a loss of the fees (-$380), and the gains sit in the tail. Topstep's pages today: 50K is $49 a month plus $149 activation, payouts need 5 winning days of $150 or more, and the Standard cap is $2,000 a request.

The edge is stable in risk units: 0.13R a trade in 2016 to 2021 and 0.18R in 2022 to 2026. The options data has trade prints only, with no bid or ask, from 2020.

## Round 33: NQ in your style, open, close and Asia (10 Dec 2026)

Question: on NQ, price only, with no mid session trading, what works in Asia, the first 5 and 10 minutes after the open, and the last hour; do lower highs with a first pullback work; and does leaving a trade as soon as it is invalid beat waiting for the stop. Data: LSE NQ 1 minute, 29 May 2016 to 10 Dec 2026. 34 variants, spec sha256 c7972cd9…dec31ec5, frozen before testing. Holm, placebo, design and holdout halves, last two years, latency and double cost checks.

**Verdict: nothing passed. 34 of 34 variants are dead.**

- **Asia moves away and comes back, but the open is not a magnet.** Price returns to the Asia open after its peak 31% of the time within six hours; a random level in the same session gets 33%. Bucket by bucket it matches exactly (56/56, 29/29, 12/12, 7/5). Asia is a quiet, range bound session, so any level gets revisited. After a big move (over 1.5x the usual), only 8% come back by 03:00 ET.
- **Fading back to the Asia open loses**, and reliably so: −2.6 points a trade (t −3.4) and −3.6 (t −3.6, Holm p 0.01), worse in the last two years. Following the Asia move does not work either.
- **First 5 and 10 minutes after the open:** the direction carries on to 10:30 on 51% of days, a coin flip. Opening range breakouts lose 1 to 3 points a trade; the first pullback after the break loses about 1.5 to 1.9. The failed break fade on the 5 minute range is the only lead (+1.1 points, t 1.4, chance score 98%), but it turns negative in the last two years and with double costs.
- **The last hour:** the day's direction continues into the close 51% of the time. Trend into close and a first pullback in the last hour are flat (t 0.5 and 0.9, 241 trades for the second), and flip sign between periods.
- **Lower highs with first pullback:** −1.0 to −0.2 points a trade. First pullback versus every pullback made no real difference (−0.85 vs −0.99).
- **Leaving when the trade is invalid helps, but only a little.** It beat waiting for the stop in 9 of 13 paired tests, by +0.4 to +2.3 points a trade (paired t about 2 to 2.9), because losses get 3 to 23 points smaller while the win rate drops 2 to 20 points. 0.25 points of that gain is just the cheaper exit (a market exit instead of a stop fill). It makes a bad rule lose less; it does not make one win.
- **Topstep 100K:** with no edge, 3 MNQ scaling to 5 changes little. The best three rules pass the Combine 3% to 31% of the time on rolling starts from 2022, which is luck, not a plan. Only 17% to 24% of traded days make $150 or more.

What this means: these price only setups in the open, close and Asia windows have no edge on their own. Your own results (36% wins, wins over 2x losses) are not reproduced by any mechanical version here, so whatever is working for you is in your reading of tops and bottoms, which these rules do not capture. The one tested edge, the noise area breakout, sits mostly in the NY session after 10:00 ET. Keep the invalidation habit; it costs nothing and trims losers. Files: edge\_desk\_kb/r33\_nq\_style/ (REPORT.md, results.csv).

## Round 33b: moving stops and breakeven (10 Dec 2026)

Same entries as Round 33 plus the noise rule N2, compared trade for trade. Stop rules: breakeven at +0.5R and +1R; trailing 1R behind the best price, behind the last 5 minute swing, and behind the prior 5 minute bar, each with and without the 2R target. 90 variants, spec sha256 ba9dd6f9…dd386316, Holm adjusted.

- **Breakeven does not help.** On average it costs 0.1 to 0.2 points a trade and beats the plain stop in only 3 or 4 of 12 setups. About 1 in 4 trades stopped at breakeven went on to hit the original target.
- **Trailing stops do not rescue any dead setup.** The changes are a few tenths of a point, inside noise. The best case, a swing trail with no target on the opening range first pullback, gained 1.5 points a trade but still ends at about zero and fails after Holm.
- **On N2, the one real edge, every stop rule is worse.** Breakeven at +1R costs 0.5 points a session, a swing trail 1.5 (Holm p 0.005), a bar trail 1.9. Half of the trades stopped at breakeven went on to make 2R. The edge comes from letting trend days run, so N2 stays with its plain 0.5 band width stop.

This matches the earlier trade management round: partials and breakeven hurt. Files: r33\_nq\_style/STOPS.md.

## Round 33c: 5 minute candle trail and re entries (10 Dec 2026)

All profitable intraday NQ rules (N2, C30, ORB15) and the leads (B3, C2, C3), with a stop that trails to each completed 5 minute candle's low or high, four versions of it, and up to 0, 1, 2 or 3 re entries a day after a stop out. 135 tests, spec sha256 27e73b83…0217b737, Holm adjusted.

- **The 5 minute trail hurts every profitable rule.** N2 falls from 6.9 to 0.5 points a day (t −4.6), C30 from 6.1 to 0.7, ORB15 from +2.5 to −2.0. Share of $150 days at 3 MNQ halves (29% to 14% on N2). All 61 significant differences are losses. The worst day does shrink (N2 −$2,471 to −$1,472), but the average day drops from about $41 to $3.
- **Why:** the profit is a few big trend days. A stop under the last 5 minute candle gets hit by normal pullbacks and cuts exactly those days.
- **Only slow re entries pay.** N2 already re enters at the next check if price is still beyond the band, and that slow re entry matters: with none, N2 falls from 6.9 to 4.3 points a day (t −2.4); re entries average +11 points against +5.5 for first entries. Capping at 1 to 3 changes about +0.1 a day. A faster 5 minute re entry costs about 0.9 a day. On ORB15, B3 and C2, re entries lose on average.
- **Verdict:** keep N2 as published. More trades with tighter stops trades a real edge for costs.

## Round 34: who makes money consistently, and copying their flows (10 Dec 2026)

**Baseline.** Retail day trading mostly fails: of Brazilian mini index futures day traders who kept going 300+ days, 97% lost money and 1.1% earned more than the minimum wage (Chague, De‑Losso, Giovannetti). The consistent winners in ES and NQ are paid for something: providing liquidity (market makers, not copyable at our scale), bearing risk (equity and volatility premia), or trading against flows that must happen whatever the price. We copy the flows and the premia, not the people.

**Flows from the research, and their status here:**

- *Trend day momentum (our N2).* Fits the hedging demand story: the rest of the day predicts the last 30 minutes in 60+ futures from 1974 to 2020, equity Sharpe 1.73 before costs, almost all of it on days dealers are short gamma (Baltussen, Da, Lammers, Martens, JFE 2021). Our unconditional last 30 minutes test was dead; the missing piece is the short gamma condition. Next test.
- *Month end pension rebalancing.* When stocks have beaten bonds over the month, 60/40 funds sell stocks in the last week; about 16 to 17 bp lower next day returns per standard deviation of the signal, front running Sharpe above 1 from 1997 to 2023 (Harvey, Mazzoleni, Melone). Our replication on SPY and IEF (spec sha256 2fcbb1c7…d2195d097): 2003 to March 2023 +8.9 bp a trade (t 2.7), scaled +15.4 bp (t 3.2); out of sample since April 2023 same direction but only +3.8 to +8.7 bp (t 0.7 to 1.2, 230 days); placebo on other days about zero. Intraday only (prop friendly) is weaker, +2 to +4 bp. **WATCH**: belongs on a broker account, or as a last week direction filter for N2.
- *Overnight drift 02:00 to 03:00 ET.* Worth about 3.6% a year from 1998 to 2020, largest after sell offs, but about zero since 2021 (NY Fed, July 2026). Matches our Asia last 30 minutes result. **DEAD for now**; it may come back if closing imbalances widen.
- *End of day reversal* (Baltussen, Da, Soebhag 2026): a single stock effect, not index. Skip.

**Plan.** Prop: N2 only, sized for today’s wide bands (stop about 100 points, so 1 to 2 MNQ), across staggered accounts, taking payouts quickly. Broker account once paid: IBS, month end rebalancing, trend following across many futures, later the volatility premium with a hedge. Queued for the Mac: N2 with a short gamma proxy filter, last 30 minutes conditioned the same way, month end filter on N2, FOMC eve drift on NQ and ES minute data.
