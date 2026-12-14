# Dead ends: tested and rejected

Do not retest these unless there is a new reason (new data, a defect in the old test, a
different mechanism). If you retest, say why at the top of the journal.
Format: idea, what was tested, why it failed, script.

## Index futures (NQ, ES)
- Verified trader rules, 18 of 19 (Crabel, Williams, Unger, Raschke, Turtles, Clenow, Seykota,
  Carver, Connors, PTJ): no edge after costs, or just equity drift. mf/legends.py, run_legends.py.
- Prop "winner" replications (JadeCap sweep, Kane 4h sweep with SMT, Okala 80/20): breakeven or negative.
- Hermes NQ ORB 3m: the original used the volume of the fill bar (look ahead). Honest PF 0.70 to 1.05.
- Session range breaks (Asia, London, overnight, opening range): no edge. run_sessions.py.
- Head and shoulders intraday: beats random by about 0.1R but negative after costs. run_hns.py.
- Candle ideas: stop hunt fade, gap fill, round numbers: nothing. Opening drive weak (t 1.4). run_candles.py.
- Last half hour momentum: rejected. run_lasthalf.py.
- VWAP recross follow and fade: rejected. VWAP-RECROSS-RESULTS.md.
- CPI price response follow and fade: no policy passed. CPI-PRICE-RESPONSE-RESULTS.md.
- ES information for NQ volatility: made forecasts worse. ES-NQ-VOLATILITY-RESULTS.md.
- 19 crowd and forced flow signals on their own (turn of month, OPEX, month end, pre FOMC,
  overnight, COT crowding, gap fade, London handoff and more): none passed after costs. run_flows.py.
- Month end rebalancing front run: gone since 2020. Pre FOMC drift: gone. Turn of month: weak.
- VIX regime filter and ES agreement filter on the noise trade: inconsistent.
- Noise signal expressed through QQQ 0DTE OTM options: loses 13% to 68% a trade. run_convex0dte.py.
- MA100 and MA50 exits: worse than VWAP exit. run_exits.py.
- ATH broken then reversed (failed breakout) as a short: next 5 days about flat on NQ, small
  negative on ES. No reliable edge. run_monday2.py. (Stretched highs are worth a conditional retest, see queue.)

- Key levels (prior day high/low, overnight high/low) traded as breakout or fade with a 0.30% target (about 90 NQ points)
  and 0.15% stop: all versions about -1 to -2 bp after cost and no better than placebo levels; target hit 35% (chance).
  The "institutions reverse at levels" fade did not show up. run_levels.py.
- 60 minute Donchian channel breakout on NQ: +2.6 pts per trade, t 1.6. Weak, and a cousin of the noise trade. run_levels.py.
- Breakeven stops and partial profits on the noise trade: both lower the average. run_trade_mgmt.py.
- Friday session direction predicting Monday: slight reversal, too weak. run_week_cycle.py.
- Multi timeframe sweep (run_mtf.py): momentum, spike fade, 20 bar breakout, EMA20 stop and reverse, RSI(2) extremes on
  1, 3, 5, 15, 30, 60 min and 4h NQ bars. 1 to 5 min: every rule loses about the 1.1 pt cost (gross edges under 0.4 pts).
  EMA20 reverse loses at every intraday timeframe. v2 (session seams fixed): 30 min breakout +2.7 pts (t 1.4) and 4h breakout
  +9.4 pts (t 0.65, n 140) are positive in both halves; both weak.
  Higher timeframe trend agreement does not help 5 min breakouts.
- Cross market lead and lag (ES, gold, silver to NQ at 1 to 60 min): all below 0.035. No early signal.
- News: chasing the first 5 or 15 min after CPI or Fed decisions; fading the first minute. No edge (run_news_events.py).
- Wave and opening formation study (run_wave_open.py, 11 Oct 2026, frozen spec 7fa4b453072b9104, design before Jul 2021, holdout after):
  first 5, 15, 30, 60 minute and 4 hour direction read with the open's position in the last 2, 5, 10, 21 days, 480 cells:
  3 passed design (3 expected by luck), 0 held. Reward to risk 1:1 to 1:10 with the stop at the far side of the first window:
  same average for every target, sign flips between halves, ES negative. Impulse, tight consolidation, breakout (intraday NQ, ES
  and daily QQQ, SPY, GLD): no better than loose consolidations or random entries; daily shorts lose. Opening follow by volatility
  regime: nothing in high or extreme volatility. Journal 2026-10-11-1600.
- QQQ trade ticks (vault, Apr to Jul 2026 only, run_wave_ticks.py): after a quick 10 second move the next 10 to 300 seconds are a
  coin flip; opening signed volume does not predict the rest of the day. Small sample, description only.

## Options
- QQQ 0DTE crash guards (stops, wings): never pay. run_guards*.py.
- Breakeven iron condor on QQQ 0DTE: loses in every version. run_bic.py, run_bic2.py.
- Barbell wings when implied vol is cheap: rejected.
- Earnings: selling ATM straddles loses on average (tails); cheap versus rich implied move filter
  does not help; name persistence not stable. run_earnings.py (partial, see journal).
- 15:55 exit replay on 0DTE: trade prints about 4x fair value, cannot be trusted.

- Post earnings drift by surprise size on 69 large caps (2018 to 2026): top minus bottom quintile about zero. Long after a
  beat plus a big jump: +0.9% but t 0.9 clustered by week and no better than random dates on the same stocks. run_audit_pead.py.
- Tight hard stop (0.35 to 0.5 of 1R) as an EDGE improvement on the noise trade: only works with perfect stop fills;
  fails with 2 to 4 NQ points of slippage and on ES. run_audit_stops.py. (Still useful purely to cap risk in small accounts.)

## Other markets
- Kalshi versus Polymarket cross venue gaps on NFL moneylines (27 Sep 2026 snapshot, 24 matched games): prices agree
  within about a cent; buying both sides costs 1.4 to 7.7 cents per $1 after fees. No locked gap. (/tmp/pm/xvenue.py in cloud,
  port to algo/pm.py if rescanning.)
- Full Kelly or half Kelly sized from backtest volatility: ruin once an unseen crash is allowed (algo/sim.py). Always cap by worst day.
- Trend on 19 futures (daily, 2000 to 2025): Sharpe about 0.1. run_book_edges.py.
- Prediction markets as a taker (Kalshi 2,948 and Polymarket 2,611 markets): no edge after fees.
- Copying top Polymarket wallets: mostly one shot gamblers, not proven.
- Insider cluster buys: edge only in illiquid microcaps (capacity about $1.5M to $3M). Possible small
  capital niche, but not a priority.
- Oil after a big 20 day drop, 30Y yield after a spike to a 1 year high: no follow through edge.
- Prop firm stacking as a plan: with intraday drawdown modelled, most firm fleets lose; withdrawn.
- Picking crypto 10x winners from price and volume (27 Sep 2026). 679 Binance USDT pairs incl. 194 delisted,
  2017 to 2026. Features: listing age, 30d and 90d momentum, distance from high, volatility, volume trend, liquidity,
  BTC regime. AUC 0.65 before 2022, 0.58 from 2022 (bar was 0.65). Top decile no better than the universe, more
  80% losers, lost to BTC. Base rates: 4.5% of coins do 10x in a year, 0.22% do 100x, median coin loses 42%.
  2020 entries hit 10x 47% of the time, every other year 0 to 4%: it is a regime, not a pattern. run_multibagger_crypto.py.
- Young liquid coin basket bought when BTC reclaims its 200d after a 70%+ fall (27 Sep 2026). 8 triggers: basket
  beat BTC only 4 times, all in 2019 to 2020. Bar not met. BTC itself was up 1.4x to 6.4x a year after every
  trigger (in sample, about 3 cycles): see queue. run_regime_entry.py.

- 2026-09-29 Round 11: Polymarket/Kalshi BTC 5m and 15m Up/Down fair value and stale quote rules (calibrated market, fees, 2.2s late public stamps, UK close only). BTC ETH SOL 1m/5m direction, lead lag, USDT premium, flow imbalance, OI/funding change, hour/funding windows. Crypto noise area breakout. Crypto same weekday momentum.

- 2026-09-29 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 116, mean +36.9 bp after costs, t 1.65, P 0.796, placebo p 0.007. Failed the harness gate: P(mean>0 after 50% haircut) 0.80 below 0.85.

- 2026-09-29 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, P 0.825, placebo p 0.001. Failed the harness gate: P(mean>0 after 50% haircut) 0.82 below 0.85.

- 2026-09-29 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3454, mean +11.2 bp after costs, t 2.53, P 0.897, placebo p 0.256. Failed the harness gate: placebo p 0.26 above 0.1, random entries do about as well.

- 2026-09-29 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 392, mean -8.4 bp after costs, t -1.38, P 0.246, placebo p 0.968. Failed the harness gate: P(mean>0 after 50% haircut) 0.25 below 0.85; halves -6.9 and -9.8 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-09-29 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10320, mean +5.1 bp after costs, t 1.6, P 0.788, placebo p 0.276. Failed the harness gate: P(mean>0 after 50% haircut) 0.79 below 0.85; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-09-29 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 80, mean +127.2 bp after costs, t 2.16, P 0.86, placebo p 0.255. Failed the harness gate: placebo p 0.25 above 0.1, random entries do about as well.

- 2026-09-29 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 640, mean -9.0 bp after costs, t -1.27, P 0.262, placebo p 0.958. Failed the harness gate: P(mean>0 after 50% haircut) 0.26 below 0.85; halves -17.0 and -0.9 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-09-29 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 316, mean -10.7 bp after costs, t -1.48, P 0.23, placebo p 0.879. Failed the harness gate: P(mean>0 after 50% haircut) 0.23 below 0.85; halves -10.2 and -11.2 bp are not both positive; placebo p 0.88 above 0.1, random entries do about as well.

- 2026-09-29 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 316, mean +4.7 bp after costs, t 0.31, P 0.561, placebo p 0.276. Failed the harness gate: P(mean>0 after 50% haircut) 0.56 below 0.85; halves +12.0 and -2.6 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-09-29 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 32, mean +141.9 bp after costs, t 1.68, P 0.8, placebo p 0.31. Failed the harness gate: P(mean>0 after 50% haircut) 0.80 below 0.85; placebo p 0.31 above 0.1, random entries do about as well.

- 2026-09-29 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 57, mean +6.7 bp after costs, t 0.15, P 0.531, placebo p 0.625. Failed the harness gate: P(mean>0 after 50% haircut) 0.53 below 0.85; halves +25.8 and -11.7 bp are not both positive; placebo p 0.63 above 0.1, random entries do about as well.

- 2026-09-29 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 957, mean +0.4 bp after costs, t 0.03, P 0.507, placebo p 1.0. Failed the harness gate: P(mean>0 after 50% haircut) 0.51 below 0.85; halves -9.1 and +9.9 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-09-29 (intraday lab) VWAP 1 minute flip on NQ and ES: about 16 to 17 trades a day, gross +$1.80 and +$0.56 a trade against $2.48 and $3.98 cost, net negative (P 0.03 and 0.00). Cost drag, not a signal problem.
- 2026-09-29 (intraday lab) Opening range breakout, long and short, 1R and 2R, on NQ and ES, and long only on ES: P 0.15 to 0.69, halves not both positive. Only long 1R on NQ passes, marginally (P 0.88).
- 2026-09-29 (intraday lab) Overnight (16:00 ET close to 09:30 ET open) on NQ and ES futures: P 0.80 and 0.66, and not Topstep legal. SPY and QQQ overnight pass on daily data.
- 2026-09-29 (intraday lab) NQ noise band run on ES: net +$2.11 a trade, P 0.71. Quiet day ORB on ES: P 0.80, first half negative (WATCH only).

- 2026-09-29 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2037, mean -1.6 bp after costs, t -0.02, P 0.495, placebo p 0.913. Failed the harness gate: P(mean>0 after 50% haircut) 0.50 below 0.85; halves +78.1 and -81.1 bp are not both positive; placebo p 0.91 above 0.1, random entries do about as well.

- 2026-09-29 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2037, mean -312.2 bp after costs, t -5.41, P 0.003, placebo p 1.0. Failed the harness gate: P(mean>0 after 50% haircut) 0.00 below 0.85; halves -336.2 and -288.2 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-09-29 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1006, mean +53.8 bp after costs, t 1.29, P 0.74, placebo p 0.892. Failed the harness gate: P(mean>0 after 50% haircut) 0.74 below 0.85; halves +176.8 and -69.3 bp are not both positive; placebo p 0.89 above 0.1, random entries do about as well.

- 2026-09-29 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 285, mean +13.8 bp after costs, t 0.67, P 0.63, placebo p 0.116. Failed the harness gate: P(mean>0 after 50% haircut) 0.63 below 0.85; halves +35.9 and -8.1 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-02 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10327, mean +0.5 bp after costs, t 1.92, P 0.831, placebo p 0.621. Failed the harness gate: P(mean>0 after 50% haircut) 0.83 below 0.85; placebo p 0.62 above 0.1, random entries do about as well.

- 2026-10-02 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3226, mean -0.0 bp after costs, t -0.03, P 0.494, placebo p 0.834. Failed the harness gate: P(mean>0 after 50% haircut) 0.49 below 0.85; halves -0.2 and +0.2 bp are not both positive; placebo p 0.83 above 0.1, random entries do about as well.

- 2026-10-02 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 298, mean +22.1 bp after costs, t 2.94, P 0.93, placebo p 0.117. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-02 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, P 0.902, placebo p 0.373. Failed the harness gate: placebo p 0.37 above 0.1, random entries do about as well.

- 2026-10-03 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10327, mean +0.5 bp after costs, t 1.92, P 0.832, placebo p 0.62. Failed the harness gate: P(mean>0 after 50% haircut) 0.83 below 0.85; placebo p 0.62 above 0.1, random entries do about as well.

- 2026-10-03 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 298, mean +22.3 bp after costs, t 2.97, P 0.931, placebo p 0.115. Failed the harness gate: placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-03 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, P 0.902, placebo p 0.373. Failed the harness gate: placebo p 0.37 above 0.1, random entries do about as well.

- 2026-10-03 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3226, mean -0.0 bp after costs, t -0.01, P 0.497, placebo p 0.832. Failed the harness gate: P(mean>0 after 50% haircut) 0.50 below 0.85; halves -0.2 and +0.2 bp are not both positive; placebo p 0.83 above 0.1, random entries do about as well.

- 2026-10-03 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, P 0.825, placebo p 0.001. Failed the harness gate: P(mean>0 after 50% haircut) 0.82 below 0.85.

- 2026-10-03 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10320, mean +0.7 bp after costs, t 3.01, P 0.934, placebo p 0.16. Failed the harness gate: placebo p 0.16 above 0.1, random entries do about as well.

- 2026-10-03 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 392, mean -8.4 bp after costs, t -1.38, P 0.246, placebo p 0.97. Failed the harness gate: P(mean>0 after 50% haircut) 0.25 below 0.85; halves -6.9 and -9.8 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-10-03 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3458, mean +11.2 bp after costs, t 2.53, P 0.897, placebo p 0.269. Failed the harness gate: placebo p 0.27 above 0.1, random entries do about as well.

- 2026-10-03 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 116, mean +36.9 bp after costs, t 1.65, P 0.796, placebo p 0.013. Failed the harness gate: P(mean>0 after 50% haircut) 0.80 below 0.85.

- 2026-10-03 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 80, mean +127.2 bp after costs, t 2.16, P 0.86, placebo p 0.252. Failed the harness gate: placebo p 0.25 above 0.1, random entries do about as well.

- 2026-10-03 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 640, mean -9.0 bp after costs, t -1.27, P 0.262, placebo p 0.963. Failed the harness gate: P(mean>0 after 50% haircut) 0.26 below 0.85; halves -17.0 and -0.9 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-03 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 316, mean -10.7 bp after costs, t -1.48, P 0.23, placebo p 0.879. Failed the harness gate: P(mean>0 after 50% haircut) 0.23 below 0.85; halves -10.2 and -11.2 bp are not both positive; placebo p 0.88 above 0.1, random entries do about as well.

- 2026-10-03 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 316, mean +4.7 bp after costs, t 0.31, P 0.561, placebo p 0.286. Failed the harness gate: P(mean>0 after 50% haircut) 0.56 below 0.85; halves +12.0 and -2.6 bp are not both positive; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-10-03 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1006, mean +53.8 bp after costs, t 1.29, P 0.74, placebo p 0.892. Failed the harness gate: P(mean>0 after 50% haircut) 0.74 below 0.85; halves +176.9 and -69.3 bp are not both positive; placebo p 0.89 above 0.1, random entries do about as well.

- 2026-10-03 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2037, mean -1.6 bp after costs, t -0.02, P 0.495, placebo p 0.907. Failed the harness gate: P(mean>0 after 50% haircut) 0.50 below 0.85; halves +78.0 and -81.1 bp are not both positive; placebo p 0.91 above 0.1, random entries do about as well.

