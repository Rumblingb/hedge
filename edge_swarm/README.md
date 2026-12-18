# edge_swarm

The Edge Desk starting book as a small Python package. It turns the r41 research into a daily brief: levels for the prop account, shadow targets for the broker account, and review alerts. It is research, paper and shadow only.

## Safety statement

* It never places, changes or cancels an order. It imports no broker or exchange library.
* The prop account (Topstep 100K) is traded by hand. The package only prints levels and rules.
* The only network call is an optional free daily data read through yfinance, and only when you pass `--fetch`. It writes to `edge_swarm/data_cache/` and nowhere else.
* The governor raises alerts. It never switches a sleeve off or changes a size.
* A test (`tests/test_edge_swarm.py::test_safety_*`) scans the package source for broker libraries, network libraries and order words, and fails if it finds any.

## Run it

```
cd /Users/brain/hedge/edge_swarm
python3 -m edge_swarm.runner --date 2026-12-10            # no network
python3 -m edge_swarm.runner --date 2026-12-14 --fetch    # refresh free daily bars first
python3 -m pytest -q tests
```

Output goes to `out/intents_DATE.json` and `out/brief_DATE.md` (UK times). Each run also appends the intents to `journal/intents.csv`. Add outcomes with `journal.log_outcome(...)` so forward evidence builds up. Use `--no-journal` for a dry run.

Needs Python 3, pandas, numpy, pyarrow, pytest. yfinance only for `--fetch`. Data paths are in `edge_swarm/data.py` (NQ minute cache from the LSE folder, daily files from r40).

## The starting book

| Status | Sleeves |
|---|---|
| ACTIVE_PROP, manual | N2 at 1 MNQ, signal c at 1 MNQ (skip FOMC days) |
| ACTIVE_BROKER_SHADOW | IBS basket (SPY QQQ IWM EFA), BTC above its 50 day MA, at a 13.5% vol target per GBP 10,000 |
| WATCH_PAPER | SPY 200 day MA, GTAA 10 month, PEAD gap long 20 day (stub), 0DTE condor (stub), month end |
| DEAD | short only families (r39), trailing and breakeven variants, Asia fade |

Full detail is in `registry.json`. Goals and kill criteria are in `GOALS.md`.

## Modules and swarm lanes

| Module | What it does | Lane and source |
|---|---|---|
| `data.py` | NQ 1 minute and daily loaders, FOMC dates, optional `--fetch` | r33 `load.py`, r40 data |
| `signals/n2.py` | N2 levels and backtest | r33, r38 `n2_trades.py` |
| `signals/open5.py` | Signal c rule and backtest | r36 `check_c.py` |
| `signals/ibs.py`, `signals/btc_trend.py` | Broker sleeves | r40, L4 |
| `signals/events.py` | NFP fade, Monday after OPEX long, pre FOMC drift (paper) | r49 W2B |
| `signals/watch.py` | SPY 200, GTAA10, month end, PEAD and condor stubs | L2, L3, L4 |
| `allocator.py` | ERC weights, broker vol target sizes | L1 |
| `governor.py` | Alerts (a) health, (b) drawdown, (c) NQ vol | L1 |
| `runner.py`, `journal.py` | Daily brief, forward evidence log | L5 (this lane) |

Copies of the L1 to L4 reports and specs are in `Research/edge_desk/r41_swarm/<lane>/`.

## Known limits

* Signal c reproduces the research file to within about 5% in total, not exactly (see the test). N2, IBS, BTC, SPY 200 and month end match the research daily P&L.
* The IBS expectations in the registry come from the five ETF basket (with EEM). The live basket has four.
* The N2 levels before the open assume the open equals the prior close. They move with the real open.
* The p95 drawdown estimate in the scale rule scales L1's 1,821 dollar figure by the 250 day vol ratio. It is an approximation, not the L1 bootstrap.

## Round 49 notes

* No Sharpe 3 was found. Across nine research lanes no leg or sizing idea reached a stable 3, and none reached 2 after costs on its own.
* The best honest book is about 2.1 in the holdout (W3A, vol targeted NQ legs plus the event sleeve) and about 1.7 after a 30 percent haircut on every leg. Plan for 1.3 to 1.7 live.
* New in the package: a 20 day vol target multiplier (0.5x to 2x, lagged one day) on N2 and signal c, shown in the daily brief with the resulting MNQ size, floored at 1 and capped by the registry. It mainly cuts drawdown and the worst day. It does not add a significant Sharpe gain.
* New in `signals/events.py`, all WATCH_PAPER at minimum size: NFP_FADE15, OPEX_MONDAY_LONG and PRE_FOMC_DRIFT. Dates come from `ref/nfp_dates.csv` (ends 2026-07-02, so refresh it), `ref/fomc_dates.csv`, and the third Friday rule.
* Copies of the round 49 reports and specs are in `Research/edge_desk/r49_overnight/<lane>/`.
