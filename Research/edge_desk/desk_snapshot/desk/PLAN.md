# Edge Desk plan: 28 Sep to 31 Oct 2026

Written 27 Sep 2026 by Claude (research lead). Rajiv owns every decision marked **DECIDE**.
All times UK. Phase 1 (research) rules still apply: paper only, no orders, no live money.
Sources for numbers: `algo/data/edges.parquet` (full history of each edge, after costs),
`outputs/robust/scale_schedule.csv`, BOOK.md, DEAD-ENDS.md. Refresh this file every Saturday.

---

## 1. What works (evidence, best first)

| Edge | Our evidence | Outside evidence | Status | How it loses |
|---|---|---|---|---|
| QQQ 0DTE strangle, 15:00 New York, hedged | $21 per structure raw, 76% win, both halves; about $10 after the exercise fix | 0DTE options are priced with a variance premium ([Bandi, Fusari, Renò](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4503344)) | PAPER from Mon 28 Sep | Many small wins, a rare big loss. A move over 2 priced moves loses. A crash day can be about 4x the worst day we have seen. |
| NQ noise area breakout (intraday momentum) | 0.089R a trade, t 2.9, 2016 to 2026, VWAP exit best | SPY version: Sharpe 1.33, 2007 to 2024 ([Zarattini, Aziz, Barbon](https://ssrn.com/abstract=4824172)) | PAPER (daemon running, no trades logged yet) | Loses on 58% of trade days. Profit comes from the best 5% of days. **2026 so far: −1.35% on 84 trade days.** Published May 2024, so crowding is a live risk. |
| NQ dip buying (IBS, RSI(2)) | 28 to 36 bp a day in the trade, t 3.3 to 3.9, 28 years. Decided live at 15:40 New York: Sharpe 0.71 (0.89 on the close) | Short term reversal in indices is long documented | CANDIDATE, order capped at 0.588x equity (just under the 60% guard) since 27 Sep | Loses on 56% of trades but wins are twice the size. A crash day at planned size costs about 8% of equity. |
| BTC trend, long or flat | Sharpe 1.1 to 1.4, both halves, every average from 50 to 200 days. Lost 44% in 2018 (hold 74%), 20% in 2022 (hold 64%) | Crypto time series momentum is well documented | CANDIDATE | 48% losing days. Long flat or down spells (374 days underwater once). |
| Earnings miss with a big drop, short 20 days | +2.3% after costs, market adjusted, both halves, 122 events | Post earnings drift | WATCH. No borrow costs yet | Short squeezes. Small sample. |
| Sizing: total wealth Kelly | 34% a year median on account plus reserve (edges at half of backtest). Quarter Kelly now: about 18% a year on the account alone, 3% to 5% chance of a 5 year loss, worst drawdown about 25% (algo/sim.py, 4 edges) | Kelly growth theory | Rule written, off by default | The first stake is blown 30% to 54% of the time. That is the price. |
| VIX above 40, BTC deep bear reclaim | 12 VIX events (92% up after 6 months); BTC up 1.4x to 6.4x after all 8 reclaims | Buying after panics | Big bet playbook | Rare. Deep further dips first. Only about 3 BTC cycles. |

**What does not work** (do not spend time here): the tighter noise stop as an edge (only works with perfect fills),
gold and silver overnight (just gold beta), buying after an earnings beat, earnings straddle selling (−3.8%) and far
strangle buying (−9.2%, 552 reports), verified trader rules (18 of 19 failed), session range breaks,
CPI and FOMC direction, month end, taking on prediction markets, picking crypto 10x coins, full Kelly or more,
prop firm stacking. Full list in DEAD-ENDS.md.

**Pattern across all of it.** What survives is someone paying us for a service: insurance (options premium),
liquidity (buying dips others must sell), or patience (holding trends others cut). Chart patterns alone do not survive.

---

## 2. What to test, in order

| # | Test | Why | When | Pass bar |
|---|---|---|---|---|
| T1 | Cash settled 0DTE (XSP, SPX, NDXP): data probe, then the same rule | Removes the QQQ exercise problem, the main leak in our best edge | Week 1 probe, week 3 result | Positive in both halves after 2% and 5% slippage |
| T2 | NQ noise area: is 2026 decay or noise? | 2026 is negative. Need to know before scaling it | Week 1 | 2026 inside the 90% range of random 84 day windows from 2016 to 2025 |
| T3 | IBS paper spec: below the 200 day line, 2022, stop rule | Needed before it trades on paper | Week 1 and 2 | Positive in down years, or a written stand aside rule |
| T4 | BTC deep bear reclaim on longer data, plus NDX after 50% falls | Only 3 cycles so far | Week 2 | Beats random 200 day reclaims every cycle |
| T5 | Rates filter: 30Y at a 1 year high after a 10bp jump | 30Y is near 5.5% now | Week 2 | Effect in both halves and in 1994, 2013, 2022 |
| T6 | Earnings far strangles on names that beat implied moves | Big bet playbook, earnings season starts mid October | Week 2 build, week 3 to 5 paper | Positive in both halves after 2% slippage |
| T7 | Event convexity table (CPI, FOMC, jobs, big tech earnings) | Which events pay for far options | Week 3 | Positive expected value in both halves |
| T8 | Crypto rebuild with real fees (BTC trend, small coin momentum) | Moves BTC trend from cloud to the Mac with honest costs | Week 4 | Survives 0.1% a side, both halves |
| T9 | Prediction market maker paper log (Kalshi) | Taking is dead, the maker side is untested | Week 4 and 5 | Spread capture beats adverse moves over 100 fills |
| T11 | Earnings miss short: widen to about 300 stocks, add borrow costs | Only 122 events so far; October is earnings season | Week 3 to 5: log every qualifying miss as a paper event | Still positive in both halves after borrow |
| T10 | Small cap value, cash flow and growth screen | The route to 10x stocks in the literature | Blocked until a delisted inclusive data source exists | Survivorship free, both halves |

---

## 3. Losing days: what is normal and what is not

These come from each edge's full history at the planned size (quarter Kelly, capped), in % of equity.

| Edge | Trade days a month | Normal month (bad 1 in 10 / typical / good 1 in 10) | Chance a month is red | Longest losing run: typical / bad (in 60 trades) | Worst day seen |
|---|---|---|---|---|---|
| NQ noise | about 11 | −2.4% / +0.6% / +4.1% | 38% | 6 / 9 | −5.1% |
| QQQ 0DTE | about 20 | −0.5% / +0.7% / +1.8% | 23% | 3 / 5 | −1.4% (a crash can be about 4x this) |
| IBS QQQ | about 3 days in the market | −1.1% / 0.0% / +3.0% | 18% | 6 / 9 | −8.2% |
| BTC trend | about 12 | −3.4% / 0.0% / +8.3% | 34% | 5 / 7 | −5.6% |
| Topstep, 1 MNQ, 40 point hard stop | | Chance of losing the account in 60 days: 22% (2 points slippage), 26% (4), 33% (8); normal stop 44% | | | Only 2 years of trades behind these |
| **Whole book** | | | **23% of months, 39% of weeks, 45% of days** | 9 days in a row seen | −4.6% day, −8.6% month, −9.4% worst drawdown |

The whole book figures are 2022 to 2026 backtest means in full. Expect roughly half the return; expect the
losses in full.

**Rules for a losing day** (write each loss in the journal the same evening):
1. Do not change size after a loss. Not up to win it back, not down out of fear. Size changes only on Saturday, from the rules.
2. Do not skip the next signal. Noise area makes its money on a few big trend days. Skipping after losses is the most expensive mistake it allows.
3. Check execution first: was the fill late, was the price different from the backtest price, did the data arrive? An execution defect stops that edge until it is fixed and rerun.
4. A loss inside the table above is normal. Say so in the report and move on.
5. **Amber** (review at the Saturday review, no change midweek): a losing run longer than the "bad" column, a red month worse than the "bad 1 in 10" figure, or a day worse than the worst day seen.
6. **Red** (stop that edge now): results below the backtest by more than 2 standard errors over 30 trades (BOOK kill switch), a data or code defect, or the reason for the edge disappears.
7. Whole book: no new risk after a 3% down day (guard). A 10% drawdown from the peak cuts all size to half until a new high (governor). At 20%, stop and review everything with Rajiv.

---

## 4. The daily routine (weekdays)

| UK time | What | Who |
|---|---|---|
| 12:30 | Data checks: yesterday's bars present, no gaps, clocks right, paper desk alive (`live/health.json`) | Claude (headless) |
| 13:00 | Pre market brief: news and events today, levels, what each edge wants to do, any skip rules today | Daemon + Claude |
| 13:30 | US data releases on most days (jobs, CPI, PPI) | Watch only |
| 14:30 | US cash open. Noise area checks every 30 minutes from 15:00 to 20:30 | Paper daemon |
| 20:16 | 0DTE entry (15:00 New York prices, quotes 15 minutes late) | Paper daemon |
| 13:55 | Open leg: BTC trend rebalance (about 30% of the account) | `algo/run_daily.py open`, scheduled; plan only until keys and ARMED |
| 20:35 | Close leg: IBS decision at 15:40 New York | `algo/run_daily.py close`, scheduled; plan only until keys and ARMED |
| 20:55 | Noise area flat | Paper daemon |
| 21:15 | End of day report: every paper trade against its backtest, red or amber flags, research done today | Claude |
| Evening | One research test from section 2, pre registered in the journal first | Claude |

Saturday: weekly review (book health against section 3, verdicts, queue reorder, one page for Rajiv).
Sunday: set up the week (event calendar, skip days, data pulls inside the LSE budget).

**Clock warning:** UK clocks go back on Sun 25 Oct and US clocks on Sun 1 Nov. For the week of 26 Oct every US
time above is **one hour earlier** in UK time (open 13:30, close 20:00, FOMC 18:00). The daemon runs on New York
time, so it is fine. Only the human facing times move.

---

## 5. Day by day

Paper edges already running: **NQ noise** (daemon) and **QQQ 0DTE** (first paper trade Mon 28 Sep).
"Introduce" means it starts on paper, only if its gate is met.

### Week 1: 28 Sep to 2 Oct (quarter end, jobs report)

| Day | Market | Paper book | Research and actions |
|---|---|---|---|
| Mon 28 Sep | Normal | 0DTE paper starts. Noise running. Alpaca runner plans BTC and IBS (plan only until keys and ARMED). | T2 pre registration: is noise 2026 decay? Run it. |
| Tue 29 Sep | Normal | Same | T1: probe the LSE vault for XSP, SPX, NDXP (one small pull, check budget first) |
| Wed 30 Sep | Month and quarter end | Same. Note any quarter end flows in the report | T3 part 1: IBS below the 200 day line and in 2022 |
| Thu 1 Oct | ISM usually 15:00 (confirm) | Same | T3 part 2: IBS stop rule and correlation with noise |
| Fri 2 Oct | **Jobs report 13:30** | Same. 0DTE trades as normal (the release is before the open) | Week 1 report. **DECIDE 1:** keep the IBS order at 0.588x equity (current code) or accept a higher per order cap (guard unchanged unless you say so). **DECIDE 2:** the 0DTE daemon has no Fed day skip; patch it, or tag FOMC trades as excluded. |
| Sat 3 Oct | | | Weekly review. Noise T2 verdict decides whether noise stays at full paper size. |

### Week 2: 5 to 9 Oct

| Day | Market | Paper book | Research and actions |
|---|---|---|---|
| Mon 5 Oct | Normal | BTC trend sends paper orders from here **if Rajiv has added the keys and created algo/ARMED** | T4: BTC reclaim on 2014 onward data, NDX after 50% falls |
| Tue 6 Oct | Normal | Same | T4 finish. Null of random reclaims. |
| Wed 7 Oct | FOMC minutes (expected 19:00, confirm) | Same | T5: rates filter pre registration and run |
| Thu 8 Oct | Normal | **Introduce IBS QQQ** on paper (close leg 20:40), only if DECIDE 1 is done and T3 passed | T6 build: list names whose last 8 reports beat the implied move; get their October report dates |
| Fri 9 Oct | Normal | Same | Week 2 report |
| Sat 10 Oct | | | Weekly review. First look at 0DTE: about 10 trades. Only look for execution defects; 10 trades cannot judge an edge. |

### Week 3: 12 to 16 Oct (CPI, options expiry, banks report)

| Day | Market | Paper book | Research and actions |
|---|---|---|---|
| Mon 12 Oct | US bond market closed, stocks open | Same | T1 run: XSP or SPX 0DTE replication, if the data exists |
| Tue 13 Oct | Big banks start reporting (confirm dates) | **Introduce earnings strangles** on paper: fixed small size, only T6 names, 1% a month big bet budget. **Start the T11 miss short event log.** | T1 finish |
| Wed 14 Oct | **CPI 13:30** | Normal rules (CPI is before the open). Big bet log: realised move vs implied | T7: event convexity table starts with this CPI |
| Thu 15 Oct | PPI 13:30 | Same | T7 continue |
| Fri 16 Oct | **Monthly options expiry**, import prices 13:30 | 0DTE: expiry day, note pinning in the report | Week 3 report |
| Sat 17 Oct | | | Review. 0DTE has about 14 trades, noise about 7. Still too few for the 2 standard error test (needs 30). Check fills and slippage against the backtest only. |

### Week 4: 19 to 23 Oct (earnings season, heavy)

| Day | Market | Paper book | Research and actions |
|---|---|---|---|
| Mon 19 Oct | Earnings season | Same | T8: crypto rebuild with fees, data pull |
| Tue 20 Oct | Normal | Same | T8 run |
| Wed 21 Oct | Normal | Same | T9: Kalshi maker paper log starts (public data only) |
| Thu 22 Oct | Normal | Same | T9 continue. Pre register the FOMC week rules. |
| Fri 23 Oct | Normal | Same | Week 4 report. Reminder: next week's times move one hour earlier in UK time. |
| Sat 24 Oct | | | Review. **DECIDE 3:** reserve R and total wealth sizing on paper (only for futures or options sleeves; Alpaca guard blocks it) |

### Week 5: 26 to 30 Oct (clock gap week, FOMC, big tech)

| Day | Market | Paper book | Research and actions |
|---|---|---|---|
| Mon 26 Oct | **US open 13:30 UK this week** | Same | Check the daemon's first day in the clock gap week |
| Tue 27 Oct | FOMC day 1. Big tech reports (confirm) | Same | T9 continue |
| Wed 28 Oct | **FOMC decision 18:00 UK, press 18:30** | **0DTE: skip** (book rule). If the daemon still trades, tag it excluded. Noise: normal rules. | Big bet log for FOMC |
| Thu 29 Oct | Big tech reports (confirm) | Same | Earnings strangle results so far |
| Fri 30 Oct | Employment cost index 12:30 UK, month end | Same | Week 5 report |
| Sat 31 Oct | | | **Five week review** (below) |

### Five week review, Sat 31 Oct

- Expected paper trade counts by then: 0DTE about 23, noise about 13, IBS 1 or 2 trades, BTC about 10 days in the market.
- First 2 standard error kill switch test: 0DTE around 10 November (30 trades), noise around 18 December.
- Each edge gets one word: ON TRACK (inside the section 3 ranges), AMBER, or STOP.
- GOAL.md gate for Phase 3: 60 paper trades or 3 months, inside the expected range. 0DTE reaches both around late
  December. Noise, IBS and BTC trade too rarely to reach 60 soon, so their gate is 3 months: late December for
  noise, early January 2027 for BTC and IBS. **No live money before then**, and only with Rajiv's go.
- Write the next five week plan.

---

## 6. What Rajiv must decide (all open)

1. IBS size: code now trades 0.588x equity, under the 60% guard; raise only if Rajiv decides (by Fri 2 Oct).
2. Fed day skip in the 0DTE paper daemon (by Fri 2 Oct).
3. Create `algo/ARMED` for the Alpaca paper sleeve (BTC from 5 Oct, IBS from 8 Oct), or keep it plan only.
4. The refill reserve R for total wealth sizing (by Sat 24 Oct). Money you can lose without pain.
5. A data source for survivorship free stocks (T10), if the stock route matters to you.
6. News scoring: the 8 GB local model cannot load while the Cowork workspace VM holds about 6 GB of memory. Download a
   smaller (about 3 GB) model, or accept unscored headlines. (Raised by the desk session, not acted on.)

Note on decision 1 (updated 28 Sep): run_daily now caps the dip buy at 0.98 x the 0.60 guard (0.588x equity), so it
no longer gets rejected. Risk figures above that assume 0.947x overstate IBS size by about 1.6x at the current cap.