- 2026-10-03 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2037, mean -312.2 bp after costs, t -5.41, P 0.003, placebo p 1.0. Failed the harness gate: P(mean>0 after 50% haircut) 0.00 below 0.85; halves -336.3 and -288.2 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-03 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 32, mean +141.9 bp after costs, t 1.68, P 0.8, placebo p 0.314. Failed the harness gate: P(mean>0 after 50% haircut) 0.80 below 0.85; placebo p 0.31 above 0.1, random entries do about as well.

- 2026-10-03 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 58, mean +6.2 bp after costs, t 0.15, P 0.529, placebo p 0.645. Failed the harness gate: P(mean>0 after 50% haircut) 0.53 below 0.85; halves -1.6 and +14.0 bp are not both positive; placebo p 0.65 above 0.1, random entries do about as well.

- 2026-10-03 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 960, mean +1.0 bp after costs, t 0.08, P 0.516, placebo p 1.0. Failed the harness gate: P(mean>0 after 50% haircut) 0.52 below 0.85; halves -7.8 and +9.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-03 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 286, mean +13.4 bp after costs, t 0.65, P 0.628, placebo p 0.108. Failed the harness gate: P(mean>0 after 50% haircut) 0.63 below 0.85; halves +37.0 and -10.3 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-03 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 271, mean +23.5 bp after costs, t 0.96, P 0.684, placebo p 0.115. Failed the harness gate: P(mean>0 after 50% haircut) 0.68 below 0.85; halves +61.2 and -14.0 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-03 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.6 bp after costs, t 0.18, P 0.536, placebo p 0.258. Failed the harness gate: P(mean>0 after 50% haircut) 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-03 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 177, mean +129.1 bp after costs, t 3.61, P 0.964, placebo p 0.163. Failed the harness gate: placebo p 0.16 above 0.1, random entries do about as well.

- 2026-10-03 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, P 0.937, placebo p 0.476. Failed the harness gate: placebo p 0.48 above 0.1, random entries do about as well.

- 2026-10-07 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10335, mean +0.6 bp after costs, t 1.94, haircut score 0.834, placebo p 0.615. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.61 above 0.1, random entries do about as well.

- 2026-10-07 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 298, mean +22.3 bp after costs, t 2.97, haircut score 0.931, placebo p 0.114. Failed the harness gate: placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-07 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, haircut score 0.902, placebo p 0.371. Failed the harness gate: placebo p 0.37 above 0.1, random entries do about as well.

- 2026-10-07 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3231, mean +0.0 bp after costs, t 0.01, haircut score 0.501, placebo p 0.829. Failed the harness gate: haircut score 0.50 below 0.85; halves -0.2 and +0.2 bp are not both positive; placebo p 0.83 above 0.1, random entries do about as well.

- 2026-10-07 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.001. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-10-07 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10328, mean +0.7 bp after costs, t 3.03, haircut score 0.935, placebo p 0.154. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-07 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 392, mean -8.4 bp after costs, t -1.38, haircut score 0.246, placebo p 0.965. Failed the harness gate: haircut score 0.25 below 0.85; halves -6.9 and -9.8 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-07 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3460, mean +11.2 bp after costs, t 2.54, haircut score 0.898, placebo p 0.278. Failed the harness gate: placebo p 0.28 above 0.1, random entries do about as well.

- 2026-10-07 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 116, mean +36.9 bp after costs, t 1.65, haircut score 0.796, placebo p 0.011. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-10-07 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 80, mean +127.2 bp after costs, t 2.16, haircut score 0.86, placebo p 0.252. Failed the harness gate: placebo p 0.25 above 0.1, random entries do about as well.

- 2026-10-07 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 640, mean -9.0 bp after costs, t -1.27, haircut score 0.262, placebo p 0.963. Failed the harness gate: haircut score 0.26 below 0.85; halves -17.0 and -0.9 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-07 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 317, mean -10.9 bp after costs, t -1.51, haircut score 0.225, placebo p 0.884. Failed the harness gate: haircut score 0.23 below 0.85; halves -10.2 and -11.5 bp are not both positive; placebo p 0.88 above 0.1, random entries do about as well.

- 2026-10-07 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 316, mean +4.7 bp after costs, t 0.31, haircut score 0.561, placebo p 0.286. Failed the harness gate: haircut score 0.56 below 0.85; halves +12.0 and -2.6 bp are not both positive; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-10-07 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1006, mean +53.8 bp after costs, t 1.29, haircut score 0.74, placebo p 0.892. Failed the harness gate: haircut score 0.74 below 0.85; halves +176.9 and -69.2 bp are not both positive; placebo p 0.89 above 0.1, random entries do about as well.

- 2026-10-07 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2037, mean -1.5 bp after costs, t -0.02, haircut score 0.495, placebo p 0.919. Failed the harness gate: haircut score 0.50 below 0.85; halves +78.1 and -81.1 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-10-07 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2037, mean -312.1 bp after costs, t -5.41, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -336.2 and -288.1 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-07 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 32, mean +141.9 bp after costs, t 1.68, haircut score 0.8, placebo p 0.312. Failed the harness gate: haircut score 0.80 below 0.85; placebo p 0.31 above 0.1, random entries do about as well.

- 2026-10-07 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 58, mean +6.2 bp after costs, t 0.15, haircut score 0.529, placebo p 0.63. Failed the harness gate: haircut score 0.53 below 0.85; halves -1.6 and +14.0 bp are not both positive; placebo p 0.63 above 0.1, random entries do about as well.

- 2026-10-07 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 960, mean +1.0 bp after costs, t 0.08, haircut score 0.516, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.8 and +9.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-07 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 286, mean +13.5 bp after costs, t 0.66, haircut score 0.63, placebo p 0.115. Failed the harness gate: haircut score 0.63 below 0.85; halves +37.0 and -10.0 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-07 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 271, mean +23.5 bp after costs, t 0.96, haircut score 0.684, placebo p 0.112. Failed the harness gate: haircut score 0.68 below 0.85; halves +61.2 and -14.0 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-07 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.6 bp after costs, t 0.18, haircut score 0.536, placebo p 0.258. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-07 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 177, mean +129.1 bp after costs, t 3.61, haircut score 0.964, placebo p 0.158. Failed the harness gate: placebo p 0.16 above 0.1, random entries do about as well.

- 2026-10-07 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.491. Failed the harness gate: placebo p 0.49 above 0.1, random entries do about as well.

- 2026-10-10 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10335, mean +0.5 bp after costs, t 1.92, haircut score 0.832, placebo p 0.625. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.62 above 0.1, random entries do about as well.

- 2026-10-10 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 298, mean +22.3 bp after costs, t 2.97, haircut score 0.931, placebo p 0.119. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-10 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, haircut score 0.902, placebo p 0.374. Failed the harness gate: placebo p 0.37 above 0.1, random entries do about as well.

- 2026-10-10 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3231, mean -0.0 bp after costs, t -0.02, haircut score 0.496, placebo p 0.832. Failed the harness gate: haircut score 0.50 below 0.85; halves -0.2 and +0.2 bp are not both positive; placebo p 0.83 above 0.1, random entries do about as well.

- 2026-10-10 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.001. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-10-10 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10328, mean +0.7 bp after costs, t 3.02, haircut score 0.935, placebo p 0.147. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-10 (harness) g_iwm_overnight_dip: IWM down more than 0.5% on the day and the prior close above its 200d SMA: buy the close, sell the next open. n 1221, mean +6.3 bp after costs, t 3.16, haircut score 0.943, placebo p 0.102. Failed the harness gate: placebo p 0.10 above 0.1, random entries do about as well.

- 2026-10-10 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 392, mean -8.4 bp after costs, t -1.38, haircut score 0.246, placebo p 0.974. Failed the harness gate: haircut score 0.25 below 0.85; halves -6.9 and -9.8 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-10-10 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3463, mean +11.2 bp after costs, t 2.54, haircut score 0.898, placebo p 0.278. Failed the harness gate: placebo p 0.28 above 0.1, random entries do about as well.

- 2026-10-10 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 116, mean +36.9 bp after costs, t 1.65, haircut score 0.796, placebo p 0.009. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-10-10 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 80, mean +127.2 bp after costs, t 2.16, haircut score 0.86, placebo p 0.258. Failed the harness gate: placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-10 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 640, mean -9.0 bp after costs, t -1.27, haircut score 0.262, placebo p 0.956. Failed the harness gate: haircut score 0.26 below 0.85; halves -17.0 and -0.9 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-10 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 317, mean -10.9 bp after costs, t -1.51, haircut score 0.225, placebo p 0.884. Failed the harness gate: haircut score 0.23 below 0.85; halves -10.2 and -11.5 bp are not both positive; placebo p 0.88 above 0.1, random entries do about as well.

- 2026-10-10 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 317, mean +4.3 bp after costs, t 0.28, haircut score 0.556, placebo p 0.274. Failed the harness gate: haircut score 0.56 below 0.85; halves +12.0 and -3.3 bp are not both positive; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-10-10 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1012, mean +44.9 bp after costs, t 1.04, haircut score 0.699, placebo p 0.922. Failed the harness gate: haircut score 0.70 below 0.85; halves +174.2 and -84.4 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-10-10 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2039, mean -2.6 bp after costs, t -0.04, haircut score 0.492, placebo p 0.916. Failed the harness gate: haircut score 0.49 below 0.85; halves +77.1 and -82.3 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-10-10 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2039, mean -312.7 bp after costs, t -5.43, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -336.5 and -288.9 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-10 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.272. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-10-10 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.605. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.60 above 0.1, random entries do about as well.

- 2026-10-10 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 960, mean +1.0 bp after costs, t 0.08, haircut score 0.516, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.8 and +9.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-10 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 286, mean +13.3 bp after costs, t 0.65, haircut score 0.628, placebo p 0.11. Failed the harness gate: haircut score 0.63 below 0.85; halves +37.0 and -10.3 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-10 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 271, mean +23.5 bp after costs, t 0.96, haircut score 0.684, placebo p 0.117. Failed the harness gate: haircut score 0.68 below 0.85; halves +61.2 and -14.0 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-10 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.6 bp after costs, t 0.18, haircut score 0.536, placebo p 0.249. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.25 above 0.1, random entries do about as well.

- 2026-10-10 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 177, mean +129.1 bp after costs, t 3.61, haircut score 0.964, placebo p 0.152. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-10 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.497. Failed the harness gate: placebo p 0.50 above 0.1, random entries do about as well.

- 2026-10-10 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1560, mean -7.7 bp after costs, t -1.17, haircut score 0.279, placebo p 0.715. Failed the harness gate: haircut score 0.28 below 0.85; halves +3.9 and -19.4 bp are not both positive; placebo p 0.71 above 0.1, random entries do about as well.

- 2026-10-10 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1920, mean -3.3 bp after costs, t -0.29, haircut score 0.442, placebo p 0.435. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.2 and -4.5 bp are not both positive; placebo p 0.43 above 0.1, random entries do about as well.

- 2026-10-10 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3420, mean +1.1 bp after costs, t 0.77, haircut score 0.649, placebo p 0.007. Failed the harness gate: haircut score 0.65 below 0.85; halves +2.6 and -0.4 bp are not both positive.

- 2026-10-11 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10335, mean +0.5 bp after costs, t 1.92, haircut score 0.832, placebo p 0.625. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.62 above 0.1, random entries do about as well.

- 2026-10-11 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 298, mean +22.3 bp after costs, t 2.97, haircut score 0.931, placebo p 0.119. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-11 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, haircut score 0.902, placebo p 0.374. Failed the harness gate: placebo p 0.37 above 0.1, random entries do about as well.

- 2026-10-11 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3231, mean -0.0 bp after costs, t -0.02, haircut score 0.495, placebo p 0.834. Failed the harness gate: haircut score 0.50 below 0.85; halves -0.2 and +0.2 bp are not both positive; placebo p 0.83 above 0.1, random entries do about as well.

- 2026-10-11 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.001. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-10-11 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10328, mean +0.7 bp after costs, t 3.02, haircut score 0.934, placebo p 0.148. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-11 (harness) g_iwm_overnight_dip: IWM down more than 0.5% on the day and the prior close above its 200d SMA: buy the close, sell the next open. n 1221, mean +6.3 bp after costs, t 3.16, haircut score 0.943, placebo p 0.102. Failed the harness gate: placebo p 0.10 above 0.1, random entries do about as well.

- 2026-10-11 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 392, mean -8.4 bp after costs, t -1.38, haircut score 0.246, placebo p 0.974. Failed the harness gate: haircut score 0.25 below 0.85; halves -6.9 and -9.8 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-10-11 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3463, mean +11.2 bp after costs, t 2.54, haircut score 0.898, placebo p 0.278. Failed the harness gate: placebo p 0.28 above 0.1, random entries do about as well.

- 2026-10-11 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 116, mean +36.9 bp after costs, t 1.65, haircut score 0.796, placebo p 0.009. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-10-11 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 80, mean +127.2 bp after costs, t 2.16, haircut score 0.86, placebo p 0.258. Failed the harness gate: placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-11 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 640, mean -9.0 bp after costs, t -1.27, haircut score 0.262, placebo p 0.956. Failed the harness gate: haircut score 0.26 below 0.85; halves -17.0 and -0.9 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-11 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 317, mean -10.9 bp after costs, t -1.51, haircut score 0.225, placebo p 0.884. Failed the harness gate: haircut score 0.23 below 0.85; halves -10.2 and -11.5 bp are not both positive; placebo p 0.88 above 0.1, random entries do about as well.

- 2026-10-11 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 317, mean +4.3 bp after costs, t 0.28, haircut score 0.556, placebo p 0.274. Failed the harness gate: haircut score 0.56 below 0.85; halves +12.0 and -3.3 bp are not both positive; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-10-11 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1012, mean +44.9 bp after costs, t 1.04, haircut score 0.699, placebo p 0.922. Failed the harness gate: haircut score 0.70 below 0.85; halves +174.2 and -84.4 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-10-11 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2039, mean -2.6 bp after costs, t -0.04, haircut score 0.492, placebo p 0.916. Failed the harness gate: haircut score 0.49 below 0.85; halves +77.1 and -82.3 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-10-11 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2039, mean -312.7 bp after costs, t -5.43, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -336.5 and -288.9 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-11 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.272. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-10-11 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.605. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.60 above 0.1, random entries do about as well.

- 2026-10-11 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 960, mean +1.0 bp after costs, t 0.08, haircut score 0.516, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.8 and +9.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-11 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 286, mean +13.3 bp after costs, t 0.65, haircut score 0.628, placebo p 0.11. Failed the harness gate: haircut score 0.63 below 0.85; halves +37.0 and -10.3 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-11 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 271, mean +23.5 bp after costs, t 0.96, haircut score 0.684, placebo p 0.117. Failed the harness gate: haircut score 0.68 below 0.85; halves +61.2 and -14.0 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-11 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.6 bp after costs, t 0.18, haircut score 0.536, placebo p 0.249. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.25 above 0.1, random entries do about as well.

- 2026-10-11 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 177, mean +129.1 bp after costs, t 3.61, haircut score 0.964, placebo p 0.152. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-11 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.497. Failed the harness gate: placebo p 0.50 above 0.1, random entries do about as well.

- 2026-10-11 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1560, mean -7.7 bp after costs, t -1.17, haircut score 0.279, placebo p 0.717. Failed the harness gate: haircut score 0.28 below 0.85; halves +3.9 and -19.4 bp are not both positive; placebo p 0.72 above 0.1, random entries do about as well.

- 2026-10-11 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1920, mean -3.3 bp after costs, t -0.29, haircut score 0.442, placebo p 0.435. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.2 and -4.5 bp are not both positive; placebo p 0.43 above 0.1, random entries do about as well.

- 2026-10-11 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3420, mean +1.1 bp after costs, t 0.77, haircut score 0.649, placebo p 0.007. Failed the harness gate: haircut score 0.65 below 0.85; halves +2.6 and -0.4 bp are not both positive.

- 2026-10-17 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10343, mean +0.5 bp after costs, t 1.85, haircut score 0.823, placebo p 0.659. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-10-17 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 300, mean +22.6 bp after costs, t 3.02, haircut score 0.934, placebo p 0.115. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-17 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, haircut score 0.902, placebo p 0.361. Failed the harness gate: placebo p 0.36 above 0.1, random entries do about as well.

- 2026-10-17 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3236, mean -0.0 bp after costs, t -0.05, haircut score 0.491, placebo p 0.84. Failed the harness gate: haircut score 0.49 below 0.85; halves -0.2 and +0.2 bp are not both positive; placebo p 0.84 above 0.1, random entries do about as well.

