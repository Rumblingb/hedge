# Weekly discovery, 5 Dec 2026 (Claude, scheduled run, about 10:00 to 10:20 UK, GMT)

Research and paper only. No orders, no ARMED (checked absent before and after the harness run), no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md (card ids and headings), algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF block (1 Dec scheduler repair), last discovery log (28 Nov).
Search: two Sonnet subagents (US equity, rates, vol and calendar; FX, commodities, crypto and country ETFs), told to open the pages they cite and given the full exclusion list. 6 candidates returned, 5 carded. Each card is a frozen spec written here, not the paper's exact code.
New files only: five cards under algo/cards/ (w49_*) and this log. No other code edited. Harness output kept in /tmp/harness_w49_20261205.log.

## Cards tried (py_compile ok, smoke test ok: columns, sides +1/-1, no NaN returns)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo p | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w49_stress_rev_spy | Dujava 2025, Quantpedia, Short-Term Correlated Stress Reversal Trading | 1534 | +8.9 | 2.77 (month) | 0.917 | 0.018 | +6.6 / +11.1 | PASS, FLAGGED (Holm p 0.087) |
| w49_lumber_gold_spy_ief | Bilello and Gayed 2015, Lumber: Worth Its Weight in Gold (NAAIM Wagner), WOOD proxy | 935 | +17.2 | 3.39 (week) | 0.955 | 0.36 | +22.4 / +12.0 | FAIL (placebo) |
| w49_opex_week_spy | Stivers and Sun 2013, JBF 37(11), SSRN 1571786 | 395 | +16.8 | 1.35 (month) | 0.750 | 0.64 | +28.6 / +4.9 | FAIL (haircut, placebo) |
| w49_em_us_spread_trend | Dujava, Quantpedia 7 Apr 2026, EM vs U.S. momentum allocation | 548 rows | +15.6 | 1.28 (month) | 0.739 | 0.21 | +31.1 / +0.1 | FAIL (haircut, placebo) |
| w49_ctry_overnight | Knuteson 2020, arXiv 2010.01727 | 55150 rows | -1.6 | -1.16 (week) | 0.28 | 0.50 | -1.5 / -1.6 | FAIL (all three) |

Rules
- Stress reversal: SPY closes down and IEF closes up on the day: buy SPY at that close, sell at the next close. 2004 on, 1bp a side. Only the SPY/IEF pair; the GLD and USO pairs and the composite were not run.
- Lumber/gold: each week's last close, if WOOD beat GLD over 65 sessions hold SPY 5 sessions, else IEF. 2009 on, 1bp a side. WOOD stands in for lumber because Yahoo lumber futures start Aug 2022 (LBR=F; LBS=F is gone).
- OPEX week: long SPY from the close of the Friday one week before the third Friday to the third Friday close. 1994 on, 1bp a side.
- EM vs US trend: month end, EEM/SPY above the mean of its last 6 month end values: long EEM short SPY to next month end, else the reverse. 2004 on, 2bp a side per leg.
- Country overnight: 10 country ETFs (EWJ EWG EWU EWC EWA EWZ EWY EWT FXI EEM), close to next open every session. 2005 on, 2bp a side.

Notes
- Stress reversal passed the gate but not the family adjusted test (family 'other', 36 variants, Holm p 0.087, deflated Sharpe 0.73). Quick checks run in a one off python command (no files written, not part of the gate, exploratory only):
  - Most of it is the plain down day reversal: any SPY down day +6.5 bp (n 2575, t about 3.3); down day with IEF also down +3.0 bp (n 1041, t about 0.8). The IEF up condition adds about 6 bp over that control; the difference itself was not tested.
  - Replicates in sign on QQQ (+9.0 bp, t 2.3), DIA (+8.2 bp, t 2.65), IWM (+7.6 bp, t 1.8) and with TLT instead of IEF (+7.5 bp, t 2.3). These share most days with SPY, so they are not independent markets.
  - 36% of stress days are also overnight dip signal days (SPY down more than 0.5% above its 200d). Stress days that are not dip days: +11.0 bp, t about 2.5.
  - Last 2 years only +3.1 bp. Weak and fading; overlaps the dip family.
