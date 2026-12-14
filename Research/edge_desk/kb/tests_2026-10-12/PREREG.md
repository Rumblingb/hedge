# Pre registration, 12 Oct 2026 evening. Written before any number. Research only, no orders.

## T-A  Selling deep ITM puts when the bias is up (QQQ)
Data: the July option print table (lse-edge/options/cache/trades_itm.parquet): QQQ puts, 5 to 15 days to expiry, entry and
exit at the 11:00 to 14:00 New York print VWAP, held 2 or 3 sessions, 174 entry dates Mar 2023 to Feb 2026.
Trade: SELL the put (delta about -0.55, -0.70, -0.80, -0.90). P&L = minus the long put's gross P&L, minus the same costs.
Bias: UP when QQQ's heat score (brain/heat.py, weekly then daily) is 4 at the prior close. No other bias is tried.
Benchmark: holding the same delta in shares over the same days.
Pass, for the 0.80 and 0.90 puts pooled (the "deep" ones): on UP days the mean net P&L is above zero with a t of 2 or
more clustered by entry date, AND it is not worse than the share benchmark, AND UP days beat not UP days. All four
deltas are reported. Known limit, stated now: deep strikes only print after the market has moved, so the sample is biased.

## T-B  Dip buying held 1 month, 6 months, 3 years
Rule (the desk's IBS rule, frozen): RSI2 below 10 and IBS below 0.25 at the close; buy the next open.
Assets: SPY QQQ IWM DIA EFA EEM XLK XLF XLE, Yahoo daily, 2006 to now. Cost 2bp a side.
Holds: the rule's own exit (RSI2 above 50, at the next open), and fixed 21, 126, 756 trading days.
Measure: return of the dip entry minus the average return of the same asset over the same number of days from every
day (so plain market drift is taken out). t clustered by entry month. One entry per asset per month for the long holds.
Pass at a hold: excess above zero with clustered t of 2 or more. No other threshold or asset is tried.

## A3  Noise rule only on days known in advance. Written 12 Oct 2026 before any number.
Lead: the check interval study said CPI and payroll days and big gap days were the rule's best days. That came from
2022 to 2026, so 2016 to 2021 is the clean test.
Day sets, all known before the first entry: CPI days; payroll days; DATA = either; GAP = the open is at least half of the
14 day average daily range away from the prior close. Calendar: the cached LSE US calendar (ends Jul 2026).
Measure: the published rule's daily P&L in R (points divided by that day's band width; zero on days with no trade).
Pass for a set: mean daily R on the set is above the mean on other days in BOTH 2016 to 2021 and 2022 on, AND the gap
between them over all years has a t of 2 or more (Welch, days as units). Four sets, so the bar after Holm is stricter:
the best set needs p below 0.0125. Also reported: what trading ONLY those days would have made.

## A4  Take every signal, or skip after losses? Written before any number.
Published NQ rule, all trades 2016 to Oct 2026, in R. Three skip rules, fixed: S1 skip the next trade after two losing
trades in a row; S2 stop for the day after two losing trades that day; S3 skip the day after a losing day.
Skipping HELPS only if the skipped trades average less than the kept trades in both 2016 to 2021 and 2022 on, with a
Welch t of -2 or lower over all years. Otherwise "take every signal" stands.

## B3 and B4  Payout policy and account size (Topstep rules in mf/topstep.py, daily loss limit applied inside trades)
Source days: NQ rule 2022 to 2026, backtest world and half edge world, 252 day paths, 1,500 paths, block 10.
B3 at 5 micros on a 50K: buffer kept in the account before withdrawing {0, 1500, 3000}; stop for the week after a payout
{yes, no}; payout path {standard, consistency}. B4: 50K at 5 micros, 100K at 5 and 10, 150K at 5, 10 and 15. Fees are
ASSUMED: $95, $145, $195 a combine. Report median and mean net over a year and the share of losing years. No pass bar:
this picks a policy, it does not claim an edge. The half edge world decides ties.

## A5 and B2  A second and third prop rule, and different rules per account. Written before any number.
A5a NQ_ORB15_2R, the desk's frozen spec (algo/nq_orb15.py SPEC_TEXT), run for the first time on real NQ futures 1 minute
    bars, 2016 to Oct 2026. Pass: mean R above zero in 2016 to 2021 AND 2022 on, with a week clustered t of 2 or more overall.