- 2026-10-17 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.001. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-10-17 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10336, mean +0.7 bp after costs, t 2.98, haircut score 0.932, placebo p 0.169. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-10-17 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 393, mean -8.6 bp after costs, t -1.42, haircut score 0.239, placebo p 0.966. Failed the harness gate: haircut score 0.24 below 0.85; halves -6.9 and -10.4 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-10-17 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3468, mean +11.1 bp after costs, t 2.5, haircut score 0.895, placebo p 0.284. Failed the harness gate: placebo p 0.28 above 0.1, random entries do about as well.

- 2026-10-17 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 116, mean +36.9 bp after costs, t 1.65, haircut score 0.796, placebo p 0.011. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-10-17 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 80, mean +127.2 bp after costs, t 2.16, haircut score 0.86, placebo p 0.251. Failed the harness gate: placebo p 0.25 above 0.1, random entries do about as well.

- 2026-10-17 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 642, mean -9.2 bp after costs, t -1.32, haircut score 0.255, placebo p 0.962. Failed the harness gate: haircut score 0.26 below 0.85; halves -16.9 and -1.6 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-17 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 317, mean -10.9 bp after costs, t -1.51, haircut score 0.225, placebo p 0.867. Failed the harness gate: haircut score 0.23 below 0.85; halves -10.2 and -11.5 bp are not both positive; placebo p 0.87 above 0.1, random entries do about as well.

- 2026-10-17 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 317, mean +4.3 bp after costs, t 0.28, haircut score 0.556, placebo p 0.275. Failed the harness gate: haircut score 0.56 below 0.85; halves +12.0 and -3.3 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-10-17 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1015, mean +42.4 bp after costs, t 0.97, haircut score 0.687, placebo p 0.936. Failed the harness gate: haircut score 0.69 below 0.85; halves +174.5 and -89.4 bp are not both positive; placebo p 0.94 above 0.1, random entries do about as well.

- 2026-10-17 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2046, mean -4.5 bp after costs, t -0.07, haircut score 0.486, placebo p 0.913. Failed the harness gate: haircut score 0.49 below 0.85; halves +77.3 and -86.3 bp are not both positive; placebo p 0.91 above 0.1, random entries do about as well.

- 2026-10-17 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2046, mean -313.9 bp after costs, t -5.47, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -336.3 and -291.6 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-17 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.28. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-10-17 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.603. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.60 above 0.1, random entries do about as well.

- 2026-10-17 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 960, mean +1.0 bp after costs, t 0.08, haircut score 0.516, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.8 and +9.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-17 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 286, mean +12.9 bp after costs, t 0.62, haircut score 0.621, placebo p 0.135. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.2 bp are not both positive; placebo p 0.14 above 0.1, random entries do about as well.

- 2026-10-17 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 272, mean +22.3 bp after costs, t 0.91, haircut score 0.676, placebo p 0.117. Failed the harness gate: haircut score 0.68 below 0.85; halves +58.7 and -14.0 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-17 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.6 bp after costs, t 0.18, haircut score 0.536, placebo p 0.258. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-17 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 177, mean +129.1 bp after costs, t 3.61, haircut score 0.964, placebo p 0.146. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-17 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.503. Failed the harness gate: placebo p 0.50 above 0.1, random entries do about as well.

- 2026-10-17 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1560, mean -7.7 bp after costs, t -1.17, haircut score 0.279, placebo p 0.719. Failed the harness gate: haircut score 0.28 below 0.85; halves +3.9 and -19.4 bp are not both positive; placebo p 0.72 above 0.1, random entries do about as well.

- 2026-10-17 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1920, mean -3.3 bp after costs, t -0.29, haircut score 0.442, placebo p 0.443. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.2 and -4.5 bp are not both positive; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-10-17 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3420, mean +1.1 bp after costs, t 0.77, haircut score 0.649, placebo p 0.013. Failed the harness gate: haircut score 0.65 below 0.85; halves +2.6 and -0.4 bp are not both positive.

- 2026-10-24 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10351, mean +0.5 bp after costs, t 1.83, haircut score 0.82, placebo p 0.656. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-10-24 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 300, mean +22.6 bp after costs, t 3.02, haircut score 0.934, placebo p 0.122. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-24 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, haircut score 0.902, placebo p 0.354. Failed the harness gate: placebo p 0.35 above 0.1, random entries do about as well.

- 2026-10-24 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3238, mean -0.0 bp after costs, t -0.03, haircut score 0.494, placebo p 0.831. Failed the harness gate: haircut score 0.49 below 0.85; halves -0.3 and +0.2 bp are not both positive; placebo p 0.83 above 0.1, random entries do about as well.

- 2026-10-24 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.002. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-10-24 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10344, mean +0.7 bp after costs, t 2.94, haircut score 0.929, placebo p 0.171. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-10-24 (harness) g_iwm_overnight_dip: IWM down more than 0.5% on the day and the prior close above its 200d SMA: buy the close, sell the next open. n 1222, mean +6.3 bp after costs, t 3.16, haircut score 0.943, placebo p 0.108. Failed the harness gate: placebo p 0.11 above 0.1, random entries do about as well.

- 2026-10-24 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 393, mean -8.6 bp after costs, t -1.42, haircut score 0.239, placebo p 0.972. Failed the harness gate: haircut score 0.24 below 0.85; halves -6.9 and -10.4 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-10-24 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3473, mean +11.0 bp after costs, t 2.5, haircut score 0.894, placebo p 0.274. Failed the harness gate: placebo p 0.27 above 0.1, random entries do about as well.

- 2026-10-24 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 117, mean +37.5 bp after costs, t 1.7, haircut score 0.802, placebo p 0.011. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-10-24 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.313. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.31 above 0.1, random entries do about as well.

- 2026-10-24 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 642, mean -9.2 bp after costs, t -1.32, haircut score 0.255, placebo p 0.963. Failed the harness gate: haircut score 0.26 below 0.85; halves -16.9 and -1.6 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-24 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 317, mean -10.9 bp after costs, t -1.51, haircut score 0.225, placebo p 0.884. Failed the harness gate: haircut score 0.23 below 0.85; halves -10.2 and -11.5 bp are not both positive; placebo p 0.88 above 0.1, random entries do about as well.

- 2026-10-24 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 317, mean +4.3 bp after costs, t 0.28, haircut score 0.556, placebo p 0.252. Failed the harness gate: haircut score 0.56 below 0.85; halves +12.0 and -3.3 bp are not both positive; placebo p 0.25 above 0.1, random entries do about as well.

- 2026-10-24 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1019, mean +45.0 bp after costs, t 1.05, haircut score 0.701, placebo p 0.924. Failed the harness gate: haircut score 0.70 below 0.85; halves +174.6 and -84.4 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-10-24 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2056, mean -5.2 bp after costs, t -0.08, haircut score 0.484, placebo p 0.906. Failed the harness gate: haircut score 0.48 below 0.85; halves +78.0 and -88.5 bp are not both positive; placebo p 0.91 above 0.1, random entries do about as well.

- 2026-10-24 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2056, mean -313.9 bp after costs, t -5.49, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -334.5 and -293.2 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-24 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.27. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-10-24 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.599. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.60 above 0.1, random entries do about as well.

- 2026-10-24 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 960, mean +1.0 bp after costs, t 0.08, haircut score 0.516, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.8 and +9.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-24 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 286, mean +12.6 bp after costs, t 0.59, haircut score 0.617, placebo p 0.148. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.9 bp are not both positive; placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 272, mean +22.3 bp after costs, t 0.91, haircut score 0.676, placebo p 0.129. Failed the harness gate: haircut score 0.68 below 0.85; halves +58.7 and -14.0 bp are not both positive; placebo p 0.13 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.6 bp after costs, t 0.18, haircut score 0.536, placebo p 0.262. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 177, mean +129.1 bp after costs, t 3.61, haircut score 0.964, placebo p 0.146. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.509. Failed the harness gate: placebo p 0.51 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1560, mean -7.7 bp after costs, t -1.17, haircut score 0.279, placebo p 0.716. Failed the harness gate: haircut score 0.28 below 0.85; halves +3.9 and -19.4 bp are not both positive; placebo p 0.72 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1920, mean -3.3 bp after costs, t -0.29, haircut score 0.442, placebo p 0.451. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.2 and -4.5 bp are not both positive; placebo p 0.45 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3420, mean +1.1 bp after costs, t 0.77, haircut score 0.649, placebo p 0.012. Failed the harness gate: haircut score 0.65 below 0.85; halves +2.6 and -0.4 bp are not both positive.

- 2026-10-24 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1272, mean +36.3 bp after costs, t 1.32, haircut score 0.745, placebo p 0.403. Failed the harness gate: haircut score 0.75 below 0.85; placebo p 0.40 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2622, mean +23.3 bp after costs, t 1.09, haircut score 0.707, placebo p 0.064. Failed the harness gate: haircut score 0.71 below 0.85.

- 2026-10-24 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2624, mean +16.8 bp after costs, t 1.2, haircut score 0.725, placebo p 0.048. Failed the harness gate: haircut score 0.73 below 0.85.

- 2026-10-24 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 406, mean +58.8 bp after costs, t 3.76, haircut score 0.97, placebo p 0.166. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-10-24 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 819, mean -2.1 bp after costs, t -0.87, haircut score 0.331, placebo p 0.474. Failed the harness gate: haircut score 0.33 below 0.85; halves +2.2 and -6.4 bp are not both positive; placebo p 0.47 above 0.1, random entries do about as well.

- 2026-10-31 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10359, mean +0.5 bp after costs, t 1.83, haircut score 0.82, placebo p 0.668. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.67 above 0.1, random entries do about as well.

- 2026-10-31 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 300, mean +22.6 bp after costs, t 3.02, haircut score 0.934, placebo p 0.116. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-31 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2772, mean +53.3 bp after costs, t 2.59, haircut score 0.902, placebo p 0.344. Failed the harness gate: placebo p 0.34 above 0.1, random entries do about as well.

- 2026-10-31 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3241, mean -0.0 bp after costs, t -0.01, haircut score 0.499, placebo p 0.819. Failed the harness gate: haircut score 0.50 below 0.85; halves -0.3 and +0.3 bp are not both positive; placebo p 0.82 above 0.1, random entries do about as well.

- 2026-10-31 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.0. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-10-31 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10352, mean +0.7 bp after costs, t 2.93, haircut score 0.928, placebo p 0.18. Failed the harness gate: placebo p 0.18 above 0.1, random entries do about as well.

- 2026-10-31 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 393, mean -8.6 bp after costs, t -1.42, haircut score 0.239, placebo p 0.974. Failed the harness gate: haircut score 0.24 below 0.85; halves -6.9 and -10.4 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-10-31 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3478, mean +11.0 bp after costs, t 2.48, haircut score 0.893, placebo p 0.288. Failed the harness gate: placebo p 0.29 above 0.1, random entries do about as well.

- 2026-10-31 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 117, mean +37.5 bp after costs, t 1.7, haircut score 0.802, placebo p 0.011. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-10-31 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.289. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-10-31 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 642, mean -9.2 bp after costs, t -1.32, haircut score 0.255, placebo p 0.957. Failed the harness gate: haircut score 0.26 below 0.85; halves -16.9 and -1.6 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-10-31 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 317, mean -10.9 bp after costs, t -1.51, haircut score 0.225, placebo p 0.864. Failed the harness gate: haircut score 0.23 below 0.85; halves -10.2 and -11.5 bp are not both positive; placebo p 0.86 above 0.1, random entries do about as well.

- 2026-10-31 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 317, mean +4.3 bp after costs, t 0.28, haircut score 0.556, placebo p 0.244. Failed the harness gate: haircut score 0.56 below 0.85; halves +12.0 and -3.3 bp are not both positive; placebo p 0.24 above 0.1, random entries do about as well.

- 2026-10-31 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1026, mean +49.4 bp after costs, t 1.18, haircut score 0.722, placebo p 0.919. Failed the harness gate: haircut score 0.72 below 0.85; halves +170.7 and -72.0 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-10-31 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2083, mean -17.6 bp after costs, t -0.26, haircut score 0.447, placebo p 0.954. Failed the harness gate: haircut score 0.45 below 0.85; halves +85.7 and -120.7 bp are not both positive; placebo p 0.95 above 0.1, random entries do about as well.

- 2026-10-31 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2083, mean -314.8 bp after costs, t -5.58, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -334.4 and -295.3 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-31 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.262. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-31 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.608. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.61 above 0.1, random entries do about as well.

- 2026-10-31 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 960, mean +1.0 bp after costs, t 0.08, haircut score 0.516, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.8 and +9.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-10-31 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 286, mean +12.6 bp after costs, t 0.6, haircut score 0.617, placebo p 0.141. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.8 bp are not both positive; placebo p 0.14 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 272, mean +22.3 bp after costs, t 0.91, haircut score 0.676, placebo p 0.125. Failed the harness gate: haircut score 0.68 below 0.85; halves +58.7 and -14.0 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.6 bp after costs, t 0.18, haircut score 0.536, placebo p 0.264. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 178, mean +128.8 bp after costs, t 3.62, haircut score 0.965, placebo p 0.133. Failed the harness gate: placebo p 0.13 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.498. Failed the harness gate: placebo p 0.50 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1566, mean -7.9 bp after costs, t -1.2, haircut score 0.274, placebo p 0.725. Failed the harness gate: haircut score 0.27 below 0.85; halves +2.3 and -18.0 bp are not both positive; placebo p 0.72 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1926, mean -3.5 bp after costs, t -0.31, haircut score 0.438, placebo p 0.445. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.0 and -5.1 bp are not both positive; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3420, mean +1.1 bp after costs, t 0.77, haircut score 0.649, placebo p 0.015. Failed the harness gate: haircut score 0.65 below 0.85; halves +2.6 and -0.4 bp are not both positive.

- 2026-10-31 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1272, mean +37.4 bp after costs, t 1.35, haircut score 0.75, placebo p 0.394. Failed the harness gate: haircut score 0.75 below 0.85; placebo p 0.39 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2628, mean +23.8 bp after costs, t 1.12, haircut score 0.711, placebo p 0.07. Failed the harness gate: haircut score 0.71 below 0.85.

- 2026-10-31 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2624, mean +16.9 bp after costs, t 1.2, haircut score 0.726, placebo p 0.05. Failed the harness gate: haircut score 0.73 below 0.85.

- 2026-10-31 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 406, mean +58.8 bp after costs, t 3.76, haircut score 0.97, placebo p 0.184. Failed the harness gate: placebo p 0.18 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 819, mean -2.1 bp after costs, t -0.88, haircut score 0.331, placebo p 0.491. Failed the harness gate: haircut score 0.33 below 0.85; halves +2.2 and -6.4 bp are not both positive; placebo p 0.49 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2816, mean -2.4 bp after costs, t -0.2, haircut score 0.46, placebo p 0.504. Failed the harness gate: haircut score 0.46 below 0.85; halves +1.5 and -6.3 bp are not both positive; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.339. Failed the harness gate: placebo p 0.34 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1284, mean -2.6 bp after costs, t -0.44, haircut score 0.413, placebo p 0.201. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.8 and -7.1 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.662. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-10-31 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1644, mean -21.1 bp after costs, t -2.32, haircut score 0.123, placebo p 0.927. Failed the harness gate: haircut score 0.12 below 0.85; halves -17.8 and -24.3 bp are not both positive; placebo p 0.93 above 0.1, random entries do about as well.

- 2026-11-07 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10367, mean +0.5 bp after costs, t 1.79, haircut score 0.815, placebo p 0.677. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.68 above 0.1, random entries do about as well.

- 2026-11-07 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 300, mean +22.6 bp after costs, t 3.02, haircut score 0.934, placebo p 0.117. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-11-07 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2784, mean +55.3 bp after costs, t 2.68, haircut score 0.91, placebo p 0.321. Failed the harness gate: placebo p 0.32 above 0.1, random entries do about as well.

- 2026-11-07 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3246, mean -0.0 bp after costs, t -0.02, haircut score 0.497, placebo p 0.82. Failed the harness gate: haircut score 0.50 below 0.85; halves -0.3 and +0.3 bp are not both positive; placebo p 0.82 above 0.1, random entries do about as well.

- 2026-11-07 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.0. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-11-07 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10360, mean +0.7 bp after costs, t 2.9, haircut score 0.926, placebo p 0.174. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-11-07 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 393, mean -8.6 bp after costs, t -1.42, haircut score 0.239, placebo p 0.974. Failed the harness gate: haircut score 0.24 below 0.85; halves -6.9 and -10.4 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-11-07 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3482, mean +10.7 bp after costs, t 2.41, haircut score 0.886, placebo p 0.289. Failed the harness gate: placebo p 0.29 above 0.1, random entries do about as well.

- 2026-11-07 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 118, mean +38.4 bp after costs, t 1.75, haircut score 0.809, placebo p 0.011. Failed the harness gate: haircut score 0.81 below 0.85.

- 2026-11-07 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.301. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.30 above 0.1, random entries do about as well.

