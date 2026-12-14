# Weekly discovery, 12 Dec 2026 (Claude, scheduled run, about 22:35 to 23:05 UK, GMT; slot was 10:12 UK, fired late)

Research and paper only. No orders, no ARMED (checked absent before and after the harness run), no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md (card ids and headings), algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF blocks (10 Dec NQ studies and regime selector), last discovery log (5 Dec).
Search: two Sonnet subagents (US equity, rates, vol and calendar; FX, commodities, crypto and international), told to open the pages they cite and given the full exclusion list. 7 candidates returned, 5 carded. Each card is a frozen spec written here, not the source's exact code.
New files only: five cards under algo/cards/ (w50_*) and this log. No other code edited. Harness output kept in /tmp/harness_w50_20261212.log.

## Cards tried (py_compile ok, smoke test ok: columns, sides +1/-1, no NaN returns)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo p | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w50_multiasset_pullback | Quantpedia 2025/26, AI assisted multi asset pullback (3 down day version) | 1474 | +9.6 | 3.36 (month) | 0.953 | 0.00 | +12.0 / +7.3 | PASS, FLAGGED (Holm p 0.014, deflated Sharpe 0.88) |
| w50_lastweek_rev_spy | Graziani 2024, Time Series Reversal: A Payment Cycle Friction (AFA) | 177 | +113.6 | 3.08 (month) | 0.938 | 0.26 | +44.9 / +181.6 | FAIL (placebo) |
| w50_fxe_uup_gate_spy | Quanta72 Substack, Avoiding SPY Drawdowns With Currency ETFs | 488 | +26.1 | 2.56 (week) | 0.899 | 0.30 | +20.7 / +31.6 | FAIL (placebo) |
| w50_gld_overnight | Blose and Gondhalekar 2014 AEL; Blose, Gondhalekar and Kort 2018 JEF | 5520 | +2.4 | 2.13 (week) | 0.857 | 0.49 | +1.3 / +3.5 | FAIL (placebo) |
| w50_wti_brent_spread | Evans, Dunis and Laws, via Quantpedia Trading WTI/BRENT Spread | 1324 rows | +13.1 | 1.89 (month) | 0.828 | 0.18 | +12.0 / +14.2 | FAIL (haircut, placebo) |

Rules
- Multi asset pullback: SPY EEM IEF FXE GLD DBC; close above its 200 day SMA after 3 down closes in a row: buy that close, sell the next close. 2006 on, 1bp a side.
- Last week reversal: month end close, if SPY fell over the last 5 sessions of the month, hold SPY to the next month end close. 1994 on, 1bp a side.
- FXE vs UUP gate: each week's last close, if FXE's 20 session return beat UUP's, hold SPY to the next week's last close. 2007 on, 1bp a side.
- Gold overnight: buy GLD every close, sell the next open. 2005 on, 1bp a side.
- WTI/Brent: S = CL=F minus BZ=F; short the spread while S closes above its 20 session SMA, long while below, switch at each cross; two legs equal notional. 2008 on, 1bp a side per leg. Placebo hold set to 4 sessions, the median episode length, from hold lengths only before any return was seen.

Notes
- Multi asset pullback passed the gate and beat every placebo run, but is flagged (Holm p 0.014 in family 'other', 40 variants; deflated Sharpe 0.88). Quick per ETF split (one off python command, no files written, exploratory only):
  - EEM +25.8 bp (n 228, t 2.7), SPY +16.3 bp (n 294, t 2.8), IEF +4.6 (t 1.8), DBC +4.0, GLD +3.3, FXE +2.6 (all t under 1). It is mostly an equity dip buy; ex SPY +7.9 bp.
  - Last 2 years +0.5 bp (n 193). Same fade as the stress reversal card. SPY trades overlap the desk's dip family (IBS, overnight dip, stress reversal).
- Last week reversal has the best t of the week (3.08) but random 21 day SPY holds do about as well (placebo p 0.26): mostly SPY drift. Its second half (+182 bp) is far above the first; no consistent conditioning edge. Dead as carded.
- FXE vs UUP gate: same story, SPY drift with a currency label (placebo p 0.30). Dead.
- Gold overnight: +2.4 bp after cost, no better than random GLD overnights (placebo p 0.49), i.e. GLD's own drift. Dead.
- WTI/Brent: positive in both halves but under the haircut bar and placebo p 0.18; Yahoo front months are not roll adjusted and roll on different days, so the test is noisy. Dead as carded; a clean test needs roll adjusted continuous contracts.
- The four fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded
- Own volatility index z score gate (Hsu 2025, Economics Bulletin 45(4): SPY/^VIX, QQQ/^VXN, DIA/^VXD with IEF as defence): re entry rule ambiguous in the paper, few regime switches, and close to the dead VIX gates. Left for a later week.
- FX weekend gap reversal (NTU repository, Dao): Yahoo FX Monday opens are not true Sunday opens, so the signal cannot be built honestly.
- Rejected by the subagents after reading: SPY 20 day SMA gating HYG/LQD (close to the dead cross asset momentum), first trading day of the quarter (subset of turn of month), Kamstra Kramer Levi Treasury seasonality (no rule), VIX calendar effects (no tradable result), VIX vs MOVE (no rule), Nadler and Schmidt 21 day ETF reversal and Micaletti reversal indicator (paywalled), commodity currency lead lag (no predictability), FX volume contrarian (needs volume), basis reversal (needs the curve), bitcoin intraday seasonality and pre holiday (intraday or weak), crypto MAX and BTC MIN10/MAX10 (duplicates).

## Harness headline (python3 -m algo.harness --all)

19 of 79 cards passed the gate. 0 card errors. New cards: 1 of 5 passed (w50_multiasset_pullback, flagged).
Change from 5 Dec: w50_multiasset_pullback is the new pass. All 18 earlier passes unchanged.
Passes: bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont, g_iwm_overnight_dip, g_spy_overnight_dip, g_turn_of_month,
monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy, w41_overnight_tug_sector, w42_audjpy_vix_gate,
w46_cmdty_preholiday, w47_natgas_eia_thursday_short, w47_treasury_auction_ief, w49_stress_rev_spy, w50_multiasset_pullback.
w49_stress_rev_spy: n 1537, +8.8 bp, Holm p 0.090, still flagged.
The harness registered w50_multiasset_pullback as TESTED on the ladder (its normal behaviour on a gate pass). Nothing promoted to PAPER. Ideas tried on the ledger: 104.

## Needs preregistration or replication before paper

1. w50_multiasset_pullback (new, flagged): replicate frozen on assets the source did not use (QQQ, IWM, EFA, TLT, SLV, USO, FXY) and preregister against a plain "one down day above the 200d" control; measure overlap with IBS, overnight dip and w49_stress_rev_spy; last 2 years about flat, so watch item only.
2. w49_stress_rev_spy (flagged, from 5 Dec): still open; preregister against the plain down day control.
3. w47_treasury_auction_ief (from 21 Nov, still open): preregister as written, replicate on 2y and 7y auctions and ZN=F, check overlap with tlt_monthend_lastday and TOM.
4. w47_natgas_eia_thursday_short (flagged): replicate on NG=F before UNG; watch item only.
