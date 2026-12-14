# Weekly discovery, 28 Nov 2026 (Claude, scheduled run, about 10:05 to 10:20 UK, GMT)

Research and paper only. No orders, no ARMED (checked absent before and after the harness run), no ladder_human edits, algo.living daily not run.
Read first: desk/KNOWLEDGE.md, desk/QUEUE.md, desk/DEAD-ENDS.md (card ids and headings), algo/cards/README.md, algo/cards/TEMPLATE.py, newest HANDOFF blocks (9 Nov r32), last discovery logs (14 and 21 Nov).
Search: two Sonnet subagents (US equity, rates, vol and calendar; FX, crypto, commodities and country ETFs), told to open the pages they cite. 4 candidates returned, 3 carded. Each card is a frozen spec written here, not the paper's exact code.
New files only: three cards under algo/cards/ (w48_*) and this log. No other code edited. CPI-U NSA (FRED CPIAUCNS) was pulled once on 28 Nov and frozen inside the inflation card.

## Cards tried (py_compile ok, smoke test ok: columns, sides +1/-1, no NaN returns, entries from META start)

| card | source | n | mean bp after cost | t (clustered) | P (haircut score) | placebo p | halves bp | gate |
|---|---|---|---|---|---|---|---|---|
| w48_payday_spy | Ma and Pratt, Payday Anomaly (Quantpedia summary: +0.214% on the 16th, t 3.07, 1980 to 2010) | 395 | +11.4 | 1.83 (month) | 0.820 | 0.07 | +20.0 / +2.8 | FAIL (haircut) |
| w48_inflation_regime_gld_ief | Dujava 2025, Quantpedia, inflation data for gold and Treasury timing | 132 | +63.6 | 1.66 (month) | 0.796 | 0.44 | +1.5 / +125.7 | FAIL (haircut, placebo) |
| w48_country_spy_spread_rev | Leung and Kang, arXiv 1611.03110; Levy and Lieberman 2013, JBF 37(5) | 2452 rows | -1.1 | -0.31 (week) | 0.438 | 0.155 | +7.4 / -9.6 | FAIL (all three) |

Rules
- Payday: long SPY from the close of the last session dated on or before the 15th to the next close, 1994 on, 1bp a side.
- Inflation regime: at each month end, CPI YoY (newest month released by then) rose two months running and GLD rose last month: hold GLD a month; fell two months running and IEF rose last month: hold IEF a month; else flat (SHY in the source). 2005 on, 1bp a side.
- Country spread: EWJ or FXI return minus SPY return below -1.0% at the close: long the ETF, short SPY, exit 3 closes later, no overlap per ETF, 2005 on, 2bp a side per leg.

Notes
- Payday is the closest miss. The effect is in the first half (+20 bp, roughly 1994 to 2010, the paper's period) and nearly gone after (+2.8 bp). Placebo is beaten (p 0.07). Reads as a published anomaly that decayed after publication. The 15th to 16th window can share days with OPEX week; not checked separately. Dead for now.
- Inflation regime: the whole mean comes from the second half (gold in 2019 to 2026) and random GLD and IEF months do about as well (placebo p 0.44). The source's tables were images the subagent could not read, so this is a reproduction of the idea, not the paper's numbers. Dead.
- Country spread reversion: nothing on daily closes since 2005; the second half is negative. The papers used ADR and ETF overnight versus intraday legs, which this close to close card does not capture. Dead as a daily close rule.
- All three fails were appended to desk/DEAD-ENDS.md by the harness.

Candidates found but not carded
- Gold overnight drift (Blose, Gondhalekar and Kort 2018, Journal of Economics and Finance 42): already tested on the desk (run_audit_overnight_metals.py), switched off as gold beta with less time in the market. Not retested.
- Rejected by the subagents after reading: Bitcoin Monday effect (Quantpedia: not different from random, and a cousin of the BTC Monday test), crypto weekend and turn of month (no consistent pattern), EIA crude Wednesday (intraday half hour effect), USDA WASDE (seconds to minutes volatility, no drift, no free date list), triple witching week (p 0.72), TLT first half short and second half long (cousin of TLT month end), bond time series momentum (cousin of TLT trend), index level 52 week high (out of sample R squared about 0.1%).

## Harness headline (python3 -m algo.harness --all)

18 of 69 cards passed the gate. 0 card errors. New cards: 0 of 3 passed.
Passes: the 17 from 21 Nov plus g_iwm_overnight_dip, which passed again after failing the placebo by a hair last week (n 1226, +6.4 bp, t 3.25, haircut 0.948). A borderline flip, not a rule change.
bk_chan_pairs_ewa_ewc, bk_connors_cumrsi, bk_connors_double7, bk_connors_rsi2, g_earnings_gap_cont, g_iwm_overnight_dip, g_spy_overnight_dip, g_turn_of_month,
monday_rebound_qqq, overnight_dip_spy, tlt_monthend_lastday, tom_spy, w41_overnight_tug_sector, w42_audjpy_vix_gate, w42_btc_10d_extreme,
w46_cmdty_preholiday, w47_natgas_eia_thursday_short, w47_treasury_auction_ief.
FLAGGED FOR REVIEW: tlt_monthend_lastday, w42_audjpy_vix_gate, w46_cmdty_preholiday, w47_natgas_eia_thursday_short (passed the gate, not the adjusted test; no automatic change). Unchanged from 21 Nov.
Nothing promoted. Ideas tried on the ledger: 94.

## Needs preregistration or replication before paper

Nothing new this week. The open items from 21 Nov still stand:
1. w47_treasury_auction_ief (Holm p 0.001): preregister as written, replicate on the 2 year and 7 year auctions and on ZF=F or ZN=F, keep the month end control, check overlap with tlt_monthend_lastday and TOM.
2. w47_natgas_eia_thursday_short (flagged): replicate on NG=F and 2002 to 2007 before UNG; watch item only.
