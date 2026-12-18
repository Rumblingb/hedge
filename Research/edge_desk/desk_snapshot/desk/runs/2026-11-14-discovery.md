# Weekly discovery, 14 Nov 2026 (Claude, scheduled run, 10:08 to 10:19 UK, GMT)

Research and paper only. No orders, no ARMED (checked absent), no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md, algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF blocks (9 Nov r32 options, futures, portfolio), last discovery log (7 Nov).
Search: two Sonnet subagents (equity, vol and rates timing; FX, crypto, commodities and country ETFs), 9 candidates returned, 5 carded.
Caveat on the search: both subagents saw search titles and URLs only and did not open the pages, so the cited effect sizes are unverified. Each card is a frozen spec written here, not the paper's exact rule.
New files only: five cards under algo/cards/ and this log. No other code edited.

## Cards tried (py_compile ok, smoke test ok: columns, no NaN returns, entries from META start)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo p | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w46_cmdty_preholiday | Quantpedia pre holiday effect in commodities; Ariel 1990, JF | 910 | +18.3 | 2.49 (week) | 0.894 | 0.001 | +19.2 / +17.5 | PASS, flagged (Holm p 0.032, deflated Sharpe 0.82) |
| w46_vol_managed_spy | Moreira and Muir 2017, JF; Cederburg et al 2020, JFE | 322 | +83.6 | 3.92 (month) | 0.975 | 0.51 | +48.7 / +118.5 | FAIL (placebo) |
| w46_vix_rel_spike_spy | CXO Advisory, short term relative VIX level | 371 | +17.5 | 1.72 (month) | 0.805 | 0.21 | +29.4 / +5.6 | FAIL (haircut, placebo) |
| w46_sector_breadth_thrust | Zweig 1986; Fosback 1976 (practitioner only) | 145 | +71.7 | 1.90 (month) | 0.830 | 0.52 | +29.5 / +113.4 | FAIL (haircut, placebo) |
| w46_vix_cyc_def_rotation | CXO Advisory, cyclical defensive rotation by VIX level | 8406 | -0.0 | -0.00 (week) | 0.500 | 0.28 | +0.8 / -0.8 | FAIL (all three) |

Notes
- Commodity pre holiday: long GLD SLV USO DBA DBC over the last session before each scheduled NYSE holiday (182 eves since 2007, 5 ETFs). All five ETFs positive on their own: USO +28.1, SLV +23.9, DBC +17.3, GLD +13.0, DBA +9.3 bp. Basket per eve: +18.3 bp, t 2.49, 58% up. Last 2 years +7.2 bp (smaller). Fragile: dropping the best 5% of eves leaves +5.4 bp, so the mean leans on a few big days. Weak months: March (Good Friday eves, -15.8) and June (-7.6). The five ETFs move together, so the 910 rows are really about 182 bets. Placebo random days average -1.5 bp. Harness flagged it: passed the gate, not the adjusted test across ideas tried (83 on the ledger).
- Vol managed SPY: the mean is just SPY drift. Placing the same weights on random dates earns the same (+83.2 bp), so the weight timing adds nothing as a mean. Moreira and Muir's claim is a Sharpe gain, which this gate does not measure, and Cederburg et al find it weak out of sample. Not a lead for this desk.
- Relative VIX spike to SPY: +17.5 bp over about 3 sessions, but random 3 day SPY holds make +9.6 bp, the second half shrinks to +5.6 bp, and it overlaps the dead VIX spike and VIX jump ideas. Dead.
- Sector breadth thrust: +71.7 bp over 20 sessions, but random 20 day SPY holds make +73.1 bp. Dead.
- VIX level cyclical versus defensive rotation: zero. Dead.
- All four fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded: gold seasonal (August, September and January; about 50 windows since 2000, too few); country ETF Halloween (same family as the dead w43_halloween_sector_rotation, about 25 seasons a country); FX Wednesday triple rollover on AUDJPY (overlaps w42_audjpy_vix_gate, yfinance FX daily closes poor); crypto volatility compression breakout (no published directional evidence, BTC family already crowded).

## Harness headline (python3 -m algo.harness --all)

16 of 62 cards passed the gate. 0 card errors. New cards: 1 of 5 passed (w46_cmdty_preholiday).
Passes: the same 15 as 7 Nov (bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont,
g_iwm_overnight_dip, g_spy_overnight_dip, g_turn_of_month, monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy,
w41_overnight_tug_sector, w42_audjpy_vix_gate, w42_btc_10d_extreme) plus w46_cmdty_preholiday.
FLAGGED FOR REVIEW: tlt_monthend_lastday and w46_cmdty_preholiday (passed the gate, not the adjusted test; no automatic change).
The harness registered w46_cmdty_preholiday as TESTED in the ladder (its normal behaviour). Nothing promoted.

## Needs preregistration or replication before paper

w46_cmdty_preholiday. Before any paper journal: (1) preregister one frozen spec (this card as written, sha of the file) and its family count;
(2) replicate out of sample on markets not used here, for example the continuous futures GC=F SI=F CL=F HG=F ZC=F before 2007
(watch roll gaps) and other commodity ETFs or non US holiday calendars; (3) check the result without the top 5% of eves and per holiday,
since the mean leans on a few days. About 9 eves a year, so forward proof is slow; treat forward rows as a kill check.
Ideas tried on the ledger: 87.
