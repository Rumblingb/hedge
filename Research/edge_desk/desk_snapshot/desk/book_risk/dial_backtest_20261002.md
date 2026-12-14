> **STALE CLAIMS NOTE (3 Oct 2026).** The dial is withdrawn and disabled in code (Codex review, 2 Oct): this walk forward used the smeared series, so its claimed benefit is not established. Do not quote it. Corrected results: desk/book_risk/book_true_20261003.md (true daily marks to market for all 18 sources, built causally; the gate, the demotions and the book scale are there). Codex's review of 2 Oct (desk/CODEX-REPAIRS-20261002.md) found that the figures below spread each trade's final result over its earlier holding days, which understates risk, and that the correlation, autocorrelation, worst day and week, drawdown and scale numbers built on them cannot be relied on. Nothing below has been deleted.

# Aggression dial, walk forward test, 2026-10-02 17:03 UK

Period 2000-03-01 to 2026-10-02, 16 edges, decisions each month from earlier data only. Both arms: half Kelly weights re-estimated every month times 0.3, per edge 6 percent worst day cap, drawdown governor. The dial arm also multiplies each edge by 0.25 to 1.5 from its recent record against its own earlier history (126 day window) and its record by regime tag.

| | growth % a year (log) | max drawdown % | worst day % | Sharpe | vol % |
|---|---|---|---|---|---|
| fixed | 63.1 | 39.1 | -8.24 | 3.97 | 16.2 |
| dial | 62.3 | 40.5 | -8.16 | 3.97 | 16.0 |

* first half: fixed growth 88.1 percent, max DD 39.1; dial growth 82.9 percent, max DD 40.5.
* second half: fixed growth 38.1 percent, max DD 26.5; dial growth 41.6 percent, max DD 23.8.

Checks: growth higher NO; max drawdown not worse NO; worst day not worse yes; growth higher in both halves NO.
Mean multiplier 0.946; edges above 1 in 46 percent of edge months, below 1 in 48 percent.

Verdict: the dial is LEFT OFF (failed: growth higher, max drawdown not worse, growth higher in both halves). Parameters were fixed before the run (window 126 days, thresholds as in the docstring), nothing was tuned. A first version that also pulled the multiplier down in a straight line between expectation and the floor was run once and also lost (growth 58.5 against 63.1 percent), so that unrequested rule was removed. Both arms use walk forward half Kelly x 0.3, the governor, and 6 percent worst day caps.
