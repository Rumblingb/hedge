# The book: live candidates

## Binding review update, 2 October 2026

EARNINGS_GAP_CONT is OFF. Its old candidate and paper labels below are historical. Reopen only after point in time membership including delistings, stock drift and beta controls, dated earnings availability, realistic fills and independent out of sample tests.

The 0.29 scale is a provisional ceiling for research plans. The earlier 23% annual figure is an in sample model output, not a return forecast. The corrected report is an incomplete research diagnostic and cannot size the full book. Some weak negative correlations exist; many equity strategies still overlap in stress.

Connors rules are research candidates only. Their old fixed-horizon daily risk paths were invalid for variable exits. Forward evidence requires recorded signal and entry timestamps; the legacy journals remain available but cannot clear live promotion gates. Broker writes and the aggression dial are disabled.


Status words: CANDIDATE (passed tests, not yet paper), PAPER (running on the paper desk),
WATCH (promising, more work needed), LIVE (real money, Rajiv only).
Numbers are after costs unless stated. Update this file whenever a verdict changes.
Last full review: 27 Sep 2026.

## 1. NQ noise area breakout (Zarattini style)   PAPER
- Rule: band from 14 day average move from the open, checks every 30 min 15:00 to 20:30 UK,
  flat by 20:55 UK. 1R hard stop. Best exit: VWAP on 1m bars.
- Numbers (NQ.F 1m, 2016 to 2026): plain 0.089R per trade both halves; crowd sizing
  (order flow, volume and gap agree) about 0.18 to 0.20R; VWAP exit 0.111R (t 4.1).
  Longs 0.123R, shorts 0.064R. Survives +4 ticks. Not beta.
- Weak spots: most profit comes from the best 5% of days (trend days), so never skip
  signals; 1 to 2 minute late fills cost 35 to 50% of the edge; 2026 flat to negative so far.
- ES version weak (0.047 to 0.056R). GC and SI no edge.
- Paper: `live/desk_daemon.py` (running). Scripts: run_noise_robust.py, run_exits.py, mf/noise_mae.py.
- Tight stop (audited 27 Sep, run_audit_stops.py): a hard stop at 0.35 of the rule's 1R looked better with perfect
  fills (0.24 per unit of risk, t 3.7), but it is NOT robust: add 2 NQ points of stop slippage and it halves, add 4 and
  it is gone in the early years; on ES it fails with 0.5 point of slippage; since Jul 2023 on NQ a 0.5R stop is worse
  than the rule stop. Keep the rule stop for the edge itself. Use a tighter stop only as a RISK tool for small accounts.
- Topstep with $1,000 room (run_prop_stops.py, trades since Jul 2024, 1 MNQ, 60 trading days): rule stop 44% chance to
  lose the account (mean +$425). 40 point hard stop: 22% with 2 pts slippage, 26% with 4 pts, 33% with 8 pts (mean
  +$700, +$590, +$400). 2 MNQ: 86%. A $400 daily stop makes it worse. Only 2 years of trades: treat as a guide.

## 2. QQQ 0DTE strangle, 30 delta at 15:00 ET, hedged   WATCH (downgraded)
- Pre registered study in `lse-edge/options`. Raw: about $21 per structure, 76% win, both halves.
- Problem: QQQ options are American and physically settled; holders can exercise after the
  close. If they decide by 16:30 ET the edge falls to about $10 (t 3.5), by 17:00 ET about $6.
  Exiting at 15:55 does not work (trade prints about 4x fair value).
- Crash guards (stops, wings) do not pay. Loses on any move over 2 priced moves.
- Next: replicate on cash settled index options (XSP, SPX, NDXP) where the exercise problem
  does not exist. Size cap 1 strangle per $30k; skip Fed days.
- Paper: `live/odte_desk.py` wired into the daemon, first paper trade Mon 28 Sep.

## 3. NQ dip buying: IBS and RSI(2)   CANDIDATE
- IBS < 0.2 on NQ: about 28 bp per day in the trade, t 3.3, beats 100% of random entries.
- RSI(2) < 10 and IBS < 0.25: best version, NQ 36 bp, ES 27 bp per day in the trade.
- RSI(2) dip buy on NQ beat 98.9% of random entries 2009 to 2025.
- Risk: partly equity drift; needs a regime check (worked in bull markets). Paper spec needed.
- Live timing audit (run_audit_ibs_timing.py, NQ 1m 2016 to 2026): deciding at 15:40 ET and filling at the close
  (what the runner does) gives Sharpe 0.71 versus 0.89 when deciding on the close itself; first half 0.26, second 1.20.
  Expect about 20% less than the backtest live.
- Scripts: run_ibs.py, run_book_edges.py, run_audit_ibs_timing.py.

## 3b. Earnings miss with a big drop: short for 20 days   WATCH (new 27 Sep)
- 69 large US stocks 2018 to 2026 (run_pead.py, run_audit_pead.py): miss plus a day one fall of more than 3% versus
  SPY, short from the first full day's close for 20 days: +2.3% beta adjusted after 0.1% cost, t 2.7 clustered by week,
  both halves positive (+2.6% / +2.1%). Only 122 events. Borrow cost not included.
- The long side (beat plus a jump) is NOT real once clustered by week (t 0.9) and it does not beat random dates on the
  same stocks. Sorting by surprise size shows nothing.

