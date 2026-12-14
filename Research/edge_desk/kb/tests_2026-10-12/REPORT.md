# Two tests, 12 Oct 2026 evening. Pre registered in PREREG.md. Research only.

## T-A Selling deep ITM puts on QQQ when the bias is up: FAILS as an edge
202 trades on 111 entry dates, Mar 2023 to Feb 2026, held 2 to 3 sessions, dollars per contract.
* It made money: +$256 a trade, 70% winners (t 4.5). The 0.90 delta put: +$381, 77% winners.
* But holding the same delta in shares made MORE: +$280. The short put was $24 a trade worse (t -2.7), and $50 worse at 0.90 delta.
  You give up the upside beyond the strike and get almost no premium for it.
* The up bias did not help. On UP days (heat 4) the deep puts made $37 a trade LESS than on other days.
* The profit is the market, not the option: QQQ rose through the sample, and deep puts only print after a fall, so the
  sample is mostly "sold after a drop, then it bounced". That is the dip buying edge again, in a worse wrapper.
* It is also too thin to trade: a median of 7 contracts stand behind each entry price.
* Worst trade -$1,692 a contract. The loss is not small or fixed.
Verdict: do not sell deep ITM puts for direction. If the view is up, shares or a micro future do the same job better.

## T-B Dip buying held 1 month, 6 months, 3 years: the edge lives only in the short exit
Nine ETFs, 2006 to now, return minus the same asset's average over the same hold.
| Hold | Entries | Extra return | t | Pass |
|---|---|---|---|---|
| Rule's own exit (a few days) | 2,628 | +0.52% | 2.7 | yes |
| 1 month | 1,383 | +0.36% | 0.9 | no |
| 6 months | 1,361 | +0.55% | 0.2 | no |
| 3 years | 1,203 | +2.7% | 0.4 | no |
* The dip gives about half a percent, and it is all earned in the first few days. Holding longer adds nothing that
  plain holding does not already give.
* So long holds belong to the buy and hold book, chosen on other grounds. Dip signals are for the short book only.
* The short exit result agrees with the desk's own number (+0.45% a trade), from a separate build.
Files: run_tests.py, TA_deep_itm_put_selling.csv, TB_dip_buy_holds.csv, TB_entries_*.csv.

