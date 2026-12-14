# TOM_HOLD5_v1, pre registration

FROZEN on 2026-10-08 (UK). Version 1. Research only: no orders, no keys, no sizing. Nothing has been run on this rule before this freeze: no replay, no look at the 5 day numbers.
Nobody may change any line below. A different hold length, filter or instrument is a new pre registration with a new name. The evidence log is desk/prereg/TOM_HOLD5_v1.log.jsonl (append only; created empty at the freeze).

## Hypothesis

SPY has a positive net expected return when it is bought at the close of the last trading day of the month and sold at the close of the 5th trading day of the next month, because month end and month start flows (salary and pension money, fund rebalancing, window dressing) lean one way around the turn of the month. This is the 5 day version of the turn of month idea. The desk already tests a 3 day version with a trend filter (TURN_OF_MONTH, tom_spy); this one has no filter and holds 2 days longer.

## Exact rule

* Instrument: SPY only, the dividend adjusted daily series (the harness load_daily series), one position, long only, notional 1.0, no stop, no trend filter, no volatility filter, no second entry.
* Month end: the last NYSE session of each calendar month (the NYSE calendar in algo/shadow_rules.py, last_of_month).
* Entry (day 0): buy SPY at the close of the month end session.
* Exit (day 5): sell SPY at the close of the 5th NYSE session after day 0. Day 1 is the first session of the new month, so the trade earns the returns of days 1 to 5 only.
* A month end or exit session with no SPY price is dropped and the drop is counted in the report.

Rule text sha256: 96f5dd746d2a643fce4f5905ba28919a2eacad75a4e63d9f126e03a5f2e5562b
The hash is of the five bullet lines above, joined by newline characters, with no trailing newline.

## Data

SPY daily bars, dividend adjusted, from the first SPY bar (1993) to the last month end whose exit session is complete before this freeze (entry Wed 30 Sep 2026, exit Wed 7 Oct 2026). Roughly 400 month ends. The NYSE calendar is the rule based one in algo/shadow_rules.py. Forward events: month ends dated after 2026-10-08, the first being Fri 30 Oct 2026 (exit Fri 6 Nov 2026).

## Costs

Headline: 1 bp per side (2 bp round trip), as the desk's other SPY cards. Stress: 5 bp per side (10 bp round trip). Both are reported; the gates below say which one each uses.

## Evaluation

Stage 1, historical replay, run once after this freeze through the harness (the run appends one line to algo/data/tests_ledger.csv with the numbers). One trade per month end, so each trade is its own month.
1. Net mean at 1 bp per side above zero.
2. Two halves: the events in time order are split into the first half and the second half; each half has a net mean above zero.
3. t statistic clustered by calendar month (also printed clustered by year). Holm adjusted one sided p of at most 0.05 inside the calendar and seasonal family of algo/multitest.py. Holm count: the ledger holds 55 ids today, 8 of them in the calendar and seasonal family (g_opex_wed, g_turn_of_month, monday_rebound_qqq, opex_wed_oc, tlt_monthend, tlt_monthend_lastday, tom_spy, w41_iwm_preholiday). This test makes it 56 ids and 9 in the family, so Holm is computed with m = 9 (row for TOM_HOLD5_v1 appended to the ledger at the freeze, with blank results, p counted as 1 until the run). The 3 day tom_spy result is not reused.
4. Placebo: 10,000 random 5 session windows of SPY inside the same date range (random entry close, same cost, seed 20261008). Placebo p = the share of placebo mean returns at or above the rule's mean. Needs p of at most 0.10.
5. Stress: net mean at 5 bp per side above zero.
6. Last 2 years reported separately: the 24 month ends from Oct 2024 to Sep 2026, mean, hit rate and worst trade, shown beside the full sample. It is not a threshold, except that a negative last 2 year mean caps the verdict at KEEP TESTING.

Stage 2, forward test: every month end after 2026-10-08 is one fresh event, logged in the evidence log by an explicit call with the real entry and exit closes. Report at 12 events (information only, never a stop) and judge at 24 events (about two years). The 12 event look cannot change the rule.

## Success and kill criteria

* PROMOTE to the next ladder step (paper, no size from this document): all of gates 1 to 5 pass, the last 2 year mean is not negative, and at 24 fresh events the forward net mean at 1 bp per side is above zero.
* KEEP TESTING: gates 1 and 2 and 5 pass but gate 3 (Holm), gate 4 (placebo) or the last 2 year sign fails. It stays in the ledger, gets no paper size, and only forward events can move it.
* KILL (recorded as a dead end in desk/DEAD-ENDS.md): net mean at 1 bp per side at or below zero, or either half at or below zero, or at 24 fresh events a forward net mean below zero. A killed rule is not retuned: no other hold length, no filter, no other index.

## Known weaknesses at the freeze

The turn of month effect is a published idea, so the history is not a clean out of sample test: the direction was known before this test. The 5 day length is not tuned in this document, but the desk already looked at the 3 day version, and days 1 to 3 of this trade are the same returns as TURN_OF_MONTH, so the two are strongly related and this is not independent evidence. The effect may have faded in recent years, which is why the last 2 years are shown on their own. With about 400 trades, one per month, the t statistic is modest even for a real edge of 20 to 30 bp, and the 24 event forward test has almost no power by itself (24 months of SPY has a standard error of roughly 60 to 90 bp per trade against a hoped for edge of a few tens of bp); the forward test can kill the rule or fail to confirm it, it cannot prove it.

## Evidence log

desk/prereg/TOM_HOLD5_v1.log.jsonl, append only, created empty at the freeze. Each line, when added, carries the sha256 of the line before it, the month end date, the real entry close and exit close, costs, and the net result. Lines are never edited or removed. algo/prereg.py does not run this one automatically (its SPECS list covers only the NFP and earnings tests), so the lines are added by hand or by the harness run that implements this rule.