- 2026-11-07 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 642, mean -9.2 bp after costs, t -1.32, haircut score 0.255, placebo p 0.956. Failed the harness gate: haircut score 0.26 below 0.85; halves -16.9 and -1.6 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-11-07 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 317, mean -10.9 bp after costs, t -1.51, haircut score 0.225, placebo p 0.871. Failed the harness gate: haircut score 0.23 below 0.85; halves -10.2 and -11.5 bp are not both positive; placebo p 0.87 above 0.1, random entries do about as well.

- 2026-11-07 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 317, mean +4.3 bp after costs, t 0.28, haircut score 0.556, placebo p 0.263. Failed the harness gate: haircut score 0.56 below 0.85; halves +12.0 and -3.3 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-11-07 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1025, mean +50.8 bp after costs, t 1.21, haircut score 0.728, placebo p 0.903. Failed the harness gate: haircut score 0.73 below 0.85; halves +173.6 and -71.7 bp are not both positive; placebo p 0.90 above 0.1, random entries do about as well.

- 2026-11-07 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2089, mean -18.8 bp after costs, t -0.28, haircut score 0.444, placebo p 0.956. Failed the harness gate: haircut score 0.44 below 0.85; halves +88.1 and -125.6 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-11-07 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2089, mean -313.3 bp after costs, t -5.58, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -336.0 and -290.5 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-07 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.244. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.24 above 0.1, random entries do about as well.

- 2026-11-07 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.592. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.59 above 0.1, random entries do about as well.

- 2026-11-07 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 963, mean +1.1 bp after costs, t 0.09, haircut score 0.518, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.3 and +9.5 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-07 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 287, mean +12.7 bp after costs, t 0.6, haircut score 0.618, placebo p 0.13. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.6 bp are not both positive; placebo p 0.13 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 272, mean +22.2 bp after costs, t 0.91, haircut score 0.675, placebo p 0.128. Failed the harness gate: haircut score 0.67 below 0.85; halves +58.7 and -14.3 bp are not both positive; placebo p 0.13 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.7 bp after costs, t 0.18, haircut score 0.536, placebo p 0.285. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 178, mean +128.8 bp after costs, t 3.62, haircut score 0.965, placebo p 0.143. Failed the harness gate: placebo p 0.14 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.486. Failed the harness gate: placebo p 0.49 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1566, mean -7.9 bp after costs, t -1.2, haircut score 0.274, placebo p 0.724. Failed the harness gate: haircut score 0.27 below 0.85; halves +2.3 and -18.0 bp are not both positive; placebo p 0.72 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1926, mean -3.5 bp after costs, t -0.31, haircut score 0.438, placebo p 0.439. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.0 and -5.1 bp are not both positive; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3432, mean +1.0 bp after costs, t 0.72, haircut score 0.641, placebo p 0.011. Failed the harness gate: haircut score 0.64 below 0.85; halves +2.6 and -0.6 bp are not both positive.

- 2026-11-07 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1278, mean +33.6 bp after costs, t 1.21, haircut score 0.727, placebo p 0.42. Failed the harness gate: haircut score 0.73 below 0.85; placebo p 0.42 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2634, mean +23.7 bp after costs, t 1.11, haircut score 0.711, placebo p 0.066. Failed the harness gate: haircut score 0.71 below 0.85.

- 2026-11-07 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2632, mean +15.9 bp after costs, t 1.14, haircut score 0.715, placebo p 0.061. Failed the harness gate: haircut score 0.72 below 0.85.

- 2026-11-07 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 406, mean +58.8 bp after costs, t 3.76, haircut score 0.97, placebo p 0.169. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 819, mean -2.1 bp after costs, t -0.88, haircut score 0.331, placebo p 0.493. Failed the harness gate: haircut score 0.33 below 0.85; halves +2.2 and -6.4 bp are not both positive; placebo p 0.49 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2824, mean -3.3 bp after costs, t -0.28, haircut score 0.444, placebo p 0.518. Failed the harness gate: haircut score 0.44 below 0.85; halves +2.1 and -8.7 bp are not both positive; placebo p 0.52 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.316. Failed the harness gate: placebo p 0.32 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1284, mean -2.6 bp after costs, t -0.44, haircut score 0.413, placebo p 0.195. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.8 and -7.1 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.655. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1650, mean -20.4 bp after costs, t -2.26, haircut score 0.13, placebo p 0.922. Failed the harness gate: haircut score 0.13 below 0.85; halves -17.5 and -23.4 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w45_cmdty_skew_xs: At each month end close rank commodity ETFs by 252 day skewness of daily returns; long the 3 lowest and short the 3 highest to the next month end. n 1278, mean +40.0 bp after costs, t 1.61, haircut score 0.789, placebo p 0.389. Failed the harness gate: haircut score 0.79 below 0.85; placebo p 0.39 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w45_cmdty_weekly_tsmom: Each week's last close, for 15 commodity ETFs: long if the last 5 session return is positive, short if negative, hold 5 sessions. n 13118, mean -1.0 bp after costs, t -0.2, haircut score 0.461, placebo p 0.138. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.2 and -4.3 bp are not both positive; placebo p 0.14 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w45_copper_gold_tlt: At the close, if log(HG=F/GC=F) rose over 5 sessions short TLT for 3 sessions, if it fell long TLT for 3 sessions; non overlapping. n 1999, mean -0.4 bp after costs, t -0.13, haircut score 0.475, placebo p 0.287. Failed the harness gate: haircut score 0.47 below 0.85; halves +2.1 and -2.9 bp are not both positive; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w45_oil_lag_spy: At each month end close: if CL=F fell over the month, long SPY to the next month end; if it rose, short SPY to the next month end. n 310, mean +5.0 bp after costs, t 0.2, haircut score 0.539, placebo p 0.249. Failed the harness gate: haircut score 0.54 below 0.85; halves -11.7 and +21.6 bp are not both positive; placebo p 0.25 above 0.1, random entries do about as well.

- 2026-11-07 (harness) w45_utilities_lead: Each week's last close: if XLU's 20 session return beat SPY's, long XLU and short SPY for 5 sessions; else long SPY and short XLU. n 2800, mean -1.7 bp after costs, t -0.55, haircut score 0.391, placebo p 0.46. Failed the harness gate: haircut score 0.39 below 0.85; halves +2.4 and -5.8 bp are not both positive; placebo p 0.46 above 0.1, random entries do about as well.

- 2026-11-14 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10375, mean +0.5 bp after costs, t 1.82, haircut score 0.819, placebo p 0.662. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-11-14 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 302, mean +22.2 bp after costs, t 2.99, haircut score 0.932, placebo p 0.123. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-11-14 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2784, mean +55.3 bp after costs, t 2.68, haircut score 0.91, placebo p 0.314. Failed the harness gate: placebo p 0.31 above 0.1, random entries do about as well.

- 2026-11-14 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3250, mean -0.0 bp after costs, t -0.1, haircut score 0.48, placebo p 0.837. Failed the harness gate: haircut score 0.48 below 0.85; halves -0.3 and +0.2 bp are not both positive; placebo p 0.84 above 0.1, random entries do about as well.

- 2026-11-14 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.001. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-11-14 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10368, mean +0.7 bp after costs, t 2.95, haircut score 0.93, placebo p 0.175. Failed the harness gate: placebo p 0.18 above 0.1, random entries do about as well.

- 2026-11-14 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 393, mean -8.6 bp after costs, t -1.42, haircut score 0.239, placebo p 0.973. Failed the harness gate: haircut score 0.24 below 0.85; halves -6.9 and -10.4 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-11-14 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3486, mean +10.7 bp after costs, t 2.42, haircut score 0.887, placebo p 0.287. Failed the harness gate: placebo p 0.29 above 0.1, random entries do about as well.

- 2026-11-14 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 118, mean +38.4 bp after costs, t 1.75, haircut score 0.809, placebo p 0.007. Failed the harness gate: haircut score 0.81 below 0.85.

- 2026-11-14 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.304. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.30 above 0.1, random entries do about as well.

- 2026-11-14 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 642, mean -9.2 bp after costs, t -1.32, haircut score 0.255, placebo p 0.961. Failed the harness gate: haircut score 0.26 below 0.85; halves -16.9 and -1.6 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-11-14 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 318, mean -11.6 bp after costs, t -1.61, haircut score 0.211, placebo p 0.894. Failed the harness gate: haircut score 0.21 below 0.85; halves -10.4 and -12.8 bp are not both positive; placebo p 0.89 above 0.1, random entries do about as well.

- 2026-11-14 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 318, mean +3.5 bp after costs, t 0.23, haircut score 0.545, placebo p 0.275. Failed the harness gate: haircut score 0.55 below 0.85; halves +11.4 and -4.5 bp are not both positive; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-11-14 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1030, mean +50.7 bp after costs, t 1.22, haircut score 0.728, placebo p 0.916. Failed the harness gate: haircut score 0.73 below 0.85; halves +170.9 and -69.5 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-11-14 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2089, mean -18.8 bp after costs, t -0.28, haircut score 0.444, placebo p 0.957. Failed the harness gate: haircut score 0.44 below 0.85; halves +88.0 and -125.5 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-11-14 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2089, mean -313.3 bp after costs, t -5.58, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -336.2 and -290.5 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-14 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.267. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-11-14 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.602. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.60 above 0.1, random entries do about as well.

- 2026-11-14 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 963, mean +1.1 bp after costs, t 0.09, haircut score 0.518, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.3 and +9.5 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-14 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 287, mean +12.9 bp after costs, t 0.62, haircut score 0.622, placebo p 0.116. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.0 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 273, mean +23.6 bp after costs, t 0.97, haircut score 0.685, placebo p 0.118. Failed the harness gate: haircut score 0.69 below 0.85; halves +58.7 and -11.3 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.7 bp after costs, t 0.18, haircut score 0.536, placebo p 0.262. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 178, mean +128.8 bp after costs, t 3.62, haircut score 0.965, placebo p 0.139. Failed the harness gate: placebo p 0.14 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.499. Failed the harness gate: placebo p 0.50 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1566, mean -7.9 bp after costs, t -1.2, haircut score 0.274, placebo p 0.728. Failed the harness gate: haircut score 0.27 below 0.85; halves +2.3 and -18.0 bp are not both positive; placebo p 0.73 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1926, mean -3.5 bp after costs, t -0.31, haircut score 0.438, placebo p 0.438. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.0 and -5.1 bp are not both positive; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3432, mean +1.0 bp after costs, t 0.72, haircut score 0.641, placebo p 0.012. Failed the harness gate: haircut score 0.64 below 0.85; halves +2.6 and -0.6 bp are not both positive.

- 2026-11-14 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1278, mean +32.8 bp after costs, t 1.18, haircut score 0.722, placebo p 0.435. Failed the harness gate: haircut score 0.72 below 0.85; placebo p 0.43 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2640, mean +22.7 bp after costs, t 1.07, haircut score 0.703, placebo p 0.061. Failed the harness gate: haircut score 0.70 below 0.85.

- 2026-11-14 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2632, mean +16.2 bp after costs, t 1.16, haircut score 0.719, placebo p 0.054. Failed the harness gate: haircut score 0.72 below 0.85.

- 2026-11-14 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 406, mean +58.8 bp after costs, t 3.76, haircut score 0.97, placebo p 0.167. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 820, mean -2.2 bp after costs, t -0.94, haircut score 0.319, placebo p 0.496. Failed the harness gate: haircut score 0.32 below 0.85; halves +2.1 and -6.6 bp are not both positive; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2824, mean -3.0 bp after costs, t -0.25, haircut score 0.45, placebo p 0.511. Failed the harness gate: haircut score 0.45 below 0.85; halves +2.1 and -8.1 bp are not both positive; placebo p 0.51 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.308. Failed the harness gate: placebo p 0.31 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1284, mean -2.6 bp after costs, t -0.44, haircut score 0.413, placebo p 0.197. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.8 and -7.1 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.653. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.65 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1650, mean -20.6 bp after costs, t -2.28, haircut score 0.127, placebo p 0.919. Failed the harness gate: haircut score 0.13 below 0.85; halves -17.5 and -23.8 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w45_cmdty_skew_xs: At each month end close rank commodity ETFs by 252 day skewness of daily returns; long the 3 lowest and short the 3 highest to the next month end. n 1278, mean +38.9 bp after costs, t 1.57, haircut score 0.783, placebo p 0.391. Failed the harness gate: haircut score 0.78 below 0.85; placebo p 0.39 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w45_cmdty_weekly_tsmom: Each week's last close, for 15 commodity ETFs: long if the last 5 session return is positive, short if negative, hold 5 sessions. n 13133, mean -1.0 bp after costs, t -0.2, haircut score 0.461, placebo p 0.122. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.3 and -4.3 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w45_copper_gold_tlt: At the close, if log(HG=F/GC=F) rose over 5 sessions short TLT for 3 sessions, if it fell long TLT for 3 sessions; non overlapping. n 2001, mean -0.6 bp after costs, t -0.19, haircut score 0.462, placebo p 0.325. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.1 and -3.3 bp are not both positive; placebo p 0.33 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w45_oil_lag_spy: At each month end close: if CL=F fell over the month, long SPY to the next month end; if it rose, short SPY to the next month end. n 310, mean +4.1 bp after costs, t 0.17, haircut score 0.533, placebo p 0.252. Failed the harness gate: haircut score 0.53 below 0.85; halves -11.7 and +20.0 bp are not both positive; placebo p 0.25 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w45_utilities_lead: Each week's last close: if XLU's 20 session return beat SPY's, long XLU and short SPY for 5 sessions; else long SPY and short XLU. n 2802, mean -1.7 bp after costs, t -0.56, haircut score 0.39, placebo p 0.466. Failed the harness gate: haircut score 0.39 below 0.85; halves +2.3 and -5.8 bp are not both positive; placebo p 0.47 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w46_sector_breadth_thrust: When the share of 9 SPDR sectors above their 20 day SMA rises to 0.7 or more after being 0.3 or less within the last 15 sessions, buy SPY at the close and hold 20 sessions. n 145, mean +71.7 bp after costs, t 1.9, haircut score 0.83, placebo p 0.519. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.52 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w46_vix_cyc_def_rotation: Each week's last close: if VIX is above its 252 session median, long XLP XLU XLV and short XLY XLI XLF for 5 sessions; else the reverse. n 8406, mean -0.0 bp after costs, t -0.0, haircut score 0.5, placebo p 0.277. Failed the harness gate: haircut score 0.50 below 0.85; halves +0.8 and -0.8 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w46_vix_rel_spike_spy: When VIX/SMA10(VIX)-1 at the close is above its trailing 504 session 90th percentile, buy SPY at the next open and sell at the close 3 sessions after the signal. n 371, mean +17.5 bp after costs, t 1.72, haircut score 0.805, placebo p 0.214. Failed the harness gate: haircut score 0.81 below 0.85; placebo p 0.21 above 0.1, random entries do about as well.

- 2026-11-14 (harness) w46_vol_managed_spy: Each month end close: weight = min(1.5, 0.15 / annualised 21 day realised vol of SPY); hold SPY at that weight to the next month end close. n 322, mean +83.6 bp after costs, t 3.92, haircut score 0.975, placebo p 0.513. Failed the harness gate: placebo p 0.51 above 0.1, random entries do about as well.

- 2026-11-21 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10383, mean +0.5 bp after costs, t 1.83, haircut score 0.82, placebo p 0.658. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-11-21 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 302, mean +22.2 bp after costs, t 2.99, haircut score 0.933, placebo p 0.118. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-11-21 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2784, mean +55.3 bp after costs, t 2.68, haircut score 0.91, placebo p 0.33. Failed the harness gate: placebo p 0.33 above 0.1, random entries do about as well.

- 2026-11-21 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3251, mean -0.0 bp after costs, t -0.1, haircut score 0.481, placebo p 0.842. Failed the harness gate: haircut score 0.48 below 0.85; halves -0.3 and +0.2 bp are not both positive; placebo p 0.84 above 0.1, random entries do about as well.

- 2026-11-21 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.001. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-11-21 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10376, mean +0.7 bp after costs, t 2.88, haircut score 0.925, placebo p 0.182. Failed the harness gate: placebo p 0.18 above 0.1, random entries do about as well.

- 2026-11-21 (harness) g_iwm_overnight_dip: IWM down more than 0.5% on the day and the prior close above its 200d SMA: buy the close, sell the next open. n 1226, mean +6.4 bp after costs, t 3.25, haircut score 0.948, placebo p 0.102. Failed the harness gate: placebo p 0.10 above 0.1, random entries do about as well.

- 2026-11-21 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 394, mean -8.7 bp after costs, t -1.43, haircut score 0.237, placebo p 0.97. Failed the harness gate: haircut score 0.24 below 0.85; halves -7.2 and -10.2 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-11-21 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3488, mean +10.4 bp after costs, t 2.35, haircut score 0.88, placebo p 0.281. Failed the harness gate: placebo p 0.28 above 0.1, random entries do about as well.

- 2026-11-21 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 118, mean +38.4 bp after costs, t 1.75, haircut score 0.809, placebo p 0.01. Failed the harness gate: haircut score 0.81 below 0.85.