## A3 Noise rule on days known in advance: PAYROLL DAYS PASS, CPI and gap days do not
Published NQ rule, 2,522 days to Jul 2026, daily P&L in R (points over that day's band width).
| Day set | Days | Mean R on those days | Mean R on other days | 2016 to 2021 | 2022 on | t | Pass |
|---|---|---|---|---|---|---|---|
| Payroll days | 117 | +0.49 | +0.05 | +0.39 vs +0.06 | +0.61 vs +0.05 | 2.7 (p 0.007) | yes |
| CPI days | 122 | +0.08 | +0.07 | -0.09 vs +0.08 | +0.26 vs +0.07 | 0.0 | no |
| Either | 238 | +0.28 | +0.05 | | | 2.4 (p 0.017) | no (misses the stricter bar) |
| Big gap days | 698 | +0.16 | +0.04 | +0.23 vs +0.02 | +0.07 vs +0.08 | 1.8 | no |
* Payroll days are 4.6% of days and 25% of the rule's profit: +2,836 of +11,251 points. +26 points a trade against +4.
* Attack on it: positive in 9 of 11 years; 46 winning days of 74 traded; a random set of 117 days does as well 4 times in
  10,000; ordinary Fridays are plain (+0.05). Without its best 5 days it is still +0.25 against +0.05. Without its best 10
  it is +0.09, so it leans on big days like the rule itself. Shorts made more than longs on these days (1,977 against 859 points).
* CPI was a holdout story only: negative in 2016 to 2021.
* What it means: do not filter the rule to payroll days (other days still pay). Payroll Friday is the one day a month the
  rule must never miss, and the natural place to test a larger size. That size tilt is a new forward test, not a result.
* Only 12 a year, so forward proof is slow. Next one: Fri 6 Nov 2026.
Files: run_a3.py, a3_skeptic.py, A3_noise_day_filters.csv.

## A4 Skip after losses? NO. Take every signal.
2,168 trades, in R. Skipped trades were BETTER than kept ones under all three skip rules:
| Skip rule | Trades skipped | Their mean R | Kept trades' mean R | Points given up |
|---|---|---|---|---|
| After two losses in a row | 495 | +0.19 | +0.06 | 6,721 of 12,188 |
| Rest of the day after two losses | 128 | +0.16 | +0.09 | 3,130 |
| The day after a losing day | 730 | +0.17 | +0.05 | 7,114 |
The trade after a run of losses is, if anything, the better one (t 1.7, not proven). Skipping would have thrown away
more than half the profit. This holds in both periods for the first and third rules.

## B3 and B4 Payout policy and account size (Topstep, one year, 1,500 paths, 5 micros on a 50K unless said)
* Standard payout path beats the consistency path clearly: median +$1,306 against -$475, losing years 36% against 55%.
* Buffer: keeping $0 or $1,500 before withdrawing is the same. Keeping $3,000 is worse (median +$793, 43% losing years).
  Take payouts early.
* Pausing for the week after a payout makes no real difference.
* Bigger accounts only help if the size goes up with them: 100K at 10 micros median +$2,195; 150K at 15 micros +$3,730,
  35% losing years. A bigger account at 5 micros is worse than a 50K at 5, because the target is further away.
* At half the backtest edge the median year is a loss in every setup. The mean stays positive (+$970 on a 50K, +$3,294
  on a 150K at 15), carried by a minority of good years.
* Fees for 100K and 150K are assumed ($145, $195), not checked.
Files: run_a4_b34.py, A4_skip_rules.csv, B3_B4_account_policy.csv.

## A5 A second and third prop rule: neither passes on its own
* NQ_ORB15_2R, first run on real NQ futures (2,298 trades, 2016 to Oct 2026): +0.026R a trade, t 1.15. FAILS. It made
  nothing in 2016 to 2021 (+0.003R), +0.051R since 2022, and 2026 is negative. Close to the cloud study's +0.047R on proxy data.
* NQ_PDH_PDL_BREAK (frozen study trades, 1,274): +6.7 points a trade, t 2.6, positive in both periods (+5.2, +8.4) and the
  last 2 years (+5.9). It stays WATCH: its earlier score across the whole family of variants was p 0.066.
* Link to the noise rule, daily P&L since 2022: PDH 0.58, ORB15 0.43. They are related bets, not separate ones.

## B2 Different rules in different accounts: helps, but the size of the help is not proven
Three Topstep 50K accounts, one year, 1,500 paths, the same days drawn for all three so the link between rules is kept.
| Setup | Median net | Losing years | Years with no payout |
|---|---|---|---|
| COPIES: noise in all three | +$3,617 | 35% | 28% |
| MIXED: noise, PDH break, ORB15 (sized to the same daily swing) | +$8,410 | 14% | 2% |
| MIXED, but the two extra rules given zero edge | +$4,801 | 24% | 4% |
* Mixing cuts the years with no payout from 28% to 2 to 4%, even when the extra rules earn nothing. That part is the
  account structure: three different paths rarely all fail.
* The jump in the median to +$8,410 depends on ORB15 and PDH keeping their 2022 to 2026 results, and ORB15 failed its own test.
* IMPORTANT LIMIT on every account figure in this file and in noise_exits: the sims charge $95 a combine and leave out the
  activation fee (about $149 in the desk's notes) and any monthly fee. A rule with zero edge shows a positive median here,
  which cannot be right after full fees. Treat the dollar figures as upper bounds and the comparisons between setups as the result.
Files: run_a5_b2.py, A5_orb15_trades.csv, B2_mixed_accounts.csv.

## A6 Dip buying in index futures: PASSES on NQ, including a version with no overnight hold
Signal at the cash close (RSI2 below 10 and IBS below 0.25), 2016 to Oct 2026, after costs.
| Market | Version | Trades | Points a trade | t | Both halves | Pass |
|---|---|---|---|---|---|---|
| NQ | hold to the rule's exit (overnight) | 135 | +108 | 3.3 | +65bp, +89bp | yes |
| NQ | next day's cash session only | 136 | +42 ($83 a micro) | 2.3 | +44bp, +28bp | yes |
| ES | hold to the rule's exit (overnight) | 128 | +26 | 2.8 | +44bp, +68bp | yes |
| ES | next day's cash session only | 129 | +9 | 1.6 | +18bp, +24bp | no |
* The day session version on NQ is a prop legal rule with a different engine from the noise breakout: it buys weakness.
  On signal days NQ rose +37bp open to close; on the other 2,408 days +0.8bp. A random set of days does as well 3 times in 20,000.
* Positive in 10 of 11 years. About 13 trades a year.
* Weak spots: it leans on big days (without its best 10 days it is +3bp, about nothing; the median day is +13bp), the
  worst day lost 398 points ($796 a micro, so one micro is the size on a 50K), and on its own days it moves with the noise rule (0.64).
  Over all days the two are 0.31 correlated.
* Same edge as the desk's IBS rule on QQQ, so this is a new vehicle, not a new discovery. It is the best candidate so far
  for a second prop rule. Next step is forward paper, not more backtests.

## F2 Commodity seasons: none pass
Natural gas into winter (gap +0.1% a month, t 0.0), gasoline in spring (+2.6%, t 1.6), gold in January, August and
September (+1.2%, t 1.7), corn outside harvest (+0.5%, t 0.6). Gasoline and gold lean the right way in both halves but
neither clears the bar, and both were much weaker in the second half.

## F3 Calendar claims on shares: none pass
Sell in May (+0.46% a month, t 1.4), Santa window (t 1.1, nothing in the second half), January small cap effect (t 0.2).
September is the nearest: SPY is 1.6% worse than other months, same sign in both halves, t -2.1, but it does not survive
counting the four claims together (adjusted p 0.18). Not tradable as a rule; worth knowing as a risk note.

## D8 Where mean reversion applies
Five day variance ratio below 0.9 in both halves (prices pull back): SPY, QQQ, DIA, EEM, XLK, XLP, XLU, SMH, TLT.
Shares 0.83 and property 0.75 revert. Commodities 0.98, currencies 0.95 and crypto 1.04 do not. Nothing trends at 20 days
in both halves. So dip buying belongs on share indexes and sectors, and should not be carried to commodities or crypto.

## D6 Heat with a six month rebalance on 29 fresh funds: passes its bar as a RISK TOOL
| Book | Yearly return | Sharpe (2007-16, 2017 on) | Worst drawdown |
|---|---|---|---|
| Equal weight hold | 7.4% | 0.27, 0.65 | -59% |
| Heat, every 6 months | 3.9% | 0.32, 0.73 | -11% |
| Heat, monthly | 1.2% | 0.11, 0.29 | -21% |
It beat the hold on Sharpe in both halves and cut the drawdown from -59% to -11%, which was the bar. The Sharpe gap is
small (0.05 to 0.08) and not tested for chance, the return is half the hold's, and the monthly version is much worse, so
the result is sensitive to how often it rebalances. Use: a drawdown switch for the hold book, not a source of return.
Files: run_batch.py, a6_skeptic.py, A6_ibs_futures.csv, F2_commodity_seasons.csv, F3_calendar.csv, D8_variance_ratio_map.csv, D6_heat_fresh_universe.csv.

## B5 Seven prop firm programmes on the same noise rule trades (with each firm's real fee model)
One 50K account, one year, 1,500 paths, the firms' rules as mf/firms.py recorded them on 24 Sep 2026.
| Programme | Micros | Median year | Mean year | Losing years | Mean year at half the edge | Mean year at ZERO edge |
|---|---|---|---|---|---|---|
| Topstep 50K | 5 | +$833 | +$2,662 | 40% | +$596 | -$486 |
| MFFU Pro 50K | 10 | +$777 | +$5,177 | 46% | +$1,156 | -$744 |
| MFFU Pro 50K | 5 | +$358 | +$3,002 | 47% | +$667 | -$799 |
| FundedNext Legacy | 5 | -$150 | +$2,018 | 52% | +$138 | -$948 |
| Tradeify Select Flex | 5 | -$165 | +$1,839 | 52% | $0 | -$1,100 |
| FundedNext Flex | 5 | -$160 | +$1,174 | 53% | +$42 | -$598 |
| MFFU Rapid EOD | 5 | -$360 | +$919 | 67% | -$282 | -$1,044 |
| Tradeify Growth | 5 | -$535 | -$202 | 58% | -$1,141 | -$1,762 |
* Topstep and MFFU Pro are the only two with a positive median year on this rule. Tradeify Growth loses even at the full backtest edge.
* With monthly fees charged properly the Topstep median is +$833, not the +$1,123 to +$1,306 my earlier sims gave. This table replaces those dollar figures.
* The zero edge check behaves: every programme loses on average with no edge (one cell, Topstep at 10 micros, is +$157 on the mean with 70% losing years, which is the lottery shape of a prop account, not an edge).
* At half the edge the median year is a loss everywhere. The business only works if the edge is close to what the backtest says.

## D7 Twelve more pairs: none pass
Chan pairs rule unchanged. V/MA is the nearest (+19bp a trade, t 2.35, both halves positive) but fails once the twelve are
counted together (adjusted p 0.24) and lost over the last five years. GLD/SLV loses badly (-49bp). EWA/EWC remains the only pair on the ladder.

## G6 A trained classifier as the free judge: no usable skill
28,747 NQ half hour states, trained on 2016 to 2023, tested on 2024 to Oct 2026 (7,702 states, 716 days).
* Logistic regression: Brier 0.6622 against 0.6655 for the base rate. The gap is real in the statistical sense (range
  -0.0050 to -0.0015) so it meets the letter of the bar, but it is half of one percent. Its top call is right 37.1% of
  the time against 36.4% for always saying the most common class, and it was over 50% sure only twice in 7,702 states.
* Boosted trees: no skill (gap +0.0001), and worse than the base rate in the Jev window.
* So the price based state itself holds almost no information about the next hour's direction. Jev failed for the same
  reason a trained model does. A "judge" needs different inputs (order flow, options, news), not a better model.
Files: run_batch2.py, B5_firms.csv, D7_pairs.csv, G6_classifier.csv, G6_states.parquet.

## Options batch on QQQ (Jan 2021 to Sep 2026, daily last trade prices, 2% cost a leg, held to expiry)
None of the five clears the bar once the five are counted together (best adjusted p 0.34). Prices are last trades, not
quotes, so real fills would be somewhat worse than shown.

**C10 Selling a 1 sd put on dip days:** +0.74% of the strike a trade (72 trades, 88% winners, worst -4.9%) against +0.54%
on other days (93% winners, worst -9.9%). Dip days lean better in both halves (t 1.9, p 0.07) but that is not proven.
Put selling made money on any day in this sample; the dip adds a little, maybe.

**C7 Verticals on dip days, as % of the most that can be lost:** call debit spread +16% (53% winners, t 1.1); put credit
spread +4.8% (88% winners, t 1.4). Neither is proven. Plain shares held the same 30 days after a dip made +2.3% (t 2.1)
against +1.0% after other days, so the direction view is right and the spreads are a legitimate fixed loss way to hold
it, but they add no edge of their own.

**C11 Covered call and collar, monthly:** covered call Sharpe 0.92 against 0.86 for QQQ, higher in both halves (0.57 vs
0.48, 1.35 vs 1.30), drawdown -29% vs -34%, total return 138% vs 142%. It meets its bar, by a small margin, on under six
years. The collar is worse than both (Sharpe 0.70, return 75%). Use: a mild smoother for the hold book, not an edge.

**C8 Buying far options at the "right time" (2 sd call and put on squeeze days, sell a leg at 3 times cost): DEAD.**
Lost 39% of the premium on average on squeeze days (t -3.6, 26% winners), worse than on other days (-33%). A leg did
reach 3 times its cost in 47% of entries, but the other leg and the misses cost more. Low volatility did not mark the right time.

**E4 Event wings (at the money call and put the day before CPI, payrolls, Fed): DEAD.** "Cheap" ones -2% (t -0.2, 93
events), costly ones +4% (t 0.5). By event: payrolls +7% (t 0.6), CPI -5%, Fed -1%. The market prices these days about right.

SPY was not run: its data needs a third export. Files: opt_engine.py, run_options.py, OPT_daily_entries.csv,
C7_verticals.csv, C11_covered_call_collar.csv, C8_far_options.csv, E4_event_wings.csv.

## G1 Weather and natural gas: real link, not tradable from past weather
NOAA population weighted heating degree days, 334 winter weeks over 16 winters, against UNG.
* Same week: colder than usual goes with gas up (mean winter correlation +0.09, t 2.1). Coldest fifth of weeks +0.6%, warmest -1.8%.
* NEXT week (the tradable question): nothing. Correlation +0.004 (t 0.07), opposite signs in the two halves. Coldest minus warmest +0.8%, t 0.6.
* The market has the weather in the price by the time the week is over. An edge here would need better forecasts than the
  market's, not weather history. Files: run_g1.py, G1_weather_gas.csv, noaa/.

## Data probes (no test possible)
* The vault's US futures are only ES, NQ, gold and silver. Its other 65 futures are European (Eurex). So oil, Russell,
  Dow, bonds, gas, copper and FX futures cannot be tested on real bars from this source (plan line A7).
* The vault has no cash settled index options (no SPX, XSP, NDX, RUT, VIX). Plan line C9 needs another source.

## A6c The dip day on index funds (Alpaca side): PASSES on all four
Signal at the close (RSI2 below 10, IBS below 0.25), buy the next open, sell that day's close. Since 2000, 2bp cost.
| Fund | Trades | Mean a trade | t | First half, second half | Last 5 years | Other days |
|---|---|---|---|---|---|---|
| QQQ | 414 | +32bp | 3.8 | +42, +22 | +27 | -3 |
| SPY | 399 | +21bp | 3.6 | +26, +16 | +26 | -1 |
| IWM | 429 | +25bp | 3.1 | +33, +16 | +35 | -3 |
| DIA | 392 | +12bp | 2.1 | +16, +9 | +20 | 0 |
* All four pass after counting them together. On every other day the open to close move is about zero or slightly
  negative, so the whole day session gain of these funds sits on the days after a weak close.
* About 16 days a year per fund, and the four signal together most of the time, so it is one bet, not four.
* Worst single day -6% to -9%: it buys falling markets, so size it for that. No overnight risk.
* The second half is about half the first half. It is fading but still clearly positive in the last five years.

## B2c Prop accounts with the two rules that passed (Topstep 50K, monthly fees)
* The dip day alone cannot run a prop account: about 13 trades a year at 1 or 2 micros never reach the target, so the
  account just pays monthly fees (-$1,140 a year, 99% losing years).
* Adding the dip day at 1 micro to a noise account helps a little: median +$873 against +$756, same losing years (40%).
  At 2 micros it is slightly worse than noise alone (the bad dip days hit the daily limit).
* Two accounts each running both rules (5 + 1): median +$1,745 against +$1,512 for two noise accounts.
* So the dip day is a small add on inside a prop account, and its real home is the brokerage account, where size is free.
  A prop account needs a rule that trades often; the noise rule is still the only one.
* At half the edge every layout has a losing median year, as before.
Files: run_round3.py, A6c_dip_day_etfs.csv, B2c_two_rules_accounts.csv.

## Options batch repeated on SPY (replication, same rules, 2021 to 2026)
* **Put selling on dip days REPLICATES.** SPY: +0.70% of the strike on dip days against +0.42% on other days, t 2.5,
  better in both halves, and it clears the family bar on SPY (adjusted p 0.077). QQQ leaned the same way (t 1.9). Two
  funds, same sign, both halves: this moves from "lean" to a candidate. Worst trade -4.4% of the strike. Note it is the
  dip edge again with a premium on top, and prices are last trades.
* Covered call does NOT replicate: on SPY it beats holding in the first half (0.63 vs 0.54) but not the second (1.24 vs
  1.27). Treat the QQQ covered call result as noise. The collar is worse than holding on both funds.
* Far options on squeeze days: dead again and worse (-66% of premium, t -5.9).
* Event wings: dead again (cheap -9%, costly -1%; CPI -12%).
* Verticals on dip days: same picture, positive and unproven (+17% and +5.5% of risk, t about 1.2).
(In the SPY covered call table the row printed as "QQQ" is the SPY hold.) Files: run_options_spy.py, spy/.
