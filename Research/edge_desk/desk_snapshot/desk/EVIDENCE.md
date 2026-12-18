# Evidence, 2026-12-09 21:46 UK

Rebuilt by every living daily run from algo/data/evidence/receipt_20261209.json (sha256 61328e37c7f070bd). Research and paper only: nothing here sends an order.

Rules of this document: every rule has a stable ID and a version hash. Evidence types are kept strictly apart and never added together. A replay or backtest row is never forward proof. Only settled intents (written before the entry) and verified captures are forward evidence. Status labels in the ladder, genie, scorecard and pre open brief are read from the latest receipt.

Futures cost basis (prop rules, intraday lab): futures $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side. Changed on 6 Oct 2026 from $0.74 per micro per side, the real Topstep figures; the lab was rerun, no gate verdict changed (net about $0.26 a trade better).

Totals: 326 forward settled trades; 356 reconstructed after the fact (never forward); 1161 replay rows; 23 open journal rows; 0 broker confirmed fills.

Status words: OFF; BLOCKED; UNVERIFIED (assumed fills, no quotes); DEMOTED (shadow WATCH, weight 0); ALARM (forward below floor); NO_EVIDENCE; REPLAY_ONLY (no forward row yet); FORWARD_EARLY (under 30); FORWARD_BUILDING (30 to 59); FORWARD_UNCONFIRMED; FORWARD_SUPPORTED (60 or more, mean above 0, t at least 2; still needs Rajiv for small live).

## Summary

| rule | version | hash | ladder stage | status | forward | reconstructed | backtest n | open | flags |
|---|---|---|---|---|---|---|---|---|---|
| NOISE_NQ | v3 | 4eb73debe6 | PAPER | REPLAY_ONLY | 0 | 3 | 1894 | 0 |  |
| IBS_QQQ | v2 | 64c1ebcaca | PAPER | FORWARD_EARLY | 6 | 6 | 0 | 0 |  |
| BTC_TREND | v2 | 9c7ed4fd45 | PAPER | FORWARD_EARLY | 26 | 30 | 0 | 0 |  |
| EARNINGS_GAP_CONT | v1 | e2daca0685 | OFF | OFF | 0 | 0 | 1399 | 0 |  |
| BTC_DROP10_BOUNCE | v1 | 880ddd7eae | WATCH | FORWARD_EARLY | 2 | 2 | 46 | 0 |  |
| VIX_JUMP_QQQ | v1 | c2d373e803 | WATCH | FORWARD_EARLY | 3 | 3 | 119 | 0 |  |
| MONDAY_PM_REBOUND | v1 | b8ec37d479 | WATCH | FORWARD_EARLY | 4 | 5 | 0 | 0 |  |
| ODTE_QQQ | v1 | 9194a7217f | WATCH | UNVERIFIED | 0 | 0 | 0 | 0 |  |
| FUT_TREND | v1 | 642d45d020 | WATCH | FORWARD_UNCONFIRMED | 64 | 72 | 10392 | 16 |  |
| SPY_OVERNIGHT_DIP | v3 | d4f304a20d | PAPER | REPLAY_ONLY | 0 | 0 | 1283 | 2 | 2 open row(s) overdue |
| IWM_OVERNIGHT_DIP | v3 | a70b69eb24 | PAPER | REPLAY_ONLY | 0 | 0 | 1226 | 0 |  |
| SHORT_VOL_GATE | v1 | d68e734169 | WATCH | FORWARD_BUILDING | 33 | 38 | 3493 | 2 |  |
| OPEX_WED | v1 | 9418a48fd4 | WATCH | FORWARD_EARLY | 1 | 1 | 394 | 0 |  |
| TURN_OF_MONTH | v2 | a8c02b85e1 | PAPER | FORWARD_EARLY | 2 | 3 | 305 | 0 |  |
| MOM_12_1 | v1 | 65cd69bf56 | WATCH | ALARM | 12 | 24 | 0 | 24 |  |
| monday_rebound_qqq | v2 | be1a54559a | TESTED | REPLAY_ONLY | 0 | 0 | 343 | 0 |  |
| overnight_dip_spy | v3 | fa687e9bbf | TESTED | REPLAY_ONLY | 0 | 0 | 1191 | 0 |  |
| tom_spy | v2 | 93e1371c03 | TESTED | REPLAY_ONLY | 0 | 0 | 300 | 0 |  |
| ORB_LONG_1R_NQ | v3 | d2cdec7bdc | PAPER | REPLAY_ONLY | 0 | 33 | 1546 | 0 | flagged for review (adjusted test) |
| ES_QUIET_ORB_ES | v3 | 064262c6e1 | WATCH | REPLAY_ONLY | 0 | 8 | 396 | 0 |  |
| ES_QUIET_ORB_NQ | v3 | da5f5d0ec7 | PAPER | REPLAY_ONLY | 0 | 10 | 406 | 0 | flagged for review (adjusted test) |
| OVERNIGHT_SPY | v3 | 006d2774fb | PAPER | DEMOTED | 0 | 51 | 8477 | 0 | flagged for review (adjusted test); demoted in the shadow book |
| OVERNIGHT_QQQ | v3 | 65655a599a | TESTED | REPLAY_ONLY | 0 | 51 | 6935 | 0 |  |
| BTC_SUNDAY_REOPEN | v1 | 2eafc72475 | WATCH | REPLAY_ONLY | 0 | 11 | 0 | 0 |  |
| tlt_monthend_lastday | v2 | e701cb8da6 | TESTED | REPLAY_ONLY | 0 | 0 | 287 | 0 | flagged for review (adjusted test) |
| bk_connors_rsi2 | v2 | c1e63266fa | TESTED | DEMOTED | 0 | 0 | 418 | 0 | demoted in the shadow book |
| bk_connors_cumrsi | v2 | 4f807e14f6 | TESTED | DEMOTED | 0 | 0 | 420 | 0 | demoted in the shadow book |
| bk_connors_double7 | v2 | 71d89e9f0c | TESTED | DEMOTED | 0 | 0 | 521 | 0 | demoted in the shadow book |
| bk_chan_pairs_ewa_ewc | v2 | d4107bde37 | TESTED | DEMOTED | 0 | 0 | 476 | 0 | demoted in the shadow book |
| w41_overnight_tug_sector | v2 | 62d659517b | TESTED | DEMOTED | 0 | 0 | 20292 | 0 | demoted in the shadow book |
| SPY_NEG_GAMMA_5D | v2 | ce00e61471 | TESTED | REPLAY_ONLY | 0 | 0 | 0 | 0 |  |
| NQ_PDH_PDL_BREAK | v2 | 4b2b36da44 | WATCH | FORWARD_EARLY | 20 | 0 | 1274 | 0 | flagged for review (adjusted test) |
| GLD_DONCHIAN55 | v1 | 7ccbc1209c | TESTED | REPLAY_ONLY | 0 | 0 | 77 | 0 | flagged for review (adjusted test) |
| INSIDER_BUY_100K | v1 | fbbb8176d0 | PAPER | FORWARD_BUILDING | 42 | 0 | 0 | 2 |  |
| NQ_ORB15_2R | v2 | 0962d3b455 | WATCH | FORWARD_BUILDING | 36 | 5 | 0 | 1 |  |
| BTC_SHOCK_FOLLOW_24H | v1 | cd2a159498 | WATCH | FORWARD_EARLY | 13 | 0 | 0 | 2 |  |
| IBS_MULTI | v1 | bbd0e618e2 | PAPER | FORWARD_EARLY | 20 | 0 | 0 | 0 |  |
| w42_audjpy_vix_gate | v1 | f410831eac | TESTED | REPLAY_ONLY | 0 | 0 | 2319 | 0 | flagged for review (adjusted test) |
| w42_btc_10d_extreme | v1 | c00887a684 | TESTED | REPLAY_ONLY | 0 | 0 | 1472 | 0 |  |
| NOISE_STOP05 | v1 | 2b9005ff8f | WATCH | FORWARD_BUILDING | 42 | 0 | 0 | 1 |  |
| w46_cmdty_preholiday | v1 | f912e541ab | TESTED | REPLAY_ONLY | 0 | 0 | 915 | 0 | flagged for review (adjusted test) |
| w47_natgas_eia_thursday_short | v1 | 8c4b3e9387 | TESTED | REPLAY_ONLY | 0 | 0 | 976 | 0 | flagged for review (adjusted test) |
| w47_treasury_auction_ief | v1 | 0dcd899dd0 | TESTED | REPLAY_ONLY | 0 | 0 | 280 | 0 |  |
| w49_stress_rev_spy | v1 | 7d4da1aafe | TESTED | REPLAY_ONLY | 0 | 0 | 1534 | 0 | flagged for review (adjusted test) |