- 2026-11-21 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.288. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-11-21 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 644, mean -9.3 bp after costs, t -1.33, haircut score 0.253, placebo p 0.964. Failed the harness gate: haircut score 0.25 below 0.85; halves -16.6 and -2.0 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-11-21 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 318, mean -11.6 bp after costs, t -1.61, haircut score 0.211, placebo p 0.895. Failed the harness gate: haircut score 0.21 below 0.85; halves -10.4 and -12.8 bp are not both positive; placebo p 0.90 above 0.1, random entries do about as well.

- 2026-11-21 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 318, mean +3.5 bp after costs, t 0.23, haircut score 0.545, placebo p 0.283. Failed the harness gate: haircut score 0.55 below 0.85; halves +11.4 and -4.5 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-11-21 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1033, mean +46.6 bp after costs, t 1.12, haircut score 0.712, placebo p 0.92. Failed the harness gate: haircut score 0.71 below 0.85; halves +173.4 and -80.0 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-11-21 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2073, mean -18.7 bp after costs, t -0.28, haircut score 0.445, placebo p 0.95. Failed the harness gate: haircut score 0.44 below 0.85; halves +84.7 and -122.0 bp are not both positive; placebo p 0.95 above 0.1, random entries do about as well.

- 2026-11-21 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2073, mean -313.4 bp after costs, t -5.55, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -336.0 and -290.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-21 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.271. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-11-21 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.588. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.59 above 0.1, random entries do about as well.

- 2026-11-21 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 963, mean +1.1 bp after costs, t 0.09, haircut score 0.518, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.3 and +9.5 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-21 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 287, mean +12.8 bp after costs, t 0.61, haircut score 0.62, placebo p 0.131. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.2 bp are not both positive; placebo p 0.13 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 273, mean +23.6 bp after costs, t 0.97, haircut score 0.685, placebo p 0.109. Failed the harness gate: haircut score 0.69 below 0.85; halves +58.7 and -11.3 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 236, mean +0.7 bp after costs, t 0.18, haircut score 0.537, placebo p 0.262. Failed the harness gate: haircut score 0.54 below 0.85; halves -5.8 and +7.1 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 178, mean +128.8 bp after costs, t 3.62, haircut score 0.965, placebo p 0.145. Failed the harness gate: placebo p 0.14 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.495. Failed the harness gate: placebo p 0.50 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1566, mean -7.9 bp after costs, t -1.2, haircut score 0.274, placebo p 0.726. Failed the harness gate: haircut score 0.27 below 0.85; halves +2.3 and -18.0 bp are not both positive; placebo p 0.73 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1926, mean -3.5 bp after costs, t -0.31, haircut score 0.438, placebo p 0.438. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.0 and -5.1 bp are not both positive; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3432, mean +1.0 bp after costs, t 0.72, haircut score 0.641, placebo p 0.014. Failed the harness gate: haircut score 0.64 below 0.85; halves +2.6 and -0.6 bp are not both positive.

- 2026-11-21 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1278, mean +33.2 bp after costs, t 1.19, haircut score 0.725, placebo p 0.421. Failed the harness gate: haircut score 0.72 below 0.85; placebo p 0.42 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2646, mean +22.5 bp after costs, t 1.06, haircut score 0.702, placebo p 0.074. Failed the harness gate: haircut score 0.70 below 0.85.

- 2026-11-21 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2632, mean +15.1 bp after costs, t 1.07, haircut score 0.704, placebo p 0.065. Failed the harness gate: haircut score 0.70 below 0.85.

- 2026-11-21 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 407, mean +58.1 bp after costs, t 3.72, haircut score 0.968, placebo p 0.171. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 820, mean -2.2 bp after costs, t -0.94, haircut score 0.319, placebo p 0.513. Failed the harness gate: haircut score 0.32 below 0.85; halves +2.1 and -6.6 bp are not both positive; placebo p 0.51 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2824, mean -3.7 bp after costs, t -0.31, haircut score 0.439, placebo p 0.518. Failed the harness gate: haircut score 0.44 below 0.85; halves +2.1 and -9.4 bp are not both positive; placebo p 0.52 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.288. Failed the harness gate: placebo p 0.29 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1284, mean -2.6 bp after costs, t -0.44, haircut score 0.413, placebo p 0.201. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.8 and -7.1 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.648. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.65 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1650, mean -21.2 bp after costs, t -2.35, haircut score 0.12, placebo p 0.919. Failed the harness gate: haircut score 0.12 below 0.85; halves -17.5 and -25.0 bp are not both positive; placebo p 0.92 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w45_cmdty_skew_xs: At each month end close rank commodity ETFs by 252 day skewness of daily returns; long the 3 lowest and short the 3 highest to the next month end. n 1278, mean +36.4 bp after costs, t 1.47, haircut score 0.768, placebo p 0.439. Failed the harness gate: haircut score 0.77 below 0.85; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w45_cmdty_weekly_tsmom: Each week's last close, for 15 commodity ETFs: long if the last 5 session return is positive, short if negative, hold 5 sessions. n 13148, mean -0.5 bp after costs, t -0.09, haircut score 0.482, placebo p 0.095. Failed the harness gate: haircut score 0.48 below 0.85; halves +2.2 and -3.2 bp are not both positive.

- 2026-11-21 (harness) w45_copper_gold_tlt: At the close, if log(HG=F/GC=F) rose over 5 sessions short TLT for 3 sessions, if it fell long TLT for 3 sessions; non overlapping. n 2002, mean -0.7 bp after costs, t -0.2, haircut score 0.459, placebo p 0.33. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.2 and -3.5 bp are not both positive; placebo p 0.33 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w45_oil_lag_spy: At each month end close: if CL=F fell over the month, long SPY to the next month end; if it rose, short SPY to the next month end. n 310, mean +6.9 bp after costs, t 0.27, haircut score 0.555, placebo p 0.22. Failed the harness gate: haircut score 0.55 below 0.85; halves -11.7 and +25.5 bp are not both positive; placebo p 0.22 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w45_utilities_lead: Each week's last close: if XLU's 20 session return beat SPY's, long XLU and short SPY for 5 sessions; else long SPY and short XLU. n 2804, mean -1.5 bp after costs, t -0.49, haircut score 0.402, placebo p 0.447. Failed the harness gate: haircut score 0.40 below 0.85; halves +2.3 and -5.4 bp are not both positive; placebo p 0.45 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w46_sector_breadth_thrust: When the share of 9 SPDR sectors above their 20 day SMA rises to 0.7 or more after being 0.3 or less within the last 15 sessions, buy SPY at the close and hold 20 sessions. n 145, mean +72.4 bp after costs, t 1.92, haircut score 0.832, placebo p 0.519. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.52 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w46_vix_cyc_def_rotation: Each week's last close: if VIX is above its 252 session median, long XLP XLU XLV and short XLY XLI XLF for 5 sessions; else the reverse. n 8412, mean +0.1 bp after costs, t 0.04, haircut score 0.508, placebo p 0.268. Failed the harness gate: haircut score 0.51 below 0.85; halves +0.8 and -0.6 bp are not both positive; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w46_vix_rel_spike_spy: When VIX/SMA10(VIX)-1 at the close is above its trailing 504 session 90th percentile, buy SPY at the next open and sell at the close 3 sessions after the signal. n 372, mean +15.8 bp after costs, t 1.54, haircut score 0.779, placebo p 0.264. Failed the harness gate: haircut score 0.78 below 0.85; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w46_vol_managed_spy: Each month end close: weight = min(1.5, 0.15 / annualised 21 day realised vol of SPY); hold SPY at that weight to the next month end close. n 322, mean +80.2 bp after costs, t 3.7, haircut score 0.968, placebo p 0.529. Failed the harness gate: placebo p 0.53 above 0.1, random entries do about as well.

- 2026-11-21 (harness) w47_cmdty_season_frontrun: Each month end, long (short) DBA DBB DBE DBP for the next month if the ETF's return 10 months ago beat (trailed) the median of its last 12 monthly returns. n 904, mean +38.9 bp after costs, t 1.7, haircut score 0.802, placebo p 0.013. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-11-21 (harness) w47_fomc_day_usd_weak: Long AUDUSD and NZDUSD, short USDCAD from the close before each scheduled FOMC statement day to its close (1 session). n 402, mean -5.4 bp after costs, t -1.18, haircut score 0.278, placebo p 0.596. Failed the harness gate: haircut score 0.28 below 0.85; halves +1.0 and -11.9 bp are not both positive; placebo p 0.60 above 0.1, random entries do about as well.

- 2026-11-28 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10391, mean +0.5 bp after costs, t 1.82, haircut score 0.818, placebo p 0.634. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.63 above 0.1, random entries do about as well.

- 2026-11-28 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 302, mean +20.9 bp after costs, t 2.74, haircut score 0.915, placebo p 0.143. Failed the harness gate: placebo p 0.14 above 0.1, random entries do about as well.

- 2026-11-28 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2784, mean +55.3 bp after costs, t 2.68, haircut score 0.91, placebo p 0.329. Failed the harness gate: placebo p 0.33 above 0.1, random entries do about as well.

- 2026-11-28 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3256, mean -0.1 bp after costs, t -0.14, haircut score 0.471, placebo p 0.84. Failed the harness gate: haircut score 0.47 below 0.85; halves -0.3 and +0.2 bp are not both positive; placebo p 0.84 above 0.1, random entries do about as well.

- 2026-11-28 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.001. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-11-28 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10384, mean +0.7 bp after costs, t 2.9, haircut score 0.927, placebo p 0.162. Failed the harness gate: placebo p 0.16 above 0.1, random entries do about as well.

- 2026-11-28 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 394, mean -8.7 bp after costs, t -1.43, haircut score 0.237, placebo p 0.97. Failed the harness gate: haircut score 0.24 below 0.85; halves -7.2 and -10.2 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-11-28 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3488, mean +10.4 bp after costs, t 2.35, haircut score 0.88, placebo p 0.28. Failed the harness gate: placebo p 0.28 above 0.1, random entries do about as well.

- 2026-11-28 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 119, mean +43.9 bp after costs, t 1.95, haircut score 0.835, placebo p 0.003. Failed the harness gate: haircut score 0.83 below 0.85.

- 2026-11-28 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.291. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-11-28 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 644, mean -9.3 bp after costs, t -1.33, haircut score 0.253, placebo p 0.972. Failed the harness gate: haircut score 0.25 below 0.85; halves -16.6 and -2.0 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-11-28 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 318, mean -11.6 bp after costs, t -1.61, haircut score 0.211, placebo p 0.882. Failed the harness gate: haircut score 0.21 below 0.85; halves -10.4 and -12.8 bp are not both positive; placebo p 0.88 above 0.1, random entries do about as well.

- 2026-11-28 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 318, mean +3.5 bp after costs, t 0.23, haircut score 0.545, placebo p 0.283. Failed the harness gate: haircut score 0.55 below 0.85; halves +11.4 and -4.5 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-11-28 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1033, mean +47.3 bp after costs, t 1.14, haircut score 0.715, placebo p 0.938. Failed the harness gate: haircut score 0.72 below 0.85; halves +174.3 and -79.4 bp are not both positive; placebo p 0.94 above 0.1, random entries do about as well.

- 2026-11-28 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2073, mean -17.8 bp after costs, t -0.26, haircut score 0.447, placebo p 0.956. Failed the harness gate: haircut score 0.45 below 0.85; halves +85.5 and -121.1 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-11-28 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2073, mean -312.5 bp after costs, t -5.55, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -335.1 and -289.9 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-28 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.272. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-11-28 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.589. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.59 above 0.1, random entries do about as well.

- 2026-11-28 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 963, mean +1.1 bp after costs, t 0.09, haircut score 0.518, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.3 and +9.5 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-11-28 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 287, mean +12.5 bp after costs, t 0.59, haircut score 0.615, placebo p 0.144. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.9 bp are not both positive; placebo p 0.14 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 273, mean +23.6 bp after costs, t 0.97, haircut score 0.685, placebo p 0.113. Failed the harness gate: haircut score 0.69 below 0.85; halves +58.7 and -11.3 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 237, mean +1.1 bp after costs, t 0.3, haircut score 0.559, placebo p 0.241. Failed the harness gate: haircut score 0.56 below 0.85; halves -5.8 and +7.8 bp are not both positive; placebo p 0.24 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 178, mean +128.8 bp after costs, t 3.62, haircut score 0.965, placebo p 0.129. Failed the harness gate: placebo p 0.13 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.489. Failed the harness gate: placebo p 0.49 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1566, mean -7.9 bp after costs, t -1.2, haircut score 0.274, placebo p 0.731. Failed the harness gate: haircut score 0.27 below 0.85; halves +2.3 and -18.0 bp are not both positive; placebo p 0.73 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1926, mean -3.5 bp after costs, t -0.31, haircut score 0.438, placebo p 0.436. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.0 and -5.1 bp are not both positive; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3432, mean +1.0 bp after costs, t 0.72, haircut score 0.641, placebo p 0.011. Failed the harness gate: haircut score 0.64 below 0.85; halves +2.6 and -0.6 bp are not both positive.

- 2026-11-28 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1278, mean +33.3 bp after costs, t 1.19, haircut score 0.725, placebo p 0.418. Failed the harness gate: haircut score 0.72 below 0.85; placebo p 0.42 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2652, mean +22.4 bp after costs, t 1.05, haircut score 0.701, placebo p 0.069. Failed the harness gate: haircut score 0.70 below 0.85.

- 2026-11-28 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2632, mean +15.8 bp after costs, t 1.12, haircut score 0.713, placebo p 0.058. Failed the harness gate: haircut score 0.71 below 0.85.

- 2026-11-28 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 407, mean +58.1 bp after costs, t 3.72, haircut score 0.968, placebo p 0.175. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 821, mean -2.1 bp after costs, t -0.89, haircut score 0.329, placebo p 0.504. Failed the harness gate: haircut score 0.33 below 0.85; halves +2.1 and -6.3 bp are not both positive; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2824, mean -3.6 bp after costs, t -0.3, haircut score 0.44, placebo p 0.52. Failed the harness gate: haircut score 0.44 below 0.85; halves +2.1 and -9.3 bp are not both positive; placebo p 0.52 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.298. Failed the harness gate: placebo p 0.30 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1284, mean -2.6 bp after costs, t -0.44, haircut score 0.413, placebo p 0.197. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.8 and -7.1 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.655. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1650, mean -20.4 bp after costs, t -2.26, haircut score 0.13, placebo p 0.905. Failed the harness gate: haircut score 0.13 below 0.85; halves -17.5 and -23.4 bp are not both positive; placebo p 0.91 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w45_cmdty_skew_xs: At each month end close rank commodity ETFs by 252 day skewness of daily returns; long the 3 lowest and short the 3 highest to the next month end. n 1278, mean +37.1 bp after costs, t 1.5, haircut score 0.773, placebo p 0.424. Failed the harness gate: haircut score 0.77 below 0.85; placebo p 0.42 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w45_cmdty_weekly_tsmom: Each week's last close, for 15 commodity ETFs: long if the last 5 session return is positive, short if negative, hold 5 sessions. n 13148, mean -0.5 bp after costs, t -0.09, haircut score 0.482, placebo p 0.091. Failed the harness gate: haircut score 0.48 below 0.85; halves +2.2 and -3.2 bp are not both positive.

