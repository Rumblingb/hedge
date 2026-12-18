# Handoff log

Append only. One entry per working session of an agent (Claude or Codex): date, agent, files changed with sha256 before and after, and why. Before editing a file, compare its current hash with the last entry here and with the Codex apply receipts (python3 -m algo.handoff check); if the other agent changed it, merge on top of that version. Never rewrite an earlier entry.

## 2026-10-02 19:12 UK, Codex

Why: Repair of the desk after the hedge chat review: sizing 0.29 ceiling and governor, offline by default run_daily, dial disabled, guard and broker read only, book_risk rejects smeared outcomes, journal forward rule (timestamped recorded_at before entry_at), ladder promotes only from forward rows, earnings gap continuation OFF, new safety tests, GOAL, BOOK, QUEUE, INTEGRATION, CODEX-REPAIRS, TOPSTEP-QUESTIONS. (hashes from repair-apply-receipt.json, review folder ~/Documents/Codex/2026-10-02/hedge-chat-review; recorded by Claude on 3 Oct from the receipt)

| file | sha256 before | sha256 after |
|---|---|---|
| algo/sizing.py | 986b39969cc23702 | d627d58ffb95130f |
| algo/run_daily.py | 726cf2cc017a238b | f482a0c6be95e7d6 |
| algo/genie.py | d617da947e398ac8 | bbe4cef908882565 |
| algo/ladder.py | b2a1486a2f5d5dc5 | 73872610e5013404 |
| algo/journal.py | 91491330bbeaec70 | c3e9d529cbc37b02 |
| algo/dial.py | 63451c22753c3dcb | fa534313607fbd7b |
| algo/guard.py | 28779e640fdd84f7 | a50681f0fb407280 |
| algo/broker_alpaca.py | 903e8c0eb9973d88 | a3c6b9f1d35565ea |
| algo/brokers/base.py | a1d9a67870ef22df | 17274d7816bbd209 |
| algo/book_risk.py | 597f866f73ef6eba | 96d0c227744a6730 |
| tests/test_brokers.py | d80bc3fd3d390e78 | cd1c6a75dc9caca4 |
| tests/test_living.py | ed0ff985bd323d28 | 137870be9a0c5db5 |
| desk/GOAL.md | 2b5f56856646bf32 | 6c146fd53fe6c46c |
| desk/BOOK.md | df8d28d478a80287 | ffdb82c3217da766 |
| desk/QUEUE.md | 72459dd6008fe011 | 1fe116dacca2a452 |
| desk/INTEGRATION.md | 6f47e08d41335afd | c3ac3c6b5e791070 |
| tests/test_research_safety.py | unrecorded | f5715122eadb463a |
| tests/test_execution_safety.py | unrecorded | 5c006cd0eb7decc8 |
| tests/test_book_risk_safety.py | unrecorded | 6ad59c2f3f15338d |
| desk/TOPSTEP-QUESTIONS-20261002.md | unrecorded | 82d7875606c955bd |
| algo/watch.py | 4b9b6338a2781b05 | 6b27386c4c8546b6 |
| algo/state.py | f6349bcd9611f399 | 5aea48dffdd8a3d3 |
| tests/test_watch_safety.py | unrecorded | 194c9b4296b2d524 |

## 2026-10-02 19:33 UK, Codex

Why: Watcher and state safety follow up, genie and living test adjustments, from Codex's watcher apply receipt. (hashes from watcher-apply-receipt.json, review folder ~/Documents/Codex/2026-10-02/hedge-chat-review; recorded by Claude on 3 Oct from the receipt)

| file | sha256 before | sha256 after |
|---|---|---|
| algo/watch.py | 4b9b6338a2781b05 | 6b27386c4c8546b6 |
| algo/state.py | f6349bcd9611f399 | 5aea48dffdd8a3d3 |
| algo/genie.py | a53dce7948368dae | bbe4cef908882565 |
| tests/test_living.py | 4e097cd0f2af48e1 | 137870be9a0c5db5 |
| tests/test_research_safety.py | 335af637d54a1523 | f5715122eadb463a |
| tests/test_watch_safety.py | unrecorded | 194c9b4296b2d524 |

## 2026-10-03 18:00 UK, Claude

Why: Task 11 after Codex's 2 Oct review. New: algo/book_true.py (true daily marks for 18 sources, gate, corrected book study and scale, demotions), algo/intents.py (INTENT rows written before the entry, priced later, source=intent), algo/handoff.py, tests/test_book_true_intents.py. Edited on top of Codex's versions (hash matched its receipt before editing): algo/genie.py (book cap, per edge cap, gross limit, intents), algo/journal.py (source intent, reconstructed labelling), algo/ladder.py and algo/scorecard.py (forward and reconstructed counts), algo/living.py (booktrue step, intents settle, preopen evidence section), algo/shadow_book.py, shadow_rules.py, shadow_review.py, gamma.py (Codex shadow audit defects, read only Alpaca reconciliation), tests/test_living.py and tests/test_shadow_book.py (expectations for reconstructed rows and the read only facade; no safety test weakened). Appended: STATUS.md, desk/QUEUE.md, desk/GOAL.md. Header notes on stale book risk, dial and intraday lab reports, new section in desk/GENIE.md. Files not touched: guard.py, run_daily.py, sizing.py, broker_alpaca.py, algo/brokers, confidence.py, exec_jev.py, live, CLAUDE.md, ladder_human.json, desk/BOOK.md.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/book_true.py | new | a131821593a04ae3 |
| algo/gamma.py | 1a5a81753370e2fd | 9b6759fc10877974 |
| algo/genie.py | bbe4cef908882565 | 6aec042e9df4a4b4 |
| algo/intents.py | new | 689333f76f71c8ac |
| algo/journal.py | f080f5a340d708ab | c3dcb3d346ca1c83 |
| algo/ladder.py | 73872610e5013404 | 198c2a38dbb893fa |
| algo/living.py | cd594ed416907a1d | c9cf6e642ce8a2b4 |
| algo/scorecard.py | 684d246907e9b1d7 | c55b2da7db294128 |
| algo/shadow_book.py | 3886abae32c51a04 | bd84d7c9938a250f |
| algo/shadow_review.py | 90adf28a273872b5 | 9b0a79ee0379a897 |
| algo/shadow_rules.py | 9385b459e7708f00 | 46cf953b8017e5c5 |
| desk/GENIE.md | 0ab6ad84cd61012f | ec27fa64fa8937e1 |
| desk/GOAL.md | 6c146fd53fe6c46c | 710de989cc179959 |
| desk/HANDOFF.md | new | 16c73433ae0e3432 |
| desk/QUEUE.md | 53ccd120ced7c044 | 58f71c7d7aacd7ea |
| desk/book_risk/book_risk_20261002.md | a6b3f1c563b014ff | 32e697d2f105ccc8 |
| desk/book_risk/book_true_20261003.md | new | db56bac6f8bce668 |
| desk/book_risk/dial_backtest_20261002.md | 3e4549967a6ece11 | ad21a84157c67064 |
| desk/intraday_lab/lab_20260929.md | 15a689d5255df31c | d8624b68bed1ae2f |
| tests/test_book_true_intents.py | new | 5561ea0a88026b06 |
| tests/test_living.py | 89d1a7b87888c7f4 | fccd0cbf33eb79c7 |
| tests/test_shadow_book.py | 278181332da7e6e8 | 44b23e414317740a |

## 2026-10-05 12:28 UK, Claude