## One table per rule

### NOISE_NQ

ID NOISE_NQ, version v3, rule hash 4eb73debe6a013ec7b867cf1e1a9fcf846dfdd83942047fa3286f87c6491c7ec. Components (first 16 hex): genie_condition 63a77617cbfe73f0, lab_strategy adc2b6e42f09d3e9.
Ladder stage PAPER. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1894 | | trades, not independent days | 2016-07-08 to 2026-07-24 | intraday lab NOISE_BAND_NQ; mean 4.65 bp, t 3.26, haircut score 0.948 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 3 | 0 | 3 | 2026-09-28 to 2026-10-08 | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: intraday lab costs (1.09 bp per unit trade; futures $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side). Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### IBS_QQQ

ID IBS_QQQ, version v2, rule hash 64c1ebcaca6e6679753df42eee7a0ae09c05cc844c5d0394cee0d1d94b10cbb6. Components (first 16 hex): genie_condition 6be921488740c0ba, shadow_rule b275b36a47724151.
Ladder stage PAPER. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | ladder backtest stats only: seeded from registry status CANDIDATE. edges_raw.parquet, per active day, 1x notional; mean 24.9 bp, t None, haircut score None |
| replay journal rows | 16 | 0 | 16 | 2025-10-10 to 2026-07-30 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 6 | 0 | 6 | 2026-10-14 to 2026-11-23 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 6 | 0 | 6 | 2026-10-15 to 2026-11-23 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 4 | 0 | | 2026-10-14 to 2026-11-23 | simulated, not broker fills; net $1328.62 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: card cost; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### BTC_TREND

ID BTC_TREND, version v2, rule hash 9c7ed4fd45c40deb36268c3f3277bf00f156c127824abf1a98f0110499bcd989. Components (first 16 hex): genie_condition aa4d24bc2d0c9927, shadow_rule 771e8f84e68a85d4.
Ladder stage PAPER. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | ladder backtest stats only: seeded from registry status CANDIDATE. edges_raw.parquet, per active day, 1x notional; mean 39.5 bp, t None, haircut score None |
| replay journal rows | 70 | 0 | 70 | 2025-09-29 to 2026-11-03 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 30 | 0 | 30 | 2026-09-28 to 2026-11-05 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 26 | 0 | 26 | 2026-10-03 to 2026-11-06 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 1 | 0 | | 2026-10-02 to 2026-11-06 | simulated, not broker fills; net $-989.14 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: card cost; shadow book: 1.0 bp per side plus slippage [10.0] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### EARNINGS_GAP_CONT

ID EARNINGS_GAP_CONT, version v1, rule hash e2daca0685a0f36ffdc36a4030d9702360eb5b3655a6ef0f345193ba714f83b4. Components (first 16 hex): genie_condition eac7a7144b1f2bf2, card fff755193254b6c5.
Ladder stage OFF. Status: OFF.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1399 | | trades, not independent days | 2005-01-13 to 2026-10-29 | card g_earnings_gap_cont; mean 49.49 bp, t 3.49, haircut score 0.96 |
| replay journal rows | 113 | 0 | 76 | 2025-10-01 to 2026-12-04 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 5 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'event and earnings', 7 variants tried, haircut score 0.96, Holm p 0.0017, deflated Sharpe 0.982.

### BTC_DROP10_BOUNCE

ID BTC_DROP10_BOUNCE, version v1, rule hash 880ddd7eaef746ec9122ab6f937e9dfbf8b0431009af7957185a72061cc1aaf2. Components (first 16 hex): genie_condition dd6222fe1a11e9c3, card aed0d45fe5a73137.
Ladder stage WATCH. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 46 | | trades, not independent days | 2015-01-03 to 2026-12-04 | card g_btc_drop10_bounce; mean 134.06 bp, t 1.4, haircut score 0.758 |
| replay journal rows | 1 | 0 | 1 | 2026-02-05 to 2026-02-06 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 2 | 0 | 2 | 2026-12-03 to 2026-12-05 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 2 | 0 | 2 | 2026-12-04 to 2026-12-06 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 10 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'crypto', 2 variants tried, haircut score 0.758, Holm p 0.0808, deflated Sharpe 0.806.

### VIX_JUMP_QQQ

ID VIX_JUMP_QQQ, version v1, rule hash c2d373e803b8f523943c2e4f6fd532ba305db349aef3d0dc57a28adabf4de021. Components (first 16 hex): genie_condition 67a6e2ae174722b4, card e6c101dae2f08ca7.
Ladder stage WATCH. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 119 | | trades, not independent days | 2001-09-17 to 2026-11-20 | card g_vix_jump_qqq; mean 43.94 bp, t 1.95, haircut score 0.835 |
| replay journal rows | 5 | 0 | 5 | 2025-10-10 to 2026-06-08 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 3 | 0 | 3 | 2026-10-16 to 2026-11-23 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 3 | 0 | 3 | 2026-10-19 to 2026-11-23 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'volatility and gamma', 6 variants tried, haircut score 0.835, Holm p 0.0768, deflated Sharpe 0.74.

### MONDAY_PM_REBOUND