- 2026-11-28 (harness) w45_copper_gold_tlt: At the close, if log(HG=F/GC=F) rose over 5 sessions short TLT for 3 sessions, if it fell long TLT for 3 sessions; non overlapping. n 2004, mean -0.6 bp after costs, t -0.19, haircut score 0.463, placebo p 0.319. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.4 and -3.7 bp are not both positive; placebo p 0.32 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w45_oil_lag_spy: At each month end close: if CL=F fell over the month, long SPY to the next month end; if it rose, short SPY to the next month end. n 310, mean +5.2 bp after costs, t 0.21, haircut score 0.542, placebo p 0.231. Failed the harness gate: haircut score 0.54 below 0.85; halves -11.7 and +22.2 bp are not both positive; placebo p 0.23 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w45_utilities_lead: Each week's last close: if XLU's 20 session return beat SPY's, long XLU and short SPY for 5 sessions; else long SPY and short XLU. n 2804, mean -1.5 bp after costs, t -0.49, haircut score 0.402, placebo p 0.476. Failed the harness gate: haircut score 0.40 below 0.85; halves +2.3 and -5.4 bp are not both positive; placebo p 0.48 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w46_sector_breadth_thrust: When the share of 9 SPDR sectors above their 20 day SMA rises to 0.7 or more after being 0.3 or less within the last 15 sessions, buy SPY at the close and hold 20 sessions. n 145, mean +71.7 bp after costs, t 1.9, haircut score 0.83, placebo p 0.516. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.52 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w46_vix_cyc_def_rotation: Each week's last close: if VIX is above its 252 session median, long XLP XLU XLV and short XLY XLI XLF for 5 sessions; else the reverse. n 8412, mean +0.1 bp after costs, t 0.04, haircut score 0.508, placebo p 0.261. Failed the harness gate: haircut score 0.51 below 0.85; halves +0.8 and -0.6 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w46_vix_rel_spike_spy: When VIX/SMA10(VIX)-1 at the close is above its trailing 504 session 90th percentile, buy SPY at the next open and sell at the close 3 sessions after the signal. n 373, mean +15.5 bp after costs, t 1.5, haircut score 0.774, placebo p 0.27. Failed the harness gate: haircut score 0.77 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w46_vol_managed_spy: Each month end close: weight = min(1.5, 0.15 / annualised 21 day realised vol of SPY); hold SPY at that weight to the next month end close. n 322, mean +82.2 bp after costs, t 3.84, haircut score 0.973, placebo p 0.508. Failed the harness gate: placebo p 0.51 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w47_cmdty_season_frontrun: Each month end, long (short) DBA DBB DBE DBP for the next month if the ETF's return 10 months ago beat (trailed) the median of its last 12 monthly returns. n 904, mean +39.3 bp after costs, t 1.72, haircut score 0.804, placebo p 0.009. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-11-28 (harness) w47_fomc_day_usd_weak: Long AUDUSD and NZDUSD, short USDCAD from the close before each scheduled FOMC statement day to its close (1 session). n 402, mean -5.4 bp after costs, t -1.18, haircut score 0.278, placebo p 0.621. Failed the harness gate: haircut score 0.28 below 0.85; halves +1.0 and -11.9 bp are not both positive; placebo p 0.62 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w48_country_spy_spread_rev: EWJ or FXI daily return minus SPY's below -1.0% at the close: long the ETF and short SPY at that close, exit at the close 3 sessions later. n 2452, mean -1.1 bp after costs, t -0.31, haircut score 0.438, placebo p 0.155. Failed the harness gate: haircut score 0.44 below 0.85; halves +7.4 and -9.6 bp are not both positive; placebo p 0.15 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w48_inflation_regime_gld_ief: Month end: if US CPI YoY rose two months running and GLD rose last month hold GLD a month; if it fell two months running and IEF rose last month hold IEF a month; else flat. n 132, mean +63.6 bp after costs, t 1.66, haircut score 0.796, placebo p 0.435. Failed the harness gate: haircut score 0.80 below 0.85; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-11-28 (harness) w48_payday_spy: Long SPY from the close of the last session on or before the 15th of each month to the close of the next session (1 day). n 395, mean +11.4 bp after costs, t 1.83, haircut score 0.82, placebo p 0.07. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-12-01 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10399, mean +0.5 bp after costs, t 1.82, haircut score 0.818, placebo p 0.644. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.64 above 0.1, random entries do about as well.

- 2026-12-01 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 302, mean +20.9 bp after costs, t 2.75, haircut score 0.916, placebo p 0.13. Failed the harness gate: placebo p 0.13 above 0.1, random entries do about as well.

- 2026-12-01 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2784, mean +55.3 bp after costs, t 2.68, haircut score 0.91, placebo p 0.327. Failed the harness gate: placebo p 0.33 above 0.1, random entries do about as well.

- 2026-12-01 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3258, mean -0.1 bp after costs, t -0.14, haircut score 0.472, placebo p 0.851. Failed the harness gate: haircut score 0.47 below 0.85; halves -0.3 and +0.2 bp are not both positive; placebo p 0.85 above 0.1, random entries do about as well.

- 2026-12-01 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 44, mean +174.3 bp after costs, t 1.87, haircut score 0.825, placebo p 0.0. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-12-01 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10392, mean +0.7 bp after costs, t 2.91, haircut score 0.927, placebo p 0.16. Failed the harness gate: placebo p 0.16 above 0.1, random entries do about as well.

- 2026-12-01 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 394, mean -8.7 bp after costs, t -1.43, haircut score 0.237, placebo p 0.977. Failed the harness gate: haircut score 0.24 below 0.85; halves -7.2 and -10.2 bp are not both positive; placebo p 0.98 above 0.1, random entries do about as well.

- 2026-12-01 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3489, mean +10.5 bp after costs, t 2.37, haircut score 0.882, placebo p 0.271. Failed the harness gate: placebo p 0.27 above 0.1, random entries do about as well.

- 2026-12-01 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 119, mean +43.9 bp after costs, t 1.95, haircut score 0.835, placebo p 0.004. Failed the harness gate: haircut score 0.83 below 0.85.

- 2026-12-01 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.304. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.30 above 0.1, random entries do about as well.

- 2026-12-01 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 644, mean -9.3 bp after costs, t -1.33, haircut score 0.253, placebo p 0.972. Failed the harness gate: haircut score 0.25 below 0.85; halves -16.6 and -2.0 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-12-01 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 318, mean -11.6 bp after costs, t -1.61, haircut score 0.211, placebo p 0.885. Failed the harness gate: haircut score 0.21 below 0.85; halves -10.4 and -12.8 bp are not both positive; placebo p 0.89 above 0.1, random entries do about as well.

- 2026-12-01 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 318, mean +3.5 bp after costs, t 0.23, haircut score 0.545, placebo p 0.293. Failed the harness gate: haircut score 0.55 below 0.85; halves +11.4 and -4.5 bp are not both positive; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-12-01 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1033, mean +47.4 bp after costs, t 1.14, haircut score 0.715, placebo p 0.934. Failed the harness gate: haircut score 0.72 below 0.85; halves +174.3 and -79.3 bp are not both positive; placebo p 0.93 above 0.1, random entries do about as well.

- 2026-12-01 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2073, mean -17.7 bp after costs, t -0.26, haircut score 0.448, placebo p 0.957. Failed the harness gate: haircut score 0.45 below 0.85; halves +85.6 and -121.0 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-12-01 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2073, mean -312.4 bp after costs, t -5.55, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -335.1 and -289.8 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-12-01 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.273. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-12-01 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.578. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.58 above 0.1, random entries do about as well.

- 2026-12-01 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 963, mean +1.1 bp after costs, t 0.09, haircut score 0.518, placebo p 1.0. Failed the harness gate: haircut score 0.52 below 0.85; halves -7.3 and +9.5 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-12-01 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 287, mean +12.6 bp after costs, t 0.6, haircut score 0.618, placebo p 0.129. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.0 and -11.6 bp are not both positive; placebo p 0.13 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 273, mean +23.6 bp after costs, t 0.97, haircut score 0.685, placebo p 0.111. Failed the harness gate: haircut score 0.69 below 0.85; halves +58.7 and -11.3 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 237, mean +1.1 bp after costs, t 0.3, haircut score 0.559, placebo p 0.241. Failed the harness gate: haircut score 0.56 below 0.85; halves -5.8 and +7.8 bp are not both positive; placebo p 0.24 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 178, mean +128.8 bp after costs, t 3.62, haircut score 0.965, placebo p 0.133. Failed the harness gate: placebo p 0.13 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.49. Failed the harness gate: placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1572, mean -8.2 bp after costs, t -1.26, haircut score 0.265, placebo p 0.739. Failed the harness gate: haircut score 0.26 below 0.85; halves +2.1 and -18.6 bp are not both positive; placebo p 0.74 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1926, mean -3.5 bp after costs, t -0.31, haircut score 0.438, placebo p 0.427. Failed the harness gate: haircut score 0.44 below 0.85; halves -2.0 and -5.1 bp are not both positive; placebo p 0.43 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3432, mean +1.0 bp after costs, t 0.72, haircut score 0.641, placebo p 0.013. Failed the harness gate: haircut score 0.64 below 0.85; halves +2.6 and -0.6 bp are not both positive.

- 2026-12-01 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1278, mean +33.6 bp after costs, t 1.21, haircut score 0.727, placebo p 0.416. Failed the harness gate: haircut score 0.73 below 0.85; placebo p 0.42 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2658, mean +22.1 bp after costs, t 1.04, haircut score 0.699, placebo p 0.074. Failed the harness gate: haircut score 0.70 below 0.85.

- 2026-12-01 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2632, mean +15.9 bp after costs, t 1.14, haircut score 0.715, placebo p 0.051. Failed the harness gate: haircut score 0.71 below 0.85.

- 2026-12-01 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 407, mean +58.1 bp after costs, t 3.72, haircut score 0.968, placebo p 0.177. Failed the harness gate: placebo p 0.18 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 821, mean -2.1 bp after costs, t -0.89, haircut score 0.329, placebo p 0.501. Failed the harness gate: haircut score 0.33 below 0.85; halves +2.1 and -6.3 bp are not both positive; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2824, mean -3.2 bp after costs, t -0.27, haircut score 0.447, placebo p 0.494. Failed the harness gate: haircut score 0.45 below 0.85; halves +2.1 and -8.4 bp are not both positive; placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.293. Failed the harness gate: placebo p 0.29 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1290, mean -2.8 bp after costs, t -0.47, haircut score 0.407, placebo p 0.199. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.1 and -6.8 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.667. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.67 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1650, mean -20.3 bp after costs, t -2.24, haircut score 0.131, placebo p 0.901. Failed the harness gate: haircut score 0.13 below 0.85; halves -17.5 and -23.2 bp are not both positive; placebo p 0.90 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w45_cmdty_skew_xs: At each month end close rank commodity ETFs by 252 day skewness of daily returns; long the 3 lowest and short the 3 highest to the next month end. n 1278, mean +37.0 bp after costs, t 1.49, haircut score 0.772, placebo p 0.416. Failed the harness gate: haircut score 0.77 below 0.85; placebo p 0.42 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w45_cmdty_weekly_tsmom: Each week's last close, for 15 commodity ETFs: long if the last 5 session return is positive, short if negative, hold 5 sessions. n 13163, mean -0.7 bp after costs, t -0.14, haircut score 0.473, placebo p 0.111. Failed the harness gate: haircut score 0.47 below 0.85; halves +2.3 and -3.7 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w45_copper_gold_tlt: At the close, if log(HG=F/GC=F) rose over 5 sessions short TLT for 3 sessions, if it fell long TLT for 3 sessions; non overlapping. n 2004, mean -0.6 bp after costs, t -0.19, haircut score 0.463, placebo p 0.319. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.4 and -3.7 bp are not both positive; placebo p 0.32 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w45_oil_lag_spy: At each month end close: if CL=F fell over the month, long SPY to the next month end; if it rose, short SPY to the next month end. n 310, mean +5.0 bp after costs, t 0.2, haircut score 0.54, placebo p 0.234. Failed the harness gate: haircut score 0.54 below 0.85; halves -11.7 and +21.8 bp are not both positive; placebo p 0.23 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w45_utilities_lead: Each week's last close: if XLU's 20 session return beat SPY's, long XLU and short SPY for 5 sessions; else long SPY and short XLU. n 2806, mean -1.7 bp after costs, t -0.54, haircut score 0.393, placebo p 0.49. Failed the harness gate: haircut score 0.39 below 0.85; halves +2.2 and -5.5 bp are not both positive; placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w46_sector_breadth_thrust: When the share of 9 SPDR sectors above their 20 day SMA rises to 0.7 or more after being 0.3 or less within the last 15 sessions, buy SPY at the close and hold 20 sessions. n 145, mean +71.7 bp after costs, t 1.9, haircut score 0.83, placebo p 0.513. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.51 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w46_vix_cyc_def_rotation: Each week's last close: if VIX is above its 252 session median, long XLP XLU XLV and short XLY XLI XLF for 5 sessions; else the reverse. n 8418, mean -0.0 bp after costs, t -0.01, haircut score 0.497, placebo p 0.278. Failed the harness gate: haircut score 0.50 below 0.85; halves +0.9 and -1.0 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w46_vix_rel_spike_spy: When VIX/SMA10(VIX)-1 at the close is above its trailing 504 session 90th percentile, buy SPY at the next open and sell at the close 3 sessions after the signal. n 373, mean +15.5 bp after costs, t 1.5, haircut score 0.774, placebo p 0.268. Failed the harness gate: haircut score 0.77 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w46_vol_managed_spy: Each month end close: weight = min(1.5, 0.15 / annualised 21 day realised vol of SPY); hold SPY at that weight to the next month end close. n 322, mean +82.5 bp after costs, t 3.85, haircut score 0.973, placebo p 0.505. Failed the harness gate: placebo p 0.51 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w47_cmdty_season_frontrun: Each month end, long (short) DBA DBB DBE DBP for the next month if the ETF's return 10 months ago beat (trailed) the median of its last 12 monthly returns. n 904, mean +39.3 bp after costs, t 1.72, haircut score 0.805, placebo p 0.011. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-12-01 (harness) w47_fomc_day_usd_weak: Long AUDUSD and NZDUSD, short USDCAD from the close before each scheduled FOMC statement day to its close (1 session). n 402, mean -5.4 bp after costs, t -1.18, haircut score 0.278, placebo p 0.617. Failed the harness gate: haircut score 0.28 below 0.85; halves +1.0 and -11.9 bp are not both positive; placebo p 0.62 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w48_country_spy_spread_rev: EWJ or FXI daily return minus SPY's below -1.0% at the close: long the ETF and short SPY at that close, exit at the close 3 sessions later. n 2452, mean -1.1 bp after costs, t -0.31, haircut score 0.438, placebo p 0.157. Failed the harness gate: haircut score 0.44 below 0.85; halves +7.4 and -9.6 bp are not both positive; placebo p 0.16 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w48_inflation_regime_gld_ief: Month end: if US CPI YoY rose two months running and GLD rose last month hold GLD a month; if it fell two months running and IEF rose last month hold IEF a month; else flat. n 132, mean +63.6 bp after costs, t 1.66, haircut score 0.796, placebo p 0.424. Failed the harness gate: haircut score 0.80 below 0.85; placebo p 0.42 above 0.1, random entries do about as well.

- 2026-12-01 (harness) w48_payday_spy: Long SPY from the close of the last session on or before the 15th of each month to the close of the next session (1 day). n 395, mean +11.4 bp after costs, t 1.83, haircut score 0.82, placebo p 0.067. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-12-05 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10399, mean +0.5 bp after costs, t 1.83, haircut score 0.82, placebo p 0.651. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.65 above 0.1, random entries do about as well.

- 2026-12-05 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 302, mean +21.2 bp after costs, t 2.8, haircut score 0.919, placebo p 0.127. Failed the harness gate: placebo p 0.13 above 0.1, random entries do about as well.

- 2026-12-05 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2796, mean +55.5 bp after costs, t 2.7, haircut score 0.912, placebo p 0.32. Failed the harness gate: placebo p 0.32 above 0.1, random entries do about as well.

- 2026-12-05 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3258, mean -0.1 bp after costs, t -0.13, haircut score 0.475, placebo p 0.839. Failed the harness gate: haircut score 0.47 below 0.85; halves -0.3 and +0.2 bp are not both positive; placebo p 0.84 above 0.1, random entries do about as well.

- 2026-12-05 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 45, mean +150.5 bp after costs, t 1.62, haircut score 0.791, placebo p 0.003. Failed the harness gate: haircut score 0.79 below 0.85.

- 2026-12-05 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10392, mean +0.7 bp after costs, t 2.92, haircut score 0.928, placebo p 0.171. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-12-05 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 394, mean -8.7 bp after costs, t -1.43, haircut score 0.237, placebo p 0.973. Failed the harness gate: haircut score 0.24 below 0.85; halves -7.2 and -10.2 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-12-05 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3493, mean +10.5 bp after costs, t 2.38, haircut score 0.883, placebo p 0.286. Failed the harness gate: placebo p 0.29 above 0.1, random entries do about as well.

- 2026-12-05 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 119, mean +43.9 bp after costs, t 1.95, haircut score 0.835, placebo p 0.004. Failed the harness gate: haircut score 0.83 below 0.85.

- 2026-12-05 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.286. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.29 above 0.1, random entries do about as well.

- 2026-12-05 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 644, mean -9.3 bp after costs, t -1.33, haircut score 0.253, placebo p 0.977. Failed the harness gate: haircut score 0.25 below 0.85; halves -16.6 and -2.0 bp are not both positive; placebo p 0.98 above 0.1, random entries do about as well.

- 2026-12-05 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 318, mean -11.6 bp after costs, t -1.61, haircut score 0.211, placebo p 0.885. Failed the harness gate: haircut score 0.21 below 0.85; halves -10.4 and -12.8 bp are not both positive; placebo p 0.89 above 0.1, random entries do about as well.

- 2026-12-05 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 318, mean +3.5 bp after costs, t 0.23, haircut score 0.545, placebo p 0.285. Failed the harness gate: haircut score 0.55 below 0.85; halves +11.4 and -4.5 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-12-05 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1033, mean +47.5 bp after costs, t 1.14, haircut score 0.716, placebo p 0.933. Failed the harness gate: haircut score 0.72 below 0.85; halves +174.4 and -79.3 bp are not both positive; placebo p 0.93 above 0.1, random entries do about as well.

