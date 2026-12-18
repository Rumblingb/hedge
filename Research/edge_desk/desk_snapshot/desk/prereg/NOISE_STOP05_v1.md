# NOISE_STOP05_v1, pre registration

FROZEN on 2026-10-14 (UK). Version 1. Research and paper only: no orders, no keys, no sizing. This is a POST HOC LEAD, not a tested rule. Nothing has been run forward before this freeze.
Nobody may change any line of the rule below. A different stop size, check interval, filter or instrument is a new pre registration with a new name. The evidence log is desk/prereg/NOISE_STOP05_v1.log.jsonl (append only; created empty at the freeze).

## Hypothesis

The published noise area breakout on NQ (Zarattini, Aziz and Barbon, here called C30) earns more per trade, and loses less on its worst days, when a protective stop is added that exits once price has moved 0.5 band widths against the entry price. This version is called H2. The idea is that the rule's big losers are trades where price turns hard and the normal exit (back inside the band or across VWAP, checked only every 30 minutes) is slow.

## Honest status of the idea

* The stop size of 0.5 band widths was chosen AFTER looking at candle charts of the worst C30 days in the holdout period (research of 12 Oct 2026). It was fixed once and not tuned, and only one stop size was tried, but the holdout data gave the idea. So every historical number below is background, not evidence. Only FORWARD sessions from the freeze date count.
* The stop was also tried as a fresh out of sample test in the Asia and London sessions. It did not help there. The base rule also loses in those sessions, so that test says little about H2 itself, but it is not support for it either.
* The study did not test why the stop would help. It only found that H2 looked better than C30 on almost every line in a period that had already been used to find the idea.

## Exact rule

* Instrument: NQ front month, one minute bars from the desk feed (LSE vault NQ.F, Yahoo only to fill holes), regular session 09:30 to 16:00 ET, MNQ economics ($2 a point, tick 0.25), one contract, one position at a time.
* Band: for each minute of the session, the average of |close at that minute / session open - 1| over the previous 14 valid sessions. Upper band = max(open, yesterday's close) x (1 + that average), lower band = min(open, yesterday's close) x (1 - that average), with the average taken at the minute before the check.
* Checks: every 30 minutes, 10:00 ET to 15:30 ET. The test uses the close of the minute before the check, and any order fills at the open of the check minute.
* Entry (both versions): flat at a check and the close is above the upper band: long. Below the lower band: short. A position that was just closed at a check may enter again at that same check.
* Exit (both versions): at a check, a long exits when the close is at or below the higher of the upper band and VWAP; a short exits when the close is at or above the lower of the lower band and VWAP. Everything still open is closed at the open of the 15:55 ET bar.
* C30 is the published rule: the lines above and nothing else. It is the control.
* H2 is the lead: the same entries and exits plus a protective stop. On every 1 minute close after the entry fill, if the close is 0.5 band widths or more against the entry fill (a band width is the band average at the entry check x the session open), exit at the open of the next bar, filled 1 tick worse than that open. After a stop a new entry is allowed at the next check, or at the same check when its test is met.
* Skipped sessions: fewer than 300 one minute bars in the regular session, inside a quarterly roll window, or fewer than 14 earlier valid sessions. Costs: 1.11 points per round trip for both versions (0.61 commission plus 1 tick each side), and the extra stop tick for H2 only.

Rule text sha256: 67372b1c37b64682bbb3097446c8bf107c64f62a85fc8e93f2a139788a54bce8
The hash is of the eight bullet lines above, joined by newline characters, with no trailing newline. The same text is RULE_LINES in algo/noise_stop05.py and is checked by tests/test_noise_stop05.py.

## Study numbers (background only)

Research: /Users/brain/data/research/edge_desk_kb/noise_checks/REPORT.md, NQ.F one minute bars, design 2016 to 2021, holdout 2022 to Oct 2026, costs 1.11 points per round trip, NO extra tick on stop fills in the study.

| Holdout 2022 to Oct 2026 | C30 (published) | H2 (stop 0.5) |
|---|---|---|
| trades | 1,012 | 1,142 |
| trades a week | 4.1 | 4.6 |
| net points a trade | +8.12 | +8.90 |
| net points a week | 33.1 | 40.9 |
| win rate | 41.6 percent | 36.3 percent |
| profit factor | 1.28 | 1.37 |
| max drawdown, points | -1,202 | -1,074 |
| net a trade at double costs | +7.0 | +7.8 |
| net a trade without the best 5 percent of days | -3.3 | -1.0 |
| last 2 years, net a trade | +7.79 | +9.57 |