- Lumber/gold has the best t of the week (3.39) but random SPY or IEF weeks do about as well (placebo p 0.36): it is mostly SPY and IEF drift since 2009, not timing. WOOD is a timber equity basket, so the signal is partly equity vs gold momentum. Dead as carded; a true lumber test needs futures history Yahoo does not have.
- OPEX week: the effect sits in the first half (+28.6 bp, roughly the paper's period) and is nearly gone after (+4.9 bp), and the placebo is not beaten. Same decay pattern as payday last week. Dead.
- EM vs US trend: all of it is in 2004 to 2015 (+31 bp), nothing since (+0.1 bp). Dead.
- Country overnight: negative after 2bp a side in both halves, no better than random. Knuteson's cumulative overnight returns do not survive two auction fills a day. Dead.
- The four fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded
- Gold holiday drift (Dujava, Quantpedia 2025: GLD long D-2 to D+2 around Christmas, Eid al-Fitr, Diwali and Lunar New Year, Sharpe 0.71 claimed): needs a hand built date table for three moving holidays, the window is loose and the source tables were unreadable images. Left for a later week if wanted.
- Rejected by the subagents after reading: gold/silver ratio reversion (paywalled, said not to work on GLD), ETH/BTC ratio (no backtest), gold seasonal timing (Bartsch and others 2018, only trend rules survived), turn of year gold (inconsistent source), crypto trend factor (needs 3,000 coins), credit informed allocation (needs BofA default probability series), Treasury end of month (already the TLT month end card), Kamstra Kramer Levi opposing seasonalities (no rule), VIX calendar and roll yield (no rule, needs VIX futures), Santa rally and January barometer (press only).

## Harness headline (python3 -m algo.harness --all)

18 of 74 cards passed the gate. 0 card errors. New cards: 1 of 5 passed (w49_stress_rev_spy, flagged).
Change from 28 Nov: w42_btc_10d_extreme now FAILS (second half -1.2 bp, first half +48.7 bp); w49_stress_rev_spy is the new pass. All other passes unchanged.
Passes: bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont, g_iwm_overnight_dip, g_spy_overnight_dip, g_turn_of_month,
monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy, w41_overnight_tug_sector, w42_audjpy_vix_gate,
w46_cmdty_preholiday, w47_natgas_eia_thursday_short, w47_treasury_auction_ief, w49_stress_rev_spy.
FLAGGED FOR REVIEW: tlt_monthend_lastday, w42_audjpy_vix_gate, w46_cmdty_preholiday, w47_natgas_eia_thursday_short, w49_stress_rev_spy (passed the gate, not the adjusted test; no automatic change).
The harness registered w49_stress_rev_spy as TESTED on the ladder (its normal behaviour on a gate pass). Nothing promoted to PAPER. Ideas tried on the ledger: 99.

## Needs preregistration or replication before paper

1. w49_stress_rev_spy (new, flagged): preregister against the plain down day control (SPY down, IEF any) and test the difference, not the level; check overlap and correlation with overnight_dip_spy, g_spy_overnight_dip and IBS; last 2 years are only +3 bp, so treat as a watch item.
2. w47_treasury_auction_ief (Holm p 0.001, from 21 Nov, still open): preregister as written, replicate on the 2 year and 7 year auctions and on ZF=F or ZN=F, keep the month end control, check overlap with tlt_monthend_lastday and TOM.
3. w47_natgas_eia_thursday_short (flagged, from 21 Nov): replicate on NG=F and 2002 to 2007 before UNG; watch item only.
4. w42_btc_10d_extreme dropped off the pass list this week (second half now negative); no action, note only.
