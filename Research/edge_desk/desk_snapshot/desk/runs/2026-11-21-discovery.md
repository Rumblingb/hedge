# Weekly discovery, 21 Nov 2026 (Claude, scheduled run, about 10:00 to 10:20 UK, GMT)

Research and paper only. No orders, no ARMED (checked absent before the harness run), no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md (card ids and headings), algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF blocks (9 Nov r32 options, futures, portfolio), last discovery log (14 Nov).
Search: two Sonnet subagents (US equity, rates and calendar timing; FX, crypto, commodities and country ETFs). This week both were told to open the pages, and they did for the sources cited below, so the quoted effect sizes are from the sources, not from titles. 6 candidates returned, 4 carded. Each card is a frozen spec written here, not the paper's exact code.
New files only: four cards under algo/cards/ (w47_*) and this log. No other code edited. Treasury auction dates were pulled once from fiscaldata.treasury.gov (auctions_query, nominal 5-Year Notes, TIPS and FRNs excluded) and frozen inside the card.

## Cards tried (py_compile ok, smoke test ok: columns, sides +1/-1, no NaN returns, entries from META start)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w47_treasury_auction_ief | Lou, Yan and Zhang 2013, RFS 26(8); NY Fed SR1188 | 280 | +21.5 | 4.11 (month) | 0.980 | beats 100% | +27.7 / +15.3 | PASS (Holm p 0.001, deflated Sharpe 0.98) |
| w47_natgas_eia_thursday_short | Prokopczuk, Wese Simen and Wichmann 2021, Energy Journal 42(2) | 975 | +25.2 | 2.63 (month) | 0.906 | beats 99% | +27.6 / +22.9 | PASS, flagged (Holm p 0.115, deflated Sharpe 0.71) |
| w47_cmdty_season_frontrun | Quantpedia 2024, front running commodity seasonality | 904 | +38.9 | 1.70 (month) | 0.802 | beats 99% | +69.1 / +8.8 | FAIL (haircut) |
| w47_fomc_day_usd_weak | QuantSeeker 2025, The FOMC Day Puzzle; Karnaukh | 402 | -5.4 | -1.18 (month) | 0.278 | p 0.60 | +1.0 / -11.8 | FAIL (all three) |

Rules
- Treasury auction: long IEF from the close before each 5 year note auction to the close 4 sessions after it (5 sessions), 2003 on, 1bp a side.
- Natgas: short UNG from each Wednesday close to the Thursday close (EIA storage report day), 2007 on, 3bp a side.
- Commodity seasonality front run: each month end, long or short DBA DBB DBE DBP for a month by whether the return 10 months ago beat the median of the last 12 monthly returns.
- FOMC dollar: long AUDUSD and NZDUSD, short USDCAD from the close before each scheduled FOMC statement day to its close, 2010 on (dates from events.json, read only).

Diagnostics run after the harness (scratch script outside the repo, nothing written to the desk)
- Treasury auction, month end overlap check (5y auctions sit in the last week of the month since 2008, so this could have been the known TLT month end effect):
  windows with no month end +30.7 bp (n 68, t 2.87); with the month end session removed from every window +13.4 bp (t 2.65);
  2003 to 2007, when auctions were mid month, +39.0 bp (n 55, t 3.56); 2008 on +17.2 bp (t 2.91); last 2 years +17.1 bp (n 23, t 0.95).
  The auction day leg itself is -3.6 bp and the four sessions after the auction carry about +27 bp (t 5.9), the paper's dip then recovery shape.
  So it is not only month end. Do not switch to an "enter after the auction" variant now: that was seen after looking and would be a second variant.
- Natgas: fragile. Dropping the best 5% of Thursdays turns it to -11.2 bp. 2007 to 2011 +45.5 bp (t 2.05), 2012 on +19.0 bp (t 1.65), last 2 years +22.2 bp (n 99, t 0.78).
  Shorting UNG on every day earns +2.3 bp and on non Thursdays -3.6 bp, so contango drift is not the source, but the mean rests on a few large report day drops.
- Commodity front run: placebo is beaten but the second half (+8.8 bp) is small and the note's 12 versus 11 month lag contrast looks like a lag search. Dead for now.
- FOMC dollar: nothing on daily closes since 2010. Dead.
- Both fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded
- Santa window on IWM (last 5 sessions of December plus first 2 of January; Journal of Financial Planning 2015; Lynch, Puckett and Yan on turn of year): only about 25 events and overlaps turn of month and pre holiday. Too few.
- Pre central bank drift in country ETFs (EWG before ECB, EWU before BoE, EWJ before BoJ; Quantpedia): needs hand built meeting calendars and is the same family as the decayed pre FOMC drift. Possible later, with dates from the banks' own calendars.
- Rejected by the subagents after reading: LQD leads SPY (bond equity momentum family), high yield spread timing, Russell reconstitution (stock level only), Treasury day of week (1980s), BTC Monday or FOMC, gold silver ratio, country 36 month reversal.

## Harness headline (python3 -m algo.harness --all)

17 of 66 cards passed the gate. 0 card errors. New cards: 2 of 4 passed (w47_treasury_auction_ief, w47_natgas_eia_thursday_short).
Passes: 15 of the 16 from 14 Nov plus the two new ones:
bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont, g_spy_overnight_dip, g_turn_of_month,
monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy, w41_overnight_tug_sector, w42_audjpy_vix_gate, w42_btc_10d_extreme,
w46_cmdty_preholiday, w47_natgas_eia_thursday_short, w47_treasury_auction_ief.
Note: g_iwm_overnight_dip passed on 14 Nov and failed this run on the placebo by a hair (placebo p 0.10, n 1226, +6.4 bp, t 3.25, haircut 0.948) after the data refresh. A borderline flip, not a rule change.
FLAGGED FOR REVIEW: tlt_monthend_lastday, w42_audjpy_vix_gate, w46_cmdty_preholiday, w47_natgas_eia_thursday_short (passed the gate, not the adjusted test; no automatic change).
The harness registered both new passes as TESTED in the ladder (its normal behaviour). Nothing promoted.

## Needs preregistration or replication before paper

1. w47_treasury_auction_ief (best new lead, passes Holm). Before any paper journal: (a) preregister this card as written (sha of the file) with family count;
   (b) replicate out of sample with the frozen rule on the 2 year note (SHY) and 7 year note (IEF) auctions, and on ZF=F or ZN=F futures, not used here;
   (c) keep the month end control (report with the month end session removed); (d) check overlap with tlt_monthend_lastday and TOM before any sizing.
   About 12 auctions a year: forward proof is slow, so forward rows are a kill check. NY Fed SR1188 says the concession has not grown recently; the last 2 years are positive but t 0.95.
2. w47_natgas_eia_thursday_short (flagged, Holm p 0.115). Needs replication on NG=F (roll adjusted) and the mid 2002 to 2007 period before UNG, plus a check of holiday weeks when the
   release moves. It leans on its best 5% of days, so treat it as a watch item, not a paper candidate yet.
Ideas tried on the ledger: 91.