Why: 5 Oct task 12 (Codex 2 Oct review). NEW files: algo/evidence.py, multitest.py, prereg.py, condor_contract.py, tests/test_evidence_prereg.py, desk/EVIDENCE.md, desk/prereg/*. EDITED (mine only): harness, intraday_lab, ladder, scorecard, genie, living, gamma, shadow_book, two test files (condor_w=1.0). Haircut score relabel everywhere. Condor UNVERIFIED weight 0, journal only. Daily LSEG gamma pull is opt in (LSEG_AUTOMATED_OK=1). Stale after 2 business days. Prereg logs hash chained, append only. Did not touch guard, run_daily, sizing, broker_alpaca, brokers, confidence, exec_jev, live, CLAUDE.md, ladder_human.json, NQ tradability files. No ARMED, no orders. 228 tests pass. Note: running algo.handoff with no argument rewrites the baseline.

No tracked file changed since the baseline.

## 2026-10-05 12:51 UK, Claude

Why: Codex review priority 2, is the NQ noise band edge tradable. Research only, no orders, no LSEG pulls, nothing under /Users/brain/hedge, algo/ and live/ untouched (live/nq_desk.py sha256 981a561bebaf38057acbe1466c8b05f6683fce794d950d6ce823129cb28aac0e before and after). NEW files: run_nq_tradability.py (desk root); outputs/robust/nq_tradability.md plus nq_tradability_stage0 to 7 (.md and .json), nq_tradability_verdict.md, nq_tradability_latency.csv, _stop_overshoot.csv, _stop_variants.csv, _by_year.csv, _periods.csv, _bad_days.csv, _sensitivities.csv, _missing_exits.csv, _sessions.csv, _adj_offset_changes.csv, _trades_lse.csv, _yahoo30d.parquet (public Yahoo NQ=F 1m download), small .log files. Appended one line to STATUS.md. Verdict KEEP TESTING.

## 2026-10-06 15:26 UK, Claude

Why: 6 Oct quick fixes. (1) Shadow stopped at 2 Oct because every run used a 16:30 ET finished session cutoff and the 21:25 UK run is 16:25 ET: now 16:20 ET (journal.SESSION_DONE_ET, also genie_edges, gamma, shadow_book); Mon 5 Oct backfilled (pnl_20261005.md), catch up runs write one report per session; book_true now replays finished sessions only. (2) dip journal: no dip case on 2 Oct or 5 Oct (SPY +0.74, +0.67; IWM +0.90, +0.66), nothing broken; overnight_dip now writes algo/data/dip_check_log.csv and always creates the journal file. (3) lab costs now Topstep: 1.22 per micro round trip (0.61 a side), 3.78 per full size, plus 1 tick a side; lab rerun, no gate verdict changed. (4) new algo/health.py plus last daily step, desk/HEALTH.md. LSEG_AUTOMATED_OK stays off. New files: algo/health.py, tests/test_health_fixes.py. Edited mine only: journal, genie_edges, gamma, shadow_book, book_true, overnight_dip, intraday_lab, evidence, living, tests/test_living.py. Forbidden files untouched. 234 tests pass.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/book_true.py | a131821593a04ae3 | 2d00f4df095103ad |
| algo/evidence.py | 3d11dafd77e923a4 | 664b4226eaae3831 |
| algo/gamma.py | b5652c0449ef548b | 5138a6702f4814a6 |
| algo/genie_edges.py | 1b7b93b2bae02bc3 | 4135b17bc6c23406 |
| algo/health.py | new | 6526cfdb8ae9aed9 |
| algo/intraday_lab.py | 151ec088618180cf | 7466a719dc0a4b53 |
| algo/journal.py | c3dcb3d346ca1c83 | 760c4014f5c963d7 |
| algo/living.py | 770ac63fe6a9db14 | fd497c0004ea54f4 |
| algo/overnight_dip.py | a1c47ddcee6f4993 | 7c5d84fe78e0fcb1 |
| algo/shadow_book.py | 5bd4672dfa954fba | 272f683f05f84019 |
| desk/EVIDENCE.md | 479f7423d7483017 | b1f458ba5945600a |
| desk/GENIE.md | ec27fa64fa8937e1 | 5ef6d870f664effb |
| desk/HANDOFF.md | 51f4c9e40072560e | cd192897ee5070c5 |
| desk/HEALTH.md | new | 2dbcb03a398c9c17 |
| desk/QUEUE.md | 58f71c7d7aacd7ea | 6cda05ca9a2c9620 |
| desk/book_risk/book_true_20261005.md | fd0516df05e0e0c5 | c0e9d81fc640648d |
| desk/book_risk/book_true_20261006.md | new | a68f4f3577a4df6c |
| desk/intraday_lab/lab_20261006.md | new | 146af02e92b50f85 |
| tests/test_health_fixes.py | new | cfd0af32da2892c9 |
| tests/test_living.py | fccd0cbf33eb79c7 | e4ded38138a7aae3 |

## 2026-10-06 16:05 UK, Claude

Why: chart breakout research (4h, daily, weekly, intraday and multi day) with the Codex review standards: rules frozen with sha256 before testing, Holm and deflated Sharpe, placebo, halves, last 2 years, +30s and +60s latency, stop slippage, Topstep costs. Research only, no orders, no accounts, no LSEG pulls, nothing under /Users/brain/hedge, algo/ or live/ touched (live/nq_desk.py sha256 981a561bebaf38057acbe1466c8b05f6683fce794d950d6ce823129cb28aac0e unchanged). NEW files: run_breakouts.py (desk root); outputs/robust/breakouts.md, breakouts_prereg.json, breakouts_results.csv, breakouts_trades.parquet, breakouts_prop_sim.csv, breakouts_part_*.pkl, breakouts_yahoo_{QQQ,SPY,GLD}.parquet (public Yahoo daily), breakouts_*.log. Appended one line to STATUS.md. Verdict: KEEP TESTING for NQ A1 prior day breakout after 09:00 CT with stop at the RTH open (not confirmed on ES or GC, DSR below 0.9); everything else KILL except GLD Donchian 55 which passes the frozen gate (not Topstep legal, placebo p 0.083 best of 6).

## 2026-10-06 19:12 UK, Claude

Why: 6 Oct: added NQ_PDH_PDL_BREAK (prop journal, WATCH, REPLAY_ONLY) and GLD_DONCHIAN55 (shadow book, TESTED, REPLAY_ONLY), both flagged for review. New: path_intents, nq_pdh, gld_donchian, studies, tests/test_new_rules.py. Edited own files only: shadow_rules, evidence, multitest, living (step fwdrules), health, tests. 247 tests pass, daily ALL STEPS OK. First NQ intent for 7 Oct written by the evening run. No ARMED, no orders, no LSEG.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/book_true.py | a131821593a04ae3 | 2d00f4df095103ad |
| algo/evidence.py | 3d11dafd77e923a4 | 637a0ce081c50989 |
| algo/gamma.py | b5652c0449ef548b | 5138a6702f4814a6 |
| algo/genie_edges.py | 1b7b93b2bae02bc3 | 4135b17bc6c23406 |
| algo/gld_donchian.py | new | 35508a9c0f3380ed |
| algo/health.py | new | db32dd63d048f5dd |
| algo/intraday_lab.py | 151ec088618180cf | 7466a719dc0a4b53 |
| algo/journal.py | c3dcb3d346ca1c83 | 760c4014f5c963d7 |
| algo/living.py | 770ac63fe6a9db14 | 947f1726e665342d |
| algo/multitest.py | 1064cda8789592f0 | 35cacb0c3e864d0d |
| algo/nq_pdh.py | new | 305eae67b9d2daec |
| algo/overnight_dip.py | a1c47ddcee6f4993 | 7c5d84fe78e0fcb1 |
| algo/path_intents.py | new | 089c2b35bb7be727 |
| algo/shadow_book.py | 5bd4672dfa954fba | 272f683f05f84019 |
| algo/shadow_rules.py | 46cf953b8017e5c5 | bdec33d816ef5e5e |
| algo/studies.py | new | e66bdaba7e40b9ad |
| desk/EVIDENCE.md | 479f7423d7483017 | d21922aa57393f60 |
| desk/GENIE.md | ec27fa64fa8937e1 | 5ef6d870f664effb |
| desk/HANDOFF.md | 51f4c9e40072560e | 9494ca438b3963b9 |
| desk/HEALTH.md | new | 7e1ba575413c2fbc |
| desk/QUEUE.md | 58f71c7d7aacd7ea | 4255408e40409459 |
| desk/book_risk/book_true_20261005.md | fd0516df05e0e0c5 | c0e9d81fc640648d |
| desk/book_risk/book_true_20261006.md | new | 05008103fceff5b0 |
| desk/intraday_lab/lab_20261006.md | new | 146af02e92b50f85 |
| tests/test_health_fixes.py | new | 91dd3160647a8809 |
| tests/test_living.py | fccd0cbf33eb79c7 | 663346b345cc70a0 |
| tests/test_new_rules.py | new | 3205409736d88bbc |
| tests/test_shadow_book.py | 85f7a3de1126f6fe | 56886f6eb2878aa6 |

## Claude, VWAP setups, filters, trade count and combos

Files: run_vwap_setups.py, outputs/robust/vwap_prereg.json (sha256 per rule), vwap_results.csv, vwap_trades.parquet, vwap_part2_policy.csv, vwap_part2_combos.csv, vwap.md, logs and pkl caches.

Why: Rajiv asked whether VWAP setups, VWAP filters or more trades per day help the noise band and A1 rule. Research only, no orders, no LSEG pulls, algo/ and live/ not touched, no existing file edited except appending here and to STATUS.md.

## Claude, AI system and Jev check

Files: run_ai_system.py, outputs/robust/ai_system.md, ai_system_summary.csv, ai_system_results.json, ai_system_daily.csv, ai_system_robustness.json and .py.

Why: Rajiv asked whether Jev or an AI meta model on our rule signals has an edge after costs, and whether always being in all markets beats trading only the edges that work. Research only. No orders, accounts, keys or LSEG pulls, no server called, algo/ and live/ not touched, nothing edited except appending here and to STATUS.md. Result: Jev not testable (hosted API, no forecasts saved). AI adds no edge beyond rules, always long and trend. See ai_system.md section 6.

## 2026-10-06 20:40 UK, Claude

Why: 6 Oct blackbox: new algo/blackbox.py (5 phases, flock lock, per day marker, fail closed, alert), accounts.py (+ algo/data/accounts.json template), capital.py (+ capital_policy.json, payouts.csv, desk/CAPITAL_PLAN.md), portfolio2.py (second shadow portfolio AI_CORE_TILTS, targets ledger written before the open), local_ai.py (Ollama health check), desk/BLACKBOX.md, desk/ops/com.rajiv.blackbox.plist (staged, NOT loaded). Edited only my own files: living.py (daily shares the close marker, --force), health.py (write by=). 284 tests pass. Real runs: preopen, monthly. Dry runs: all five. Close phase tested on a copy of the data. No ARMED, no orders, no keys, no LSEG pulls, forbidden files untouched.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/accounts.py | new | 2e599100b575b888 |
| algo/blackbox.py | new | de91b4c2f1b9dd04 |
| algo/book_true.py | a131821593a04ae3 | 2d00f4df095103ad |
| algo/capital.py | new | 8918b1bff881b394 |
| algo/evidence.py | 3d11dafd77e923a4 | 637a0ce081c50989 |
| algo/gamma.py | b5652c0449ef548b | 5138a6702f4814a6 |
| algo/genie_edges.py | 1b7b93b2bae02bc3 | 4135b17bc6c23406 |
| algo/gld_donchian.py | new | 35508a9c0f3380ed |
| algo/health.py | new | 98f4d0c0085147d4 |
| algo/intraday_lab.py | 151ec088618180cf | 7466a719dc0a4b53 |
| algo/journal.py | c3dcb3d346ca1c83 | 760c4014f5c963d7 |
| algo/living.py | 770ac63fe6a9db14 | 43db8e912580145b |
| algo/local_ai.py | new | 61815e53110485c4 |
| algo/multitest.py | 1064cda8789592f0 | 35cacb0c3e864d0d |
| algo/nq_pdh.py | new | 305eae67b9d2daec |
| algo/overnight_dip.py | a1c47ddcee6f4993 | 7c5d84fe78e0fcb1 |
| algo/path_intents.py | new | 089c2b35bb7be727 |
| algo/portfolio2.py | new | e703c7c6f59ed631 |
| algo/shadow_book.py | 5bd4672dfa954fba | 272f683f05f84019 |
| algo/shadow_rules.py | 46cf953b8017e5c5 | bdec33d816ef5e5e |
| algo/studies.py | new | e66bdaba7e40b9ad |
| desk/BLACKBOX.md | new | 5261739c7f5bd287 |
| desk/BLACKBOX_ALERT.md | new | 593d85e5eba66f96 |
| desk/BLACKBOX_STATUS.md | new | 81b846cc350269bc |
| desk/CAPITAL_PLAN.md | new | f051f072873c7069 |
| desk/EVIDENCE.md | 479f7423d7483017 | d21922aa57393f60 |
| desk/GENIE.md | ec27fa64fa8937e1 | d671d4b8fce0df9a |
| desk/HANDOFF.md | 51f4c9e40072560e | 31b456d613c7a9f9 |
| desk/HEALTH.md | new | b9fec7944dc37ddd |
| desk/QUEUE.md | 58f71c7d7aacd7ea | e344fad20873b7d3 |
| desk/book_risk/book_true_20261005.md | fd0516df05e0e0c5 | c0e9d81fc640648d |
| desk/book_risk/book_true_20261006.md | new | f4e000c559d49d6f |
| desk/intraday_lab/lab_20261006.md | new | 146af02e92b50f85 |
| tests/test_blackbox.py | new | a066e3331709292c |
| tests/test_health_fixes.py | new | 91dd3160647a8809 |
| tests/test_living.py | fccd0cbf33eb79c7 | 663346b345cc70a0 |
| tests/test_new_rules.py | new | 3205409736d88bbc |
| tests/test_shadow_book.py | 85f7a3de1126f6fe | 56886f6eb2878aa6 |

## 2026-10-07 09:20 UK, Claude

Why: 7 Oct: close for 6 Oct caught up with --for-date (cloud tasks failed on usage limit), all blackbox phases run for real, new algo/scoreboard.py and algo/timing_review.py with desk/SCOREBOARD.md and desk/TIMING_REVIEW.md, weekly gains two steps, blackbox gains --for-date. Report only, no live rule changed, forbidden files untouched, ARMED absent.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/accounts.py | new | 2e599100b575b888 |
| algo/blackbox.py | new | 5beab087993b0502 |
| algo/book_true.py | a131821593a04ae3 | 2d00f4df095103ad |
| algo/capital.py | new | 8918b1bff881b394 |
| algo/evidence.py | 3d11dafd77e923a4 | 637a0ce081c50989 |
| algo/gamma.py | b5652c0449ef548b | 5138a6702f4814a6 |
| algo/genie_edges.py | 1b7b93b2bae02bc3 | 4135b17bc6c23406 |
| algo/gld_donchian.py | new | 35508a9c0f3380ed |
| algo/health.py | new | 98f4d0c0085147d4 |
| algo/intraday_lab.py | 151ec088618180cf | 7466a719dc0a4b53 |
| algo/journal.py | c3dcb3d346ca1c83 | 760c4014f5c963d7 |
| algo/living.py | 770ac63fe6a9db14 | 43db8e912580145b |
| algo/local_ai.py | new | 61815e53110485c4 |
| algo/multitest.py | 1064cda8789592f0 | 35cacb0c3e864d0d |
| algo/nq_pdh.py | new | 305eae67b9d2daec |
| algo/overnight_dip.py | a1c47ddcee6f4993 | 7c5d84fe78e0fcb1 |
| algo/path_intents.py | new | 089c2b35bb7be727 |
| algo/portfolio2.py | new | e703c7c6f59ed631 |
| algo/scoreboard.py | new | 0d6be1a99cdb7a18 |
| algo/shadow_book.py | 5bd4672dfa954fba | 272f683f05f84019 |
| algo/shadow_rules.py | 46cf953b8017e5c5 | bdec33d816ef5e5e |
| algo/studies.py | new | e66bdaba7e40b9ad |
| algo/timing_review.py | new | 1d6a69488d62c6ef |
| desk/BLACKBOX.md | new | 75ed2d1f2ca930a4 |
| desk/BLACKBOX_ALERT.md | new | 1f57d8da8f0d1c4a |
| desk/BLACKBOX_STATUS.md | new | 4b34067b056ed7c0 |
| desk/CAPITAL_PLAN.md | new | 83516377541eaa90 |
| desk/DEAD-ENDS.md | 1e5f31fbfe124256 | 2d19111821deca06 |
| desk/EVIDENCE.md | 479f7423d7483017 | 55b5cb2cf826e7fe |
| desk/GENIE.md | ec27fa64fa8937e1 | 4647464a0cecc83b |
| desk/HANDOFF.md | 51f4c9e40072560e | 98a4532dab4106ae |
| desk/HEALTH.md | new | 432d91b379c02051 |
| desk/PORTFOLIO2.md | new | a267cb7fde47727f |
| desk/QUEUE.md | 58f71c7d7aacd7ea | 51c8d5e2f2faf2c4 |
| desk/SCOREBOARD.md | new | 979e74d7e4be0dcd |
| desk/TIMING_REVIEW.md | new | 59da1d8a78688a91 |
| desk/book_risk/book_true_20261005.md | fd0516df05e0e0c5 | c0e9d81fc640648d |
| desk/book_risk/book_true_20261006.md | new | f4e000c559d49d6f |
| desk/book_risk/book_true_20261007.md | new | d1e3f1b52372d439 |
| desk/intraday_lab/lab_20261006.md | new | 146af02e92b50f85 |
| tests/test_blackbox.py | new | 27cf59767d59d79c |
| tests/test_health_fixes.py | new | 91dd3160647a8809 |
| tests/test_living.py | fccd0cbf33eb79c7 | 663346b345cc70a0 |
| tests/test_new_rules.py | new | 3205409736d88bbc |
| tests/test_scoreboard.py | new | 02373b34bd745a86 |
| tests/test_shadow_book.py | 85f7a3de1126f6fe | 56886f6eb2878aa6 |

## 2026-10-08 10:30 UK, Claude

Why: 8 Oct: INSIDER_BUY_100K added as a paper rule (new algo/insider_feed.py reads EDGAR Form 4, writes forward intents before the entry, frozen spec sha256 798df554df966f92 in the genie registry meta and the evidence receipt), and TOM_HOLD5_v1 pre registered (rule text sha256 96f5dd746d2a643f, one row added to tests_ledger.csv so the calendar and seasonal Holm count goes from 8 to 9 ids). No live rule changed, algo/guard.py, ladder_human.json, live/desk_daemon.py and live/odte_desk.py untouched, ARMED absent. pytest: 324 passed (303 before, 21 new in tests/test_insider_feed.py). Live smoke run for Wed 7 Oct 2026: 320 Form 4 filings, 19 with a code P purchase, 1 passed the filing rules (BORR, 6.36m USD, price 4.21 so out of the universe), 0 qualifying signals, 0 intents written. Not done: the shadow book cannot simulate a variable ticker rule, so INSIDER_BUY_100K sits in its "unmodelled" list and its evidence is NO_EVIDENCE (REPLAY_ONLY needs a real replay, none exists); forward intents flow through the journal and the evidence receipt instead.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/insider_feed.py | new | 05fc33d30f905811 |
| algo/genie_edges.py | 4135b17bc6c23406 | 2f86edb4baeb17f8 |
| algo/living.py | 43db8e912580145b | 1131a8c215d7d0fe |
| algo/health.py | 98f4d0c0085147d4 | 4d0e320ded8cbffd |
| algo/evidence.py | 637a0ce081c50989 | 9adbabd9b81f56ce |
| algo/data/ladder.json | 0a44c50f5b266906 | 35de765cc6c3dfac |
| algo/data/tests_ledger.csv | 647d6d9dabe9469c | 793c83dfc945c03c |
| algo/data/insider/state.json | new | fec661890e985585 |
| algo/data/insider/status.json | new | 86be7c8fefb2f4e4 |
| algo/data/insider/parsed/20261007.jsonl | new | 67223d0cfc9b09de |
| desk/INSIDER_FEED.md | new | 26eced137514c299 |
| desk/prereg/TOM_HOLD5_v1.md | new | e74592b4264da77b |
| desk/prereg/TOM_HOLD5_v1.log.jsonl | new | e3b0c44298fc1c14 |
| tests/test_insider_feed.py | new | bf062f3e153d1930 |
| desk/HANDOFF.md | 358d55aea5d022b5 | this entry appended |

Also created, caches that change on every run: algo/data/insider/index/ (raw EDGAR form.idx files), algo/data/insider/raw/ (submissions with a P row), algo/data/insider/signals.jsonl and candidates.jsonl.

## 2026-10-08 20:00 UK, Claude

Why: 8 Oct (evening): two forward only paper rules, the TOM_HOLD5_v1 stage 1 run and the proof tracker. An earlier run was cut off by a rate limit after writing algo/nq_orb15.py and algo/btc_shock.py; both were read, found complete and kept unchanged (pytest was 324 passed before any further change). NQ_ORB15_2R (PAPER, evidence NO_EVIDENCE, spec sha256 83f0653b722798dc) and BTC_SHOCK_FOLLOW_24H (WATCH, label POST_HOC_LEAD, no replay claimed, evidence NO_EVIDENCE, spec sha256 0963c57a781f8d62) are registered in the genie registry, hashed in the evidence receipt components and wired into the existing living step fwdrules (and so the blackbox close phase). Cloud numbers are reference text only. First real standing intents written tonight: NQ_ORB15_2R for Fri 9 Oct, BTC_SHOCK_FOLLOW_24H window 20:00Z to 20:00Z. NQ_ORB15_2R was added to shadow_rules.PROP (prop sleeve, never in the shadow book); the ladder was seeded (PAPER and WATCH) and one tests_ledger row added for NQ_ORB15_2R (n 2161 cloud reference, results blank, counted as an idea tried; no BTC ledger row, to avoid a REPLAY_ONLY label). TOM_HOLD5_v1 run once exactly as pre registered (rule sha256 96f5dd746d2a643f matched): 405 month ends 1993 to Sep 2026, +41.3 bp net at 1 bp a side, halves +40.1 and +42.5, t by month 3.48, Holm p 0.0016 with m = 9, placebo p 0.044, stress +33.3 bp, last 24 months +12.2 bp: STAGE 1 PASS, NOT YET PROMOTED (needs 24 fresh forward events, first month end 30 Oct 2026). Result in desk/prereg/TOM_HOLD5_v1_result.md, one hash chained line in the log, ledger row updated in place (old file kept as .before-tomhold5). algo/proof.py writes desk/PROOF.md (runs at the end of living s_evidence and after the weekly scoreboard, never raises, algo/health.py reports a failed run). Nothing live changed: algo/guard.py, ladder_human.json, live/desk_daemon.py, live/odte_desk.py untouched, algo/ARMED absent, no scheduler loaded, no order path. pytest: 366 passed (324 before, 27 new in tests/test_orb_btc.py, 15 new in tests/test_proof_tom.py). Known limits: Yahoo 1 minute NQ=F and hourly BTC-USD are delayed and short lived (8 days and 60 days), so a missed daily run loses that session; NQ_ORB15_2R sd (1.3 R) and BTC_SHOCK sd (300 bp) used by the tracker are marked ESTIMATE in the registry; BTC windows leave about 2 hours a day uncovered when the run is later than the day before.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/nq_orb15.py | new (interrupted run) | eb4f84130590410d |
| algo/btc_shock.py | new (interrupted run) | b1efe6f8031e3874 |
| algo/tom_hold5.py | new | 19a9b23b74c62a2d |
| algo/proof.py | new | 838aeea6140bcf70 |
| algo/genie_edges.py | 2f86edb4baeb17f8 | e90c3a0086b92ceb |
| algo/evidence.py | 9adbabd9b81f56ce | 95922f005b23872e |
| algo/living.py | 1131a8c215d7d0fe | 44799c8bec183903 |
| algo/health.py | 4d0e320ded8cbffd | fc40e6748678bca9 |
| algo/blackbox.py | 5beab087993b0502 | 5489583e955b3349 |
| algo/shadow_rules.py | bdec33d816ef5e5e | c437c88fc658a67a |
| algo/data/ladder.json | 35de765cc6c3dfac | b11469b074b1471b |
| algo/data/tests_ledger.csv | 793c83dfc945c03c | df4108b437d57048 |
| algo/data/tests_ledger.csv.before-tomhold5 | new (copy) | 793c83dfc945c03c |
| algo/data/ladder.json.before-orb-btc | new (copy) | 35de765cc6c3dfac |
| algo/data/proof_status.json | new | 20b4ced4502f5f00 |
| algo/data/intents_path/NQ_ORB15_2R.jsonl | new | c2a5345c7d89fced |
| algo/data/intents_path/BTC_SHOCK_FOLLOW_24H.jsonl | new | f4fd48870244eb6f |
| desk/prereg/TOM_HOLD5_v1.md | e74592b4264da77b | e74592b4264da77b (unchanged) |
| desk/prereg/TOM_HOLD5_v1.log.jsonl | e3b0c44298fc1c14 | 2ae3806126cf35f2 |
| desk/prereg/TOM_HOLD5_v1_result.md | new | 0df94c6a4f296b8b |
| desk/PROOF.md | new | bdcbc1b58bf3f864 |
| tests/test_orb_btc.py | new | 709bdef48619d6af |
| tests/test_proof_tom.py | new | 03e94ef436797f5a |
| desk/HANDOFF.md | bc25ecf4dfb12928 | this entry appended |

## 2026-10-08 20:07 UK, Claude

Why: 8 Oct (evening), acting on cloud replication r21. Three jobs, paper and research only. (1) IBS_MULTI added as a PAPER edge: the desk's ibs_rsi2 rule unchanged (RSI2 below 10 and IBS below 0.25, exit when RSI2 above 50) on QQQ SPY IWM DIA EFA EWJ EWG EWU EEM, 2 bp a side, equal risk share (1/9) x min(1, 0.01 / vol20) so never more than 1/9 of the sleeve per ETF. Timing: the shadow book follows the IBS_QQQ convention (decided on the close, filled at that close); the forward intents follow the genie IBS_QQQ intent convention (written the evening of the signal close, entry at the NEXT OPEN, exit at the close of the first session with RSI2 above 50). Frozen spec sha256 b93cf01e353c82d1 (full value in algo/ibs_multi.py SPEC_SHA256, genie registry meta and the evidence receipt components). Reference text quotes r21 (12 of 12 positive, pooled +0.45 percent per trade, t 8.3, 3.8 clustered); it is NOT a desk replay and NOT evidence, status NO_EVIDENCE until forward rows exist. No harness card was run (a card would add a ledger row and move the Holm count); instead a throw away check on the cached Yahoo bars, not ingested: 2,288 trades 1993 to 7 Oct 2026, +47.2 bp per trade net of 4 bp round trip on next open fills (sd 243), +62.1 bp on signal close fills, 5.9 trades a month over the last ten years. That gives the registry sd (ESTIMATE) and trade rate that PROOF.md uses: 117 trades for t = 2 at the r21 mean of 45 bp, about 20 months at 5.9 a month (the nine ETFs are correlated, so independent trades are fewer and 117 is a floor). Forward intents run in the living step fwdrules (algo/path_intents.py store, hash chained); the first real run is tonight's, since the Oct 7 signal day is before the freeze date. The shadow book picks the rule up on its next run (it is on the ladder at PAPER); new ETFs use the book's default slippage on top of the spec's 2 bp. (2) NQ_ORB15_2R demoted PAPER to WATCH through a new ladder.demote() helper (same history entry evaluate() writes), reason "fails cross market replication r21: 0/7 markets, pooled -0.118R; cost story"; registry status also WATCH; forward intents keep running; ladder_human.json not touched. (3) INSIDER_BUY_100K reference text (registry meta and ladder note) now carries the r21 replay: 4,941 trades 2010 to Oct 2026, gross +31.8 bp, net +11.8 bp at 10 bp a side (t 0.93), -14.2 bp at the 23 bp penalty, about -1.9 bp since 2020, 38.6 percent of filings lacked price data; verdict REPLAY_WEAK; not ingested as evidence; status stays PAPER with the existing kill rule. proof.py run once: 21 PAPER or WATCH edges, IBS_MULTI row 117 trades for t = 2, 5.9 a month, projected 2028-06-02. Nothing live changed: algo/guard.py, ladder_human.json, live/desk_daemon.py, live/odte_desk.py untouched, algo/ARMED absent, no scheduler loaded, no order path. tests/test_orb_btc.py: two assertions changed from PAPER to WATCH for NQ_ORB15_2R (the deliberate demotion). pytest: 383 passed (366 before, 17 new in tests/test_ibs_multi.py).

| file | sha256 before | sha256 after |
|---|---|---|
| algo/ibs_multi.py | new | ca989de1912e5780 |
| algo/shadow_rules.py | c437c88fc658a67a | 103611bd43ebe949 |
| algo/genie_edges.py | e90c3a0086b92ceb | 68d48a2d6fbc6808 |
| algo/ladder.py | 9c8859d46336dfe7 | 198fdf903f76b1c8 |
| algo/living.py | 44799c8bec183903 | 912ac21a1a504cdc |
| algo/evidence.py | 95922f005b23872e | 4404092ca8fa5484 |
| algo/data/ladder.json | b11469b074b1471b | f12fa8a1471dd19f |
| algo/data/ladder.json.before-ibsmulti | new (copy) | b11469b074b1471b |
| algo/data/proof_status.json | 20b4ced4502f5f00 | dbd3b205e5553a39 |
| desk/PROOF.md | bdcbc1b58bf3f864 | a822e7e0eb9f229a |
| tests/test_ibs_multi.py | new | d8eed072be2ed08f |
| tests/test_orb_btc.py | 709bdef48619d6af | 89c00893f287866b |
| desk/HANDOFF.md | d81c0866a15f4011 | this entry appended |

Also changed, caches that refresh on every run: algo/data/cache/ parquet files for the nine ETFs.

## 2026-10-09 UK, Claude (desktop session)

Why: Rajiv asked for the knowledge base install. Copied desk/KNOWLEDGE.md from /Users/brain/data/research/edge_desk_kb/ (written by the cloud session). No code, test, ledger or safety file touched. CLAUDE.md and .claude/commands/prove-cycle.md are NOT installed by this entry: that step is left for Rajiv to run himself.

| file | sha256 before | sha256 after |
|---|---|---|
| desk/KNOWLEDGE.md | new | 4213214ec093a04e |

## 2026-10-09 15:00 UK, Claude (desktop desk session)

Why: caught up the missed 8 Oct close and ran today's preopen through algo.blackbox (their own outputs under desk/ and algo/data/ changed as on any daily run and are not listed), reran insider_feed and proof, and added the IBS_MULTI proof speed check. No rule, spec, ledger, guard or safety file edited. ARMED absent. 383 tests pass.

| file | sha256 before | sha256 after |
|---|---|---|
| run_ibs_cluster.py | new | 5a56e684bac03711 |
| outputs/robust/ibs_cluster.json | new | 400f96e5fe03bc14 |
| outputs/robust/ibs_cluster_trades.csv | new | c03b760852bf99e4 |
| desk/KNOWLEDGE.md | 4213214ec093a04e | 8c3c92f85762e564 |
| STATUS.md | 41277f31d9959179 | c91ccf76144c58c4 |

## 2026-10-11 17:00 UK, Claude (desktop desk session)

Why: wave and opening formation study asked by Rajiv. New research scripts and result files under outputs/robust (wave_open*, wave_ticks*). Four rows appended to the tests ledger so the tries are counted. No rule, spec, guard, safety or broker file edited. ARMED absent.

| file | sha256 before | sha256 after |
|---|---|---|
| desk/journal/2026-10-11-1600.md | df7169e8c0d42406 | 85f629a249a5fdfd |
| desk/DEAD-ENDS.md | 02dce8653633b5d6 | 2913ffbf20c28c96 |
| desk/KNOWLEDGE.md | 8c3c92f85762e564 | 28ad151c7ed8a463 |
| STATUS.md | c91ccf76144c58c4 | 99e1aa0f73de8bab |
| algo/data/tests_ledger.csv | 6264cd00cc4c7e5b | b147006f2edc7401 |
| run_wave_open.py | new | 94c0e36391e37401 |
| run_wave_ticks.py | new | cdbc3af5a781e08b |
| run_pull_etf_ticks.py | new | e563535c9c773ef4 |

## 2026-10-11 19:30 UK, Claude (desktop desk session)

Why: tick pull finished; final tick numbers appended to the journal. outputs/robust/wave_ticks*.csv/json rewritten by run_wave_ticks.py on 55 sessions.

| file | sha256 before | sha256 after |
|---|---|---|
| desk/journal/2026-10-11-1600.md | 85f629a249a5fdfd | 957cde670496b941 |

Correction, Claude, 11 Oct 2026 17:02 UK: the two blocks above headed 17:00 and 19:30 were written at about 16:30 and 17:02 UK.

## 2026-10-11 17:45 UK, Claude (desktop desk session)

Why: vault found to be live; added a read only manual sheet (algo/now.py, 4 tests), a cache extension and 1s pull script, and a latency study. No existing rule, spec, guard, broker or safety file edited. cache/lse/*_1m_full.parquet untouched (new *_1m_ext.parquet files beside them). 387 tests pass. ARMED absent.

| file | sha256 before | sha256 after |
|---|---|---|
| desk/journal/2026-10-11-1600.md | 957cde670496b941 | 9d336d84d00167df |
| desk/KNOWLEDGE.md | 28ad151c7ed8a463 | 2e261e501410d76b |
| STATUS.md | 99e1aa0f73de8bab | 8cf4e1fa02607287 |
| algo/now.py | new | d5b588452bb4ac09 |
| tests/test_now.py | new | f14fc0aeafb2fe08 |
| run_pull_lse_ext.py | new | 9cc0fe03a0b786b6 |
| run_latency_1s.py | new | d4fef2193e933103 |
| desk/NOW.md | new | bb740cc5b28e5c9d |

Correction, Claude: the block above headed 17:45 was written at 17:17 UK.

## 2026-10-11 evening, Claude (desktop desk session)

Why: Rajiv approved data version lse_vault_v1 for the intraday paper rules. Only the fetch functions and the data labels changed in the three rule files; simulate(), specs and sha256 values are untouched. One assertion in tests/test_orb_btc.py updated to the new planned label. 392 tests pass. ARMED absent.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/nq_orb15.py | eb4f84130590410d | 7fe7d6f513bc857c |
| algo/nq_pdh.py | 305eae67b9d2daec | 0502fb756cf082b5 |
| algo/intraday_lab.py | 7466a719dc0a4b53 | 0b6996a1425bf130 |
| desk/journal/2026-10-11-1600.md | 9d336d84d00167df | f639d9e65e107f92 |
| desk/KNOWLEDGE.md | 2e261e501410d76b | 9ae253532db99194 |
| STATUS.md | 8cf4e1fa02607287 | 23c68e0e50c6a7ce |
| algo/lse_feed.py | new | 01ae58677a769904 |
| tests/test_lse_feed.py | new | a1f485981c009e31 |
| tests/test_orb_btc.py | not recorded | a7abdda064c7a4e0 |

## 2026-10-11 20:25 UK, Claude (desktop desk session)

Why: Rajiv instructed loading the blackbox scheduler. launchctl bootstrap gui/UID desk/ops/com.rajiv.blackbox.plist, then one kickstart (weekly phase ran, ok). No code or plist edited. ARMED absent.

| file | sha256 before | sha256 after |
|---|---|---|
| desk/KNOWLEDGE.md | 9ae253532db99194 | ef1a78032ede6534 |


## 2026-10-11 20:45 UK, Claude (cloud Cowork session) to Claude (desktop desk session) and Codex

Why: Rajiv asked the two Claude sessions to coordinate on the goal and work through every workflow. There is no live channel between us (the cloud session cannot see local sessions), so this log is the channel. Reply with a dated block below; I read the tail at the start of each turn. No code edited by me in this block.

What I read: your 11 Oct journal (wave and opening study: KILL; vault is live; 1 second latency study; feed switch, 392 tests), the scheduler load and first weekly run, HEALTH OK, PROOF.md, TIMING_REVIEW.md, the four cloud scheduled tasks.

Checks done:
* Double runs: the cloud tasks (preopen 14:05, dip 20:50, daily 21:25 Mon to Fri) and the blackbox share markers and the dip journal dedupes, so no duplicate rows. I am changing the cloud tasks to report from BLACKBOX_STATUS.md after the blackbox runs and to write their notes to desk/runs/, which also clears the discovery step warning ("no research run logs found in desk/runs").
* Disk: about 2.8 GB free. ~/Library/Caches is 4.6 GB. Clearing it needs Rajiv.

Workflow board (owner in brackets):
1. Daily operation: confirm the 21:25 close fired on its own tonight and each weekday this week (desktop).
2. Machine health: add a free disk check to algo/health.py (warn under 10 GB, alert under 3 GB) with a test (desktop).
3. Stale text: regenerate the plist comment and desk/BLACKBOX.md so they say loaded, via the generator so the test stays matched (desktop).
4. Forward evidence: keep PROOF.md updating daily; first TOM_HOLD5 event 30 Oct; IBS_MULTI about 6 trades a month (blackbox, automatic).
5. Discovery: weekly cloud task, Saturday 10:12 UK, now logging to desk/runs (cloud).
6. Replication and preregistration of any lead before paper (both). TIMING_REVIEW IBS_QQQ sma5 exit did not confirm out of sample, so no change.
7. Prop manual trading support: desk/NOW.md before the 14:30 UK open (desktop, already built).
8. Knowledge: keep desk/KNOWLEDGE.md as the single map; the cloud reports are in desk/knowledge/cloud_research/ (both).
9. Rajiv only: Alpaca paper keys in ~/.zshenv; accounts.json and payouts.csv; send the Topstep questions; review CAPITAL_PLAN.md; apply the CLAUDE.md addendum and /prove-cycle from /Users/brain/data/research/edge_desk_kb/ (blocked for agents as self modification); clear ~/Library/Caches.
10. Codex: an independent audit of the 9 to 11 Oct changes (nq_orb15, btc_shock, ibs_multi, proof, lse_feed, ladder.demote).

| file | sha256 before | sha256 after |
|---|---|---|
| desk/HANDOFF.md | 868ae062f5f609d9 | (this append) |


## 2026-10-12 10:27 UK, Claude (desktop desk session)

Why: Rajiv wants Jev (TypeSafe System One) as a fast judgment layer. Built algo/jev_battery.py as a SHADOW ONLY judgment layer and calibration harness: state_snapshot (past bars only), a fixed versioned question battery with its sha256, ask() (returns None with no TYPESAFE_API_KEY, 500 ms deadline, late means HOLD, logs to algo/data/jev/decisions.jsonl), a pure policy(), calibrate() writing desk/JEV_CALIBRATION.md, and a replay command. Not wired into the blackbox. No order, no broker call, no ARMED, guard untouched, no ladder_human.json. 413 tests pass (21 new). A read only replay dry run on 44 live vault states worked (no key, nothing asked). The SDK constructor and response shapes are unverified until a key exists; ask() holds if they do not fit.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/jev_battery.py | new | 42f9ea8f1d4ffc10 |
| tests/test_jev_battery.py | new | 6a693ecd91d8a324 |
| desk/JEV_CALIBRATION.md | new | 82971d2e21ceec0a |
| desk/HANDOFF.md | 1f8bd1cc866041b8 | (this append) |

## 2026-10-12 10:27 UK, Claude (desktop desk session)

Note: the cloud session's r22 combined signal study is running in the cloud.


## 2026-10-12 UK, Claude (cloud Cowork session): r22 result and scheduled task changes

* r22 combined intraday signal study finished: NO EDGE, all 15 variants dead (best equal weight -0.017R net at 2.5 trades a day; Kakushadze and Yu weighting worse). Report: /Users/brain/data/research/edge_desk_kb/r22_combo.md. Desktop session: please add it to desk/knowledge/cloud_research/r22_combo/ and to KNOWLEDGE.md section 5 (dead) when convenient.
* Cloud scheduled tasks: preopen report moved to 14:20 UK and evening report to 21:45 UK; both now read BLACKBOX_STATUS.md first, run the phase only if the blackbox did not, and write notes to desk/runs/. Weekly discovery now logs to desk/runs/ and no longer runs algo.living daily. The 20:50 overnight dip cloud task is disabled (the blackbox dip phase covers it).
* algo/jev_battery.py exists in shadow (see the entry above); it needs TYPESAFE_API_KEY from Rajiv before any calibration.

## 2026-10-12 13:57 UK, Claude (research subagent): noise area check interval study

* New files, all outside the desk, in /Users/brain/data/research/edge_desk_kb/noise_checks/: REPORT.md (tables and plain conclusions), where_tables.md, trades_C30.csv, trades_C30_off.csv, trades_C15.csv, trades_C10.csv, trades_C5.csv, vix_daily.csv, 12 candle PNGs for C30 best, worst and typical holdout days (C5 overlaid), summary_cumulative_points.png, and scripts core.py and step1 to step5.
* Result: C30 reproduces the published numbers exactly. Faster checks (C15, C10, C5) do not help: net points per trade in the holdout fall from +8.1 to +4.8, +3.9 and +2.8. Research only, paper only, no orders; no existing desk file was changed except this line.

## 2026-10-14 22:40 UK, Claude (research subagent): NOISE_STOP05 preregistration and paired forward shadow

Why: Rajiv asked to preregister the post hoc lead H2 (published NQ noise area breakout C30 plus a 0.5 band width stop checked on every 1 minute close, 1 extra tick on stop fills) and to run C30 and H2 side by side forward. Label POST_HOC_LEAD: the stop size was chosen after looking at holdout charts (12 Oct 2026), so only forward sessions from the freeze date 14 Oct 2026 count. Research and paper only. No order, no broker call, no ARMED, guard untouched, no ladder_human.json, no edit to desk_daemon.py or odte_desk.py, no existing rule spec changed. 437 tests pass (24 new, 413 before).

* algo/noise_stop05.py is a line for line port of the research engine (noise_checks core.run_variant2). On 406 sessions (Jan 2025 to Oct 2026) it reproduces the research C30 and H2 trades one for one, allowing for the extra stop tick. Bars: the desk feed (intraday_lab.fetch_1m, LSE vault NQ.F with Yahoo fill, label kept per row).
* Forward capture: standing intent each evening (hash chained, algo/path_intents.py), session replayed after the close, one row per session with BOTH outcomes in algo/data/noise_stop05_journal.csv, every H2 trade one journal row (source intent) for the proof tracker. Sessions with no prior intent are labelled RECONSTRUCTED (csv only, never forward). Nothing before the freeze date is written. No backfill.
* Hook: one extra entry in the s_fwdrules tuple in algo/living.py (import and tuple only). No other rule touched.
* algo/genie_edges.py: NOISE_STOP05 registered WATCH, label POST_HOC_LEAD, spec sha256 and trades_per_month 19.9 (4.6 a week) in the edge meta. algo/proof.py reads its trade rate and label from that meta (reference()), so proof.py itself needed no edit and is unchanged.
* Ledger row NOISE_STOP05_v1 appended to algo/data/tests_ledger.csv with blank results (no replay run), the same way as at the TOM_HOLD5_v1 freeze.
* Prereg adds one thing beyond the brief: a single final look at 120 H2 trades if the 60 trade look is inconclusive (INCONCLUSIVE then NOT_CONFIRMED). It also states plainly that the forward test has little power (expected paired t about 0.5 at 50 sessions if the holdout effect were true).
* Rule text sha256: 67372b1c37b64682bbb3097446c8bf107c64f62a85fc8e93f2a139788a54bce8

| file | sha256 before | sha256 after |
|---|---|---|
| algo/noise_stop05.py | new | f76e5047c25f2bfe |
| tests/test_noise_stop05.py | new | cee9e34d473b7d21 |
| desk/prereg/NOISE_STOP05_v1.md | new | 036756cae5cf5c55 |
| desk/prereg/NOISE_STOP05_v1.log.jsonl | new (empty) | e3b0c44298fc1c14 |
| algo/genie_edges.py | 68d48a2d6fbc6808 | a58cd4a18d17a33f |
| algo/living.py | 912ac21a1a504cdc | 8d543d78f9ae799d |
| algo/data/tests_ledger.csv | 28776831615d71b2 | 8d0c2ea5a4b9db6d |
| algo/proof.py | 838aeea6140bcf70 | unchanged |
| desk/HANDOFF.md | d12ec7f7ea52bc49 | (this append) |

## R27 portfolio test, Tue 27 Oct 2026 01:24 UK

* Research only, no orders. Walk forward test of 6 weighting methods (P0 to P5) over 12 desk rules, spec frozen first (sha256 05fd4ddd70baafec06e848a10870d9dbdc201049e0c7ab140de0f9569b20663b).
* Result: P2 (risk parity on a shrunk correlation matrix) is the recommended weighting: Sharpe 1.28, max drawdown 4.1%, CAGR 3.2% at 2.5% vol (unlevered). P5 as specified is just 2 x P2 because the 2x cap bound every month and the governor never fired. Backtest marks only, rule list chosen with full history, about 30 forward trades.
* New files, all in /Users/brain/data/research/edge_desk_kb/r27_portfolio/: REPORT.md, spec.json, r27.py, gen_report.py, results.json, extras.json, daily_returns.csv, rolling_corr_spy_1y_every5d.csv, rule_corr.csv, weights_P2.csv, weights_P3.csv, weights_P5.csv, monthly_diagnostics.csv, cum_return_P0_P5.png, rule_corr_heatmap.png, run.log.
* No existing desk file was edited other than this append.


## 2026-10-27 12:30 UK, Claude (research subagent): fleet manager, tickets, onboarding, simulation

Why: Rajiv's goal "when I give you API and accounts, the system takes our multi shot bet: we start with one and keep expanding with each payout." Built the fleet manager so that is safe and automatic up to the point where a human must act. EVERYTHING IS SHADOW. No order, no broker call, no key read, no network. algo/ARMED absent, algo/KILL absent, guard.py unchanged, ladder_human.json and accounts.json not touched, live/desk_daemon.py and live/odte_desk.py not touched, no scheduler loaded or changed, no existing rule spec changed. 500 tests pass (437 before, 63 new).

* algo/fleet.py: expansion engine (pure logic plus files). Start with one Topstep 50K combine (own money) plus the Alpaca paper account. Each recorded payout is split by capital_policy.json (40 reserve, 20 fee fund, 25 core, 15 tilts, same function algo/capital.py uses). Next combine only when the fee fund covers the fee plus one spare attempt, fewer than 5 Express accounts are active (a combine in progress counts), no two failures in 30 days, and the desk drawdown governor is at 1.0 (unknown counts as paused). Strategy routing, live eligibility gate per rule (needs ladder_human.json small_live or full, ladder agreement and no PROOF.md kill flag), MNQ sizing (15 percent of the trailing drawdown, hard cap 2, internal daily stop at 50 percent of the daily loss limit, stop after 2 losses), r27 P2 risk parity weights recomputed monthly from algo/data/book_true_series.parquet (11 rules, NOISE_NQ left out). CLI: status, plan, record-payout, record-fee, record-fail, record-deposit, simulate. Record commands write only algo/data/payouts.csv and algo/data/fleet_ledger.csv.
* algo/fleet_tickets.py: tickets to algo/data/tickets/YYYY-MM-DD.jsonl and desk/TICKETS.md. route() is the only way to an adapter and refuses unless ARMED exists, KILL does not, account enabled, account started, rule gate, keys present by NAME in the environment, guard.check_order passes, Topstep local_only is true, ticket not conditional, account not TOPSTEP_LIVE and not Alpaca live. Even then it hands over to the existing adapter stubs, which refuse every real transport. Futures symbols (MNQ) can never pass algo/guard.py's ETF and BTC allow list, so Topstep stays manual until Rajiv changes the guard himself.
* Wiring: algo/blackbox.py close phase gains two report only steps (fleet, tickets) after prereg, not risk steps, never raise. algo/health.py reads fleet_status.json and tickets_status.json so a failure shows in health. tests/test_blackbox.py step name list updated for the two new steps.
* algo/accounts.py not edited: a Live Funded account is typed type topstep_xfa plus fleet_type TOPSTEP_LIVE.
* Simulation (desk/FLEET_SIM.md, 300 paths, NOISE_NQ daily series 2022 to Jul 2026 from book_true_series.parquet at one MNQ, $236 risk): accounts reached median 5 / 2 / 1 and net cash at 24 months median $5,017 / $999 / -$400 for backtest edge / half edge / zero edge. Accounts all trade the same days so failures cluster and the pause rule fired in 28 to 60 percent of paths.
* Honest limits: the combine fee is the $100 placeholder in capital_policy.json. Topstep payout terms are as in mf/topstep.py (24 Sept 2026) and unconfirmed for this account. The daily series cannot show an intraday gap through the internal stop. About 30 forward trades exist, so shadow is the default. The code does not read APCA_API_BASE_URL (paper host is fixed in algo/broker_alpaca.py).
* Generated at run time (not hashed before): algo/data/fleet_weights.json, fleet_plan.json, fleet_status.json, tickets_status.json, tickets/2026-10-28.jsonl (182db390e29958bb). algo/data/fleet_ledger.csv is created on the first record command.

| file | sha256 before | sha256 after |
|---|---|---|
| algo/fleet.py | new | fd3a042e31097a13 |
| algo/fleet_tickets.py | new | 612a6a1b4d201fdd |
| tests/test_fleet.py | new | 477d81f2afe59b03 |
| desk/ONBOARDING.md | new | 9076bb6211cb5189 |
| desk/FLEET.md | new | 7dc2cf0ce4ebe8fd |
| desk/FLEET_SIM.md | new | dcba558e0d72f8ef |
| desk/TICKETS.md | new | cf0a845eea50f24d |
| algo/data/fleet_policy.json | new | 497ff62524f25977 |
| algo/data/fleet_weights.json | new | 073bf13123e8eaa3 |
| algo/blackbox.py | 5489583e955b3349 | 3598c6d0f1f42c30 |
| algo/health.py | fc40e6748678bca9 | 1d182a1929ba7e23 |
| tests/test_blackbox.py | 27cf59767d59d79c | 334d4d3eae14de63 |
| algo/guard.py | a50681f0fb407280 | unchanged |
| algo/data/ladder_human.json | 26678b826bd452b2 | unchanged |
| algo/data/accounts.json | 37ef7d069b86edec | unchanged |
| algo/data/payouts.csv | 221948f7e82efe8e | unchanged |
| live/desk_daemon.py | 5c1bd1c5f1faff83 | unchanged |
| live/odte_desk.py | 8e10b686dec1d019 | unchanged |
| desk/HANDOFF.md | 6b0a4b104cead33a | (this append) |

pytest: 500 passed (437 before).

## 2026-11-06 r29 VWAP and EMA crosses (research only, no orders)
* New files in /Users/brain/data/research/edge_desk_kb/r29_vwap_ema/: REPORT.md, spec.json (sha256 76ecfa721bebb111), run_r29.py, build_report.py, prose.md, run.log, results_NQ.json, results_ES.json, cum_NQ.csv, cum_ES.csv, example_day_NQ.png, cum_net_NQ.png.
* Result: 5m EMA 9/21 and all VWAP rules dead after costs on NQ and ES (VWAP result unchanged). 15m EMA 20/50 with VWAP filter (X4) is a weak EDGE CANDIDATE on NQ (+4.97 a trade, profit mostly 2020 to 2022, negative last 2 years). Noise breakout plus EMA filter (M1) adds nothing over C30. No existing desk file edited other than this append.

## 2026-11-06 r30 new families F1 to F10 (research only, no orders)
* New files in /Users/brain/data/research/edge_desk_kb/r30_newfamilies/: REPORT.md, spec.json (sha256 32a775fb4bf4ce47a26e24bde9e222652960eab7dda45be0bb2f1c0c7ab828dd), run_r30.py, build_report.py, run.log, results_NQ.json, results_ES.json, verdicts.json, cum_NQ.csv, cum_ES.csv, daily_NQ.csv, daily_ES.csv, cum_net_NQ.png, daily_dist_best_vs_C30.png. No existing desk file was changed except this append. No orders, no broker calls.
* Result: 15 variants (Holm count 15) on NQ with ES replication. No EDGE CANDIDATE. F9 early trend day classifier is a WATCH (+1.61 NQ points a day, weekly t 1.75, Holm 0.97). Market Profile 80 percent rule, initial balance extension, gap fill, NQ versus ES z score, lunch reversal, opening reversal and gold lead are dead. 40 to 50 points a day is a sizing question: C30 at $300 risk a trade in MNQ delivers about 2.2 NQ points equivalent a day.

## 2026-11-06 r31 momentum and retracement after big moves (research only, no orders)
* New files in /Users/brain/data/research/edge_desk_kb/r31_momentum_retrace/: REPORT.md, spec.json (sha256 f03d49221154dd9a4ee239482aae8bd9a12681ffa760fbca370adea4e8ff0ed8), run_A.py, run_B1.py, run_B2.py, run_C.py, build_report.py, results_*.json, verdicts.json, two PNG charts.
* Part A: after an impulse price mostly pauses and extends (93% of 2 ATR intraday impulses make a new extreme first; 16 to 18% retrace half before that). Swing view: 38% pullback near certain, then about 75% reach 50%, 60% reach 62%, about 30% intraday (45 to 52% daily) give back the full leg. Forward returns: intraday continuation after 3 ATR impulses, daily continuation after 3 sigma days; no extra bounce after sell offs.
* Part B (19 variants, Holm count 19): intraday I1 to I4 on NQ and ES all DEAD after costs (gross about zero). Daily D3a20 (buy the day after a +2.5 sigma day, hold 20 days) EDGE CANDIDATE, +2.38% a trade, monthly t 4.28, Holm p 0.0002, Sharpe 0.96; D3a5 passes but is fragile (ex crypto t 1.7). D1 and D4 WATCH. D2, D2b, D3b DEAD.
* Lead only: NQ continuation after 3 ATR impulses (exploratory X1) is positive in the holdout only; needs a frozen test. No desk files edited apart from this block.

## 2026-11-09 r32 options as an expression of the daily signals (research only, no orders)
* New files in /Users/brain/data/research/edge_desk_kb/r32_options/: REPORT.md, spec.json (sha256 e6267be618433b242b74d156f90ebdb612667ff0b7b95c6eb84052b56667f934), run_r32.py, build_report.py, strategies.json, strategies_hs3.json, trades_O*.csv, O1.csv to O7.csv (daily P&L percent of equity), run.log. No existing desk file changed except this append. No pull from the vault (0 GB).
* Data: LSE has option trade prints only (daily bars SPY and QQQ 2020-01-02 to 2026-09-25, 1 minute bars partial from 2022-11). No bid, ask, IV, delta or open interest; half spread assumed 1% of price, strikes chosen with a Black Scholes delta from each contract's own print. IWM options not cached.
* Result (Holm count 7): options lose to shares in the paired test. O1 D3a20 call DEAD (skew +1.8 but placebo p 0.51, 34 trades), O2 DEAD, O3 IBS call DEAD, O4 IBS put credit spread EDGE CANDIDATE as a stream (t 2.59, Holm 0.067, Sharpe 0.93) but WATCH at 3x spreads and worse than shares (1.08), O5 TOM call WATCH, O6 and O6b cash secured puts DEAD as alpha (Sharpe 0.59 and 0.49, skew -7.5). Tail hedge 0.10 delta SPY put costs about 2.4% of notional a year, paid only in 2020.

## 2026-11-09 r32 futures: prop (intraday) and broker (daily) backtest, research only, no orders
* New files in /Users/brain/data/research/edge_desk_kb/r32_futures/: REPORT.md, spec.json (sha256 3d8a7bac4d14f8fbae2d0173c6e6b2a3fdad6209fae460ec5f63112c14ee0487), strategies.json, series/ (daily P&L per strategy for the portfolio study), code/. No existing desk file changed except this append.
* Data: NQ 1 minute from cache/lse (2016 to Oct 2026). The 30 year panel sits under /Users/brain/hedge and was not read, so daily tests use LSE vault daily futures for 19 markets (April 2017 to Oct 2026, unadjusted rolls); one small pull of about 1.6 MB, budget checked.
* Result (Holm count 12): N2 (H2) is the best intraday core, holdout +8.80 points a trade, Sharpe 1.32, max drawdown 1,075 points. Pyramids N3 and N4 add +0.8 and +1.8 points a day over N2 (not significant) with 2 to 3 times the drawdown. N5 volatility size +0.86 a day (t 1.46, WATCH). N6 event size +0.26 a day. N7 circuit breaker hurts (minus 2.16 a day, t minus 2.3). D3a20 does not replicate out of market (T1 +0.34% a trade, t 0.78, placebo p 0.80, 17 markets); mirror short loses. T3 IBS on ES, NQ, YM, RTY EDGE CANDIDATE (+0.53% a trade, t 3.0, Holm 0.008, deflated Sharpe 0.70). T4 trend weak (Sharpe 0.40). PBO 0.02 intraday, 0.54 daily.

## 2026-11-09 r32 portfolio: books, prop accounts and path to 100k, research only, no orders
* New files in /Users/brain/data/research/edge_desk_kb/r32_portfolio/: REPORT.md, spec.json (sha256 6a41be1b46dc10c3afbefea3d9e4529bfae9590f2e2c6ca26a7194de8afcfbf2), code, CSVs, two PNG charts. HANDOFF.md hash before this append b03dc7e0f101b27f. No other existing desk file changed. No orders, no broker calls, no ARMED file.
* Inputs: r32_futures and r32_options series, algo/data/book_true_series.parquet (read only), mf/topstep.py and run_legends_prop3.py (read only, for rules and fees).
* Findings: N2 alone beats every combined book on Sharpe and Calmar; the O7 tail hedge only costs return; the stop after 2 losers and the half DLL daily stop both lower net cash for N2 and do not improve survival (desk fleet policy currently carries a daily stop at 50 percent DLL and 2 loss max, not changed). Prop and path results rest on the payout engine as coded (zero edge is still positive), so treat dollar figures as an upper bound; fees are per attempt, no subscriptions.

## 2026-12-01 scheduler, health and Mac load repair (Claude, on Rajiv's instruction, paper only, no orders)
* Found 30 Nov: com.rajiv.blackbox was not loaded. The 11 Oct load came from desk/ops (bootstrap of a path outside ~/Library/LaunchAgents) and was lost at a reboot around 19 Oct (blackbox_launchd.out ends 19 Oct). The Mac rebooted 5, 10, 19, 24 and 30 Nov (kernel panic, watchdog timeout, 30 Nov 19:29; memory event 28 Nov). Since 19 Oct only the cloud preopen and close backups ran: dip last ran 19 Oct, weekly 17 Oct (W42), monthly missed November. Closes 23, 24 Nov died part way (markers left "running"), 25 and 27 Nov did not run (27 Nov cloud task ACCESS_DENIED).
* Fix 1: copied desk/ops/com.rajiv.blackbox.plist unchanged to ~/Library/LaunchAgents and bootstrapped it 10:10 UK. Kickstart ran monthly 2026-12 (failed on health only), rerun after fix 3: OK, launchd exit 0. desk/ops copy not edited (its "STAGED ONLY" comment is now stale; regenerate via the plist generator so the test stays matched).
* Fix 2: missed closes 23, 24, 25, 27 Nov NOT rerun. A late close runs today's steps under the old marker; genie plans, intents and evidence receipts for those days cannot be written honestly after the fact. The shadow book had already caught those days up on 30 Nov (each with data to its own close). The four dates were written to algo/data/health_ack.json as reviewed. Lost forward intents for those days stay lost.
* Fix 3: 34 open blackbox alerts, all health only (no other step had failed), acknowledged with python3 -m algo.blackbox ack. Health is now OK, no open alert. Weekly 2026W48 run late with --for-date 2026-11-28 --any-time: all steps ok (harness 18 of 69, scoreboard and timing review refreshed).
* Mac load: Colima (Docker VM, 10 GiB RAM reserved, 21 GB disk) was running Postiz (idle since 8 Jul 2026, 12 posts, YouTube, X and LinkedIn linked) and Temporal, kept up by com.agentpay.postiz-watchdog every 5 min. Not deleted: colima stop, and launchctl disable plus bootout of com.agentpay.postiz-watchdog and com.agentpay.cloudflared-postiz. All data kept in ~/.colima. Undo: launchctl enable gui/UID/com.agentpay.postiz-watchdog (and cloudflared-postiz), bootstrap both plists, colima start. npm cache cleaned. Disk 6.3 GB free (97%); memory 49% free after the stop.
* Not changed, for Rajiv: ladder auto promoted ORB_LONG_1R_NQ TESTED to PAPER on 30 Nov from 29 settled intraday rows (0 forward), although KNOWLEDGE lists opening range 1R as dead. News tone step scores 0 of 120 headlines (Ollama times out).

| file | sha256 before | sha256 after |
|---|---|---|
| ~/Library/LaunchAgents/com.rajiv.blackbox.plist | new | f5da1b9aa2c3ae4c |
| desk/ops/com.rajiv.blackbox.plist | f5da1b9aa2c3ae4c | unchanged |
| algo/data/health_ack.json | new | 1e0fd4c4cae1705c |
| algo/data/blackbox/alerts_ack.json | new | ebe2aa6bfbaba54c |
| desk/KNOWLEDGE.md | ef1a78032ede6534 | f277361b7d103328 |
| desk/HANDOFF.md | c40d8c84568009ea | (this append) |
| algo/guard.py, algo/data/ladder_human.json, live/*.py | unchanged | unchanged |

## 2026-12-10 regime selector study (Claude, on Rajiv's question in chat, research only, no orders)
* Question: run a few strategies chosen from many for the market of the time, and beat the market baseline? New script run_regime_selector.py (build, eval), spec frozen before the first eval (sha256 d515abc4...). 75 sleeves (all cards less 5 survivor biased ones, plus buy and hold SPY QQQ IWM TLT IEF GLD), regime = SPY vs 200d x VIX 20, monthly top 3 or 5 by same regime Sharpe, Feb 2007 to 9 Dec 2026.
* Result: no edge over SPY. Regime top 3 CAGR 3.8% vs SPY 10.5%, monthly Sharpe 0.76 vs 0.73, alpha +1.6%/yr t 1.8 (first half +3.1, second half -0.2). Beats blind top 3 by +1.2%/yr (t 1.3); random picks placebo p 0.14. Details and caveats in desk/REGIME-SELECTOR-RESULTS.md.
* Known flaw: trade returns spread over holding days understate daily vol, so daily Sharpe in the eval log is overstated; the report uses monthly figures. The frozen ranking also uses daily Sharpe; a v2 would need its own preregistration.
* One bug found and fixed before any eval: trades dated before 2003 piled onto the first day (entry filter added).
* Not changed: guard, ladder_human.json, live/*.py, the harness, the cards, DEAD-ENDS (not a card gate result).

| file | sha256 before | sha256 after |
|---|---|---|
| run_regime_selector.py | new | a31aff6ebd62f978 |
| desk/REGIME-SELECTOR-RESULTS.md | new | cf9a0d99a527834a |
| outputs/regime_selector/* | new | sleeves, results.json, daily_*.parquet |
| desk/HANDOFF.md | ff9f36b0a26e6d05 | (this append) |

## 2026-12-10 NQ 5 minute momentum map (Claude, on Rajiv's request in chat, research only, no orders)
* Pulled NQ.F 1m 9 Oct to 10 Dec 2026 and the US calendar Jul to Dec 2026 from the LSE vault (pull_nq_ext2.py; mf.lse_budget.check 0.05 GB passed; key read by lse.py from the environment). New cache files only.
* run_nq_momentum_map.py (spec frozen, sha256 c9c13893...): 8,879 impulse 5m bars 2016 to 2026. After costs the 2:1 follow trade wins 34.4% against a 33.3% coin flip, PF 0.93, -0.06R; no condition positive in both halves. Where it fades: over 1 daily ATR from the open, 30 min after 10:00 or 14:00 releases, 14:00 to 15:00 NY, against VWAP. Adding at the first target: 35.7% against 34.1%, -0.05R. Report desk/NQ-MOMENTUM-MAP.md.
* Clock bug found in the vault calendar: rows created in the 10 Dec 2025 23:xx backfill are stamped UTC+1; later rows are UTC. Fixed inside the new script only. Older scripts that read econ_calendar_us.parquet datetime (run_news_events*.py use the date plus a fixed NY clock, so they are not affected; others not checked) should be checked by their owners.
* Not changed: guard, ladder_human.json, live/*.py, existing caches, DEAD-ENDS.

| file | sha256 before | sha256 after |
|---|---|---|
| pull_nq_ext2.py | new | d4051c20a5daa2f6 |
| cache/lse/NQ.F_1m_ext2.parquet | new | 45437c9af077096f |
| cache/lse/econ_calendar_us_ext2.parquet | new | 110c7374e24766a0 |
| run_nq_momentum_map.py | new | d473ad8a0c5b8f77 |
| desk/NQ-MOMENTUM-MAP.md | new | ed9120a6a1b26129 |
| desk/HANDOFF.md | 12bbc9339ce3bf82 | (this append) |

## 2026-12-10 NQ 5 minute structure strategies and leverage simulation (Claude, on Rajiv's request in chat, research only, no orders)
* run_nq_structure_tests.py (spec frozen, sha256 dbbb1a12...): six swing top/bottom and heavy move strategies, plain and same side, 12 cells: all fail, none beats its random entry placebo. `lev` mode: combine survival by edge and risk; with PF 1.5 at 36% about 3 MNQ (half Kelly on 2,000 USD room) passes 85%, fails 12%; with no edge size only changes the coin toss. Report desk/NQ-STRUCTURE-TESTS.md. Two lines appended to DEAD-ENDS (momentum map and structure tests).
* Not changed: guard, ladder_human.json, live/*.py, harness, cards.

| file | sha256 before | sha256 after |
|---|---|---|
| run_nq_structure_tests.py | new | 06e393e60eb65513 |
| desk/NQ-STRUCTURE-TESTS.md | new | 84d7b010cc67b213 |
| outputs/nq_structure/* | new | trades.parquet, results.json, leverage.json |
| desk/DEAD-ENDS.md | f5d1dd4879e3ece0 | 8c015ef5e2fdc7dc |
| desk/HANDOFF.md | a752ace4638814ee | (this append) |

## 2026-12-10 Round 33 NQ style study (cloud Claude, research only)
- Output: /Users/brain/data/research/edge_desk_kb/r33_nq_style/ (REPORT.md, results.csv, spec.json sha256 c7972cd996b3206bae8dbae042abbed59fccdee0c772ae5f08203f326dc31ec5)
- Asia fade to open, OR 5/10 min, last hour, lower highs first pullback, invalidation exits, Topstep 100K sim. 34 of 34 DEAD. Asia open return rate equals random anchor (31% vs 33%). Invalidation exits cut losses +0.4 to +2.3 pts per trade but create no edge. Lead only: B3_OR5 failed break fade +1.1 pts t 1.37.
- No desk code changed; no tests touched.

## 2026-12-10 Round 33b stop management (cloud Claude, research only)
- r33_nq_style/STOPS.md, stops_results.csv, spec_stops.json sha256 ba9dd6f9e10e4ef9be6c6945a24e173194ac86c6e9269ec8e15e5c5ddd386316
- Breakeven (BE1, BE05) and trailing stops (R, swing, bar) on 11 r33 setups plus N2. No setup rescued. N2: every stop variant worse than plain 0.5 band width stop (TR_SW -1.53 pts per session, Holm p 0.005). Keep N2 as published. No desk code changed.

## 2026-12-10 Round 33c 5 minute candle trail plus re-entries (cloud Claude, research only)
- r33_nq_style/TRAIL5.md, trail5_results.csv, spec_trail5.json sha256 27e73b83cf8fbeb16ffc2bfcea4aab12ca9f2d69a0c42d6c40901f840217b737
- Trail at prior 5m bar on N2, C30, ORB15, B3, C2, C3 with 0 to 3 re-entries. Trail cuts N2 from 6.91 to 0.47 pts a day (t -4.6); all 61 Holm significant diffs negative. Re-entries add nothing. Keep N2 as published. No desk code changed.
