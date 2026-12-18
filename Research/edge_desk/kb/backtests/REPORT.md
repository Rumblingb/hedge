# 1 year and 5 year backtests, and which backtesting tools to use. 12 Oct 2026

Research and paper only. No orders. Windows end 9 Oct 2026. Rule: published noise area breakout, costs included.

## Results
| Market | Window | Trades | Net | Per trade | Daily Sharpe | Worst drawdown |
|---|---|---|---|---|---|---|
| NQ futures, published 1 minute engine | 1 year | 200 | +869 points ($1,737 a micro) | +4.3 | n/a | n/a |
| NQ futures, published 1 minute engine | 5 years | 1,056 | +8,033 points ($16,065 a micro) | +7.6 | n/a | n/a |
| NQ futures, 5 minute bars, simple roll rule | 1 year | 216 | +1,836 points | +8.5 | 0.96 | -1,082 |
| NQ futures, 5 minute bars, simple roll rule | 5 years | 1,143 | +8,987 points | +7.9 | 1.17 | -1,622 |
| QQQ, 5 minute bars | 1 year | 230 | +$13.21 a share (+2.0% of price) | +$0.06 | 0.28 | -$36 |
| QQQ, 5 minute bars | 5 years | 1,172 | +$142 a share (+37.8% of price) | +$0.12 | 0.76 | -$54 |

* The 5 year numbers agree across versions. The 1 year numbers do not: +869 points with the desk's roll week skip and
  1 minute bars, +1,836 with 5 minute bars and the simpler roll rule. 2026 alone is +352 against +1,219. One year of this
  rule is decided by a handful of days, so small rule details move it a lot. Treat any 1 year figure as weak evidence.
* QQQ's last year is poor (Sharpe 0.28) and the best 5% of days make more than all of its profit.
* NQ by year, published engine, points: 2021 +884, 2022 +2,531, 2023 +1,487, 2024 +1,161, 2025 +2,687, 2026 +352.

## Second engine check
The same bars and bands were traded by backtesting.py, an open source framework with its own order and fill code.
QQQ: identical on all three windows (1,341 trades, same P&L every day). NQ: identical on 1 and 5 years; over 10 years it
differs on one day (a day with a missing 15:55 bar, where my engine drops the trade and backtesting.py carries it).
This checks fills, costs and bookkeeping. It does not check the band maths, which both engines share; the TradingView
script computed the bands on its own and gave the same picture over its 3 months.

## Tools
| Tool | State (GitHub, 12 Oct 2026) | Fit for us |
|---|---|---|
| backtesting.py | active, AGPL | Plugged in here as the second engine for single market intraday rules |
| bt | active, MIT | Portfolio by weights on daily data. The right one for a long and short book of daily edges. Installed in the scratch environment, not used yet |
| pysystemtrade | active (repo moved) | Carver's futures system, production grade but heavy. Only if we run a daily futures trend book |
| zipline | original stale since 2024; zipline-reloaded fork active | Daily equities. More setup than bt for no gain here |
| qstrader | last change Jun 2024 | Skip |
| pyalgotrade | archived 2023 | Skip |
| basana | active | Crypto event driven. Only if crypto intraday becomes a target |
| LSE Terminal | MIT, 60 stars, last change 2 Sep 2026 | Not needed for testing: we already pull the same data through the API with no bar limit. Could replace TradingView for charts. Its from source build needs a repo (brue-connect) that is not public, so only the installer works. It also routes orders, which the desk does not allow yet |

Both frameworks live in a scratch environment that goes away with this session. To keep them, install into a desk venv.

## Files
crosscheck.py, backtests.csv, engine_compare.csv, by_year_*.csv, my_trades_*_5y.csv, bt_trades_*_5y.csv, frame_*.parquet.
