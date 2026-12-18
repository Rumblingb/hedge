# Noise breakout: the stop lead, other markets, several accounts. 12 Oct 2026

Research and paper only. No orders. The plan and pass bars were written first (PREREG.md, 15:50 UK) and not changed.
My engine reproduces the published rule exactly (2,168 trades, +5.62 points a trade) and the stop lead exactly
(2,477 trades, 1,010 stops, +8.90 in the holdout), so the differences below come from fills, not from a different rule.

## 1. The 0.5 band width stop: FAILS. Keep the published exit.
NQ, points per MNQ contract, stop minus published exit (total over the period):

| Stop fill | Slippage | 2016 to 2021 | 2022 to Oct 2026 | All years |
|---|---|---|---|---|
| On the 1 minute close (as the lead) | none | +119 | +1,947 | +2,066 |
| On the 1 minute close | 1 point | -440 | +1,496 | +1,056 |
| On the 1 minute close | 2 points | -999 | +1,045 | +46 |
| Resting stop order | none | +515 | +619 | +1,135 |
| Resting stop order | 1 point | -137 | +66 | -70 |
| Resting stop order (primary case) | 2 points | -789 | -487 | -1,275 |
| Resting stop order | 4 points | -2,093 | -1,593 | -3,685 |

* Almost all of the lead's gain sits in 2022 to 2026, the years whose charts suggested it. In 2016 to 2021 it adds +119 with
  perfect fills and loses with 1 point of slippage.
* Pass bars at the primary case: NQ design range -1.61 to +0.57 points a day (needs above zero): fail. Holdout -487: fail.
  ES -926 (range -0.64 to -0.07 a day, clearly worse): fail. Plateau: 0.25 is -5,788 and 0.75 is +198: fail.
* Wider stops (0.75 and 1.0) are about the same as no stop. A tighter one (0.25) is much worse.
* The stop does not cut the worst day. With re entry allowed it can stop out several times a day: worst day -564 against -345.
* This matches the desk's 27 Sep audit of tight stops. Two separate tests now say the same thing.

## 2. Other markets
* ES, gold, silver futures: the plain rule makes about nothing after costs (ES +0.24 points a trade, gold -0.45), as the
  desk found before. No stop size fixes that.
* Alpaca assets, 5 minute bars, 2021 to 2026, plain rule, costs 2 basis points for ETFs and 4 for stocks:

| Asset | Trades | Net a trade (bp) | First half | Second half | Chance score (Holm) | Pass |
|---|---|---|---|---|---|---|
| QQQ | 1,341 | +3.3 | +5.0 | +1.7 | 0.011 | yes |
| SPY | 1,377 | +1.0 | +3.5 | -1.5 | 0.018 | no (second half, double cost) |
| NVDA | 1,319 | +1.4 | +6.7 | -3.9 | 0.40 | no |
| AAPL, AMZN, AVGO, GOOGL, META, MSFT | about 1,300 each | -1.9 to -3.4 | mixed | all negative | 0.9 | no |

* QQQ passes, but it is the same bet as NQ, not a second edge. Its second half is a third of its first half.
* Not tested: Topstep products with no clean local futures data (oil, bonds, FX, Russell, Dow). The 29 Sep desk study used
  proxies for those and none passed. Crypto intraday on Alpaca: no intraday data held.

## 3. One account or several (Topstep 50K, 252 trading days, 2,000 paths)
Source: NQ rule, 2022 to 2026 days. The daily loss limit is applied inside each trade (a first pass that only checked closed
trades made big sizes look far too good, so it was corrected). Combine fee $95. Net is payouts minus fees.

| Micros in one account | Backtest world: median net | lose money | Half edge world: median net | lose money |
|---|---|---|---|---|
| 1 | -$95 | 75% | -$95 | 91% |
| 2 | -$9 | 51% | -$285 | 74% |
| 3 | +$222 | 46% | -$476 | 65% |
| 5 | +$1,123 | 38% | -$475 | 56% |
| 10 | +$586 | 47% | -$855 | 57% |
| 20 | -$1,330 | 78% | -$1,520 | 86% |

* About 5 micros an account is the best size. Above that the $1,000 daily limit kills the account on normal noise.
* To run more size, add accounts at 5 micros each, do not add micros: 20 micros as 4 accounts has a median of +$4,491 and
  a mean of +$12,503, against -$1,330 for one account at 20.
* Copied accounts are one bet. They all win or all fail together; the share of losing years stays 38%.
* If the real edge is half the backtest, the typical year loses the fees at every size. The mean stays positive only because
  of a few big years. On this one rule alone, Topstep is a marginal business.
* Limits: fee is a guess ($95), the source days are the rule's best years, and the 55% consistency rule is modelled but the
  payout rules are simplified as in mf/topstep.py.

## 4. TradingView
`noise_area_strategy.pine` is on a MNQ1! chart in the Chrome tab (unsaved, named Untitled script). 15 minute chart, 30 Jun to
12 Oct 2026: 43 trades, +$1,402, profit factor 1.40, longs +$2,397, shorts -$995. My engine over the same weeks: 31 trades,
+$1,297, longs +$2,162, shorts -$866. Same picture; the count differs because the desk skips roll days and days with holes
in the data. The free plan holds about 5,000 bars, so TradingView cannot test years. Use it to watch, not to prove.

## Files
PREREG.md, engine.py, check_repro.py, run_exits.py, run_alpaca.py, run_accounts.py, exits_all.csv, alpaca_assets.csv,
accounts.csv, trades_*.csv, noise_area_strategy.pine.

## 5. Alpaca ETF family (added 12 Oct evening, after Alpaca was connected)
Pre registered in the PREREG addendum. Data: Alpaca 5 minute bars, Jan 2021 to 9 Oct 2026, cost 2 basis points a round trip.

* Data check: Alpaca and LSE QQQ prices match (median gap zero; 0.01% of bars differ by more than 5bp). The first run
  stopped on the 10% bar because Alpaca's after hours prints made 10 early close days look like full sessions. With those
  days dropped by a fixed rule (logged as an amendment before any family number was seen) the two give +3.53 and +3.35bp
  a trade, 5.4% apart, daily correlation 0.998.
* Result: 0 of 12 pass. Net a trade, in basis points: IWM -3.0, DIA -2.1, TLT -1.8, IEF -1.8, GLD -1.4, SLV -2.8,
  USO -6.1, UNG -2.6, FXE -0.6, EEM -2.4, XLE -3.7, XLF -3.6. Gross is about zero on most, so cost decides it.
* FXE is thin (504 usable days). GLD, IEF and EEM lose many days to the gap rule. Neither changes the verdict.
* So on everything tested, the noise rule works on the Nasdaq (NQ and QQQ) and nowhere else. Files: alpaca_etf_family.csv,
  trades_alpaca_*.csv, alpaca_bars/.