- 2026-12-05 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2069, mean -22.5 bp after costs, t -0.33, haircut score 0.434, placebo p 0.968. Failed the harness gate: haircut score 0.43 below 0.85; halves +85.6 and -130.5 bp are not both positive; placebo p 0.97 above 0.1, random entries do about as well.

- 2026-12-05 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2069, mean -311.6 bp after costs, t -5.55, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -333.9 and -289.2 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-12-05 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.271. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-12-05 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.592. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.59 above 0.1, random entries do about as well.

- 2026-12-05 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 966, mean -1.0 bp after costs, t -0.08, haircut score 0.484, placebo p 1.0. Failed the harness gate: haircut score 0.48 below 0.85; halves -7.2 and +5.2 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-12-05 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 288, mean +12.9 bp after costs, t 0.62, haircut score 0.621, placebo p 0.132. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.6 and -11.8 bp are not both positive; placebo p 0.13 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 273, mean +23.6 bp after costs, t 0.97, haircut score 0.685, placebo p 0.106. Failed the harness gate: haircut score 0.69 below 0.85; halves +58.7 and -11.3 bp are not both positive; placebo p 0.11 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 237, mean +1.1 bp after costs, t 0.3, haircut score 0.559, placebo p 0.236. Failed the harness gate: haircut score 0.56 below 0.85; halves -5.8 and +7.8 bp are not both positive; placebo p 0.24 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 179, mean +126.8 bp after costs, t 3.58, haircut score 0.963, placebo p 0.153. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.484. Failed the harness gate: placebo p 0.48 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1572, mean -8.2 bp after costs, t -1.26, haircut score 0.265, placebo p 0.751. Failed the harness gate: haircut score 0.26 below 0.85; halves +2.1 and -18.6 bp are not both positive; placebo p 0.75 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1932, mean -4.3 bp after costs, t -0.39, haircut score 0.424, placebo p 0.457. Failed the harness gate: haircut score 0.42 below 0.85; halves -2.5 and -6.2 bp are not both positive; placebo p 0.46 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3444, mean +1.2 bp after costs, t 0.88, haircut score 0.67, placebo p 0.006. Failed the harness gate: haircut score 0.67 below 0.85; halves +2.6 and -0.1 bp are not both positive.

- 2026-12-05 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1284, mean +32.1 bp after costs, t 1.16, haircut score 0.719, placebo p 0.442. Failed the harness gate: haircut score 0.72 below 0.85; placebo p 0.44 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2658, mean +22.1 bp after costs, t 1.04, haircut score 0.699, placebo p 0.081. Failed the harness gate: haircut score 0.70 below 0.85.

- 2026-12-05 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2640, mean +15.8 bp after costs, t 1.13, haircut score 0.714, placebo p 0.053. Failed the harness gate: haircut score 0.71 below 0.85.

- 2026-12-05 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 407, mean +58.1 bp after costs, t 3.72, haircut score 0.968, placebo p 0.172. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 822, mean -2.1 bp after costs, t -0.9, haircut score 0.326, placebo p 0.494. Failed the harness gate: haircut score 0.33 below 0.85; halves +1.9 and -6.2 bp are not both positive; placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2832, mean -3.2 bp after costs, t -0.27, haircut score 0.446, placebo p 0.496. Failed the harness gate: haircut score 0.45 below 0.85; halves +2.0 and -8.5 bp are not both positive; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.312. Failed the harness gate: placebo p 0.31 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1290, mean -2.8 bp after costs, t -0.47, haircut score 0.407, placebo p 0.199. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.1 and -6.8 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.651. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.65 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1656, mean -20.1 bp after costs, t -2.22, haircut score 0.133, placebo p 0.905. Failed the harness gate: haircut score 0.13 below 0.85; halves -18.7 and -21.5 bp are not both positive; placebo p 0.91 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w45_cmdty_skew_xs: At each month end close rank commodity ETFs by 252 day skewness of daily returns; long the 3 lowest and short the 3 highest to the next month end. n 1284, mean +38.1 bp after costs, t 1.54, haircut score 0.78, placebo p 0.397. Failed the harness gate: haircut score 0.78 below 0.85; placebo p 0.40 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w45_cmdty_weekly_tsmom: Each week's last close, for 15 commodity ETFs: long if the last 5 session return is positive, short if negative, hold 5 sessions. n 13178, mean -1.0 bp after costs, t -0.19, haircut score 0.462, placebo p 0.121. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.1 and -4.1 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w45_copper_gold_tlt: At the close, if log(HG=F/GC=F) rose over 5 sessions short TLT for 3 sessions, if it fell long TLT for 3 sessions; non overlapping. n 2005, mean -0.7 bp after costs, t -0.21, haircut score 0.458, placebo p 0.331. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.4 and -3.8 bp are not both positive; placebo p 0.33 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w45_oil_lag_spy: At each month end close: if CL=F fell over the month, long SPY to the next month end; if it rose, short SPY to the next month end. n 311, mean +4.8 bp after costs, t 0.19, haircut score 0.538, placebo p 0.247. Failed the harness gate: haircut score 0.54 below 0.85; halves -11.7 and +21.2 bp are not both positive; placebo p 0.25 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w45_utilities_lead: Each week's last close: if XLU's 20 session return beat SPY's, long XLU and short SPY for 5 sessions; else long SPY and short XLU. n 2808, mean -1.6 bp after costs, t -0.53, haircut score 0.396, placebo p 0.461. Failed the harness gate: haircut score 0.40 below 0.85; halves +2.4 and -5.6 bp are not both positive; placebo p 0.46 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w46_sector_breadth_thrust: When the share of 9 SPDR sectors above their 20 day SMA rises to 0.7 or more after being 0.3 or less within the last 15 sessions, buy SPY at the close and hold 20 sessions. n 145, mean +72.4 bp after costs, t 1.92, haircut score 0.832, placebo p 0.499. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w46_vix_cyc_def_rotation: Each week's last close: if VIX is above its 252 session median, long XLP XLU XLV and short XLY XLI XLF for 5 sessions; else the reverse. n 8424, mean -0.0 bp after costs, t -0.01, haircut score 0.498, placebo p 0.271. Failed the harness gate: haircut score 0.50 below 0.85; halves +0.7 and -0.8 bp are not both positive; placebo p 0.27 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w46_vix_rel_spike_spy: When VIX/SMA10(VIX)-1 at the close is above its trailing 504 session 90th percentile, buy SPY at the next open and sell at the close 3 sessions after the signal. n 373, mean +15.5 bp after costs, t 1.5, haircut score 0.774, placebo p 0.284. Failed the harness gate: haircut score 0.77 below 0.85; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w46_vol_managed_spy: Each month end close: weight = min(1.5, 0.15 / annualised 21 day realised vol of SPY); hold SPY at that weight to the next month end close. n 323, mean +82.1 bp after costs, t 3.85, haircut score 0.973, placebo p 0.499. Failed the harness gate: placebo p 0.50 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w47_cmdty_season_frontrun: Each month end, long (short) DBA DBB DBE DBP for the next month if the ETF's return 10 months ago beat (trailed) the median of its last 12 monthly returns. n 908, mean +39.9 bp after costs, t 1.75, haircut score 0.809, placebo p 0.011. Failed the harness gate: haircut score 0.81 below 0.85.

- 2026-12-05 (harness) w47_fomc_day_usd_weak: Long AUDUSD and NZDUSD, short USDCAD from the close before each scheduled FOMC statement day to its close (1 session). n 402, mean -5.4 bp after costs, t -1.18, haircut score 0.278, placebo p 0.614. Failed the harness gate: haircut score 0.28 below 0.85; halves +1.0 and -11.9 bp are not both positive; placebo p 0.61 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w48_country_spy_spread_rev: EWJ or FXI daily return minus SPY's below -1.0% at the close: long the ETF and short SPY at that close, exit at the close 3 sessions later. n 2454, mean -1.2 bp after costs, t -0.34, haircut score 0.432, placebo p 0.172. Failed the harness gate: haircut score 0.43 below 0.85; halves +7.3 and -9.7 bp are not both positive; placebo p 0.17 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w48_inflation_regime_gld_ief: Month end: if US CPI YoY rose two months running and GLD rose last month hold GLD a month; if it fell two months running and IEF rose last month hold IEF a month; else flat. n 132, mean +63.6 bp after costs, t 1.66, haircut score 0.796, placebo p 0.428. Failed the harness gate: haircut score 0.80 below 0.85; placebo p 0.43 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w48_payday_spy: Long SPY from the close of the last session on or before the 15th of each month to the close of the next session (1 day). n 395, mean +11.4 bp after costs, t 1.83, haircut score 0.82, placebo p 0.078. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-12-05 (harness) w42_btc_10d_extreme: BTC-USD closes at its 10 day high or its 10 day low (including today): long from that close to the next close (1 day); flat otherwise. n 1472, mean +23.8 bp after costs, t 2.57, haircut score 0.9, placebo p 0.002. Failed the harness gate: halves +48.7 and -1.2 bp are not both positive.

- 2026-12-05 (harness) w49_ctry_overnight: Every session buy 10 country ETFs (EWJ EWG EWU EWC EWA EWZ EWY EWT FXI EEM) at the close and sell at the next open. n 55150, mean -1.6 bp after costs, t -1.16, haircut score 0.28, placebo p 0.5. Failed the harness gate: haircut score 0.28 below 0.85; halves -1.5 and -1.7 bp are not both positive; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w49_em_us_spread_trend: Month end: if EEM/SPY is above the mean of its last 6 month end values, long EEM and short SPY to the next month end; else long SPY and short EEM. n 548, mean +15.6 bp after costs, t 1.28, haircut score 0.739, placebo p 0.211. Failed the harness gate: haircut score 0.74 below 0.85; placebo p 0.21 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w49_lumber_gold_spy_ief: Each week's last close: if WOOD (lumber proxy) beat GLD over 65 sessions, hold SPY for 5 sessions; else hold IEF for 5 sessions. n 935, mean +17.2 bp after costs, t 3.39, haircut score 0.955, placebo p 0.361. Failed the harness gate: placebo p 0.36 above 0.1, random entries do about as well.

- 2026-12-05 (harness) w49_opex_week_spy: Long SPY from the close of the Friday one week before the monthly third Friday to the close of the third Friday (OPEX week, about 5 sessions). n 395, mean +16.8 bp after costs, t 1.35, haircut score 0.75, placebo p 0.638. Failed the harness gate: haircut score 0.75 below 0.85; placebo p 0.64 above 0.1, random entries do about as well.

- 2026-12-10 (Claude) NQ 5 minute momentum map (run_nq_momentum_map.py, spec c9c13893): 8,879 impulse bars 2016 to 2026; 2:1 follow wins 34.4% vs 33.3% coin flip, PF 0.93 after MNQ costs; fade worse; add at first target 35.7% vs 34.1%. No condition (time, news, VIX, stretch, VWAP, gap, first impulse) positive in both halves. Do not chase past 1 daily ATR from the open or in the 30 min after 10:00/14:00 releases. desk/NQ-MOMENTUM-MAP.md.
- 2026-12-10 (Claude) NQ 5 minute swing structure (run_nq_structure_tests.py, spec dbbb1a12): heavy move 50% pullback, break and retest (with and without heavy move), structure pullback to the last bottom/top, double top/bottom rejection, failed heavy move fade; each plain and same side (day direction and VWAP). 12 of 12 fail; none beats random entries with the same times and stops; Holm p 1.0. desk/NQ-STRUCTURE-TESTS.md.

- 2026-12-12 (harness) bk_carver_ewmac: Eight futures, weekly Friday close to Friday close: position = capped forecast / 10, where forecast is the average of EWMAC(8,32),(16,64),(32,128),(64,256) each divided by price volatility and scaled; sized at 10 pct vol / 8 markets. n 10407, mean +0.5 bp after costs, t 1.84, haircut score 0.821, placebo p 0.615. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.61 above 0.1, random entries do about as well.

- 2026-12-12 (harness) bk_chan_pairs_gld_gdx: GLD vs GDX: spread = log GLD minus beta x log GDX (beta from 252 day OLS, refit daily); z score over a lookback equal to the spread half life (clipped 10 to 60); enter both legs at the close when |z| > 2, exit when |z| < 0.5, stop at |z| > 4 or after 3 half lives. n 302, mean +21.5 bp after costs, t 2.87, haircut score 0.924, placebo p 0.117. Failed the harness gate: placebo p 0.12 above 0.1, random entries do about as well.

- 2026-12-12 (harness) bk_clenow_sotm: Monthly: if SPY is above its 200 day average, buy the 12 of 60 large caps with the best 90 day exponential regression slope x R squared (stock above its 100 day average, no daily move over 15 pct in 90 days), equal weight, hold to next month end; beta adjusted to SPY. n 2796, mean +55.5 bp after costs, t 2.7, haircut score 0.912, placebo p 0.306. Failed the harness gate: placebo p 0.31 above 0.1, random entries do about as well.

- 2026-12-12 (harness) bk_kaufman_er_trend: Eight futures, weekly Friday close to Friday close: long when the close is above KAMA(10,2,30), short when below, but only when the 20 day efficiency ratio is at least 0.30; sized at 10 pct vol / 8 markets. n 3260, mean -0.1 bp after costs, t -0.11, haircut score 0.478, placebo p 0.846. Failed the harness gate: haircut score 0.48 below 0.85; halves -0.3 and +0.2 bp are not both positive; placebo p 0.85 above 0.1, random entries do about as well.

- 2026-12-12 (harness) g_btc_drop10_bounce: BTC down 10% or more in a day (UTC): long the next day (close to close). n 46, mean +124.2 bp after costs, t 1.25, haircut score 0.734, placebo p 0.009. Failed the harness gate: haircut score 0.73 below 0.85.

- 2026-12-12 (harness) g_fut_trend: Eight futures, weekly Friday close to Friday close, long or short by the sign of the 12 minus 1 month return. n 10400, mean +0.7 bp after costs, t 2.89, haircut score 0.926, placebo p 0.171. Failed the harness gate: placebo p 0.17 above 0.1, random entries do about as well.

- 2026-12-12 (harness) g_opex_wed: Long SPY from Tuesday close to Wednesday close, the Wednesday two days before the monthly third Friday. n 394, mean -8.7 bp after costs, t -1.43, haircut score 0.237, placebo p 0.976. Failed the harness gate: haircut score 0.24 below 0.85; halves -7.2 and -10.2 bp are not both positive; placebo p 0.98 above 0.1, random entries do about as well.

- 2026-12-12 (harness) g_short_vol_gate: Hold SVXY the next day while VIX/VIX3M is below 1.00 (one trade per day). n 3497, mean +10.3 bp after costs, t 2.34, haircut score 0.879, placebo p 0.304. Failed the harness gate: placebo p 0.30 above 0.1, random entries do about as well.

- 2026-12-12 (harness) g_vix_jump_qqq: VIX up 20% or more in a day: long QQQ the next day (close to close). n 120, mean +44.6 bp after costs, t 1.99, haircut score 0.841, placebo p 0.002. Failed the harness gate: haircut score 0.84 below 0.85.

- 2026-12-12 (harness) gold_rates_shock: Long GLD for the next 20 days after the 30 year yield (^TYX) rose 25bp or more in 20 days (first signal, then no overlap). n 81, mean +118.4 bp after costs, t 2.01, haircut score 0.843, placebo p 0.281. Failed the harness gate: haircut score 0.84 below 0.85; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-12-12 (harness) opex_wed_oc: Long SPY and QQQ from the open to the close on the Wednesday of monthly OPEX week (third Friday minus 2 days). n 644, mean -9.3 bp after costs, t -1.33, haircut score 0.253, placebo p 0.98. Failed the harness gate: haircut score 0.25 below 0.85; halves -16.6 and -2.0 bp are not both positive; placebo p 0.98 above 0.1, random entries do about as well.

- 2026-12-12 (harness) payrolls_fade_es_1d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 1 trading day. n 319, mean -11.9 bp after costs, t -1.65, haircut score 0.205, placebo p 0.898. Failed the harness gate: haircut score 0.20 below 0.85; halves -10.4 and -13.3 bp are not both positive; placebo p 0.90 above 0.1, random entries do about as well.

- 2026-12-12 (harness) payrolls_fade_es_5d: Fade the NFP day direction on SPY: enter at the NFP day close against that day's move, hold 5 trading days. n 319, mean +2.5 bp after costs, t 0.16, haircut score 0.532, placebo p 0.315. Failed the harness gate: haircut score 0.53 below 0.85; halves +11.4 and -6.4 bp are not both positive; placebo p 0.31 above 0.1, random entries do about as well.

- 2026-12-12 (harness) pead_largecap_control: Large cap beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions (control). n 1034, mean +46.4 bp after costs, t 1.12, haircut score 0.711, placebo p 0.945. Failed the harness gate: haircut score 0.71 below 0.85; halves +177.4 and -84.7 bp are not both positive; placebo p 0.94 above 0.1, random entries do about as well.

