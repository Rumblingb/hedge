# NFP_OPTION_ENTRY_v1, pre registration

FROZEN on 2026-10-05 (UK). Version 1. Research only: no orders, no keys, no sizing. Source: outputs/robust/r14_100x.md (run 2 Oct 2026), section 3a, the "best looking example".
Nobody may change any line below. If the idea needs a different rule, it is a new pre registration with a new name and new fresh events. The evidence log is desk/prereg/NFP_OPTION_ENTRY_v1.log.jsonl (append only, hash chained).

## Hypothesis

QQQ same day options bought on the morning of the US payrolls release (Non Farm Payrolls) have a positive net expected value after costs, because the release day gives the underlying a fat tail move that a cheap far out of the money option owns.

## Exact rule

* Event day: the day of the US Employment Situation (Non Farm Payrolls) release. By default the first Friday of the month; if the file algo/data/prereg/nfp_dates.json lists the official release dates, those dates are used instead.
* At 10:30 ET (15:30 UK) buy ONE QQQ 0DTE out of the money call and ONE QQQ 0DTE out of the money put. For each side the strike is the one whose premium is closest to $0.10 (an entry price of at least $0.02 is required, otherwise no ticket for that side).
* Hold both tickets to the 16:00 ET close. The exit value is the intrinsic value at the closing cross. No stop, no ladder, no early exit, no second entry time.

## Universe

QQQ only. Same day expiry only. Nothing else may be added, including other times of day, other premiums, SPY, or other event days (CPI, FOMC and gaps all failed in r14).

## Costs

Cost per side is the larger of $0.01 and 5 percent of the premium (the r14 rule). Cash settled finish pays no exit cost. The log must also record the actual bid and ask at entry when they exist.

## What counts as a fresh independent event

One NFP morning is one event: the call and the put of that day are one cluster. Only events dated AFTER 2026-10-05 count. The r14 sample (QQQ 0DTE 2022-11-02 to 2026-07-24, about 41 NFP mornings, 80 tickets) is the discovery sample and is excluded, and so are the NFP days between 25 Jul and 5 Oct 2026, which happened before this freeze.

## Pass condition (evaluated once, at exactly 24 fresh events, about two years; no peeking and no optional stopping)

All four must hold. Event return = (sum of the two tickets' net results) divided by (sum of the two entry premiums), after costs.
1. The 5th percentile of the mean event return is above zero (bootstrap of the 24 events, 10,000 resamples, seed 20261005).
2. The mean event return is above zero in each half (the first 12 events and the last 12).
3. The mean event return stays above zero after removing the single best event (tail concentration).
4. Executable: at least 12 of the 24 events have entry and exit taken from synchronized bid and ask quotes with size (fill basis bid_ask in the log). With fewer, the best possible verdict is "positive on prints, UNVERIFIED as executable".
If all four hold, the hypothesis stays alive as a hedge candidate and still gets no size from this document. If any fails, it is closed as a dead end. A report must always show: the number of independent events, tail concentration, executable entry and exit, net expected value, and that this rule was selected from 264 QQQ 0DTE variants in r14.

## Known weaknesses at the freeze (from r14, so nobody oversells it)

80 tickets in about 3.7 years. Mean +159 percent, median minus 100 percent, mean without the top 1 percent of tickets +44 percent, 3.8 percent of tickets reached 10x. Haircut score 0.71 (a heuristic from the t statistic, not a probability), below the 0.85 gate. Halves +34 and +284 percent. Same rule at 12:00 and 13:30 ET loses (mean minus 33 to minus 79 percent). Probability of a losing year at 0.25 percent risk per ticket: 44 percent. It was the best looking of 264 variants, so the discovery numbers are biased upward.

## Evidence log

The living daily run appends one line to the log only when a qualifying fresh event occurs (an NFP day after 2026-10-05 whose session has finished). An outcome line is appended later, only by an explicit call (algo/prereg.py record_outcome) with the real entry and exit data. Lines are never edited or removed; each carries the hash of the line before it.
