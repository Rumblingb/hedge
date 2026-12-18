# Weekly discovery, 7 Nov 2026 (Claude, scheduled run, 10:14 to 10:20 UK, GMT)

Research and paper only. No orders, no ARMED, no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md, algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF blocks (6 Nov r29, r30, r31), last two discovery logs.
Search: two Sonnet subagents (equity and intermarket ideas; commodities, rates and crypto ideas), 9 candidates returned, 5 carded.
New files only: five cards under algo/cards/ and this log. No other code edited.

## Cards tried (py_compile ok, smoke test ok: columns, no NaN returns, entries from META start)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo p | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w45_oil_lag_spy | Driesprong, Jacobsen and Maat 2008, JFE | 310 | +5.0 | 0.20 | 0.539 | 0.25 | -11.7 / +21.6 | FAIL (all three) |
| w45_utilities_lead | Bilello and Gayed 2014, NAAIM Wagner award | 2800 | -1.7 | -0.55 | 0.391 | 0.46 | +2.4 / -5.8 | FAIL (all three) |
| w45_copper_gold_tlt | Parnes 2024, North American Journal of Economics and Finance | 1999 | -0.4 | -0.13 | 0.475 | 0.29 | +2.1 / -2.9 | FAIL (all three) |
| w45_cmdty_weekly_tsmom | Kwon, Kang and Yun 2020, Finance Research Letters | 13118 | -1.0 | -0.20 | 0.461 | 0.14 | +2.2 / -4.3 | FAIL (all three) |
| w45_cmdty_skew_xs | Fernandez-Perez, Frijns, Fuertes and Miffre 2018, JBF | 1278 | +40.0 | 1.61 | 0.789 | 0.39 | +32.7 / +47.3 | FAIL (haircut, placebo) |

Notes
- Oil lag: month end CL=F down means long SPY next month, up means short. Nothing since 2001; first half negative. The paper's 1973 to 2003 effect does not show up out of sample.
- Utilities lead: tested as the relative bet the rotation implies (XLU minus SPY for a week after XLU led over 20 sessions). No signal, second half negative.
- Copper/gold to TLT: 5 session ratio change, 3 session non overlapping TLT trade. Nothing. The paper gives regressions only; our lookback and hold were one frozen guess.
- Commodity weekly time series momentum on 15 single commodity ETFs: about zero gross; second half negative.
- Commodity skewness (long 3 lowest skew, short 3 highest, monthly): +40 bp a month with both halves positive, but random long/short holds on the same ETFs make +33 bp (placebo p 0.39). The return is mostly the short side earning contango decay in UNG, USO style ETFs, not skewness. Holm p 0.97, deflated Sharpe 0.38. Not a lead.
- All five fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded: lumber/gold ratio (Gayed and Bilello 2015; no clean lumber history on Yahoo); commodity returns predicting equities (Alves and Szymanowska 2019; same family as the oil card, which failed); LQD or HYG monthly gate on SPY (CXO Advisory blog only, about 30 switches, mostly 2008); Bitcoin Monday effect (Caporale and Plastun; weak and overlaps btc_sunday); Dow theory transport confirmation (Brown, Goetzmann and Kumar 1998; edge eroded after 1929, rule not specified); high volume return premium (Gervais, Kaniel and Mingelgrin 2001; single stock effect only).

## Harness headline (python3 -m algo.harness --all)

15 of 57 cards passed the gate. 0 card errors. New cards: 0 of 5 passed.
Passes (all existing cards, same 15 as 31 Oct): bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont,
g_iwm_overnight_dip, g_spy_overnight_dip, g_turn_of_month, monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy,
w41_overnight_tug_sector, w42_audjpy_vix_gate, w42_btc_10d_extreme.
FLAGGED FOR REVIEW: tlt_monthend_lastday (passed the gate, not the adjusted test; no automatic change).

## Needs preregistration or replication before paper

None from this run. No new card passed. Ideas tried on the ledger: 82.
