# Edge Desk goal

## Current safety decision, 2 October 2026

Rajiv requested end to end repair of the latest desk findings. Phase 1 research remains binding. Earnings gap continuation is OFF pending a point in time universe and drift controlled retest. Research plans are capped at 0.29 of half Kelly. Exposure falls from 1.00 at 10% drawdown to 0.25 at 25% drawdown. These settings are defensive reductions, not validated future loss bounds. The aggression dial is disabled because the old study used noncausal daily paths.

Full book risk is unavailable until every edge has actual daily position marks. Legacy rows without captured entry provenance do not count as verified forward evidence. No broker order endpoint, new scheduler, account change or live execution is authorised. See CODEX-REPAIRS-20261002.md and QUEUE.md for current work.


Set 27 Sep 2026 by Rajiv. Owner of decisions: Rajiv. Research lead: Claude Code.

## North star

Make a lot of money from markets with small capital, safely. Do it with edges that are
real, not stories: find them, prove them, run them small, then scale what keeps working.
A few high payoff bets (10:1 to 100:1) are welcome if they are sized so that losing all of
them barely hurts.

## Where we are going, in three phases

### Phase 1: Research (NOW)
Goal: a book of at least 3 proven, low correlation edges plus a written big bet playbook.
- Work the queue in `desk/QUEUE.md`, one pre registered test at a time.
- Learn from people who actually made money: prop firms, market makers (Jane Street, HRT,
  Citadel, Jump, Optiver), quant funds (Renaissance, Two Sigma, DE Shaw, Cubist, Point72),
  verified traders, and what their leaders say on major podcasts and in interviews.
  Replicate the mechanism, not the marketing.
- Cover every market we can reach: index futures, rates, oil, metals, equity options
  (0DTE and earnings), crypto, prediction markets.
- Gate to Phase 2: an edge passes the full protocol AND survives the skeptic AND has a
  written paper spec (entry, exit, size, kill switch, expected numbers).

### Phase 2: Daily paper operations (needs Rajiv's go)
- A daily routine in UK time: 13:00 pre market brief (news, levels, what the book wants to
  do), 14:30 to 21:00 paper signals, 21:15 end of day report, weekly review on Saturday.
- Every paper trade logged against its backtest expectation, with an edge health alarm.
- Gate to Phase 3: 60 paper trades (or 3 months) per edge within the expected range.

### Phase 3: Small live (needs Rajiv's go, and his own execution)
- Start at the smallest size. Rajiv places trades himself or approves each one.
- Scale only after live results match paper. Kill switches are automatic and binding.

## What "done well" looks like each week
- At least 3 hypotheses tested to a verdict, each written up plainly.
- The book and dead ends files current. No result that has not been attacked.
- One short weekly summary for Rajiv: what we learned, what changed in the book, what is next.

## Things that are ours to use (the small capital advantage)
- Capacity limited edges: microcaps, thin options, prediction markets, small crypto names.
- No need to be in the market every day: wait for the rare high odds setups.
- Speed of iteration: test an idea in an hour, not a quarter.

## Things we do not do
- No martingale, no averaging down without a tested rule, no undefined risk on tail events.
- No trading on a backtest the skeptic has not attacked.
- No paying for data, accounts or tools without Rajiv's approval.

## Living algo (standing goal, 29 Sep 2026)
Turn the genie into a living algo: every edge is journalled on paper, judged against its own backtest, and moves up or down a ladder by rule.
* Stages: IDEA, TESTED, WATCH, PAPER, SMALL_LIVE, FULL, OFF. State in algo/data/ladder.json.
* Evidence: each edge's paper journal (algo/data/journal/). Expected = n trades x backtest mean. Floor = expected minus 2 x backtest sd x sqrt(n).
* WATCH to PAPER: 30 settled trades (or 40 trading days with at least 10), mean above zero, cumulative above the floor.
* Any stage back to WATCH: cumulative below the floor (from 5 trades on). Same spirit as the kill switches in BOOK.md.
* PAPER to SMALL_LIVE: never automatic. At 60 trades, t of 2 and above the floor the ladder only flags it. Rajiv moves an edge up or off by writing algo/data/ladder_human.json ({"off": [], "small_live": [], "full": []}).
* The ladder only changes what the genie plans. Orders still need run_daily.py, guard.py and algo/ARMED, which the living algo never creates.
* Daily: `python3 -m algo.living daily` (Fridays add the scorecard in desk/scorecards/). No scheduler is installed; Rajiv decides when to add one.

### Faster discovery and promotion (added 29 Sep 2026, before the Wed 30 Sep 14:30 UK open)
* Test cards (algo/cards/<id>.py) run through `python3 -m algo.harness <id>` or `--all`: costs, optional beta adjustment, t clustered by week or month, both halves, a placebo of random entries, P(mean > 0) after a 50% haircut. Gate: P at least 0.85, both halves positive, placebo p at most 0.10 (and at least 20 trades). Every run is counted in algo/data/tests_ledger.csv. A pass registers the edge as TESTED, a fail goes to DEAD-ENDS.md.
* `python3 -m algo.replay` runs each daily edge over the last 252 sessions using only data up to each day; rows are marked source=replay.
* WATCH to PAPER now needs the test gate AND replay plus forward rows with n at least 30 (or 40 trading days and 10 rows), mean above zero, above the 2 sigma floor. Small live eligibility counts forward rows only, and it is still only a flag: Rajiv decides through ladder_human.json.
* `python3 -m algo.living preopen` writes the morning brief (red folder events in UK time, earnings, market state, PAPER edges, NQ desk status, warnings).


## 2026-10-03 note (Claude)
Book risk is now computed from true daily marks for all 18 sources (desk/book_risk/book_true_20261003.md), so the earlier line that full book risk is unavailable no longer holds. It is retrospective and in sample. The 0.29 ceiling, the drawdown governor, the earnings OFF control and the rule that only forward evidence (intents priced after the exit, verified captures) can reach SMALL_LIVE are unchanged.