- 2026-12-12 (harness) pead_smallmid: S&P 400/600 stock beats EPS consensus and closes its first post release session above the open: buy the next open, hold 60 sessions. n 2069, mean -22.5 bp after costs, t -0.33, haircut score 0.434, placebo p 0.965. Failed the harness gate: haircut score 0.43 below 0.85; halves +85.6 and -130.5 bp are not both positive; placebo p 0.96 above 0.1, random entries do about as well.

- 2026-12-12 (harness) pead_smallmid_stop: Same as pead_smallmid (EPS beat and up open to close reaction, buy next open, hold 60 sessions) but exit early if price falls 5% below entry. n 2069, mean -311.6 bp after costs, t -5.55, haircut score 0.003, placebo p 1.0. Failed the harness gate: haircut score 0.00 below 0.85; halves -334.0 and -289.2 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-12-12 (harness) qqq_after_30y_high_20d: Long QQQ for 20 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 33, mean +154.5 bp after costs, t 1.87, haircut score 0.825, placebo p 0.28. Failed the harness gate: haircut score 0.82 below 0.85; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-12-12 (harness) qqq_after_30y_high_5d: Long QQQ for 5 trading days after ^TYX closes at a new 1 year (252 day) high (first signal, then no overlap). n 59, mean +10.2 bp after costs, t 0.24, haircut score 0.548, placebo p 0.582. Failed the harness gate: haircut score 0.55 below 0.85; halves -1.6 and +21.5 bp are not both positive; placebo p 0.58 above 0.1, random entries do about as well.

- 2026-12-12 (harness) sector_mom_9m: At each month end buy the 3 SPDR sector ETFs with the best 9 month return, hold to next month end; ret is excess over the equal weight of the available sectors. n 966, mean -1.0 bp after costs, t -0.08, haircut score 0.484, placebo p 1.0. Failed the harness gate: haircut score 0.48 below 0.85; halves -7.2 and +5.2 bp are not both positive; placebo p 1.00 above 0.1, random entries do about as well.

- 2026-12-12 (harness) tlt_monthend: Long TLT from the close 3 trading days before month end to the month end close. n 288, mean +12.5 bp after costs, t 0.59, haircut score 0.616, placebo p 0.138. Failed the harness gate: haircut score 0.62 below 0.85; halves +37.6 and -12.6 bp are not both positive; placebo p 0.14 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w41_curve_carry_tlt: Every 21 sessions: if the 10y minus 3m Treasury spread (^TNX minus ^IRX) is at or above its 33rd percentile of all history seen so far, long TLT for 21 days, else short TLT for 21 days. n 274, mean +24.1 bp after costs, t 0.99, haircut score 0.689, placebo p 0.102. Failed the harness gate: haircut score 0.69 below 0.85; halves +57.9 and -9.8 bp are not both positive; placebo p 0.10 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w41_iwm_preholiday: Long IWM from the close two sessions before a scheduled US market holiday to the close of the last session before it (1 day), beta adjusted to SPY. n 237, mean +1.1 bp after costs, t 0.3, haircut score 0.559, placebo p 0.234. Failed the harness gate: haircut score 0.56 below 0.85; halves -5.8 and +7.8 bp are not both positive; placebo p 0.23 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w41_vrp_spy: At each month end: VRP = (VIX/100)^2 x 21/252 minus the sum of squared SPY daily returns over 21 days; if VRP is above its median of all prior month ends, long SPY for the next 21 sessions. n 179, mean +126.8 bp after costs, t 3.58, haircut score 0.963, placebo p 0.148. Failed the harness gate: placebo p 0.15 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w41_xasset_bond_equity_mom: Monthly, using 252 day returns in excess of SHY: long SPY for 21 days when both SPY and IEF trends are positive; long IEF for 21 days when IEF is positive and SPY negative (flight to quality); else flat. n 164, mean +81.6 bp after costs, t 3.06, haircut score 0.937, placebo p 0.459. Failed the harness gate: placebo p 0.46 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w42_btc_10d_extreme: BTC-USD closes at its 10 day high or its 10 day low (including today): long from that close to the next close (1 day); flat otherwise. n 1473, mean +23.9 bp after costs, t 2.6, haircut score 0.903, placebo p 0.001. Failed the harness gate: halves +48.7 and -0.8 bp are not both positive.

- 2026-12-12 (harness) w42_fx_xs_mom_1m: At each month end, rank 9 currencies against USD by their 21 day spot return; long the top 3 and short the bottom 3 against USD, hold 21 sessions. n 1572, mean -8.2 bp after costs, t -1.26, haircut score 0.265, placebo p 0.744. Failed the harness gate: haircut score 0.26 below 0.85; halves +2.1 and -18.6 bp are not both positive; placebo p 0.74 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w42_sector_52wh_spread: At each month end close, nearness = close / 252 day max close for each SPDR sector; long the 3 nearest their 52 week high and short the 3 furthest, equal weight, hold 21 sessions. n 1932, mean -4.3 bp after costs, t -0.39, haircut score 0.424, placebo p 0.455. Failed the harness gate: haircut score 0.42 below 0.85; halves -2.5 and -6.2 bp are not both positive; placebo p 0.45 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w42_stockbond_rebal: Last 6 closes of each month (5 days before the last session and the last session itself): if SPY month to date beat IEF, short SPY and long IEF for 1 day, else the reverse (two legs, one row each). n 3444, mean +1.2 bp after costs, t 0.87, haircut score 0.669, placebo p 0.006. Failed the harness gate: haircut score 0.67 below 0.85; halves +2.6 and -0.1 bp are not both positive.

- 2026-12-12 (harness) w43_commodity_xs_mom_etf: At each month end close rank commodity ETFs by return from 12 months to 1 month ago; long the top 3 and short the bottom 3 until the next month end. n 1284, mean +30.8 bp after costs, t 1.11, haircut score 0.71, placebo p 0.453. Failed the harness gate: haircut score 0.71 below 0.85; placebo p 0.45 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w43_crypto_xs_mom_1w: Each Sunday close rank 12 large coins by their past 7 day return; long the top 3 and short the bottom 3 for 7 days. n 2664, mean +21.1 bp after costs, t 1.0, haircut score 0.691, placebo p 0.073. Failed the harness gate: haircut score 0.69 below 0.85.

- 2026-12-12 (harness) w43_halloween_sector_rotation: At each month end close, for a Nov to Apr month go long XLI XLB XLE XLK XLF and short XLP XLV XLU; for a May to Oct month the reverse; hold to the next month end. n 2640, mean +15.4 bp after costs, t 1.1, haircut score 0.71, placebo p 0.06. Failed the harness gate: haircut score 0.71 below 0.85.

- 2026-12-12 (harness) w43_lunar_new_moon_spy: Long SPY from the last close before new moon minus 7 days to the last close before new moon plus 7 days, once per lunar cycle. n 407, mean +58.1 bp after costs, t 3.72, haircut score 0.968, placebo p 0.16. Failed the harness gate: placebo p 0.16 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w43_size_leadlag_iwm: When SPY closes up and beats IWM by more than 0.3% on the day, buy IWM at the close and hold 1 day (beta adjusted to SPY). n 823, mean -2.1 bp after costs, t -0.87, haircut score 0.332, placebo p 0.487. Failed the harness gate: haircut score 0.33 below 0.85; halves +1.9 and -6.0 bp are not both positive; placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w44_country_xs_mom_11m: At each month end close rank 19 country ETFs by their 11 month return; long the top 4 and short the bottom 4 until the next month end. n 2832, mean -3.5 bp after costs, t -0.29, haircut score 0.441, placebo p 0.507. Failed the harness gate: haircut score 0.44 below 0.85; halves +2.0 and -9.0 bp are not both positive; placebo p 0.51 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w44_fomc_even_weeks_spy: Long SPY over each even week of the FOMC cycle (trading days -1..+3, +9..+13, +19..+23, +29..+33 around each scheduled announcement), entering at the close before each window, 5 sessions each. n 414, mean +31.5 bp after costs, t 3.06, haircut score 0.937, placebo p 0.294. Failed the harness gate: placebo p 0.29 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w44_fx_value_5y: At each month end, rank 9 currencies against USD by their 60 month spot change; long the 3 that fell most and short the 3 that rose most against USD, hold 21 sessions. n 1290, mean -2.8 bp after costs, t -0.47, haircut score 0.407, placebo p 0.196. Failed the harness gate: haircut score 0.41 below 0.85; halves +1.1 and -6.8 bp are not both positive; placebo p 0.20 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w44_macro_announce_spy: Long SPY from the close before to the close of each scheduled CPI, payrolls or FOMC announcement day (1 day hold). n 516, mean +1.7 bp after costs, t 0.31, haircut score 0.562, placebo p 0.659. Failed the harness gate: haircut score 0.56 below 0.85; halves +4.4 and -1.1 bp are not both positive; placebo p 0.66 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w44_sector_same_month_season: At each month end close rank the 9 SPDR sectors by their average past return in the coming calendar month (5 or more prior years); long the top 3 and short the bottom 3 to the next month end. n 1656, mean -20.1 bp after costs, t -2.22, haircut score 0.133, placebo p 0.901. Failed the harness gate: haircut score 0.13 below 0.85; halves -18.7 and -21.5 bp are not both positive; placebo p 0.90 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w45_cmdty_skew_xs: At each month end close rank commodity ETFs by 252 day skewness of daily returns; long the 3 lowest and short the 3 highest to the next month end. n 1284, mean +38.0 bp after costs, t 1.54, haircut score 0.779, placebo p 0.392. Failed the harness gate: haircut score 0.78 below 0.85; placebo p 0.39 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w45_cmdty_weekly_tsmom: Each week's last close, for 15 commodity ETFs: long if the last 5 session return is positive, short if negative, hold 5 sessions. n 13193, mean -1.1 bp after costs, t -0.22, haircut score 0.457, placebo p 0.119. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.1 and -4.4 bp are not both positive; placebo p 0.12 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w45_copper_gold_tlt: At the close, if log(HG=F/GC=F) rose over 5 sessions short TLT for 3 sessions, if it fell long TLT for 3 sessions; non overlapping. n 2007, mean -0.7 bp after costs, t -0.21, haircut score 0.459, placebo p 0.32. Failed the harness gate: haircut score 0.46 below 0.85; halves +2.5 and -3.8 bp are not both positive; placebo p 0.32 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w45_oil_lag_spy: At each month end close: if CL=F fell over the month, long SPY to the next month end; if it rose, short SPY to the next month end. n 311, mean +3.8 bp after costs, t 0.15, haircut score 0.53, placebo p 0.261. Failed the harness gate: haircut score 0.53 below 0.85; halves -11.7 and +19.2 bp are not both positive; placebo p 0.26 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w45_utilities_lead: Each week's last close: if XLU's 20 session return beat SPY's, long XLU and short SPY for 5 sessions; else long SPY and short XLU. n 2810, mean -1.7 bp after costs, t -0.56, haircut score 0.39, placebo p 0.469. Failed the harness gate: haircut score 0.39 below 0.85; halves +2.4 and -5.9 bp are not both positive; placebo p 0.47 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w46_sector_breadth_thrust: When the share of 9 SPDR sectors above their 20 day SMA rises to 0.7 or more after being 0.3 or less within the last 15 sessions, buy SPY at the close and hold 20 sessions. n 145, mean +72.4 bp after costs, t 1.92, haircut score 0.832, placebo p 0.5. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.50 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w46_vix_cyc_def_rotation: Each week's last close: if VIX is above its 252 session median, long XLP XLU XLV and short XLY XLI XLF for 5 sessions; else the reverse. n 8430, mean -0.0 bp after costs, t -0.02, haircut score 0.497, placebo p 0.277. Failed the harness gate: haircut score 0.50 below 0.85; halves +0.6 and -0.7 bp are not both positive; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w46_vix_rel_spike_spy: When VIX/SMA10(VIX)-1 at the close is above its trailing 504 session 90th percentile, buy SPY at the next open and sell at the close 3 sessions after the signal. n 373, mean +15.5 bp after costs, t 1.5, haircut score 0.774, placebo p 0.282. Failed the harness gate: haircut score 0.77 below 0.85; placebo p 0.28 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w46_vol_managed_spy: Each month end close: weight = min(1.5, 0.15 / annualised 21 day realised vol of SPY); hold SPY at that weight to the next month end close. n 323, mean +81.7 bp after costs, t 3.83, haircut score 0.972, placebo p 0.487. Failed the harness gate: placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w47_cmdty_season_frontrun: Each month end, long (short) DBA DBB DBE DBP for the next month if the ETF's return 10 months ago beat (trailed) the median of its last 12 monthly returns. n 908, mean +38.6 bp after costs, t 1.69, haircut score 0.801, placebo p 0.019. Failed the harness gate: haircut score 0.80 below 0.85.

- 2026-12-12 (harness) w47_fomc_day_usd_weak: Long AUDUSD and NZDUSD, short USDCAD from the close before each scheduled FOMC statement day to its close (1 session). n 402, mean -5.4 bp after costs, t -1.18, haircut score 0.278, placebo p 0.609. Failed the harness gate: haircut score 0.28 below 0.85; halves +1.0 and -11.9 bp are not both positive; placebo p 0.61 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w48_country_spy_spread_rev: EWJ or FXI daily return minus SPY's below -1.0% at the close: long the ETF and short SPY at that close, exit at the close 3 sessions later. n 2456, mean -1.1 bp after costs, t -0.31, haircut score 0.437, placebo p 0.164. Failed the harness gate: haircut score 0.44 below 0.85; halves +7.4 and -9.6 bp are not both positive; placebo p 0.16 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w48_inflation_regime_gld_ief: Month end: if US CPI YoY rose two months running and GLD rose last month hold GLD a month; if it fell two months running and IEF rose last month hold IEF a month; else flat. n 132, mean +63.6 bp after costs, t 1.66, haircut score 0.796, placebo p 0.414. Failed the harness gate: haircut score 0.80 below 0.85; placebo p 0.41 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w48_payday_spy: Long SPY from the close of the last session on or before the 15th of each month to the close of the next session (1 day). n 395, mean +11.4 bp after costs, t 1.83, haircut score 0.82, placebo p 0.06. Failed the harness gate: haircut score 0.82 below 0.85.

- 2026-12-12 (harness) w49_ctry_overnight: Every session buy 10 country ETFs (EWJ EWG EWU EWC EWA EWZ EWY EWT FXI EEM) at the close and sell at the next open. n 55200, mean -1.6 bp after costs, t -1.2, haircut score 0.275, placebo p 0.491. Failed the harness gate: haircut score 0.27 below 0.85; halves -1.5 and -1.8 bp are not both positive; placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w49_em_us_spread_trend: Month end: if EEM/SPY is above the mean of its last 6 month end values, long EEM and short SPY to the next month end; else long SPY and short EEM. n 548, mean +15.6 bp after costs, t 1.28, haircut score 0.739, placebo p 0.214. Failed the harness gate: haircut score 0.74 below 0.85; placebo p 0.21 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w49_lumber_gold_spy_ief: Each week's last close: if WOOD (lumber proxy) beat GLD over 65 sessions, hold SPY for 5 sessions; else hold IEF for 5 sessions. n 936, mean +16.8 bp after costs, t 3.31, haircut score 0.951, placebo p 0.401. Failed the harness gate: placebo p 0.40 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w49_opex_week_spy: Long SPY from the close of the Friday one week before the monthly third Friday to the close of the third Friday (OPEX week, about 5 sessions). n 395, mean +16.8 bp after costs, t 1.35, haircut score 0.75, placebo p 0.623. Failed the harness gate: haircut score 0.75 below 0.85; placebo p 0.62 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w50_fxe_uup_gate_spy: Each week's last close: if FXE's 20 session return beat UUP's, hold SPY to the next week's last close; else flat. n 488, mean +26.1 bp after costs, t 2.56, haircut score 0.899, placebo p 0.298. Failed the harness gate: placebo p 0.30 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w50_gld_overnight: Every session buy GLD at the close and sell at the next open (gold overnight drift). n 5520, mean +2.4 bp after costs, t 2.13, haircut score 0.857, placebo p 0.491. Failed the harness gate: placebo p 0.49 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w50_lastweek_rev_spy: At each month end close, if SPY fell over the last 5 sessions of the month, hold SPY to the next month end close. n 177, mean +113.6 bp after costs, t 3.08, haircut score 0.938, placebo p 0.261. Failed the harness gate: placebo p 0.26 above 0.1, random entries do about as well.

- 2026-12-12 (harness) w50_wti_brent_spread: CL=F minus BZ=F: short the spread while it closes above its 20 session SMA, long while below, switch at each cross. n 1324, mean +13.1 bp after costs, t 1.89, haircut score 0.828, placebo p 0.179. Failed the harness gate: haircut score 0.83 below 0.85; placebo p 0.18 above 0.1, random entries do about as well.