ID MONDAY_PM_REBOUND, version v1, rule hash b8ec37d479e5b8ff9ce5d8a8e88381aa2799dca8a8c81786f025bf23a2c85d41. Components (first 16 hex): genie_condition ae887d016d655b5b.
Ladder stage WATCH. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | ladder backtest stats only: seeded from registry status WATCH. BOOK 3c on NQ (+63bp), sd estimate; mean 63 bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 5 | 0 | 5 | 2026-09-28 to 2026-12-02 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 4 | 0 | 4 | 2026-10-20 to 2026-12-02 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: journal cost 2 bp per trade. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### ODTE_QQQ

ID ODTE_QQQ, version v1, rule hash 9194a7217f7473fe3ce56f5ad340fa41d06b03bfa86572dee10146c11b35197d. Components (first 16 hex): genie_condition 2e75acc67aae1ab6, condor_model 171340e9a2b85aee.
Ladder stage WATCH. Status: UNVERIFIED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | none found; mean None bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: no cost recorded. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### FUT_TREND

ID FUT_TREND, version v1, rule hash 642d45d020a0ee2bf5c44fa32737b8bc845dd0dc898434ee0d0881bd5320ecb7. Components (first 16 hex): genie_condition 3b8d282fba515160, card da769827fb3dcedb.
Ladder stage WATCH. Status: FORWARD_UNCONFIRMED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 10392 | | trades, not independent days | 2002-01-04 to 2026-11-27 | card g_fut_trend; mean 0.68 bp, t 2.92, haircut score 0.928 |
| replay journal rows | 408 | 0 | 51 | 2025-09-26 to 2026-12-04 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 72 | 8 | 9 | 2026-10-01 to 2026-11-30 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 64 | 0 | 8 | 2026-10-05 to 2026-11-30 | written before entry, priced after exit; 8 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 0 bp per side. Unresolved open exposure: 16 (journal rows 8, shadow lots 0, intents waiting 8). Multiple testing: family 'trend and momentum', 9 variants tried, haircut score 0.928, Holm p 0.014, deflated Sharpe 0.919.

### SPY_OVERNIGHT_DIP

ID SPY_OVERNIGHT_DIP, version v3, rule hash d4f304a20df36d8989e121a1e9205e77ed7800da87b592309ea4a6f5b80ec381. Components (first 16 hex): genie_condition 413e6791a32dca76, card 53536d3642f5a64f, shadow_rule fe5ff91dbe30c2d0, module 7c5d84fe78e0fcb1.
Ladder stage PAPER. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1283 | | trades, not independent days | 1995-01-19 to 2026-11-19 | card g_spy_overnight_dip; mean 6.07 bp, t 3.81, haircut score 0.972 |
| replay journal rows | 54 | 0 | 54 | 2025-10-10 to 2026-11-18 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 2 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 8 | 0 | | 2026-10-14 to 2026-11-18 | simulated, not broker fills; net $58.78 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 2 (journal rows 2, shadow lots 0, intents waiting 0; 2 overdue, should have been priced). Multiple testing: family 'overnight and dips', 5 variants tried, haircut score 0.972, Holm p 0.0002, deflated Sharpe 0.995.

### IWM_OVERNIGHT_DIP

ID IWM_OVERNIGHT_DIP, version v3, rule hash a70b69eb2494e01c3d24b891140658cf9391ccde7186795af297803db10c6056. Components (first 16 hex): genie_condition ef087085c5eee129, card dace17e09ab9972f, shadow_rule 4efd656757d1ed66, module 7c5d84fe78e0fcb1.
Ladder stage PAPER. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1226 | | trades, not independent days | 2002-01-07 to 2026-11-12 | card g_iwm_overnight_dip; mean 6.43 bp, t 3.25, haircut score 0.948 |
| replay journal rows | 84 | 0 | 84 | 2025-10-07 to 2026-11-13 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 5 | 0 | | 2026-10-06 to 2026-11-13 | simulated, not broker fills; net $7.94 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [1.0] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'overnight and dips', 5 variants tried, haircut score 0.948, Holm p 0.0012, deflated Sharpe 0.98.

### SHORT_VOL_GATE

ID SHORT_VOL_GATE, version v1, rule hash d68e73416945e6a4ea24716f71a30d02751c4b033fe465d4d37a650f333a0e76. Components (first 16 hex): genie_condition b1565512ea8643da, card c4db1aa5d75b1006.
Ladder stage WATCH. Status: FORWARD_BUILDING.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 3493 | | trades, not independent days | 2012-01-03 to 2026-12-03 | card g_short_vol_gate; mean 10.51 bp, t 2.38, haircut score 0.883 |
| replay journal rows | 241 | 0 | 241 | 2025-09-26 to 2026-11-30 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 38 | 1 | 38 | 2026-09-28 to 2026-12-09 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 33 | 0 | 33 | 2026-10-05 to 2026-12-09 | written before entry, priced after exit; 1 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 2 bp per side. Unresolved open exposure: 2 (journal rows 1, shadow lots 0, intents waiting 1). Multiple testing: family 'volatility and gamma', 6 variants tried, haircut score 0.883, Holm p 0.0346, deflated Sharpe 0.86.

### OPEX_WED

ID OPEX_WED, version v1, rule hash 9418a48fd466937e9025df15c3700d41b7b7994ff41028992c9418de07808a1e. Components (first 16 hex): genie_condition 245eace4b7843862, card 6e14ae54d8addaa6.
Ladder stage WATCH. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 394 | | trades, not independent days | 1994-01-18 to 2026-11-17 | card g_opex_wed; mean -8.69 bp, t -1.43, haircut score 0.237 |
| replay journal rows | 13 | 0 | 13 | 2025-10-14 to 2026-10-14 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 1 | 0 | 1 | 2026-11-17 to 2026-11-18 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 1 | 0 | 1 | 2026-11-18 to 2026-11-18 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'calendar and seasonal', 11 variants tried, haircut score 0.237, Holm p 1.0, deflated Sharpe 0.001.

### TURN_OF_MONTH

ID TURN_OF_MONTH, version v2, rule hash a8c02b85e156527f0b62fc65f95cf3cb6e7728dc39ba267e453e8ce753cdd5d8. Components (first 16 hex): genie_condition b06d1a19d1843376, card 593cf82b39153d2e, shadow_rule b90c8a94ca8fb54f.
Ladder stage PAPER. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 305 | | trades, not independent days | 1994-07-29 to 2026-11-30 | card g_turn_of_month; mean 37.08 bp, t 4.04, haircut score 0.978 |
| replay journal rows | 12 | 0 | 12 | 2025-09-30 to 2026-10-05 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 3 | 0 | 3 | 2026-09-29 to 2026-12-03 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 2 | 0 | 2 | 2026-11-02 to 2026-12-03 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 1 | 0 | | 2026-11-30 to 2026-12-03 | simulated, not broker fills; net $334.99 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'calendar and seasonal', 11 variants tried, haircut score 0.978, Holm p 0.0003, deflated Sharpe 0.991.

### MOM_12_1

