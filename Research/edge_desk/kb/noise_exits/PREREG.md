# Pre registration: noise breakout exits, other markets, several accounts
Written 12 Oct 2026, before any number below was computed. Research and paper only. No orders.

## What is already known (not retested here)
* Entry timing: checks every 5, 10, 15 minutes are worse than the published 30 minutes (noise_checks/REPORT.md).
* Topstep list: the plain rule passes the desk gate only on NQ (outputs/robust/topstep_universe.md, 29 Sep).
* Tight stop: a hard stop at 0.35 to 0.5 of the band looked good with perfect fills and failed with 2 to 4 NQ points of
  slippage (desk/BOOK.md, 27 Sep audit).
* The new lead H2 (stop 0.5 band widths from entry, on 1 minute closes, no slippage) was picked from charts of 2022 to 2026 days.

## Hypotheses, all fixed now
H-A  The H2 stop (k = 0.5) improves net points per trade over the published exit once stop fills carry real slippage.
H-B  If H-A is real it shows on data that did not suggest it: NQ 2016 to 2021, and ES (never charted).
H-C  The plain rule has an edge on the Alpaca assets we hold data for (QQQ, SPY, seven big stocks, 5 minute bars).
H-D  Several Topstep accounts at one micro each beat one account at several micros, for the same total size.

## Fixed design
* Entries: published 30 minute checks only. No entry variant is tuned here.
* Exits compared, same entries engine: BASE (published), STOP k in {0.25, 0.5, 0.75, 1.0} band widths from entry.
  k = 0.5 is the only one that can pass; the others only show whether 0.5 sits on a plateau or a spike.
* Two stop fills: CLOSE (1 minute close beyond the level, fill next open, as H2) and TOUCH (resting stop order, fill at
  the level or the open if it gaps). A new entry is allowed at the next check, as live.
* Stop slippage in ticks, on top of the usual cost: NQ 0, 4, 8, 16 ticks (0, 1, 2, 4 points). ES 0, 2, 4. GC and SI 0, 2, 4.
  Primary case: TOUCH with NQ 8 ticks, ES 2 ticks, GC and SI 2 ticks.
* Periods: design 2016 to 2021, holdout 2022 to Oct 2026, last 2 years.
* Statistic: per day P&L of STOP minus BASE (zero on days without a trade). 95% range from 4,000 bootstrap resamples of
  whole weeks.

## Pass bars
H-A and H-B pass only if ALL hold at the primary case:
 1. NQ design: lower end of the 95% range of (STOP 0.5 minus BASE) is above zero.
 2. NQ holdout and NQ last 2 years: the difference is positive.
 3. ES full sample: the difference is positive.
 4. Plateau: k = 0.25 and k = 0.75 are also positive on NQ full sample.
 If any fails: the stop stays a risk tool for small accounts, not an edge. Report drawdown and worst day either way.
H-C per asset: net mean above zero after costs, both halves positive, sign flip chance score at most 0.10 after a Holm
 adjustment across the nine assets, still positive at double cost. Costs: 2 basis points a round trip for ETFs, 4 for stocks.
H-D: Topstep 50K rules from mf/topstep.py. Block bootstrap of the NQ daily trades, 252 trading days. Compare 1, 2, 3, 5
 accounts at one MNQ each (copied trades) with one account at 2, 3, 5 MNQ. Report median net dollars after combine fees,
 share of paths that lose money, and share where every account fails. Copied accounts are one bet, so no claim of
 diversification is allowed.

## Not allowed
No new filter, stop size or market is added after seeing results. Anything noticed becomes a new lead for a later test.

## Addendum, 12 Oct 2026 evening, written before any number: Alpaca ETF family
H-E  The plain published noise rule has an edge on Alpaca tradable ETFs that stand in for the rest of the Topstep list.
Family fixed now (12): IWM, DIA, TLT, IEF, GLD, SLV, USO, UNG, FXE, EEM, XLE, XLF. Data: Alpaca 5 minute bars (SIP feed,
split adjusted), 4 Jan 2021 to 9 Oct 2026, cash session 09:30 to 16:00 New York. Same engine, same checks, cost 2 basis
points a round trip. Pass per asset: net mean above zero, both halves positive, still positive at double cost, sign flip
chance score at most 0.10 after Holm across the 12. No stop, no filter, no other variant. Data check first: Alpaca QQQ
against the LSE QQQ bars used earlier; if the QQQ result differs by more than 10% the family is not run and the reason is reported.

### Amendment to the addendum, 12 Oct 2026 17:15 UK, before any family number was seen
The QQQ data check stopped the run: totals differed 10.1%. Cause found: Alpaca bars include after hours prints, so the 10
early close days (day after Thanksgiving, 3 Jul, 24 Dec) were treated as full sessions and traded after the 13:00 close.
Prices themselves match (median gap 0, 0.01% of bars differ by more than 5bp). Fix, fixed now: on Alpaca data drop any day
where the volume from 13:05 to 16:00 New York is under 10% of that day's session volume. Then repeat the QQQ check with the
same 10% bar. Nothing else changes. If it still fails, the family is not run.
