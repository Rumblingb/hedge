# EARNINGS_WING_CHEAP_IV_v1, pre registration

FROZEN on 2026-10-05 (UK). Version 1. Research only: no orders, no keys, no sizing. Source: outputs/robust/r14_100x.md (run 2 Oct 2026), section 3b, the rule "implied below own median past move" at 2.0 implied moves.
Nobody may change any line below. A different rule is a new pre registration with new fresh events. The evidence log is desk/prereg/EARNINGS_WING_CHEAP_IV_v1.log.jsonl (append only, hash chained).

## Hypothesis

When a stock's options price its earnings move below the stock's own median past earnings reaction, the far out of the money wings (2.0 implied moves) have a positive net expected value after costs, because the straddle is cheap relative to how far the stock usually moves.

## Exact rule

* Qualifying event: a US earnings report of a stock in the universe below, after 2026-10-05, where the implied move is strictly below the median of that stock's own absolute reaction day moves over all its previous earnings events (at least 4 previous events are required, otherwise the event does not qualify).
* Implied move: the price of the at the money straddle on the entry close, on the nearest expiry on or after the reaction day (within 9 days), divided by the stock price.
* Entry: the close before the reaction (after close reports: the report day close; before open reports: the prior day close). Buy ONE out of the money call and ONE out of the money put, each struck at 2.0 implied moves from the stock price (nearest listed strike). A side needs an entry price of at least $0.05, otherwise no ticket for that side.
* Exit: sell both at the close of the reaction day. No ladder, no use of the reaction day high, no other strike, no calls only version, no run up filter.

## Universe

Primary (held out): the genie earnings universe (EARN_UNIVERSE in algo/genie_edges.py, 62 large caps) minus the 18 names of the r14 study, which leaves 48 names. The held out set is the one that counts for the pass condition.
Secondary (reported, never counted toward the pass): the 18 r14 names (AAPL ADBE AMD AMZN AVGO COIN CRM GOOGL META MSFT MSTR MU NFLX NVDA ORCL PLTR SMCI TSLA), fresh events only.

## Costs

Cost per side is the larger of $0.01 and 5 percent of the premium (the r14 rule), paid on the entry and on the exit. The log must also record the actual bid and ask at entry and exit when they exist.

## What counts as a fresh independent event

One qualifying report is one event (its call and put are one cluster). Only reports dated after 2026-10-05 count. The 551 events of r14 (2018 to Sep 2026, 18 names) are the discovery sample and are excluded.

## Pass condition (evaluated once, at exactly 40 qualifying fresh events on the primary universe; no peeking and no optional stopping)

All four must hold. Event return = (sum of the two tickets' net results) divided by (sum of the two entry premiums), after costs.
1. The 5th percentile of the mean event return is above zero (bootstrap of the 40 events, 10,000 resamples, seed 20261005).
2. The mean event return is above zero in each half (first 20 events and last 20).
3. The mean event return stays above zero after removing the single best event.
4. Executable: at least 20 of the 40 events have entry and exit taken from synchronized bid and ask quotes with size. With fewer, the best possible verdict is "positive on prints or daily closes, UNVERIFIED as executable".
If all four hold the hypothesis stays alive as a hedge candidate and still gets no size from this document; if any fails it is closed as a dead end. A report must always show: independent events, tail concentration, executable entry and exit, net expected value, and that the rule was selected from 66 earnings wing variants in r14. The control (reports where the implied move is NOT below the median) is reported next to it and is not part of the pass.

## Known weaknesses at the freeze (from r14)

77 qualifying events, 153 tickets: mean +42 percent, median minus 98 percent, mean without the top 1 percent minus 10 percent, 5.2 percent reached 10x, haircut score 0.69 (a heuristic, not a probability), placebo p 0.09, halves +34 and +49 percent, chance of a losing year 46 percent. Daily closes of far out of the money options can be stale last trades, so every multiple is an upper bound. Selected from 66 variants. The expected qualifying rate is about 14 percent of reports, so 40 events on 48 names takes roughly 18 months.

## Evidence log

The living daily run appends a line to the log only when a qualifying fresh event occurs. Whether an event qualifies needs the implied move, so the inputs for each report are supplied in algo/data/prereg/earnings_inputs.json (event id, implied move, median past move, number of past events, strikes) by whoever pulls the option data; the daily run evaluates the rule and logs only qualifying events. Reports that do not qualify are listed in algo/data/prereg/pending.json for audit and are not in the evidence log. Outcome lines are appended only by an explicit call with the real entry and exit data. Lines are never edited or removed; each carries the hash of the line before it.