ID MOM_12_1, version v1, rule hash 65cd69bf565c9698393b2befc1333b9825a0aeaa10e937435e61c49db954bd16. Components (first 16 hex): genie_condition 2ebe5f7f9d5b2095.
Ladder stage WATCH. Status: ALARM.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | ladder backtest stats only: seeded from registry status WATCH. estimate, survivor biased; mean 50 bp, t None, haircut score None |
| replay journal rows | 144 | 0 | 12 | 2025-09-30 to 2026-10-29 | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 24 | 12 | 2 | 2026-09-29 to 2026-12-01 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 12 | 0 | 1 | 2026-11-02 to 2026-12-01 | written before entry, priced after exit; 12 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: journal cost 10 bp per trade. Unresolved open exposure: 24 (journal rows 12, shadow lots 0, intents waiting 12).

### monday_rebound_qqq

ID monday_rebound_qqq, version v2, rule hash be1a54559a8f6554b6a4c3832da65d9bf0f698b3d9f31a134fd8cc7c1053de64. Components (first 16 hex): card b3a5dbffdab56df6, shadow_rule a0f1b9f722ac0599.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 343 | | trades, not independent days | 2000-01-24 to 2026-11-16 | card monday_rebound_qqq; mean 37.74 bp, t 3.48, haircut score 0.959 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 4 | 0 | | 2026-10-12 to 2026-12-08 | simulated, not broker fills; net $52.19 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'calendar and seasonal', 11 variants tried, haircut score 0.959, Holm p 0.0023, deflated Sharpe 0.967.

### overnight_dip_spy

ID overnight_dip_spy, version v3, rule hash fa687e9bbfe8e53b44be2218be761f846523b155682197e7aa612e845eefc3ae. Components (first 16 hex): card a1c67a7458f4e9dc, shadow_rule fe5ff91dbe30c2d0, module 7c5d84fe78e0fcb1.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1191 | | trades, not independent days | 1995-01-19 to 2026-11-17 | card overnight_dip_spy; mean 7.1 bp, t 4.73, haircut score 0.991 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'overnight and dips', 5 variants tried, haircut score 0.991, Holm p 0.0, deflated Sharpe 1.0.

### tom_spy

ID tom_spy, version v2, rule hash 93e1371c037f2555c4b23d43c6dd92f134bc07f221254dd6ba484e89cf9ed484. Components (first 16 hex): card 6f0743e5e402ac27, shadow_rule b90c8a94ca8fb54f.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 300 | | trades, not independent days | 1995-01-31 to 2026-11-30 | card tom_spy; mean 38.39 bp, t 4.14, haircut score 0.981 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'calendar and seasonal', 11 variants tried, haircut score 0.981, Holm p 0.0002, deflated Sharpe 0.993.

### ORB_LONG_1R_NQ

ID ORB_LONG_1R_NQ, version v3, rule hash d2cdec7bdcfcaa1732ab2c6bd8fae087222e3bbb837e5e11cc9188c33953d965. Components (first 16 hex): lab_strategy fc3de66e45f4d9df.
Ladder stage PAPER. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1546 | | trades, not independent days | 2016-06-10 to 2026-07-17 | intraday lab ORB_LONG_1R_NQ; mean 3.42 bp, t 2.39, haircut score 0.884 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 33 | 0 | 33 | 2026-09-25 to 2026-12-09 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: intraday lab costs (1.1 bp per unit trade; futures $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side). Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'intraday lab (NQ, ES, overnight ETFs)', 18 variants tried, haircut score 0.884, Holm p 0.1264, deflated Sharpe 0.704; FLAGGED FOR REVIEW (no automatic change).

### ES_QUIET_ORB_ES

ID ES_QUIET_ORB_ES, version v3, rule hash 064262c6e15b20c20cd732637134090ab908262ebf02c1df4af74537913863ed. Components (first 16 hex): lab_strategy b7ba0d467cb01725.
Ladder stage WATCH. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 396 | | trades, not independent days | 2016-06-22 to 2026-07-15 | intraday lab ES_QUIET_ORB_ES; mean 4.99 bp, t 2.08, haircut score 0.807 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 8 | 0 | 8 | 2026-10-07 to 2026-11-11 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: intraday lab costs (2.09 bp per unit trade; futures $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side). Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'intraday lab (NQ, ES, overnight ETFs)', 18 variants tried, haircut score 0.807, Holm p 0.244, deflated Sharpe 0.589.

### ES_QUIET_ORB_NQ

ID ES_QUIET_ORB_NQ, version v3, rule hash da5f5d0ec780de8e7dcf18d7057b0f18973042e15720670c63f5a0d39ab0e0f5. Components (first 16 hex): lab_strategy d50714e686658116.
Ladder stage PAPER. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 406 | | trades, not independent days | 2016-06-22 to 2026-07-02 | intraday lab ES_QUIET_ORB_NQ; mean 9.3 bp, t 2.11, haircut score 0.854 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 10 | 0 | 10 | 2026-09-30 to 2026-12-03 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: intraday lab costs (1.09 bp per unit trade; futures $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side). Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'intraday lab (NQ, ES, overnight ETFs)', 18 variants tried, haircut score 0.854, Holm p 0.244, deflated Sharpe 0.601; FLAGGED FOR REVIEW (no automatic change).

### OVERNIGHT_SPY

ID OVERNIGHT_SPY, version v3, rule hash 006d2774fb42df576a584a6f30514ced51c1993d2680beef2e234a41f70ce772. Components (first 16 hex): shadow_rule ba50147201dc8462, lab_strategy 5c98095380c899b5.
Ladder stage PAPER. Status: DEMOTED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 8477 | | trades, not independent days | 1993-01-29 to 2026-10-02 | intraday lab OVERNIGHT_SPY; mean 2.04 bp, t 2.96, haircut score 0.931 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 51 | 0 | 51 | 2026-09-24 to 2026-12-09 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: intraday lab costs (2.0 bp per unit trade; futures $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side); shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'intraday lab (NQ, ES, overnight ETFs)', 18 variants tried, haircut score 0.931, Holm p 0.0246, deflated Sharpe 0.866; FLAGGED FOR REVIEW (no automatic change).

### OVERNIGHT_QQQ

ID OVERNIGHT_QQQ, version v3, rule hash 65655a599a6277d803363cf7dca39de13c00d655b0c72c6747e3bbbfdd11b05d. Components (first 16 hex): shadow_rule 25ec1d988469dcf4, lab_strategy 5c98095380c899b5.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 6935 | | trades, not independent days | 1999-03-10 to 2026-10-02 | intraday lab OVERNIGHT_QQQ; mean 3.6 bp, t 3.52, haircut score 0.961 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 51 | 0 | 51 | 2026-09-24 to 2026-12-09 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 3 | 0 | | 2026-10-05 to 2026-10-08 | simulated, not broker fills; net $-16.45 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: intraday lab costs (2.0 bp per unit trade; futures $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side); shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'intraday lab (NQ, ES, overnight ETFs)', 18 variants tried, haircut score 0.961, Holm p 0.0039, deflated Sharpe 0.952.

### BTC_SUNDAY_REOPEN