* 1,010 of the 2,477 H2 trades in the full sample ended on the stop (about 40 percent). In the design years H2 made +3.06 a trade against +3.43 for C30, with more points in total.
* Both versions are carried by a few big trend days. Without the best 5 percent of days both are negative. One day, 9 April 2025, is 19 percent of the C30 holdout total.
* The desk's own engine (algo/noise_stop05.py) reproduces the research trades one for one on 406 sessions from Jan 2025 to Oct 2026, for both C30 and H2, once the extra stop tick is allowed for. The extra tick on stop fills costs about 0.1 point a trade on average (0.25 point on about 40 percent of trades), so forward H2 numbers should come in slightly below the study's.
* How big the paired difference is: in the holdout, the difference between H2 and C30 per trading day averaged about +3.0 points with a standard deviation of about 44 points. That is the number the forward test has to detect.

## Forward test

* The desk shadow runs both versions on the same bars every session (python3 -m algo.living daily, step fwdrules, module algo/noise_stop05.py). Bars come from the desk feed, the LSE vault NQ.F with holes filled from Yahoo, with the data label written on every row (lse_vault_v1, lse_vault_v1_nofill or yahoo_delayed).
* Each evening a standing intent is written to the hash chained intent store before 09:25 ET of the next session (the first one is the session of 15 Oct 2026). After the close both versions are replayed from that session's bars. One row per session, with BOTH outcomes, goes to algo/data/noise_stop05_journal.csv. Every H2 trade is also one journal row with source intent, which the proof tracker (desk/PROOF.md) reads.
* A session on or after the freeze date with no intent (the desk did not run) is replayed at end of day and labelled RECONSTRUCTED. It is never counted. Nothing before the freeze date is written. There is no backfill.
* Pairing: the unit is the session. Only sessions where C30 or H2 traded count. Each gives the difference, H2 net points minus C30 net points that day. Both versions share the same first entry on every session, so the pairs are on the same days and the same entries; they differ only after a stop.

## Success and kill criteria

Judged on forward sessions only, once H2 has at least 60 forward trades (about 13 weeks at 4.6 a week). The first 60 H2 trades in time order, including the rest of the session that makes the 60th, are the sample.

* PASS: H2's forward mean per trade is above zero AND above the paired C30 forward mean per trade over the same sessions, AND the paired t of the daily differences (mean difference over its standard error, sessions as the sample size) is at least 1.65. A pass moves H2 from POST HOC LEAD to a normal PAPER candidate, with no size from this document.
* KILL: at 60 forward trades H2's forward mean per trade is below zero, or below the paired C30 mean. H2 is dropped and recorded in desk/DEAD-ENDS.md. It is not retuned: no other stop size, no trailing version.
* INCONCLUSIVE: H2 is positive and at or above C30 but the paired t is under 1.65. The shadow keeps running with no change. There is one more and final look when H2 has 120 forward trades, with the same tests. If it is still not a pass at 120, the verdict is NOT CONFIRMED and H2 stays WATCH with no size. There are no other looks.
* algo/noise_stop05.py judge() computes these numbers from the csv journal. Looking at the numbers earlier is allowed and changes nothing.

## Known weaknesses at the freeze

* The forward test is weak for this question. If the holdout effect were exactly true, the expected paired t after about 50 sessions is only about 0.5, and about 1.1 after 250 sessions. A t of 1.65 would need roughly 580 sessions. So even if H2 really is better, a PASS at 60 trades is unlikely. The holdout effect is also probably flattered, because it is the data that gave the idea.
* The kill rule is noisy too. If the holdout effect were true, there would still be roughly a one in three chance that H2 shows a lower mean than C30 after 60 trades, just by luck.
* So this test is mostly able to find a clear failure (H2 negative, or well below C30) and to slowly build a picture. It cannot prove the stop.
* C30 itself has a thin recent record: over the last 2 years the chance score was 0.11, and it depends on a few big days. H2 inherits that. Neither version has been shown to beat chance by a Holm adjusted test in the last 2 years.
* H2 is one of seven tests in the study's family (C30, C30 off grid, C15, C10, C5, H1, H2), and it was picked from them after the charts. The ledger row for this id is added at the freeze with blank results, so the multiple testing count includes it.
* Data quality: the vault feed has holes that Yahoo fills, and a fill can differ by a point or two on a roll day. Sessions inside the quarterly roll windows are skipped, as in the study.

## Evidence log

desk/prereg/NOISE_STOP05_v1.log.jsonl, append only, created empty at the freeze. At each judging look one line is added with the sha256 of the line before it, the date, the output of python3 -m algo.noise_stop05 report and the verdict. Lines are never edited or removed. The working journal is algo/data/noise_stop05_journal.csv (one row per session, label FORWARD or RECONSTRUCTED) and the intent chain is algo/data/intents_path/NOISE_STOP05.jsonl.
