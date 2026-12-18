# The blackbox

One system on the Mac mini that runs the whole desk from start to finish: research and edges, intents, settling, total positions and risk across every account, a plan to grow equity with each payout, and AI only where it has earned a place. Its only purpose is to grow its strategies over time and take profit. It is paper and shadow until Rajiv arms it. Nothing in it can send an order.

Written 6 Oct 2026. Code: algo/blackbox.py, algo/accounts.py, algo/capital.py, algo/portfolio2.py, algo/local_ai.py. Tests: tests/test_blackbox.py.

## What runs, and when (UK time)

| phase | when | what it runs, in this order |
|---|---|---|
| preopen | 14:05, Monday to Friday | pre open brief, check every intent chain, total risk, news tone (only if the local Ollama passes its health check), health, status |
| dip | 20:50, Monday to Friday | the SPY and IWM overnight dip check (paper journal), status |
| close | 21:25, every day | market state, gamma cache, true book marks, the risk guard, genie plan, intents (GLD and NQ), settle, intraday paper, BTC Sunday, shadow book, second shadow portfolio, evidence, ladder, prereg, scorecard on Fridays, health, status |
| weekly | Saturday 09:00 | backtest stats, card harness, replay, multiple testing, true book review, second portfolio replay, scorecard, edge scoreboard (desk/SCOREBOARD.md), entry and exit timing review (desk/TIMING_REVIEW.md), a check that the Claude research task ran |
| monthly | day 1, 10:00 | true book review, risk guard, payout and capital plan |

Run one by hand: `python3 -m algo.blackbox run --phase close`. Look first with `--dry-run`: it takes the lock, checks that every step is wired, runs nothing and writes no marker. `--phase auto` is what the scheduler calls: it picks the phase whose time slot is due now.

The close phase uses the same step names and log lines as `python3 -m algo.living daily`, so the daily health check reads either one the same way.

## One run per period, whoever calls

* A lock (a file lock the operating system releases even after a crash) means a second caller at the same moment sees "busy" and does nothing.
* A marker file (algo/data/blackbox/markers/PHASE_KEY.json) means a finished run is never repeated. The key is the UK date, or the ISO week for weekly, or the month for monthly.
* A failed run may be tried again, three attempts at most. After that it says "gave up" and waits for a person. `--force` overrides, and only a person should use it.
* `python3 -m algo.living daily` takes part in the same marker for the close phase. After 21:20 UK it claims the close marker, and a second call the same day is skipped with a clear message (`--force` runs it again). Before 21:20 UK it runs unmarked, so a morning catch up never blocks the evening run.

## Fail closed

The first step that raises an error blocks every later step that would plan new risk: the genie plan, intents, the shadow book, the second portfolio and the capital sizing. Steps that only settle, record or report still run, so the alert is accurate. The risk guard runs before any planning: if a hard limit is breached it raises, and nothing new is planned until a person looks.

Every run writes three files. desk/HEALTH.md is the health check plus any open alert. desk/BLACKBOX_STATUS.md is one page with the phases, this run's steps, total risk, both shadow portfolios, capital and intents. desk/BLACKBOX_ALERT.md lists every open alert. An alert closes when its phase later runs ok, or when a person acknowledges it with `python3 -m algo.blackbox ack ID`. Another phase running fine never hides it.

## Total risk across accounts

algo/data/accounts.json is a template Rajiv fills by hand: name, type (Topstep combine, Topstep XFA, Alpaca paper, Alpaca live, IBKR), balance, loss room, contract caps, what the account follows, and any open positions. Every account starts disabled. Nothing is fetched and nothing is guessed. algo/accounts.py adds up the open risk and exposure of the shadow book, the prop journal intents and every enabled account, and checks hard limits:

* open risk per account at most half of the loss room Rajiv typed, and no room typed means no risk allowed
* contracts per symbol at most the account's cap, and at most 2 micro contracts on a Topstep account (the research says 1 to 2), no full size futures there
* shadow book: sleeve scale at most 0.29, open risk at most 6% of equity, gross at most 1.5 times equity
* a position with no stop or no price counts as unknown risk, and unknown risk is a breach
* the drawdown governor below 1.0 is a warning that freezes growth

A person may tighten a limit in the file, never loosen it. `accounts.can_open()` is the one question any future execution layer has to ask before sizing a trade. It only answers yes or no with reasons.

## Capital and payouts

The written policy is desk/CAPITAL_PLAN.md and its numbers are in algo/data/capital_policy.json. Payouts are typed by Rajiv in algo/data/payouts.csv and never inferred. The size dial only moves up one step at a time, and only when the evidence ladder, the drawdown governor and the loss streak rules all allow it. The page shows projected paths with honest ranges, replay and forward kept apart.

## The second shadow portfolio

AI_CORE_TILTS (algo/portfolio2.py, desk/PORTFOLIO2.md): a core of always long equal risk QQQ, SPY, GLD and BTC, plus BTC trend, Monday QQQ, IBS QQQ and GLD Donchian tilts at half size, from outputs/robust/ai_system.md. Each evening it writes its targets for the next session before that session opens (hash chained, algo/data/portfolio2/targets.jsonl). A session priced without a target on file is marked late and never counts as forward. It is reported next to the current shadow book every day. It starts flat, so it begins with no history, and its replay (weekly) is a separate line that is never mixed with forward.

## Where AI is used, and why