ID BTC_SUNDAY_REOPEN, version v1, rule hash 2eafc724757fa2df408b01e2b60f157f3bb5c8eac9a0a3ca7f27cbfd814988a8. Components (first 16 hex): genie_condition 69b89d5a9cc55f36, module 49d6d529fccfca87.
Ladder stage WATCH. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | ladder backtest stats only: seeded from registry status WATCH. Yahoo BTC-USD hourly, 2 years, n 72, t 0.56 (research: +$27 per MBT on spot; mean 8.88 bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 11 | 0 | 11 | 2026-08-30 to 2026-12-07 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: journal cost 10.0 bp per trade. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### tlt_monthend_lastday

ID tlt_monthend_lastday, version v2, rule hash e701cb8da60e58950dae1f154b68df42df0d3f8a5c13374cce323e5727ceb794. Components (first 16 hex): card a3cd119fb3cef2cf, shadow_rule ded6c1f2f97ff4ad.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 287 | | trades, not independent days | 2003-01-30 to 2026-11-27 | card tlt_monthend_lastday; mean 15.32 bp, t 3.06, haircut score 0.937 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 2 | 0 | | 2026-10-29 to 2026-11-30 | simulated, not broker fills; net $422.85 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [1.0] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'calendar and seasonal', 11 variants tried, haircut score 0.937, Holm p 0.0077, deflated Sharpe 0.923; FLAGGED FOR REVIEW (no automatic change).

### bk_connors_rsi2

ID bk_connors_rsi2, version v2, rule hash c1e63266fa7991d06588a617d051da302c7193a6b31c1f6f427e83983d94283e. Components (first 16 hex): card 33f6f2d729ba1f46, shadow_rule bcce2e05c263df38.
Ladder stage TESTED. Status: DEMOTED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 418 | | trades, not independent days | 2000-01-04 to 2026-11-16 | card bk_connors_rsi2; mean 54.65 bp, t 5.45, haircut score 0.997 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'Connors rules', 3 variants tried, haircut score 0.997, Holm p 0.0, deflated Sharpe 1.0.

### bk_connors_cumrsi

ID bk_connors_cumrsi, version v2, rule hash 4f807e14f6a949b2a9e7e1d340cdbcee5e2e93da4f1deac676e92463420d4f88. Components (first 16 hex): card 52dd300f8d8c8d46, shadow_rule bcce2e05c263df38.
Ladder stage TESTED. Status: DEMOTED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 420 | | trades, not independent days | 2000-01-04 to 2026-11-17 | card bk_connors_cumrsi; mean 56.77 bp, t 5.22, haircut score 0.995 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'Connors rules', 3 variants tried, haircut score 0.995, Holm p 0.0, deflated Sharpe 1.0.

### bk_connors_double7

ID bk_connors_double7, version v2, rule hash 71d89e9f0c0ce06dadedca7f8dfb88a6f19db440df5656689e60cd297b9fe9ef. Components (first 16 hex): card e750012b5ae39d68, shadow_rule bcce2e05c263df38.
Ladder stage TESTED. Status: DEMOTED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 521 | | trades, not independent days | 2000-01-03 to 2026-10-30 | card bk_connors_double7; mean 61.98 bp, t 4.43, haircut score 0.987 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'Connors rules', 3 variants tried, haircut score 0.987, Holm p 0.0, deflated Sharpe 1.0.

### bk_chan_pairs_ewa_ewc

ID bk_chan_pairs_ewa_ewc, version v2, rule hash d4107bde3753f6c615d9ee10f2345b37bf4d88141cea37615cba757fe4b41f80. Components (first 16 hex): card 7f4f484a8c62b452, shadow_rule 4114a2ed9fa98b12.
Ladder stage TESTED. Status: DEMOTED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 476 | | trades, not independent days | 2002-01-18 to 2026-12-01 | card bk_chan_pairs_ewa_ewc; mean 31.71 bp, t 4.42, haircut score 0.986 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 2 bp per side; shadow book: 2.0 bp per side plus slippage [3.0] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'pairs', 2 variants tried, haircut score 0.986, Holm p 0.0, deflated Sharpe 1.0.

### w41_overnight_tug_sector

ID w41_overnight_tug_sector, version v2, rule hash 62d659517b7d3890883711c7f4e0707e128a98186c8221b029d365884dd1dbb9. Components (first 16 hex): card b456d5b493de354b, shadow_rule 783d688cfa42d3f4.
Ladder stage TESTED. Status: DEMOTED.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 20292 | | trades, not independent days | 2001-01-02 to 2026-12-03 | card w41_overnight_tug_sector; mean 3.75 bp, t 4.24, haircut score 0.983 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side; shadow book: 1.0 bp per side plus slippage [2.0] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'overnight and dips', 5 variants tried, haircut score 0.983, Holm p 0.0, deflated Sharpe 0.999.

### SPY_NEG_GAMMA_5D

ID SPY_NEG_GAMMA_5D, version v2, rule hash ce00e61471773efe85dc7e356e117a60de410386f503a749d8203e8d1ee45ee0. Components (first 16 hex): genie_condition 84c00c6355c9f59f, shadow_rule 9baa61442981c526.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | ladder backtest stats only: backtest from the harness gate: r15 gamma proxy: long SPY at a negative gamma close, 5 sessions, n 734 after b; mean 45.9 bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: card cost; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### NQ_PDH_PDL_BREAK

ID NQ_PDH_PDL_BREAK, version v2, rule hash 4b2b36da44ac3beedacbd3ff6a72b20d9a674e4f94121208f946e98f171a1125. Components (first 16 hex): frozen_rule b3ee30d50fad7353, module 0502fb756cf082b5.
Ladder stage WATCH. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1274 | | trades, not independent days | 2016-06-28 to 2026-07-24 | registered study outputs/robust/breakouts.md A1|t0=30|stop=open|exit=TR|on=0 (sha256 b3ee30d50fad7353), study verdict KEEP TESTING; mean 5.37 bp, t 3.11, haircut score 0.94 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 20 | 0 | 20 | 2026-10-07 to 2026-12-04 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: MNQ $1.22 round trip plus 1 tick each side (stop exits carry the slip in the fill). Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'NQ intraday rules (70 tests)', 70 variants tried, haircut score 0.94, Holm p 0.066, deflated Sharpe 0.686; FLAGGED FOR REVIEW (no automatic change). Flags: best variant of 24 in its family, chosen after the fact; Holm p 0.066 is above 0.05 (adjusted test not passed); deflated Sharpe 0.686 is below 0.90; same rule on ES -0.2 bp and on GC -0.8 bp, so the edge is specific to NQ; front month data jumps at contract rolls; the study could not remove them.

### GLD_DONCHIAN55

ID GLD_DONCHIAN55, version v1, rule hash 7ccbc1209c8eef9c2226abcf6cf03832ea0acbd4b89b857e1f159f75e1ff4b91. Components (first 16 hex): frozen_rule da12a6cd62aa3c31, module 35508a9c0f3380ed, shadow_rule e5dc462b21b23134.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 77 | | trades, not independent days | 2005-06-24 to 2026-08-21 | registered study outputs/robust/breakouts.md B1|N=55|k=2 (sha256 da12a6cd62aa3c31), study verdict PROMOTE; mean 126.69 bp, t 2.748, haircut score 0.915 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side (the study); the shadow book adds 0.5 bp slippage per side; shadow book: 1.0 bp per side plus slippage [0.5] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'GLD daily and weekly rules (6 tests)', 6 variants tried, haircut score 0.915, Holm p 0.018, deflated Sharpe 0.987; FLAGGED FOR REVIEW (no automatic change). Flags: best of 6 variants in the GLD family, chosen after the fact; a gold bull run sample: the last two years average +268 bp a trade, and buy and hold gold made 3.9 bp a day; only 77 trades in 21 years, placebo p 0.083 is close to the 0.10 limit; the study's other three GLD variants and QQQ and SPY at the same rule were KILL.

### INSIDER_BUY_100K

ID INSIDER_BUY_100K, version v1, rule hash fbbb8176d0bcdab261a64f2790b8f789660bb330a4483b22b50a106616f1a4ba. Components (first 16 hex): genie_condition cd0beaa80655db7d, frozen_rule 798df554df966f92, module 05fc33d30f905811.
Ladder stage PAPER. Status: FORWARD_BUILDING.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | none found; mean None bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 42 | 0 | 16 | 2026-10-12 to 2026-12-09 | written before entry, priced after exit; 2 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: journal cost 20.0 bp per trade. Unresolved open exposure: 2 (journal rows 0, shadow lots 0, intents waiting 2).

### NQ_ORB15_2R

ID NQ_ORB15_2R, version v2, rule hash 0962d3b455c01eb9935843af410e2fde6b851edd4d94a0a45a6714c70e3ad501. Components (first 16 hex): genie_condition 0fd5a4bd6627d459, frozen_rule 83f0653b722798dc, module 7fe7d6f513bc857c.
Ladder stage WATCH. Status: FORWARD_BUILDING.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | none found; mean None bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 5 | 0 | 5 | 2026-10-08 to 2026-11-30 | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 36 | 0 | 36 | 2026-10-09 to 2026-12-09 | written before entry, priced after exit; 1 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: journal cost 0.288, 0.311, 0.315, 0.316, 0.356, 0.358, 0.359, 0.36, 0.362, 0.371, 0.372, 0.374, 0.375, 0.376, 0.377, 0.378, 0.381, 0.385, 0.386, 0.391, 0.393, 0.394, 0.398, 0.401, 0.402, 0.404, 0.406, 0.409, 0.411, 0.412, 0.413, 0.415, 0.417, 0.42, 0.421, 0.436 bp per trade. Unresolved open exposure: 1 (journal rows 0, shadow lots 0, intents waiting 1). Multiple testing: family 'other', 36 variants tried, haircut score nan, Holm p 1.0, deflated Sharpe None.

### BTC_SHOCK_FOLLOW_24H

ID BTC_SHOCK_FOLLOW_24H, version v1, rule hash cd2a159498fcd48efe39afa336271951eb9bf54fadd8532d9b0c6efedc14653e. Components (first 16 hex): genie_condition dc01e7e254c09ad7, frozen_rule 0963c57a781f8d62, module b1efe6f8031e3874.
Ladder stage WATCH. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | none found; mean None bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 13 | 0 | 13 | 2026-10-13 to 2026-12-07 | written before entry, priced after exit; 2 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: journal cost 12.0 bp per trade. Unresolved open exposure: 2 (journal rows 0, shadow lots 0, intents waiting 2).

### IBS_MULTI

ID IBS_MULTI, version v1, rule hash bbd0e618e24b023fc7f65d20f1e65b1686e82e9bdf1d9254ac6f785e818a0433. Components (first 16 hex): genie_condition abe0da45f1317496, frozen_rule b93cf01e353c82d1, module ca989de1912e5780, shadow_rule 7337e9de96e451dc.
Ladder stage PAPER. Status: FORWARD_EARLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | none found; mean None bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 20 | 0 | 8 | 2026-10-15 to 2026-12-09 | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 20 | 0 | | 2026-10-14 to 2026-12-09 | simulated, not broker fills; net $25.1 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: card cost; shadow book: 2.0 bp per side plus slippage [0, 0.5, 1.0] bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0).