## 3c. Monday afternoon rebound   WATCH (new 27 Sep)
- run_week_cycle.py Q5 and run_monday_rebound.py (NQ 2016 to 2026): when Monday 13:00 to 16:00 ET is in the bottom
  fifth of the trailing 52 Mondays, buy Monday's close and sell Wednesday's close: +63 bp after cost, t 2.9, halves
  +66 / +61 bp (n 90). Bottom 10% and 30% versions agree (t 2.6 and 3.1). Only 15 of 90 overlap with the IBS dip buy;
  without those days +53 bp (t 2.2). Any Monday to Wednesday gives +27 bp, so the excess is about +35 bp (t about 1.7).
- ES agrees but weaker (+38 bp, t 2.0). Next: QQQ version for the Alpaca sleeve, paper spec.

## Trade management (applies to the noise trade, 27 Sep, run_trade_mgmt.py)
- Breakeven stops, partial profits and a 1R trail from +1R all LOWER the average (partials by 0.032R, t -3.0).
- Holding to 15:55 with a 1R or 2R trail from the best price keeps or slightly raises the average (+0.090 to +0.104R)
  and makes results steadier (t 3.9, less reliance on the top 5% of trades). Let winners run; do not lock in early.

## 4. Gold and silver overnight only   DOWNGRADED to metal beta (27 Sep audit)
- run_audit_overnight_metals.py: GLD overnight Sharpe 0.66 after 0.5 bp a side, but negative at 3 bp a side; lost
  money 2012 to 2019; across gold down years it lost 45% versus 48% for simply holding. Nearly all of gold's return
  happens overnight, so this is gold exposure with less time in the market, not an independent edge.
- SLV overnight avoids silver's weak day session (down years -22% versus -101% holding) but t is only 1.9 and 0.5 at 3 bp.
- A 200 day trend gate (one variant, run_audit_overnight_trend.py) halves the drawdown but does not fix 2012 to 2019.
- Status: off the live sleeve. Could return only as a deliberate metal view, sized as such.

## 5. VIX above 40 panic buy   CANDIDATE (rare event playbook)
- 12 events since 2000, 92% higher after 126 days, but deep further dips first.
- Use as a big bet playbook: scale in over days, defined risk, long dated.

## 6. BTC trend (long or flat)   CANDIDATE (on the Alpaca paper sleeve)
- run_audit_btc_trend.py (2014 to 2026, 0.1% a switch): long above the 100 day average, flat below: Sharpe 1.21, both
  halves 1.23; nearby lookbacks 50 to 200 days all 1.14 to 1.37. Max drawdown -61% versus -83% holding; 2018 -44%
  versus -74%, 2022 -20% versus -64%. It still rides bitcoin's drift, so size small (0.30x notional).
- Cross sectional momentum in small coins looked like a small capital edge in the cloud study; not rebuilt yet.

## Alpaca paper sleeve (27 Sep 2026)
- `algo/run_daily.py` trades IBS_QQQ (decide 15:40 ET, fill at the close) and BTC trend on the Alpaca PAPER account.
  GLD and SLV overnight were switched OFF after the audit (they are metal beta, see section 4). Sizing: 50% haircut
  means, quarter Kelly, stress capped. Notional per equity: QQQ 0.95x wanted but capped at 0.588x (just under the
  guard's 60% per order limit, 27 Sep), BTC 0.30x. Guards in `algo/guard.py`.
- Portfolio sim (algo/sim.py, 4 edges: noise NQ, 0DTE, IBS, BTC trend): naive Kelly on backtest vol is ruin (the
  0DTE crash is not in the data). Stress capped, 50% haircut, quarter Kelly, 5 years: median 18% a year (16% with the
  drawdown governor), 1 in 10 paths 3% to 5%, 3% to 5% chance of a 5 year loss, median max drawdown about 25%.
  Backtest means kept in full: about 50% a year. 30% kept: about 6%. The worst day caps bind, so growth now needs
  more uncorrelated edges, not more leverage.

## Sizing schedule: risk more while small (27 Sep 2026, run_scale_schedule.py)
- Rule: half Kelly x min(4, (account + refill reserve) / account); quarter Kelly once the account is 10x the cash put in.
  This is Kelly on all the money we are willing to lose, so it shrinks by itself as the account grows.
- 4 edge book, 5 years, crash days injected. Median growth a year on all cash set aside: 34% (edges at 50% of
  backtest) and 12% (at 30%), versus 8% and 3% for today's quarter Kelly. Whole reserve lost: 0 to 0.1%.
  These are on account plus the idle reserve. On the account alone quarter Kelly is about 18% a year (algo/sim.py),
  so the two studies agree.
- Cost: the first stake is blown and refilled 30% to 54% of the time. Use only money that is truly spare.
- 2x Kelly: 15% to 41% chance of losing everything. Never size above Kelly.
- Sizing alone gives at most about 2% chance of 100x in 5 years. 100x needs convex bets, not leverage.
- In run_daily behind EDGE_TW_RESERVE and EDGE_TW_CASH_IN (off by default). Guards still bind.

## Big bet playbook (10:1 to 100:1)
- Earnings far strangles: about 1 in 40 pays 10x or more, average ticket loses 9%.
  Only as small fixed size bets on names that have been moving more than implied
  (recently CRM, ORCL, META). Regime dependent (worked 2023, 2024, 2026).
- VIX > 40 events: long dated calls on the index after the panic, scaled in.
- Keep total big bet risk small (for example 1% of capital a month) so a losing year is cheap.

## Kill switches (apply to every edge on paper or live)
- Paper or live results fall below the backtest by more than 2 standard errors over 30 trades.
- A new data or code defect is found in the edge's test: stop until it is rerun.
- The economic reason for the edge disappears (rule change, product change, crowding).