| where | what it does | why it is allowed | limits |
|---|---|---|---|
| Claude scheduled research and discovery (desk/run_research.sh, cloud scheduled tasks) | reads sources, finds ideas, writes hypotheses and notes | wide reading is what a model is good at | an idea is only a hypothesis. It must pass the deterministic harness, and the multiple testing table counts every try. The blackbox does not start it, it only checks it ran this week |
| Sonnet writing cards (algo/cards/g_*.py) | turns a hypothesis into a frozen test card | cheap and fast | the card is tested by code (harness gate, placebo, haircut). The model's words are never trusted |
| Codex audits through desk/HANDOFF.md | independent replays and reviews | it found the book smearing and the Connors and pairs failures | audits are read, not obeyed. File hashes are checked at every handoff |
| Local news tone (Ollama, algo/news.py) | scores RSS headline tone | free, local, context only | runs only if Ollama answers its health check. It never sizes or triggers anything |
| Jev (TypeSafe AI) | nothing today. Shadow only | no evidence of edge and nothing to test: no key, no saved forecasts, status ACCESS_REQUIRED | when a key exists, judge it only forward: the rule against Jev against a random veto, on every eligible signal, net cash and tail losses. It never sizes |

No AI sleeve sizes positions. The meta model failed its test (outputs/robust/ai_system.md): its direction hit rate of 52.5% to 53.4% did not beat simply guessing up (53.7%), its alpha against our own books was negative in every variant, and the placebo test did not reject luck. Sizing, risk limits, the payout split, the growth gates and the order path are plain code with tests.

## What this does not do

* It does not trade. Orders to the Alpaca paper account still go only through algo/run_daily.py plus algo/guard.py, run by hand or by the existing flow, and arming (algo/ARMED) is a human act. The blackbox imports none of those files, reads no key and never creates ARMED.
* It does not fetch balances or payouts. A person types them.
* It does not start the discovery task. The Claude scheduled task still does that.

## Scheduler (staged, not loaded)

The launchd file is desk/ops/com.rajiv.blackbox.plist. It calls `python3 -m algo.blackbox run --phase auto` at the times above and writes logs to algo/logs/blackbox_launchd.out and .err. It is generated by `python3 -m algo.blackbox plist` and a test keeps the file and the schedule in step. It has not been loaded.

Load it (one line):

`launchctl bootstrap gui/$(id -u) /Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/desk/ops/com.rajiv.blackbox.plist`

Unload it (one line):

`launchctl bootout gui/$(id -u)/com.rajiv.blackbox`

Things to know before loading:

* The slot times use the Mac's own clock, which must be Europe/London. If it is not, `--phase auto` still decides by UK time and runs nothing when no UK slot is due, but the slots would be missed, so fix the time zone first.
* A sleeping Mac misses slots. launchd runs a missed slot once on wake, and each phase has a tolerance window (close 2.5 hours, preopen 3 hours, dip 20 minutes, weekly 40 hours, monthly 5 days) after which it is skipped on purpose.
* macOS may block a launchd job from reading the Documents folder. If algo/logs/blackbox_launchd.err says "Operation not permitted", give the Python in the plist (/opt/homebrew/bin/python3) Full Disk Access in System Settings, or move the folder.
* In the one or two weeks a year when the US and UK clocks differ, the US close is an hour earlier in UK time. The close phase starts at 21:25 UK, which is after the close in every case, and the shadow book uses the 16:20 New York cutoff itself. The dip check at 20:50 UK is one hour late in those weeks. Check the dip rows by hand then.

The current cloud scheduled tasks can stay as a backup. Because of the markers, whichever of them or the launchd job runs the close phase second sees "already done" and does nothing. Cloud tasks that only write a brief are not marker aware and may repeat a brief, which is harmless.

Look at the state any time: `python3 -m algo.blackbox status` rewrites desk/BLACKBOX_STATUS.md and desk/BLACKBOX_ALERT.md without running anything.

Paper and shadow only. Nothing here sends an order.

## Catching up a missed period (7 Oct)
`python3 -m algo.blackbox run --phase close --any-time --for-date YYYY-MM-DD` runs a phase for an earlier period (marker key and for_date recorded, caught_up_at stamped) without blocking today's own run. Used on 7 Oct for the 6 Oct close, because the cloud scheduled tasks for 6 Oct (21:25 close and 20:50 dip) failed with a usage limit. The dip check for 6 Oct could not be rerun after the fact (the 20:50 UK snapshot is gone), so 6 Oct has no dip check row. Rule: a morning catch up is valid forward evidence for the close phase as long as the intent is written before the earliest fill (NQ_PDH_PDL_BREAK 14:01 UTC).

## Scoreboard and timing review (weekly)
algo/scoreboard.py writes desk/SCOREBOARD.md: true daily marks per rule, Sharpe, drawdown, worst day, rolling 2 year Sharpe, CUSUM and publication date break tests, halves, last 2 years, a verdict (MAKING MONEY, FADING, DISINTEGRATED, TOO FEW TRADES TO TELL, NEVER WORKED) and the book if only MAKING MONEY rules were kept. algo/timing_review.py writes desk/TIMING_REVIEW.md for the MAKING MONEY rules (frozen entry and exit alternatives, choose on the first 70 percent, confirm on the last 30 percent). Both are report only, both rebuilt by the weekly phase, neither can change a rule, weight or size.