### w42_audjpy_vix_gate

ID w42_audjpy_vix_gate, version v1, rule hash f410831eacc9c291fc4419ed4e8fbabc7799b29683ce83a7aedf250002e39263. Components (first 16 hex): card 123b4740dc80a585.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 2319 | | trades, not independent days | 2005-01-10 to 2026-12-03 | card w42_audjpy_vix_gate; mean 4.45 bp, t 2.78, haircut score 0.918 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 2 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'volatility and gamma', 6 variants tried, haircut score 0.918, Holm p 0.0136, deflated Sharpe 0.93; FLAGGED FOR REVIEW (no automatic change).

### w42_btc_10d_extreme

ID w42_btc_10d_extreme, version v1, rule hash c00887a68435835ba0d7fa39532fc4577961ea601ad6f11653050466e5a7129e. Components (first 16 hex): card fb6f0088e0a65c6d.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1472 | | trades, not independent days | 2015-01-03 to 2026-12-04 | card w42_btc_10d_extreme; mean 23.75 bp, t 2.57, haircut score 0.9 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 10 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'crypto', 2 variants tried, haircut score 0.9, Holm p 0.0102, deflated Sharpe 0.98.

### NOISE_STOP05

ID NOISE_STOP05, version v1, rule hash 2b9005ff8f7808765a196a198ac7f2018a1c2df104dc477cbd5b15390244e75a. Components (first 16 hex): genie_condition c90a7f284b89fbce.
Ladder stage WATCH. Status: FORWARD_BUILDING.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 0 | |  |  | none found; mean None bp, t None, haircut score None |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 42 | 0 | 24 | 2026-10-16 to 2026-12-09 | written before entry, priced after exit; 1 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: journal cost 0.369, 0.372, 0.374, 0.378, 0.387, 0.388, 0.389, 0.393, 0.395, 0.396, 0.397, 0.399, 0.401, 0.403, 0.406, 0.412, 0.414, 0.426, 0.452, 0.454, 0.455, 0.456, 0.464, 0.471, 0.474, 0.479, 0.489, 0.496, 0.497, 0.505, 0.506, 0.541 bp per trade. Unresolved open exposure: 1 (journal rows 0, shadow lots 0, intents waiting 1).

### w46_cmdty_preholiday

ID w46_cmdty_preholiday, version v1, rule hash f912e541ab58b0d300fee0993e238918c179c2943e57bfae3b610d39486bf176. Components (first 16 hex): card f6e016ab83e1ccb0.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 915 | | trades, not independent days | 2007-01-11 to 2026-11-24 | card w46_cmdty_preholiday; mean 18.82 bp, t 2.57, haircut score 0.901 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 2 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'calendar and seasonal', 11 variants tried, haircut score 0.901, Holm p 0.0305, deflated Sharpe 0.828; FLAGGED FOR REVIEW (no automatic change).

### w47_natgas_eia_thursday_short

