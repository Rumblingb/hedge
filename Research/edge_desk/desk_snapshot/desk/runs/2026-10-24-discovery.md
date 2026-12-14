# Weekly discovery, 24 Oct 2026 (Claude, scheduled run, 10:12 to 10:22 UK)

Research and paper only. No orders, no ARMED, no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md, algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF block (14 Oct NOISE_STOP05).
Search: two Sonnet subagents (equity ETF ideas; cross asset ideas), 8 candidates returned, 5 carded.

## Cards tried (all new files under algo/cards/, py_compile ok, smoke test ok)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo p | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w43_halloween_sector_rotation | Jacobsen and Visaltanachoti 2009, Financial Review | 2624 | +16.8 | 1.20 | 0.725 | 0.048 | +30.3 / +3.3 | FAIL (haircut) |
| w43_size_leadlag_iwm | Hou 2007, RFS | 819 | -2.1 | -0.87 | 0.331 | 0.474 | +2.2 / -6.4 | FAIL (all three) |
| w43_commodity_xs_mom_etf | Asness, Moskowitz and Pedersen 2013, JF; Miffre and Rallis 2007 | 1272 | +36.3 | 1.32 | 0.745 | 0.403 | +55.6 / +17.0 | FAIL (haircut, placebo) |
| w43_crypto_xs_mom_1w | Liu, Tsyvinski and Wu 2022, JF | 2622 | +23.3 | 1.09 | 0.707 | 0.064 | +37.7 / +8.9 | FAIL (haircut) |
| w43_lunar_new_moon_spy | Yuan, Zheng and Zhu 2006, JEF | 406 | +58.8 | 3.76 | 0.970 | 0.166 | +53.3 / +64.3 | FAIL (placebo) |

Notes
- Lunar: the high t is SPY drift over a 10 session hold; random 10 session SPY holds do about as well (placebo p 0.17). No lunar effect beyond drift.
- Halloween rotation and crypto cross sectional momentum: positive but most of the result is in the first half; second halves +3 and +9 bp. Decayed.
- Commodity momentum on single commodity ETFs: no better than random long/short entries (placebo p 0.40).
- Size lead lag (large caps leading small caps) is gone in ETFs.
- Crypto card uses a survivor biased universe (coins Yahoo still lists); a pass would have needed a point in time universe anyway.
- All five fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded: volatility managed SPY (a sizing rule, not a mean return signal, so the harness gate does not fit it);
VRP equity timing (close to the dead w41_vrp_spy); Treasury auction cycle, Lou, Yan and Zhang 2013 RFS (needs a dated auction calendar
that the harness does not load; worth a dedicated study with TreasuryDirect dates if wanted).

## Harness headline (python3 -m algo.harness --all)

14 of 47 cards passed the gate. 0 card errors. New cards: 0 of 5 passed.
Passes (all existing cards): bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont,
g_spy_overnight_dip, g_turn_of_month, monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy, w41_overnight_tug_sector,
w42_audjpy_vix_gate, w42_btc_10d_extreme.
FLAGGED FOR REVIEW: tlt_monthend_lastday (passed the gate, not the adjusted test; no automatic change).

## Needs preregistration or replication before paper

None from this run. No new card passed.