A5b NQ_PDH_PDL_BREAK: no new run. Its frozen trades (outputs/robust/breakouts_trades.parquet) are reported by period. Its
    earlier Holm p was 0.066, so it stays WATCH unless a new sample appears.
Also reported: the correlation of daily P&L between the noise rule and each of the two.
B2  Three Topstep 50K accounts for one year, 2022 on days, 1,500 paths, daily loss limit inside trades:
    COPIES = the noise rule at 5 micros in all three. MIXED = noise at 5 micros, the other two sized so their daily
    dollar swing matches noise at 5 micros (rounded, at least 1). Report total net, losing years, and years with no payout
    at all. MIXED is only worth it if it lowers the share of losing years without cutting the median. No rule is tuned.

## Batch of 12 Oct evening: A6, F2, F3, D8, D6. All written before any number.
A6  Dip buying in index futures. Signal at the cash close on NQ and ES day session bars: RSI2 below 10 and IBS below 0.25.
    (a) buy the next cash open, exit at the first cash open after RSI2 is above 50 (holds overnight); (b) buy the next
    cash open, sell that day's cash close (no overnight hold, always allowed on a prop account). Costs: NQ 1.11 points, ES
    0.74 points a round trip. Pass: mean above zero in both halves and a month clustered t of 2 or more.
F2  Commodity seasons, claims fixed from common lore: UNG long September to November; UGA long February to May; GLD long
    January, August and September; CORN weak July to September (so long October to June). Yahoo daily from each fund's start.
    Measure: mean monthly return in the window minus the other months, t with years as units. Holm across the four.
F3  Calendar claims on shares: SPY November to April against May to October; SPY in the last 5 sessions of December plus
    the first 2 of January against all other days; IWM minus SPY in January against other months; SPY in September
    against other months. From 1993 (IWM from 2000). Pass: same sign in both halves, t of 2 or more, Holm across the four.
D8  Where mean reversion applies: variance ratio of daily returns at 5 and 20 days for the 35 brain assets, 2007 to now,
    both halves. A map, no pass bar. An asset is called mean reverting only if the ratio is below 0.9 in both halves at 5 days.
D6  Heat with a six month rebalance on a FRESH universe never used for heat: country funds EWJ EWG EWU EWC EWA EWZ EWW EWY
    EWT EWH EWS EWP EWI EWQ EWL EWD FXI and industry funds XHB XRT XME KRE KBE IBB ITB OIH XOP SOXX IYT IYR. Same score,
    same costs. Pass: Sharpe above the equal weight hold in both halves AND a smaller worst drawdown.

## Batch 2 of 12 Oct evening: B5, D7, G6. Written before any number.
B5  Other prop firms on the same noise rule trades (mf/firms.py, seven 50K programmes, fees as that file records them,
    including monthly evaluation fees). One account, one year, 2022 on days, 1,500 paths, 5 and 10 micros, daily loss
    limits applied inside trades where the firm has one. Worlds: backtest, half edge, ZERO edge (a sanity check: it must
    lose money). No pass bar; it ranks firms. Their rules were read on 24 Sep 2026 and may have changed.
D7  Pairs, the desk's Chan card rule unchanged (252 day hedge ratio, half life lookback, enter beyond 2, exit inside 0.5,
    2bp a side each leg). Twelve pairs fixed now: KO/PEP, XOM/CVX, GLD/SLV, SPY/IWM, QQQ/SPY, XLE/XOP, EWG/EWQ, V/MA,
    HD/LOW, GS/MS, UPS/FDX, EWU/EWL. Yahoo daily from 2005. Pass per pair: mean above zero, both halves positive, month
    clustered t of 2 or more, Holm across the twelve at 0.10.
G6  A trained classifier as the free judge. Same state fields and the same three way label (up, down, flat over the next
    60 minutes) as the Jev test, NQ only, half hourly 10:00 to 15:00 New York. Train 2016 to 2023. Two fixed models: a
    logistic regression and a gradient boosted tree with default settings (no tuning). Test 2024 to Oct 2026, and the
    Jev window (27 Jul to 9 Oct 2026) on its own. Pass: Brier score below the base rate guess on the test years with a
    95% range (days resampled) that excludes zero. Also reported: the average R of following its top call when it is over 50% sure.