ID w47_natgas_eia_thursday_short, version v1, rule hash 8c4b3e9387503b8821c2111dca9908741d5ae20c9107635d643aa6bdc7bdc841. Components (first 16 hex): card 97c296dabf4e9fcb.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 976 | | trades, not independent days | 2007-06-06 to 2026-12-02 | card w47_natgas_eia_thursday_short; mean 24.76 bp, t 2.58, haircut score 0.901 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 3 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'other', 36 variants tried, haircut score 0.901, Holm p 0.1482, deflated Sharpe 0.667; FLAGGED FOR REVIEW (no automatic change).

### w47_treasury_auction_ief

ID w47_treasury_auction_ief, version v1, rule hash 0dcd899dd0c00a68aa7212238bae7f05c9199b87110d9fb887a67ac1d8761d9b. Components (first 16 hex): card 778f3e87becc1099.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 280 | | trades, not independent days | 2003-02-10 to 2026-09-22 | card w47_treasury_auction_ief; mean 21.51 bp, t 4.11, haircut score 0.98 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'other', 36 variants tried, haircut score 0.98, Holm p 0.0007, deflated Sharpe 0.973.

### w49_stress_rev_spy

ID w49_stress_rev_spy, version v1, rule hash 7d4da1aafe3be444487f5f683686df511ad408653ede24752b3a335feaf8f94e. Components (first 16 hex): card 3dce39d3447a454a.
Ladder stage TESTED. Status: REPLAY_ONLY.

| evidence type | settled | open | independent days or events | source dates | note |
|---|---|---|---|---|---|
| historical replay (backtest) | 1534 | | trades, not independent days | 2004-01-09 to 2026-11-25 | card w49_stress_rev_spy; mean 8.88 bp, t 2.77, haircut score 0.917 |
| replay journal rows | 0 | 0 | 0 |  | walk forward replay of the last year; never forward |
| forward reconstructed (after the fact) | 0 | 0 | 0 |  | built after the fact; never forward evidence |
| unverified legacy or imported rows | 0 | 0 | 0 |  | no proof the decision came first; never forward |
| forward intent settled | 0 | 0 | 0 |  | written before entry, priced after exit; 0 waiting |
| forward verified capture | 0 | 0 | 0 |  | timestamps prove the capture came first |
| simulated quote fills (shadow book) | 0 | 0 | |  | simulated, not broker fills; net $0.0 |
| broker confirmed fills | 0 | | | | none recorded |

Costs used: 1 bp per side. Unresolved open exposure: 0 (journal rows 0, shadow lots 0, intents waiting 0). Multiple testing: family 'other', 36 variants tried, haircut score 0.917, Holm p 0.0869, deflated Sharpe 0.733; FLAGGED FOR REVIEW (no automatic change).

## Missing sessions

* Last complete session: 2026-12-09.
* Shadow book: 48 of 48 sessions processed since 2026-10-02; missing: none.
* Genie plans: 50 plan files since 2026-09-29; sessions with no plan file: 2026-10-13, 2026-10-20, 2026-10-30, 2026-11-03, 2026-11-11, 2026-11-23, 2026-11-24, 2026-11-25, 2026-11-27.
* Gamma table: last QQQ row 2026-10-02, 48 sessions behind the last complete session (stale after 2 business days, the condor skip then fails closed).

## Open positions (every journal row without a result, and the shadow book lots)

| rule | entry date | symbol | side | horizon | type | overdue |
|---|---|---|---|---|---|---|
| FUT_TREND | 2026-12-04 | ES=F | long | 5 | reconstructed | no |
| FUT_TREND | 2026-12-04 | NQ=F | long | 5 | reconstructed | no |
| FUT_TREND | 2026-12-04 | ZN=F | short | 5 | reconstructed | no |
| FUT_TREND | 2026-12-04 | ZB=F | short | 5 | reconstructed | no |
| FUT_TREND | 2026-12-04 | CL=F | long | 5 | reconstructed | no |
| FUT_TREND | 2026-12-04 | GC=F | short | 5 | reconstructed | no |
| FUT_TREND | 2026-12-04 | 6E=F | short | 5 | reconstructed | no |
| FUT_TREND | 2026-12-04 | 6J=F | short | 5 | reconstructed | no |
| SPY_OVERNIGHT_DIP | 2026-10-16 | SPY | long | 1 | unverified | YES |
| SPY_OVERNIGHT_DIP | 2026-12-04 | SPY | long | 1 | unverified | YES |
| SHORT_VOL_GATE | 2026-12-09 | SVXY | long | 1 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | MU | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | AMD | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | INTC | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | TXN | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | COP | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | TGT | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | AMAT | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | XOM | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | CVX | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | CSCO | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | MRK | long | 21 | reconstructed | no |
| MOM_12_1 | 2026-11-30 | DE | long | 21 | reconstructed | no |

Shadow book lots: none.

## Multiple testing

Haircut score: The haircut score is a heuristic from the t statistic (the normal CDF of half the clustered t). It is not a calibrated probability that a selected strategy is real and it ignores how many variants were tried.

Variants tried in the ledger: 99 ids, 888 runs, 24 passed the harness gate. Adjusted test: Holm p at most 0.05 and deflated Sharpe at least 0.95.

| family | variants tried | runs | passed the gate | pass the adjusted test too |
|---|---|---|---|---|
| Connors rules | 3 | 45 | 3 | 3 |
| calendar and seasonal | 11 | 129 | 6 | 4 |
| crypto | 2 | 28 | 0 | 0 |
| event and earnings | 7 | 106 | 1 | 1 |
| intraday lab (NQ, ES, overnight ETFs) | 18 | 72 | 5 | 1 |
| other | 36 | 222 | 3 | 1 |
| overnight and dips | 5 | 62 | 4 | 4 |
| pairs | 2 | 30 | 1 | 1 |
| trend and momentum | 9 | 124 | 0 | 0 |
| volatility and gamma | 6 | 70 | 1 | 0 |
| QQQ 0DTE far OTM buys (outputs/robust/r14_100x.md), reported only | 264 | n/a | 0 | 0 |
| earnings wings (outputs/robust/r14_100x.md), reported only | 66 | n/a | 0 | 0 |
| chart breakouts (outputs/robust/breakouts.md), reported only | 232 | n/a | 3 | 1 |

