# Genie: the regime aware conductor

Genie reads the market each day, checks a registry of edges, and writes a PAPER plan and SHADOW orders.
It never places an order of any kind. It does not import the broker, the guard or Jev.

## What it does (python3 -m algo.genie)
1. Loads the market state (latest algo/data/state_*.json; `--fresh-state` rebuilds it with algo.state, which writes today's state file).
2. Evaluates every edge in `algo/genie_edges.py`. Each edge says fire or not, which side, and why.
3. Applies the gates to anything that adds risk:
   - registry status must be PAPER or CANDIDATE (WATCH and OFF only give "would trade" lines);
   - `confidence.allowed()` must pass (P(edge > 0) at least 0.85 and the BOOK status map allows it). An edge with no test series fails closed.
   - Exits reduce risk, so they skip the gate, as in run_daily.py.
4. Sizes with half Kelly from `kelly_weights.json` (50% haircut means, stress capped), the edge's own max weight, a regime scale
   (VIX high 0.7, panic 0.5; bear trend halves dip buys) and the `sizing.governor` drawdown scale. The regime scale is a judgement, not a tested rule.
   The governor needs `GENIE_EQUITY` set (paper equity in $); without it the governor stays at 1.00 and equity is assumed to be $100,000.
5. Writes `algo/data/genie_plan_YYYYMMDD.json`, `algo/data/genie_jev_shadow.json`, step logs in `algo/logs/`, and prints a plain English summary
   (regime, fires, blocks, planned paper orders, Jev shadow orders).

## Edges in the registry (status from BOOK.md)
| Edge | Status | What genie does |
| --- | --- | --- |
| NOISE_NQ | PAPER | reports only, the live desk (live/desk_daemon.py) trades it |
| IBS_QQQ | CANDIDATE | same rule as run_daily (RSI2 below 10 and IBS below 0.25, exit above RSI2 50) |
| BTC_TREND | CANDIDATE | long above the 100 day average, target weight capped at 0.30x |
| EARNINGS_GAP_CONT | CANDIDATE, new | about 60 large caps, first session after earnings, move minus beta times SPY beyond +/-5%, go with it days 2 to 10. No test series yet, so the gate blocks it: it shows entries as "would trade" until it is tested and added to edges_raw and confidence.STATUS |
| BTC_DROP10_BOUNCE | WATCH | long BTC next day after a 10% down day, would trade line only |
| VIX_JUMP_QQQ | WATCH | long QQQ next day after VIX up 20%, would trade line only |
| MONDAY_PM_REBOUND | WATCH | report only, Monday PM in the bottom fifth of 52 Mondays (1h QQQ bars, about 13:30 to 16:00 ET) |
| ODTE_QQQ | WATCH | would trade unless: Fed day, NFP day, red folder US event day, VIX at or above VIX3M, VIX9D above VIX |
| FUT_TREND | CANDIDATE | 8 futures, 12 minus 1 month trend, vol targeted weights, weekly rebalance; blocked (no test series); flags positive 63d SPY/TLT correlation |
| SPY_OVERNIGHT_DIP, IWM_OVERNIGHT_DIP | WATCH | buy the close after a day down more than 0.5% above the 200d, sell next open; needs a 20:50 UK run, the daily run only sees yesterday |
| SHORT_VOL_GATE | WATCH | SVXY while VIX/VIX3M is below 1.00, cap 0.25x, severe tail |
| OPEX_WED | WATCH | long SPY/QQQ on the Wednesday before monthly expiry week's Friday |
| TURN_OF_MONTH | WATCH | SPY from the last close of the month to the close of day 3, above 200d only |
| MOM_12_1 | WATCH | monthly top 12 of about 60 large caps by 12 minus 1 month return, SPY above 200d only |

## Adding an edge
1. Add a function to `algo/genie_edges.py` with the `@edge(name, status, instrument, horizon, conf, max_w)` decorator. It takes `(state, cx)` and returns
   `(fire, side, reason)` or `(fire, side, reason, extra)`. Use `cx.px(symbol)` for data and `cx.done(df)` to drop an unfinished bar.
2. Start it as WATCH. To let it reach PAPER: add its test series to `edges_raw.parquet`, add it to `confidence.STATUS`, update `desk/BOOK.md`, then change the registry status.
3. Only after that does the paper desk (run_daily.py) need a matching leg. Genie never adds that for you.

## Safety chain
- Genie plans. It cannot send.
- `algo/run_daily.py` plus `algo/guard.py` are the only path to Alpaca paper (needs `algo/ARMED`, no `algo/KILL`, all guards passing).
- Jev is SHADOW. `genie_jev_shadow.json` lists what genie would hand to Jev; nothing is sent and `algo.exec_jev` is not imported.
  It stays that way until Rajiv arms it himself.
- Genie never creates `algo/ARMED`, never reads keys or .env files, and makes no network calls except market data reads (yfinance) and the calendar in state.

## Data notes
- FOMC decision days are a constant in genie_edges.py: check it against the Fed calendar each year.
- Earnings dates come from yfinance `get_earnings_dates`, cached in `algo/data/genie_earnings_cache.json` for 7 days.
- The first run downloads about 60 tickers and takes under a minute.

## Living algo (added 29 Sep 2026)
Genie is now one part of a daily loop: `python3 -m algo.living daily [--scorecard] [--fresh-state]`.
Steps, each logged and isolated (one failure does not stop the next; exit code 1 if any failed): state (latest saved) and ladder seed, genie, journal settle, ladder evaluate, and the scorecard on Fridays or with `--scorecard`.
* `algo/journal.py`: every edge that fires is journalled as a would trade in `algo/data/journal/<EDGE>.csv` (entry at the latest completed close, regime tags, horizon, cost). Rows are priced later at the close `horizon_days` sessions on, result in bp after cost. Missing data leaves a row open. NOISE_NQ (live/journal.csv) and the overnight dip (dip_journal.csv) are read, not duplicated. ODTE_QQQ stays in odte_desk's own dollar journal.
* `algo/ladder.py`: IDEA, TESTED, WATCH, PAPER, SMALL_LIVE, FULL, OFF in `algo/data/ladder.json`. The genie reads it: only ladder stage PAPER (or above) can become a planned paper order, and it still needs `confidence.allowed()`, then run_daily.py and guard.py downstream.
* `algo/scorecard.py`: weekly markdown in `desk/scorecards/`.
* Tests: `python3 tests/test_living.py` (or pytest). They use LIVING_DATA_DIR, a temp folder, so real data is never touched.
* Backtest sd in the ladder is an estimate for most new edges (see BT in genie_edges.py). Replace it with the tested figure when known.

## Faster discovery (29 Sep 2026)
* `algo/harness.py` runs test cards from `algo/cards/` (see its docstring for the card format); `algo/replay.py` replays the last 252 sessions; the ladder promotes WATCH to PAPER only if the harness gate passed and replay plus forward rows meet the rule (forward rows alone decide small live eligibility).
* `python3 -m algo.living preopen` writes `desk/briefs/brief_YYYYMMDD.md`.
* A ladder stage of PAPER lets the genie plan an order only if `confidence.allowed()` also passes. Edges without a series in edges_raw.parquet (for example the overnight dips) stay BLOCKED there by design; they run through `algo/overnight_dip.py` as paper journal rows.

## Intraday lab and BTC Sunday reopen (29 Sep 2026)
* `python3 -m algo.intraday_lab run` runs every strategy on the same cached NQ and ES 1m bars with the same fills (next bar open), costs and gate, and writes `desk/intraday_lab/lab_YYYYMMDD.md`. New strategy = a small class in that file (wants_day, start_day, on_bar returning an Order), then add it to lineup().
* `python3 -m algo.intraday_lab paper` (also a living daily step) rebuilds the latest finished sessions from Yahoo NQ=F and ES=F 1m bars and journals lab edges that are on the ladder, source paper. Passing strategies enter the ladder as TESTED, the ES quiet day ORB as WATCH.
* BTC_SUNDAY_REOPEN is a WATCH edge, report only. The genie shows the weekend move; `algo/btc_sunday.py` (also a living daily step) journals finished weekends from Yahoo BTC-USD hourly bars. Rule: move of at least 0.5% from Friday 21:00 UK to Sunday 23:00 UK, trade with it at the reopen, stop 1.5%, out 05:00 UK Monday.
* Nothing here sends an order. The overnight test is not Topstep legal on futures (holds past 15:10 CT).

## Book risk, aggression dial and watcher (2 Oct 2026)
* **STALE CLAIMS NOTE (3 Oct 2026).** The book risk and dial figures from 2 Oct are superseded by desk/book_risk/book_true_20261003.md (true daily marks, causal rules). The dial is disabled in code.
* `python3 -m algo.book_risk [--refresh]`: daily series for every PAPER or TESTED edge (edges_raw, the harness card, or the intraday lab), correlation, worst 10 days and weeks with causes, stress cases, half Kelly weights with a 6 percent worst day cap, expected growth. Output in desk/book_risk/ and algo/data/book_risk.json (the genie reads each edge's cap_notional from it).
* `python3 -m algo.dial backtest` tests the dial walk forward and writes dial_status.json; `python3 -m algo.dial show` prints today's dial per PAPER edge. The genie plan carries a dial field per sized edge and applies it only if the status file says enabled (it is off: it lost to fixed sizing). Topstep accounts stay at 1 micro (dial.size_futures).
* `python3 -m algo.watch --once` is one watcher pass (alerts in algo/data/alerts.jsonl, plain lines in algo/logs/watch.log); `--loop` polls every 5 minutes through the US session when Rajiv starts it. Nothing here sends an order.


## Shadow book and gamma (added 2026-10-03)
* python3 -m algo.shadow_book run | weights | report. Runs inside python3 -m algo.living daily (21:25 UK) after the ladder step. It never sends: no import of exec_jev, guard, run_daily or brokers, and the only broker call is the read only Alpaca positions and account reconciliation.
* python3 -m algo.gamma update | show. Daily dealer gamma proxy for SPY and QQQ from option volume (Round 15). A row dated D describes the close of D and is used only for later decisions. The condor gate fails closed when the row is missing or older than 4 days.
* Shadow weights refresh monthly from data up to the prior month end; copies are counted once by correlation above 0.8.
* The shadow report headline, month to date, since start, drawdown, worst day, open risk, exposure by asset, the improvement review and regime notes are in desk/shadow/pnl_YYYYMMDD.md.

## True book marks, demotions and intent capture (3 Oct 2026)
* `python3 -m algo.book_true [--refresh]`: causal true daily mark to market series for all 18 sources (15 rule keys from the shadow unit run, plus the three NQ prop sources from the intraday lab, flat by the close), the gate (net positive in both halves, Connors family corrected p, Codex's independent replays), the book study and the scale. Output: desk/book_risk/book_true_YYYYMMDD.md and algo/data/book_true.json. Runs inside `living daily` (step booktrue).
* Corrected scale: the recommended scale can only lower Codex's 0.29 ceiling; today it is 0.29. The genie multiplies every plan by cap mult (recommended over 0.29), applies a per edge cap (6 percent worst marked day), a gross limit of 1.5x equity on added risk, and the drawdown governor. The shadow book uses the same weights cap.
* Demoted to WATCH at weight 0 in the shadow book (log algo/data/shadow/demotions.csv, state demotions.json; the ladder file and human controls are untouched): bk_connors_rsi2, bk_connors_cumrsi, bk_connors_double7, bk_chan_pairs_ewa_ewc, OVERNIGHT_SPY, w41_overnight_tug_sector.
* Intents (algo/intents.py): the genie writes one INTENT row per fired, journalled edge BEFORE the entry (timestamp, rule version, planned entry, stop, exit) to algo/data/intents/YYYYMMDD.jsonl, first write wins, backdating refused. `intents.settle` prices them only after the entry session opened and the exit session closed, and the journal row is source=intent (the only forward evidence besides verified paper/live captures with entry_at). Rows made after the fact are source=reconstructed and never count toward SMALL_LIVE or forward stats. The scorecard and the preopen brief show forward and reconstructed counts separately.
* Shadow Alpaca reconciliation is read only (account and positions through a facade over the guard reviewed AlpacaPaper), needs `--broker-read` or SHADOW_BROKER_READ=1, and has a test proving no submit path.
* Handoff log: `python3 -m algo.handoff log AGENT "why"` appends to desk/HANDOFF.md with sha256 before and after for every changed file; `python3 -m algo.handoff check` compares files with Codex's apply receipts.

## Evidence, multiple testing, condor and prereg (5 Oct 2026)
* algo/evidence.py: stable rule ID plus version hash, one table per rule in desk/EVIDENCE.md, evidence types kept apart (replay, reconstructed, intent settled, verified capture, simulated shadow fills, broker fills). Status comes from the latest receipt. Run: python3 -m algo.evidence.
* algo/multitest.py: haircut score (heuristic, not a probability), family counts from the tests ledger, Holm p and deflated Sharpe. Flagged for review means the gate was passed but the adjusted test fails. Nothing is auto demoted. Run: python3 -m algo.multitest.
* Condor: weight 0 until algo/data/evidence/condor_quote_verification.json shows synchronized bid and ask with size and a source. Journal only meanwhile.
* LSEG gamma pull runs only with LSEG_AUTOMATED_OK=1.
* algo/prereg.py: frozen specs in desk/prereg, append only chained logs, checked at the end of each living daily run.

## 6 Oct, forward rules
Two frozen rules now run through algo/path_intents.py: intent file per rule in algo/data/intents_path, outcomes in a separate file. Settled after the session, source intent.

## 6 Oct, blackbox
The genie plan, intents and shadow book now also run from algo.blackbox (phase close). Same step names and log lines as living daily, so health reads either. A blocked step (fail closed) writes an alert, never a silent skip.

## 7 Oct, scoreboard (Claude)
desk/SCOREBOARD.md ranks every rule by its last 2 years of true daily marks and flags FADING and DISINTEGRATED ones. It is a review flag only; genie plans, sizes and the dial are unchanged.
