# Weekly discovery, 31 Oct 2026 (Claude, scheduled run, 13:19 to 13:30 UK, GMT)

Research and paper only. No orders, no ARMED, no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md, algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF blocks (27 Oct R27 portfolio, fleet manager), last week's run log.
Search: two Sonnet subagents (equity calendar and macro ideas; cross asset ideas), 8 candidates returned, 5 carded.
New files only: five cards under algo/cards/ and this log. No other code edited.

## Cards tried (py_compile ok, smoke test ok: columns, no NaN returns, entries from META start)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo p | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w44_fomc_even_weeks_spy | Cieslak, Morse and Vissing-Jorgensen 2019, JF | 414 | +31.5 | 3.06 | 0.937 | 0.34 | +53.2 / +9.8 | FAIL (placebo) |
| w44_macro_announce_spy | Savor and Wilson 2013, JFQA | 516 | +1.7 | 0.31 | 0.562 | 0.66 | +4.5 / -1.1 | FAIL (all three) |
| w44_country_xs_mom_11m | Muller and Ward 2010; Asness, Moskowitz and Pedersen 2013, JF | 2816 | -2.4 | -0.20 | 0.460 | 0.50 | +1.5 / -6.3 | FAIL (all three) |
| w44_sector_same_month_season | Heston and Sadka 2008, JFE; Keloharju, Linnainmaa and Nyberg 2016, JF | 1644 | -21.1 | -2.32 | 0.123 | 0.93 | -17.8 / -24.3 | FAIL (all three) |
| w44_fx_value_5y | Menkhoff, Sarno, Schmeling and Schrimpf 2017, RFS | 1284 | -2.6 | -0.44 | 0.413 | 0.20 | +1.8 / -7.1 | FAIL (all three) |

Notes
- FOMC even weeks: the t of 3.06 is SPY drift over 5 session holds; random 5 session SPY holds do about as well (placebo p 0.34). Second half +9.8 bp against +53.2 bp in the first; the effect has faded since the paper's 1994 to 2015 sample. Dates: scheduled meetings 2010 to Sep 2026 copied from desk/knowledge/cloud_research/events/build_events.py.
- Macro announcement days (CPI, payrolls, FOMC; dates read from events/events.json): no premium over ordinary days since 2010 (the paper's sample ended 2009).
- Country momentum: nothing in single country ETFs since 1997, long/short top 4 versus bottom 4.
- Sector same month seasonality: significantly NEGATIVE (t -2.32, both halves negative), i.e. last years' best sector for a calendar month tends to lag. This is a post hoc reversal; flipping the sign after looking would be data mining, so it is logged as dead, not as a lead.
- FX value: spot only and nominal (no CPI or interest differential), first signal Dec 2008. Nothing.
- All five fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded: gold overnight vs intraday on GLD (Blose, Gondhalekar and Kort 2018; Yahoo opens are known to overstate overnight drift, so a fair test needs real opening prints); gold Sept/Nov or Nov to Apr seasonality (Baur 2013; failed the published data snooping check by Bartsch et al. 2018, about 25 events); USO pre holiday drift (Quantpedia blog only, no peer review); pre holiday SPY (Ko and Yang 2024 say it is gone for large caps, and w41_iwm_preholiday already failed).

## Harness headline (python3 -m algo.harness --all)

15 of 52 cards passed the gate. 0 card errors. New cards: 0 of 5 passed.
Passes (all existing cards): bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont,
g_iwm_overnight_dip, g_spy_overnight_dip, g_turn_of_month, monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy,
w41_overnight_tug_sector, w42_audjpy_vix_gate, w42_btc_10d_extreme.
Change from last week: g_iwm_overnight_dip now passes (placebo p about 0.10, was 0.108 last week; same rule, one more week of data). Borderline, not new evidence.
FLAGGED FOR REVIEW: tlt_monthend_lastday (passed the gate, not the adjusted test; no automatic change).

## Needs preregistration or replication before paper

None from this run. No new card passed. g_iwm_overnight_dip flipping to a pass on the placebo boundary is not a reason to promote it.
