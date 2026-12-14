# Rajiv research inventory (r19), read only

Root: /Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program. Data to 7 Oct 2026. STATUS.md sits at the root, not in desk/. ../robust is outputs/robust (listed only). Nothing on the Mac changed.

| Idea or strategy | Family | Status | Key result (source) |
|---|---|---|---|
| IBS_QQQ | equities daily | EDGE (candidate) | 2y Sharpe 0.92, halves positive, alpha t 3.2 (SCOREBOARD.md) |
| TURN_OF_MONTH | equities daily | WATCH | Half Sharpes 0.90 and 0.38 (SCOREBOARD.md) |
| SPY_NEG_GAMMA_5D | options | WATCH | 2y Sharpe 0.88, alpha vs SPY t 0.9 (SCOREBOARD.md) |
| BTC_TREND | crypto | PAPER | Sharpe 1.24, 61% drawdown, 2 forward rows (SCOREBOARD.md) |
| NOISE_NQ | intraday futures | PAPER | Full Sharpe 1.09, 2y 0.72, fading (SCOREBOARD.md) |
| ORB_LONG_1R_NQ, ES_QUIET_ORB_NQ | intraday futures | WATCH | Pass gate marginally, 2y t 1.3 (tests_ledger.csv, SCOREBOARD.md) |
| FUT_TREND | macro futures | WATCH | Placebo p 0.15 fails gate (tests_ledger.csv) |
| EARNINGS_GAP_CONT | equities daily | WATCH, blocked | Card t 3.5, survivor sample only (QUEUE.md) |
| Overnight dips SPY and IWM, OVERNIGHT_QQQ, monday_rebound_qqq, GLD_DONCHIAN55 | equities daily | WATCH | Card gates pass, 2y t 0.8 to 1.2 (SCOREBOARD.md) |
| BTC_DROP10_BOUNCE | crypto | WATCH | Card t 1.9, P 0.825 misses 0.85 (tests_ledger.csv) |
| VIX_JUMP_QQQ, SHORT_VOL_GATE | options | WATCH | Fail placebo or haircut gate (tests_ledger.csv) |
| MOM_12_1, MONDAY_PM_REBOUND, NQ_PDH_PDL_BREAK, BTC_SUNDAY_REOPEN, ODTE_QQQ | mixed | WATCH | Replay only, no card (genie_edges.py, SCOREBOARD.md) |
| INSIDER_BUY_100K | data/flow | PAPER | Microcaps only, about $1.5M to $3M capacity (DEAD-ENDS.md) |
| tlt_monthend_lastday | macro rates | DEAD | Disintegrated, 2y -0.9 bp (SCOREBOARD.md) |
| OVERNIGHT_SPY, OVERNIGHT_NQ, OVERNIGHT_ES | equities and intraday | DEAD | Never worked or fail gate (SCOREBOARD.md) |
| Connors RSI2, cumRSI, double7 | equities daily | DEAD | Card t 5.6, causal replay failed (CODEX-REPAIRS-20261002.md) |
| VWAP setups, VWAP flip, VWAP recross; opening range 1R and 2R | intraday futures | DEAD | All KILL or fail halves (vwap.md, DEAD-ENDS.md) |
| About 25 harness cards, e.g. Carver, Clenow, PEAD, VRP | mixed | DEAD | Fail placebo or haircut gate (tests_ledger.csv) |
| 100x wings, crypto 10x picks | options and crypto | DEAD | 0 of 264 variants pass (r14_100x.md) |

## Not yet tested (checked against QUEUE.md, STATUS.md and desk files)

1. 15 minute ORB on NQ and ES: partly tested. 1R and 2R long and short on NQ and ES (DEAD-ENDS.md line 103). No 15 minute version found.
2. Opening range mean reversion: untested. Nearest is opening drive, t 1.4 (DEAD-ENDS.md line 13).
3. VWAP filters: tested, 165 variants all KILL (outputs/robust/vwap.md).
4. ES/NQ correlation or lead lag: tested. Correlation 0.92 to 0.93; lead lag under 0.035 (STATUS.md lines 572, 583).
5. Account switching or multi account prop policies: untested. Only a fleet sim (STATUS.md line 435) and open rule questions (line 454).
6. Crypto perp funding: tested and dead for windows and fades on BTC, ETH, SOL (STATUS.md lines 604, 612).
7. News or red folder trades: tested, 0 of 332 pass (STATUS.md line 601; lines 573, 582 for CPI, NFP, FOMC).
8. Pre FOMC drift: tested, dead (DEAD-ENDS.md lines 19 to 21).
9. Order flow imbalance: proxy only, measured flow unavailable (FLOW-INPUT-FEASIBILITY.md). Proxy follow and fade dead (STATUS.md line 458).

TOM_HOLD5_v1 is pre registered for 8 Oct and not yet run (tests_ledger.csv, last row). No rule is live, and the scoreboard is report only.