## Options batch (C7, C8, C10, C11, E4) on QQQ. Written 12 Oct 2026 before any number.
Data: LSE daily option bars for QQQ, Jan 2021 to Sep 2026 (the last trade of each contract each day; the vault has no
quotes). Spot: Yahoo QQQ close. Rules that apply to every test, fixed now:
* A leg can be used on a day only if it traded at least 10 contracts that day. Its price is that day's last trade.
* Cost: each leg pays 2% of its price, at least 2 cents, each time it is traded. Positions are held to expiry and settled
  at the gap between the QQQ close and the strike (early exercise and share delivery are ignored; stated as a limit).
* Expiry: the listed one nearest 30 days out, between 25 and 40. Strikes are set in "sd" = spot x 20 day realised vol x
  sqrt(days/252), rounded to the nearest listed strike that passes the volume rule.
* Dip day = the desk's rule (RSI2 below 10 and IBS below 0.25 at the close). Entries at that day's close.
* t statistics clustered by entry month. One entry per expiry per rule.
C10 Sell a put 1 sd below spot on dip days. Compare with selling the same put on every other day. Result in % of the
    strike. Pass: dip days beat other days with t of 2 or more and the same sign in both halves.
C7  The fixed loss way to hold a view. On dip days: (a) buy a call spread, at the money against 1 sd above; (b) sell a
    put spread, 1 sd against 2 sd below. Result as % of the most that can be lost. Pass each: mean above zero, t of 2 or
    more, positive in both halves. Shares over the same days are shown beside them.
C11 Covered call: hold QQQ and each expiry sell the call 1 sd above. Collar: the same plus buying the put 1 sd below.
    Against plain QQQ, Jan 2021 on. Pass: higher Sharpe than QQQ in both halves. Short sample (under six years), stated now.
C8  Buying far options at the "right time". Squeeze day = 20 day realised vol in the lowest fifth of its last 252 days.
    Buy the call 2 sd above and the put 2 sd below. Exit a leg at the first daily close where it is worth 3 times what
    was paid (the high gamma exit), otherwise hold to expiry. Compare squeeze days with all other days, one entry a week.
    Pass: squeeze entries have a mean above zero with t of 2 or more, and beat other days.
E4  Event wings. The day before CPI, payrolls and Fed decisions: buy the at the money call and put in the first expiry
    after the event. "Cheap" = cost as % of spot is below the average absolute QQQ move on the last 12 events of that
    kind. Pass: cheap ones have a mean above zero with t of 2 or more. Costly ones are shown beside them.
Five tests, so the bar for calling any one a result is the Holm adjusted p at 0.10 across the five primary numbers.

## G1  Weather and natural gas. Written before any number.
Data: NOAA CPC daily population weighted heating degree days, whole US (the CONUS row), 2006 to 2026. UNG weekly returns
(Friday close to Friday close). Heating season only: weeks ending November to March.
Anomaly for a week = that week's total degree days minus the average for the same week of the year over all EARLIER
years (so it is known when the week ends). At least 5 earlier years.
T1 (context, not tradable): same week anomaly against the same week UNG return.
T2 (the tradable question): this week's anomaly against NEXT week's UNG return. Pass: Spearman correlation with a t of 2 or
more using winters as units (mean of the per winter correlations), the same sign in both halves. Also shown: next week's
return after the coldest fifth and the warmest fifth of weeks. No other lag, region or instrument is tried.

## Round 3, 12 Oct 18:05 UK. Written before any number.
B2c Prop accounts with the two rules that passed: the NQ noise breakout and the NQ dip day (cash session only).
    Topstep 50K from mf/firms.py with monthly fees, daily loss limit inside trades, one year, 1,500 paths, the same days
    drawn for both rules. Sizes fixed now: noise 5 micros; dip day 1 micro (its worst day lost 398 points) and 2 micros.
    Setups: 2 accounts both noise; 1 noise + 1 dip; both rules inside each of 2 accounts. Worlds: backtest and half edge.
    Uses 2022 on days. No pass bar: it picks the layout. Known limit: both rules were tested on these same years.
A6c The dip day on Alpaca tradable index funds: signal at the close (RSI2 below 10, IBS below 0.25), buy the next open,
    sell that day's close. QQQ, SPY, IWM, DIA, Yahoo daily from 2000 (QQQ from its start), 2bp a round trip. Pass per
    fund: mean above zero in both halves, month clustered t of 2 or more, Holm across the four at 0.10.