| id | family | n | t | haircut score | Holm p | deflated Sharpe | gate | adjusted test |
|---|---|---|---|---|---|---|---|---|
| bk_connors_cumrsi | Connors rules | 420 | 5.22 | 0.995 | 0.000 | 1.00 | passed | passes |
| bk_connors_double7 | Connors rules | 521 | 4.43 | 0.987 | 0.000 | 1.00 | passed | passes |
| bk_connors_rsi2 | Connors rules | 418 | 5.45 | 0.997 | 0.000 | 1.00 | passed | passes |
| TOM_HOLD5_v1 | calendar and seasonal | 405 | 3.48 | 0.959 | 0.002 | 0.97 | passed | passes |
| g_turn_of_month | calendar and seasonal | 305 | 4.04 | 0.978 | 0.000 | 0.99 | passed | passes |
| monday_rebound_qqq | calendar and seasonal | 343 | 3.48 | 0.959 | 0.002 | 0.97 | passed | passes |
| tlt_monthend_lastday | calendar and seasonal | 287 | 3.06 | 0.937 | 0.008 | 0.92 | passed | FLAGGED FOR REVIEW |
| tom_spy | calendar and seasonal | 300 | 4.14 | 0.981 | 0.000 | 0.99 | passed | passes |
| w46_cmdty_preholiday | calendar and seasonal | 915 | 2.57 | 0.901 | 0.030 | 0.83 | passed | FLAGGED FOR REVIEW |
| g_earnings_gap_cont | event and earnings | 1399 | 3.49 | 0.960 | 0.002 | 0.98 | passed | passes |
| lab:ES_QUIET_ORB_NQ | intraday lab (NQ, ES, overnight ETFs) | 406 | 2.11 | 0.854 | 0.244 | 0.60 | passed | FLAGGED FOR REVIEW |
| lab:NOISE_BAND_NQ | intraday lab (NQ, ES, overnight ETFs) | 1894 | 3.26 | 0.948 | 0.009 | 0.92 | passed | FLAGGED FOR REVIEW |
| lab:ORB_LONG_1R_NQ | intraday lab (NQ, ES, overnight ETFs) | 1546 | 2.39 | 0.884 | 0.126 | 0.70 | passed | FLAGGED FOR REVIEW |
| lab:OVERNIGHT_QQQ | intraday lab (NQ, ES, overnight ETFs) | 6935 | 3.52 | 0.961 | 0.004 | 0.95 | passed | passes |
| lab:OVERNIGHT_SPY | intraday lab (NQ, ES, overnight ETFs) | 8477 | 2.96 | 0.931 | 0.025 | 0.87 | passed | FLAGGED FOR REVIEW |
| w47_natgas_eia_thursday_short | other | 976 | 2.58 | 0.901 | 0.148 | 0.67 | passed | FLAGGED FOR REVIEW |
| w47_treasury_auction_ief | other | 280 | 4.11 | 0.980 | 0.001 | 0.97 | passed | passes |
| w49_stress_rev_spy | other | 1534 | 2.77 | 0.917 | 0.087 | 0.73 | passed | FLAGGED FOR REVIEW |
| g_iwm_overnight_dip | overnight and dips | 1226 | 3.25 | 0.948 | 0.001 | 0.98 | passed | passes |
| g_spy_overnight_dip | overnight and dips | 1283 | 3.81 | 0.972 | 0.000 | 0.99 | passed | passes |
| overnight_dip_spy | overnight and dips | 1191 | 4.73 | 0.991 | 0.000 | 1.00 | passed | passes |
| w41_overnight_tug_sector | overnight and dips | 20292 | 4.24 | 0.983 | 0.000 | 1.00 | passed | passes |
| bk_chan_pairs_ewa_ewc | pairs | 476 | 4.42 | 0.986 | 0.000 | 1.00 | passed | passes |
| w42_audjpy_vix_gate | volatility and gamma | 2319 | 2.78 | 0.918 | 0.014 | 0.93 | passed | FLAGGED FOR REVIEW |

Flagged for review (passed the gate, fail the adjusted test, no automatic demotion): lab:ES_QUIET_ORB_NQ, lab:NOISE_BAND_NQ, lab:ORB_LONG_1R_NQ, lab:OVERNIGHT_SPY, tlt_monthend_lastday, w42_audjpy_vix_gate, w46_cmdty_preholiday, w47_natgas_eia_thursday_short, w49_stress_rev_spy.

## 0DTE condor: UNVERIFIED

Status UNVERIFIED. Shadow weight 0.0 (journal only: the modelled line is logged, no cash or position is affected). Reason: the credit is a fixed modelled number and every fill in the r14 and condor studies is a trade print with an assumed spread; Codex's review found the four legs can each use their first print in a 3 minute window with no common fill time. Until synchronized bid and ask quotes with size exist the result is unverified, not positive.

Lifecycle fields every condor journal row now carries (algo/condor_contract.py, condor_journal_v2_2026-10-05): exit_mode, exit_time_et, settlement_style, quote_basis, fill_basis, short_legs_itm_at_close, assignment_risk_flag, residual_share_risk_flag, evidence_status, weight_applied. A pre close exit and a hold to 16:00 are recorded separately so they can be compared fairly; an ETF option short leg in the money at the close sets the assignment and residual share risk flags.

### Does LSEG offer QQQ or SPY option bid and ask with size, and XSP or SPX options?

Not offered through the vault as far as the cached catalog and our scripts show: option data is trade prints and daily or minute bars (ts, price, size, exchange; open, high, low, close, volume), with no bid, ask or quote size. SPX, XSP and other index options are not listed. This is read from cached files dated before the check and from our scripts, not a vendor confirmation: ask the vendor in writing before relying on it. the catalog lists options for 3,186 underlyings including SPY and QQQ (SPY: True, QQQ: True); SPX, SPXW, XSP, NDX, XND options: none listed (the only SPX named option rows are SPX Technologies, SPXC); catalog columns with bid, ask or size of quotes: none; the vendor scripts state the vault ships trade prints only, no quotes.

Sources read: /Users/brain/lse-edge/cache/catalog.parquet (22851 symbols, cached 25 Jul 2026); /Users/brain/lse-edge/options/tape.py; /Users/brain/lse-edge/options/condor.py; /Users/brain/lse-edge/options/spread.py.

## Vendor permission (LSEG automated use)

Codex noted that LSEG's terms for automated use are unresolved. The daily automated gamma pull is therefore opt in: it runs only when the environment variable LSEG_AUTOMATED_OK=1 is set. Otherwise gamma uses the last cached row, which is marked stale after 2 business days, and the condor skip fails closed. Every skipped pull is logged in algo/data/gamma_pull_log.jsonl.

## Convexity pre registrations

Frozen hypotheses (no refinement allowed): desk/prereg/NFP_OPTION_ENTRY_v1.md and desk/prereg/EARNINGS_WING_CHEAP_IV_v1.md. Evidence logs are appended by living daily only when a qualifying fresh event occurs.

* NFP_OPTION_ENTRY_v1: 2 qualifying fresh events logged (need 24), log desk/prereg/NFP_OPTION_ENTRY_v1.log.jsonl
* EARNINGS_WING_CHEAP_IV_v1: 0 qualifying fresh events logged (need 40), log desk/prereg/EARNINGS_WING_CHEAP_IV_v1.log.jsonl

## Blocked studies

### STOCK_MOVER_STUDY: BLOCKED

Stocks that move 5 to 20 percent and their industry spillovers. A fair continuation versus reversal test needs data this desk does not have: the full point in time universe including delisted and merged names (the cached files hold survivors), trading halts and corporate actions, short borrow availability and fees, and news or filings stamped with their publication time. Without them the result would be survivorship biased and could not be traded at the prices assumed.

Data needed: point in time constituents with delistings and corporate actions; halt and limit up or down history; short borrow rate and availability by name and date; news and filing feed with publication timestamps (not date only); non movers and losing names in the same universe, selected by information available before entry; industry and beta peer map as of each date.

