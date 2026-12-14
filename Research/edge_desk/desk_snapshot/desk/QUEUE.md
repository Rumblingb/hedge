# Research queue, 2 October 2026

Current priority order. Historical queue preserved in the 2 October source snapshot. Research only. No scheduling or data purchase.

1. **Repair daily risk evidence.** Reconstruct actual positions, entry and exit dates, cash, fees and daily marks for all book edges. Start with the three Connors rules on cached SPY/QQQ OHLC, next session open fills, fixed sleeve capital and no hindsight return allocation. Pass: future suffix changes cannot alter any earlier return; realized trade ledger reconciles to daily wealth. Full book readiness stays false while any source is missing.
2. **Earnings gap retest.** Keep OFF. Obtain an authorised point in time universe including delisted stocks and dated announcements. Compare stock drift, beta and random entry controls, split chronologically, include borrow and fill costs. No current-survivor sample may clear the gate. Blocked on appropriate data coverage and licensing.
3. **Forward evidence capture.** Separate replay, reconstruction and genuinely captured paper intent. Store decision and intended entry timestamps before the entry; join later quotes/fills and outcomes by identifier. No retrospective same-close entry may count toward promotion. Require settled verified forward rows and an independent risk review. Existing rows are retained.
4. **Portfolio controls.** Apply the 0.29 research ceiling and new governor to every plan. Recompute portfolio cash, gross and risk from the corrected causal ledger, preserve incomplete coverage, stress aligned exposures and correlated families. Validate the 0.5% per-position risk proposal only with specified stops/defined loss; notional is not loss-at-risk. No scale increase from the reduced three-source diagnostic.
5. **QQQ options execution realism.** Keep short-expiry option claims in research. Synchronous bid/ask quotes, delayed fills, exercise/assignment, share delivery and closeout costs are required. Investigate cash-settled alternatives only after data and instrument access are established. Do not treat cheap call wings as a hedge for a long equity book.
6. **Integration safety.** Legacy Alpaca writes disabled; new broker transports remain stubs. Read-only/shadow readiness needs exact account ownership, pending orders, fills, fresh quantity valuation, prior equity and reconciled exposure. No broker order calls in tests or research. Topstep remote order flow and Live Funded ProjectX access are prohibited by current official documentation. Written clarification on the actual device/location setup remains external.
7. **Diversification research.** Test genuinely distinct mechanisms such as cross-asset trend, carry and relative value with causal inputs and actual holding paths. Compare beta/residual returns and crisis overlap before adding another dip-buying variant. No automatic promotion or optimized selection on the same sample.
8. **100x research.** No tested predictive purchase edge passed. Retain as rejected/conditional research. Any convex allocation needs a stated payoff against the current book, realistic 2-cent fill economics and a total loss budget; no automatic ticket allocation.
9. **Watcher and events.** Offline fixture tests for event times, DST, stale observations and quiet vs missing-data state. Zero alerts in one run proves neither coverage nor successful market monitoring. Loop and schedulers remain off.
10. **Aggression dial.** Disabled in code. Reconsider only with audited causal daily marks, frozen rules and sufficient genuine forward evidence. Six months alone is not proof.

Low-priority or blocked historical ideas remain in the preserved queue snapshot and DEAD-ENDS.md. Do not duplicate prediction-market collection or Bill/Hermes jobs.

2026-10-03 shadow book follow ups: (1) after about 60 closed live shadow trades per edge read the review table (desk/shadow, algo/data/shadow/review_table.json) before changing any rule; (2) the condor is modelled from the underlying with a fixed 0.10 credit, replace with real quotes if LSEG option quotes become affordable; (3) SPY_NEG_GAMMA_5D is TESTED with a paper journal only, judge it against the dip edges for overlap; (4) gamma rows need a daily evening update, check the 0.05 GB per update log in algo/data/gamma_pull_log.jsonl.


## 2026-10-03 (Claude): after Codex's 2 Oct review
- DONE: true daily marks for 18 sources, corrected book study, demotions (6 to WATCH weight 0 in the shadow book), corrected book scale applied to genie and shadow book, intent capture, read only reconciliation, handoff log.
- NEXT: forward evidence now only comes from intents priced after the exit session (source=intent) and verified captures; the first settled intents arrive after the next sessions. Nothing promotes to SMALL_LIVE from reconstructed rows.
- NEXT: rebuild the book study when the three NQ prop sources have more than the current lab history; revisit the demotions only on new evidence (a fresh causal replay), not on a retrospective fit.
- OPEN for Rajiv: the 0.29 scale stays a research ceiling. desk/BOOK.md still says full book risk is unavailable; the corrected study is desk/book_risk/book_true_20261003.md (Codex owns BOOK.md, not edited).

## 5 Oct 2026 (Claude)
* Rajiv decision: set LSEG_AUTOMATED_OK=1 only after confirming the vendor terms allow automated pulls.
* Rajiv decision: the six rules flagged for review in desk/EVIDENCE.md (multiple testing) need a human call on demotion.
* Ask LSEG whether QQQ or SPY option bid and ask with sizes exist; until then the condor stays weight 0.
* Prereg logs fill only when a fresh NFP or earnings event qualifies; nothing to do by hand. No sizing attached.

## 6 Oct 2026 (Claude)
* Owners of run_r13_*.py, run_topstep_tf.py, run_nq_es_topstep.py, run_exits.py: rerun with Topstep costs ($1.22 per micro round trip, $3.78 per NQ round trip). They still use $0.74.
* If the health check lists a missed run you have looked at, add its date to algo/data/health_ack.json (a list of dates).

## 6 Oct, forward rules follow up (Claude)
- Needs daily runs: Yahoo keeps about 8 days of 1m bars, and the NQ ATR window is short until 14 sessions accumulate.
- Review both rules after 30 forward trades; NQ Holm 0.066, GLD best of 6 in a gold bull run.

## 6 Oct, blackbox follow up (Claude)
- Rajiv to review desk/CAPITAL_PLAN.md and fill algo/data/accounts.json by hand (balances, loss room), then decide on loading the launchd file (one line in desk/BLACKBOX.md).
- Type any payout into algo/data/payouts.csv; nothing is inferred.
- Check the first forward target of the second portfolio (written by the 21:25 UK close run) and the dip check hour in the weeks the US and UK clocks differ.

- 7 Oct (Claude): read desk/SCOREBOARD.md and desk/TIMING_REVIEW.md. TURN_OF_MONTH time5 exit wins out of sample in the timing review (t about 2.0, seven alternatives tried), so it is a lead for a pre registered test, not a change. Cloud scheduled tasks can fail on usage limits (6 Oct close and dip did): the Mac plist stays the intended primary once Rajiv loads it.
