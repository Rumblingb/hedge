# Living algo scorecard, Fri 20 Nov 2026

## NOISE_NQ, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 3. Mean -7.97 bp, total -24 bp, t -0.4.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 4.7 bp per trade. Expected total 14.1 bp, 2 sigma floor -176.4 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -0.4bp; gamma pos: 2 trades, mean -11.7bp.

## IBS_QQQ, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 26. Mean 34.08 bp, total +886 bp, t 0.88.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 5 trades, mean -78.45 bp, total -392 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 5 trades, mean -53.66 bp, total -268 bp. Replay rows (walk forward replay of history, not counted for small live): 16 trades, mean 96.66 bp, total +1547 bp.
* Test gate: passed.
* Backtest mean 24.9 bp per trade. Expected total 647.4 bp, 2 sigma floor -1459.5 bp.
* Alarms: none.
* Results by regime: gamma na: 10 trades, mean -66.1bp; gamma neg: 12 trades, mean +120.7bp; gamma pos: 4 trades, mean +24.6bp; rates_shock no: 16 trades, mean +96.7bp; rates_shock yes: 10 trades, mean -66.1bp; term 0.9_to_1.0: 7 trades, mean +158.9bp; term above_1.0: 4 trades, mean +67.5bp; term below_0.9: 15 trades, mean -33.1bp; trend bear: 2 trades, mean +129.1bp; trend bull: 24 trades, mean +26.2bp; vol calm: 2 trades, mean +28.0bp; vol high: 5 trades, mean +76.0bp; vol normal: 19 trades, mean +23.7bp.

## BTC_TREND, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 123. Mean -11.23 bp, total -1381 bp, t -0.56.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 26 trades, mean -42.69 bp, total -1110 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 30 trades, mean -47.8 bp, total -1434 bp. Replay rows (walk forward replay of history, not counted for small live): 67 trades, mean 17.36 bp, total +1163 bp.
* Test gate: passed.
* Backtest mean 39.5 bp per trade. Expected total 4858.5 bp, 2 sigma floor -4078.3 bp.
* Alarms: none.
* Results by regime: gamma na: 46 trades, mean -44.5bp; gamma neg: 20 trades, mean +85.6bp; gamma pos: 57 trades, mean -18.3bp; rates_shock no: 67 trades, mean +17.4bp; rates_shock yes: 56 trades, mean -45.4bp; term 0.9_to_1.0: 3 trades, mean -285.5bp; term below_0.9: 120 trades, mean -4.4bp; trend bull: 123 trades, mean -11.2bp; vol calm: 9 trades, mean +159.6bp; vol normal: 114 trades, mean -24.7bp.

## EARNINGS_GAP_CONT, stage OFF since 2026-10-02
* Evidence status from the latest evidence receipt: OFF (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 98. Mean 1.78 bp, total +174 bp, t 0.02.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 98 trades, mean 1.78 bp, total +174 bp.
* Test gate: passed.
* Backtest mean 46.5 bp per trade. Expected total 4557.0 bp, 2 sigma floor -8627.3 bp.
* Alarms: none.
* Results by regime: gamma neg: 50 trades, mean -91.3bp; gamma pos: 48 trades, mean +98.7bp; rates_shock no: 98 trades, mean +1.8bp; term 0.9_to_1.0: 28 trades, mean -190.9bp; term above_1.0: 4 trades, mean -35.1bp; term below_0.9: 66 trades, mean +85.8bp; trend bear: 1 trades, mean -191.5bp; trend bull: 97 trades, mean +3.8bp; vol calm: 6 trades, mean -229.9bp; vol high: 2 trades, mean +520.1bp; vol normal: 90 trades, mean +5.7bp.

## BTC_DROP10_BOUNCE, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 1. Mean 1232.48 bp, total +1232 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 1 trades, mean 1232.48 bp, total +1232 bp.
* Test gate: not passed.
* Backtest mean 174.34 bp per trade. Expected total 174.3 bp, 2 sigma floor -1380.7 bp.
* Alarms: none.
* Results by regime: gamma neg: 1 trades, mean +1232.5bp; rates_shock no: 1 trades, mean +1232.5bp; term above_1.0: 1 trades, mean +1232.5bp; trend bull: 1 trades, mean +1232.5bp; vol normal: 1 trades, mean +1232.5bp.

## VIX_JUMP_QQQ, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 9. Mean 99.29 bp, total +894 bp, t 3.66.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 2 trades, mean -27.81 bp, total -56 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean 128.24 bp, total +256 bp. Replay rows (walk forward replay of history, not counted for small live): 5 trades, mean 138.56 bp, total +693 bp.
* Test gate: not passed.
* Backtest mean 36.85 bp per trade. Expected total 331.7 bp, 2 sigma floor -961.6 bp.
* Alarms: none.
* Results by regime: gamma na: 4 trades, mean +50.2bp; gamma neg: 4 trades, mean +134.7bp; gamma pos: 1 trades, mean +154.2bp; rates_shock no: 5 trades, mean +138.6bp; rates_shock yes: 4 trades, mean +50.2bp; term 0.9_to_1.0: 3 trades, mean +165.8bp; term above_1.0: 2 trades, mean +97.6bp; term below_0.9: 4 trades, mean +50.2bp; trend bull: 9 trades, mean +99.3bp; vol high: 2 trades, mean +97.6bp; vol normal: 7 trades, mean +99.8bp.

## MONDAY_PM_REBOUND, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 7. Mean 124.17 bp, total +869 bp, t 6.92.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 3 trades, mean 130.09 bp, total +390 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 4 trades, mean 119.74 bp, total +479 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 63 bp per trade. Expected total 441 bp, 2 sigma floor -617.3 bp.
* Alarms: none.
* Results by regime: gamma na: 6 trades, mean +137.9bp; gamma pos: 1 trades, mean +42.0bp; rates_shock yes: 7 trades, mean +124.2bp; term below_0.9: 7 trades, mean +124.2bp; trend bull: 7 trades, mean +124.2bp; vol normal: 7 trades, mean +124.2bp.

## ODTE_QQQ, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: UNVERIFIED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## FUT_TREND, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: ALARM (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 520. Mean -10.29 bp, total -5351 bp, t -0.69.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 56 trades, mean -78.52 bp, total -4397 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 64 trades, mean -61.91 bp, total -3962 bp. Replay rows (walk forward replay of history, not counted for small live): 400 trades, mean 7.52 bp, total +3009 bp.
* Test gate: not passed.
* Backtest mean 4.48 bp per trade. Expected total 2329.6 bp, 2 sigma floor -9774.5 bp.
* Alarms: none.
* Results by regime: gamma na: 96 trades, mean -89.3bp; gamma neg: 192 trades, mean -10.3bp; gamma pos: 232 trades, mean +22.4bp; rates_shock no: 400 trades, mean +7.5bp; rates_shock yes: 120 trades, mean -69.7bp; term 0.9_to_1.0: 112 trades, mean -37.4bp; term above_1.0: 24 trades, mean -62.0bp; term below_0.9: 384 trades, mean +0.9bp; trend bear: 16 trades, mean -49.0bp; trend bull: 504 trades, mean -9.1bp; vol calm: 80 trades, mean +33.3bp; vol high: 32 trades, mean -93.5bp; vol normal: 408 trades, mean -12.3bp.

## SPY_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 48. Mean 13.3 bp, total +638 bp, t 1.53.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 48 trades, mean 13.3 bp, total +638 bp.
* Test gate: passed.
* Backtest mean 6.12 bp per trade. Expected total 293.8 bp, 2 sigma floor -582.9 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -45.5bp; gamma neg: 29 trades, mean +14.4bp; gamma pos: 18 trades, mean +14.7bp; rates_shock no: 48 trades, mean +13.3bp; term 0.9_to_1.0: 21 trades, mean +21.1bp; term above_1.0: 6 trades, mean -0.3bp; term below_0.9: 21 trades, mean +9.3bp; trend bull: 48 trades, mean +13.3bp; vol calm: 1 trades, mean +53.6bp; vol high: 6 trades, mean -1.2bp; vol normal: 41 trades, mean +14.4bp.

## IWM_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 81. Mean 13.66 bp, total +1107 bp, t 1.56.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 81 trades, mean 13.66 bp, total +1107 bp.
* Test gate: passed.
* Backtest mean 6.43 bp per trade. Expected total 520.8 bp, 2 sigma floor -774.8 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -51.7bp; gamma neg: 39 trades, mean +17.1bp; gamma pos: 41 trades, mean +12.0bp; rates_shock no: 81 trades, mean +13.7bp; term 0.9_to_1.0: 24 trades, mean +24.9bp; term above_1.0: 7 trades, mean +0.8bp; term below_0.9: 50 trades, mean +10.1bp; trend bear: 3 trades, mean +77.7bp; trend bull: 78 trades, mean +11.2bp; vol calm: 7 trades, mean -12.0bp; vol high: 8 trades, mean +1.4bp; vol normal: 66 trades, mean +17.9bp.

## SHORT_VOL_GATE, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 295. Mean -17.54 bp, total -5174 bp, t -1.41.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 26 trades, mean -87.48 bp, total -2274 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 31 trades, mean -76.87 bp, total -2383 bp. Replay rows (walk forward replay of history, not counted for small live): 238 trades, mean -2.17 bp, total -517 bp.
* Test gate: not passed.
* Backtest mean 11.25 bp per trade. Expected total 3318.8 bp, 2 sigma floor -6621.1 bp.
* Alarms: none.
* Results by regime: gamma na: 48 trades, mean -107.5bp; gamma neg: 118 trades, mean -9.2bp; gamma pos: 129 trades, mean +8.3bp; rates_shock no: 238 trades, mean -2.2bp; rates_shock yes: 57 trades, mean -81.7bp; term 0.9_to_1.0: 62 trades, mean +10.1bp; term below_0.9: 233 trades, mean -24.9bp; trend bear: 6 trades, mean -22.1bp; trend bull: 289 trades, mean -17.4bp; vol calm: 27 trades, mean -3.8bp; vol high: 5 trades, mean +92.9bp; vol normal: 263 trades, mean -21.1bp.

## OPEX_WED, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 15. Mean -23.38 bp, total -351 bp, t -1.22.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean -45.22 bp, total -45 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean -32.58 bp, total -33 bp. Replay rows (walk forward replay of history, not counted for small live): 13 trades, mean -20.99 bp, total -273 bp.
* Test gate: not passed.
* Backtest mean -7.97 bp per trade. Expected total -119.5 bp, 2 sigma floor -1045.3 bp.
* Alarms: none.
* Results by regime: gamma na: 3 trades, mean -62.6bp; gamma neg: 7 trades, mean -19.2bp; gamma pos: 5 trades, mean -5.6bp; rates_shock no: 13 trades, mean -21.0bp; rates_shock yes: 2 trades, mean -38.9bp; term 0.9_to_1.0: 3 trades, mean -16.9bp; term above_1.0: 1 trades, mean +36.6bp; term below_0.9: 11 trades, mean -30.6bp; trend bull: 15 trades, mean -23.4bp; vol normal: 15 trades, mean -23.4bp.

## TURN_OF_MONTH, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 15. Mean 64.48 bp, total +967 bp, t 2.51.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean 94.91 bp, total +95 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean 106.97 bp, total +214 bp. Replay rows (walk forward replay of history, not counted for small live): 12 trades, mean 54.87 bp, total +658 bp.
* Test gate: passed.
* Backtest mean 36.93 bp per trade. Expected total 554.0 bp, 2 sigma floor -690.2 bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean +119.8bp; gamma neg: 5 trades, mean +64.5bp; gamma pos: 8 trades, mean +50.7bp; rates_shock no: 12 trades, mean +54.9bp; rates_shock yes: 3 trades, mean +103.0bp; term 0.9_to_1.0: 1 trades, mean -14.5bp; term below_0.9: 14 trades, mean +70.1bp; trend bull: 15 trades, mean +64.5bp; vol calm: 2 trades, mean +110.4bp; vol normal: 13 trades, mean +57.4bp.

## MOM_12_1, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 144. Mean 194.66 bp, total +28030 bp, t 1.43.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 12 trades, mean -368.94 bp, total -4427 bp. Replay rows (walk forward replay of history, not counted for small live): 132 trades, mean 245.89 bp, total +32458 bp.
* Test gate: not passed.
* Backtest mean 50 bp per trade. Expected total 7200 bp, 2 sigma floor -12000.0 bp.
* Alarms: none.
* Results by regime: gamma neg: 60 trades, mean -412.6bp; gamma pos: 84 trades, mean +628.4bp; rates_shock no: 132 trades, mean +245.9bp; rates_shock yes: 12 trades, mean -368.9bp; term 0.9_to_1.0: 12 trades, mean -1043.5bp; term below_0.9: 132 trades, mean +307.2bp; trend bull: 144 trades, mean +194.7bp; vol calm: 24 trades, mean +1040.6bp; vol normal: 120 trades, mean +25.5bp.

## monday_rebound_qqq, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 38.06 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## overnight_dip_spy, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 7.12 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## tom_spy, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 38.24 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## ORB_LONG_1R_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 27. Mean -2.44 bp, total -66 bp, t -0.2.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 27 trades, mean -2.44 bp, total -66 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.29 bp per trade. Expected total 88.8 bp, 2 sigma floor -502.5 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 18 trades, mean -2.1bp; data yahoo_delayed: 1 trades, mean +58.5bp; gamma na: 21 trades, mean +0.3bp; gamma pos: 6 trades, mean -12.1bp; lab intraday: 27 trades, mean -2.4bp; trades 1: 27 trades, mean -2.4bp.

## ES_QUIET_ORB_ES, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 8. Mean 2.96 bp, total +24 bp, t 0.24.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 8 trades, mean 2.96 bp, total +24 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 4.85 bp per trade. Expected total 38.8 bp, 2 sigma floor -286.9 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 7 trades, mean +7.4bp; gamma na: 8 trades, mean +3.0bp; lab intraday: 8 trades, mean +3.0bp; trades 1: 8 trades, mean +3.0bp.

## ES_QUIET_ORB_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 9. Mean 31.36 bp, total +282 bp, t 0.76.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 9 trades, mean 31.36 bp, total +282 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 9.18 bp per trade. Expected total 82.6 bp, 2 sigma floor -451.3 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 7 trades, mean +40.4bp; gamma na: 8 trades, mean +40.2bp; gamma pos: 1 trades, mean -39.6bp; lab intraday: 9 trades, mean +31.4bp; trades 1: 9 trades, mean +31.4bp.

## OVERNIGHT_SPY, stage PAPER since 2026-11-05
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 41. Mean 2.47 bp, total +102 bp, t 0.3.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 41 trades, mean 2.47 bp, total +102 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 2.02 bp per trade. Expected total 82.8 bp, 2 sigma floor -770.6 bp.
* Alarms: none.
* Results by regime: gamma na: 32 trades, mean -0.6bp; gamma pos: 9 trades, mean +13.2bp; lab overnight: 41 trades, mean +2.5bp.

## OVERNIGHT_QQQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 41. Mean -6.01 bp, total -246 bp, t -0.38.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 41 trades, mean -6.01 bp, total -246 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.57 bp per trade. Expected total 146.4 bp, 2 sigma floor -1005.2 bp.
* Alarms: none.
* Results by regime: gamma na: 32 trades, mean -13.0bp; gamma pos: 9 trades, mean +18.9bp; lab overnight: 41 trades, mean -6.0bp.

## BTC_SUNDAY_REOPEN, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 8. Mean -37.94 bp, total -304 bp, t -1.03.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 8 trades, mean -37.94 bp, total -304 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 8.88 bp per trade. Expected total 71.0 bp, 2 sigma floor -694.3 bp.
* Alarms: none.
* Results by regime: exit stop: 3 trades, mean -160.0bp; exit time: 5 trades, mean +35.3bp; gamma na: 5 trades, mean +0.9bp; gamma pos: 3 trades, mean -102.7bp; weekend_move_pct -1.02: 1 trades, mean +35.2bp; weekend_move_pct -1.84: 1 trades, mean -160.0bp; weekend_move_pct -5.13: 1 trades, mean +73.0bp; weekend_move_pct 0.8: 1 trades, mean -160.0bp; weekend_move_pct 1.3: 1 trades, mean +57.2bp; weekend_move_pct 1.37: 1 trades, mean -160.0bp; weekend_move_pct 1.45: 1 trades, mean -1.0bp; weekend_move_pct 1.87: 1 trades, mean +12.0bp.

## tlt_monthend_lastday, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 15.27 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_rsi2, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 55.36 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_cumrsi, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 57.05 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_double7, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 63.52 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_chan_pairs_ewa_ewc, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 30.78 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## w41_overnight_tug_sector, stage TESTED since 2026-10-03
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.75 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## SPY_NEG_GAMMA_5D, stage TESTED since 2026-10-03
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 45.9 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## NQ_PDH_PDL_BREAK, stage WATCH since 2026-10-06
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 16. Mean 28.38 bp, total +454 bp, t 2.61.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 16 trades, mean 28.38 bp, total +454 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 5.37 bp per trade. Expected total 85.9 bp, 2 sigma floor -424.1 bp.
* Alarms: none.
* Results by regime: atr 329.5833333333333: 1 trades, mean -2.0bp; atr 330.75: 1 trades, mean +48.1bp; atr 347.05555555555554: 1 trades, mean +24.2bp; atr 367.1875000000006: 1 trades, mean -12.8bp; atr 383.11538461538515: 1 trades, mean +86.1bp; atr 461.2857142857148: 1 trades, mean -17.2bp; atr 493.5357142857148: 1 trades, mean -13.5bp; atr 499.7678571428577: 1 trades, mean +34.8bp; atr 512.0178571428577: 1 trades, mean +73.5bp; atr 596.8571428571431: 1 trades, mean -56.0bp; atr 609.5178571428571: 1 trades, mean +67.1bp; atr 682.5892857142857: 1 trades, mean +94.9bp; atr 743.7142857142857: 1 trades, mean +29.0bp; atr 761.9107142857143: 1 trades, mean +62.6bp; atr 787.9821428571429: 1 trades, mean +47.1bp; atr 807.2678571428571: 1 trades, mean -11.7bp; data yahoo_delayed: 14 trades, mean +29.1bp; exit 15:10 CT: 9 trades, mean +55.6bp; exit stop or trail: 7 trades, mean -6.6bp; gamma na: 16 trades, mean +28.4bp; net_usd_per_mnq -102.72: 1 trades, mean -17.2bp; net_usd_per_mnq -12.72: 1 trades, mean -2.0bp; net_usd_per_mnq -323.72: 1 trades, mean -56.0bp; net_usd_per_mnq -64.72: 1 trades, mean -11.7bp; net_usd_per_mnq -76.22: 1 trades, mean -12.8bp; net_usd_per_mnq -79.72: 1 trades, mean -13.5bp; net_usd_per_mnq 149.78: 1 trades, mean +24.2bp; net_usd_per_mnq 162.28: 1 trades, mean +29.0bp; net_usd_per_mnq 204.28: 1 trades, mean +34.8bp; net_usd_per_mnq 256.28: 1 trades, mean +47.1bp; net_usd_per_mnq 299.78: 1 trades, mean +48.1bp; net_usd_per_mnq 343.78: 1 trades, mean +62.6bp; net_usd_per_mnq 369.24: 1 trades, mean +67.1bp; net_usd_per_mnq 434.78: 1 trades, mean +73.5bp; net_usd_per_mnq 510.28: 1 trades, mean +86.1bp; net_usd_per_mnq 526.78: 1 trades, mean +94.9bp.

## GLD_DONCHIAN55, stage TESTED since 2026-10-06
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 126.69 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## INSIDER_BUY_100K, stage PAPER since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 25. Mean -246.35 bp, total -6159 bp, t -1.61.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 25 trades, mean -246.35 bp, total -6159 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: accepted_et 2026-10-08T16:05:06-04:00: 1 trades, mean -31.9bp; accepted_et 2026-10-09T21:07:26-04:00: 1 trades, mean -545.9bp; accepted_et 2026-10-20T17:49:19-04:00: 1 trades, mean -111.5bp; accepted_et 2026-10-21T17:00:47-04:00: 1 trades, mean +14.2bp; accepted_et 2026-10-21T17:46:54-04:00: 1 trades, mean -1229.2bp; accepted_et 2026-10-21T19:24:01-04:00: 1 trades, mean -14.4bp; accepted_et 2026-10-26T17:34:49-04:00: 1 trades, mean -539.4bp; accepted_et 2026-10-27T16:33:05-04:00: 1 trades, mean +479.3bp; accepted_et 2026-10-27T17:21:12-04:00: 1 trades, mean -591.1bp; accepted_et 2026-10-27T19:47:37-04:00: 1 trades, mean +536.6bp; accepted_et 2026-10-27T19:50:49-04:00: 1 trades, mean -129.8bp; accepted_et 2026-10-28T16:24:40-04:00: 1 trades, mean -3308.0bp; accepted_et 2026-10-28T17:30:03-04:00: 1 trades, mean +226.9bp; accepted_et 2026-10-29T16:41:11-04:00: 1 trades, mean -197.6bp; accepted_et 2026-10-30T14:46:30-04:00: 1 trades, mean -318.2bp; accepted_et 2026-11-03T16:30:23-05:00: 1 trades, mean -581.9bp; accepted_et 2026-11-03T16:35:30-05:00: 1 trades, mean +49.2bp; accepted_et 2026-11-03T18:49:28-05:00: 1 trades, mean -394.9bp; accepted_et 2026-11-03T19:55:18-05:00: 1 trades, mean +580.2bp; accepted_et 2026-11-04T16:02:20-05:00: 1 trades, mean -242.7bp; accepted_et 2026-11-04T16:11:05-05:00: 1 trades, mean -209.1bp; accepted_et 2026-11-04T16:30:05-05:00: 1 trades, mean -273.1bp; accepted_et 2026-11-04T17:04:05-05:00: 1 trades, mean +275.4bp; accepted_et 2026-11-05T16:15:06-05:00: 1 trades, mean +514.8bp; accepted_et 2026-11-05T16:30:16-05:00: 1 trades, mean -116.6bp; accession 0000826675-26-000121: 1 trades, mean -111.5bp; accession 0000885550-26-000203: 1 trades, mean -242.7bp; accession 0000950142-26-002870: 1 trades, mean -591.1bp; accession 0001011438-26-000643: 1 trades, mean +49.2bp; accession 0001104659-26-122247: 1 trades, mean -394.9bp; accession 0001104659-26-123375: 1 trades, mean -116.6bp; accession 0001191473-26-000008: 1 trades, mean -14.4bp; accession 0001193125-26-428018: 1 trades, mean -1229.2bp; accession 0001193125-26-432207: 1 trades, mean -539.4bp; accession 0001193125-26-436418: 1 trades, mean +226.9bp; accession 0001193125-26-447393: 1 trades, mean -273.1bp; accession 0001201917-26-000004: 1 trades, mean -31.9bp; accession 0001213900-26-113031: 1 trades, mean -129.8bp; accession 0001214659-26-013690: 1 trades, mean -581.9bp; accession 0001219004-26-000004: 1 trades, mean -197.6bp; accession 0001253170-26-000014: 1 trades, mean +536.6bp; accession 0001398344-26-018110: 1 trades, mean -545.9bp; accession 0001398344-26-018542: 1 trades, mean +14.2bp; accession 0001490816-26-000002: 1 trades, mean +514.8bp; accession 0001518992-26-000004: 1 trades, mean -209.1bp; accession 0001614143-26-000006: 1 trades, mean -318.2bp; accession 0001628280-26-067616: 1 trades, mean +479.3bp; accession 0001628280-26-067906: 1 trades, mean -3308.0bp; accession 0001674168-26-000111: 1 trades, mean +275.4bp; accession 0001724571-26-000004: 1 trades, mean +580.2bp; adv_usd 101138107: 1 trades, mean -394.9bp; adv_usd 103528844: 1 trades, mean -209.1bp; adv_usd 112351885: 1 trades, mean -197.6bp; adv_usd 116646105: 1 trades, mean +226.9bp; adv_usd 118909960: 1 trades, mean -581.9bp; adv_usd 121017938: 1 trades, mean +514.8bp; adv_usd 12311964: 1 trades, mean -545.9bp; adv_usd 130243323: 1 trades, mean -591.1bp; adv_usd 171323677: 1 trades, mean +49.2bp; adv_usd 22929602: 1 trades, mean +479.3bp; adv_usd 25424893: 1 trades, mean -273.1bp; adv_usd 25773161: 1 trades, mean -1229.2bp; adv_usd 28377671: 1 trades, mean -14.4bp; adv_usd 46996871: 1 trades, mean +275.4bp; adv_usd 57839315: 1 trades, mean -242.7bp; adv_usd 58589102: 1 trades, mean -318.2bp; adv_usd 68405909: 1 trades, mean -31.9bp; adv_usd 73112194: 1 trades, mean -129.8bp; adv_usd 7342120: 1 trades, mean -116.6bp; adv_usd 77548391: 1 trades, mean +536.6bp; adv_usd 7765574: 1 trades, mean +14.2bp; adv_usd 80213225: 1 trades, mean -3308.0bp; adv_usd 83200303: 1 trades, mean -539.4bp; adv_usd 92495628: 1 trades, mean -111.5bp; adv_usd 9965558: 1 trades, mean +580.2bp; concurrent 1: 2 trades, mean -71.7bp; concurrent 10: 2 trades, mean +79.4bp; concurrent 2: 2 trades, mean -265.9bp; concurrent 3: 1 trades, mean -1229.2bp; concurrent 4: 1 trades, mean -14.4bp; concurrent 5: 3 trades, mean -214.0bp; concurrent 6: 3 trades, mean -1283.3bp; concurrent 7: 4 trades, mean +31.5bp; concurrent 8: 4 trades, mean +10.9bp; concurrent 9: 3 trades, mean -25.5bp; cost_side_bp 10.0: 25 trades, mean -246.4bp; entry_day 2026-10-12: 1 trades, mean -31.9bp; entry_day 2026-10-13: 1 trades, mean -545.9bp; entry_day 2026-10-22: 1 trades, mean -111.5bp; entry_day 2026-10-23: 3 trades, mean -409.8bp; entry_day 2026-10-28: 1 trades, mean -539.4bp; entry_day 2026-10-29: 4 trades, mean +73.7bp; entry_day 2026-10-30: 2 trades, mean -1540.6bp; entry_day 2026-11-02: 2 trades, mean -257.9bp; entry_day 2026-11-05: 4 trades, mean -86.8bp; entry_day 2026-11-06: 4 trades, mean -112.4bp; entry_day 2026-11-09: 2 trades, mean +199.1bp; exit_day 2026-10-16: 1 trades, mean -31.9bp; exit_day 2026-10-19: 1 trades, mean -545.9bp; exit_day 2026-10-28: 1 trades, mean -111.5bp; exit_day 2026-10-29: 3 trades, mean -409.8bp; exit_day 2026-11-03: 1 trades, mean -539.4bp; exit_day 2026-11-04: 4 trades, mean +73.7bp; exit_day 2026-11-05: 2 trades, mean -1540.6bp; exit_day 2026-11-06: 2 trades, mean -257.9bp; exit_day 2026-11-11: 4 trades, mean -86.8bp; exit_day 2026-11-12: 4 trades, mean -112.4bp; exit_day 2026-11-13: 2 trades, mean +199.1bp; gamma na: 25 trades, mean -246.4bp; issuer AUTONATION, INC.: 1 trades, mean -209.1bp; issuer BREAD FINANCIAL HOLDINGS, INC.: 1 trades, mean -318.2bp; issuer Bluerock Private Real Estate Fund: 1 trades, mean -545.9bp; issuer CORNERSTONE TOTAL RETURN FUND INC: 1 trades, mean +14.2bp; issuer CREDIT ACCEPTANCE CORP: 1 trades, mean -242.7bp; issuer DYNEX CAPITAL INC: 1 trades, mean -111.5bp; issuer FB Financial Corp: 1 trades, mean -14.4bp; issuer Franklin BSP Realty Trust, Inc.: 1 trades, mean -116.6bp; issuer Gentherm Inc: 1 trades, mean -539.4bp; issuer HEXCEL CORP /DE/: 1 trades, mean +226.9bp; issuer Hilton Grand Vacations Inc.: 1 trades, mean +275.4bp; issuer LKQ CORP: 1 trades, mean -581.9bp; issuer Liberty Energy Inc.: 1 trades, mean -3308.0bp; issuer MGM Resorts International: 1 trades, mean +49.2bp; issuer MSC INDUSTRIAL DIRECT CO INC: 1 trades, mean -591.1bp; issuer NPK International Inc.: 1 trades, mean +580.2bp; issuer PIMCO Dynamic Income Fund: 1 trades, mean -31.9bp; issuer Pinnacle Financial Partners, Inc.: 1 trades, mean -197.6bp; issuer Rapport Therapeutics, Inc.: 1 trades, mean -1229.2bp; issuer SPX Technologies, Inc.: 1 trades, mean +514.8bp; issuer STEWART INFORMATION SERVICES CORP: 1 trades, mean +479.3bp; issuer Scholar Rock Holding Corp: 1 trades, mean +536.6bp; issuer SiteOne Landscape Supply, Inc.: 1 trades, mean -394.9bp; issuer Stride, Inc.: 1 trades, mean -129.8bp; issuer UPBOUND GROUP, INC.: 1 trades, mean -273.1bp; issuer_cik 0000033934: 1 trades, mean +14.2bp; issuer_cik 0000071829: 1 trades, mean +580.2bp; issuer_cik 0000088205: 1 trades, mean +514.8bp; issuer_cik 0000094344: 1 trades, mean +479.3bp; issuer_cik 0000350698: 1 trades, mean -209.1bp; issuer_cik 0000717605: 1 trades, mean +226.9bp; issuer_cik 0000789570: 1 trades, mean +49.2bp; issuer_cik 0000826675: 1 trades, mean -111.5bp; issuer_cik 0000885550: 1 trades, mean -242.7bp; issuer_cik 0000903129: 1 trades, mean -539.4bp; issuer_cik 0000933036: 1 trades, mean -273.1bp; issuer_cik 0001003078: 1 trades, mean -591.1bp; issuer_cik 0001065696: 1 trades, mean -581.9bp; issuer_cik 0001101215: 1 trades, mean -318.2bp; issuer_cik 0001157408: 1 trades, mean -129.8bp; issuer_cik 0001510599: 1 trades, mean -31.9bp; issuer_cik 0001551047: 1 trades, mean -545.9bp; issuer_cik 0001562528: 1 trades, mean -116.6bp; issuer_cik 0001649749: 1 trades, mean -14.4bp; issuer_cik 0001650729: 1 trades, mean -394.9bp; issuer_cik 0001674168: 1 trades, mean +275.4bp; issuer_cik 0001694028: 1 trades, mean -3308.0bp; issuer_cik 0001727196: 1 trades, mean +536.6bp; issuer_cik 0002012593: 1 trades, mean -1229.2bp; issuer_cik 0002082866: 1 trades, mean -197.6bp; owners ['AKKARAJU SRINIVAS']: 1 trades, mean +536.6bp; owners ['BLACK DOUG']: 1 trades, mean -394.9bp; owners ['BROWN JEFFREY J']: 1 trades, mean -273.1bp; owners ['Babcock Ken']: 1 trades, mean -3308.0bp; owners ['Bradshaw Joshua']: 1 trades, mean +14.2bp; owners ['Byrne Richard J']: 1 trades, mean -116.6bp; owners ['CLARKE ANDREW C']: 1 trades, mean -581.9bp; owners ['Deck Brian A']: 1 trades, mean +514.8bp; owners ['EPPINGER FREDERICK H']: 1 trades, mean +479.3bp; owners ['FLATTUM DAVID C']: 1 trades, mean -31.9bp; owners ['Fawcett John J.']: 1 trades, mean -318.2bp; owners ['Haggart Dylan G.', 'Fivespan Partners, LP']: 1 trades, mean -129.8bp; owners ['INGRAM DAVID B']: 1 trades, mean -197.6bp; owners ['INGRAM ORRIN H II']: 1 trades, mean -14.4bp; owners ['Ignelzi Troy A.']: 1 trades, mean -1229.2bp; owners ['JACOBSON MITCHELL']: 1 trades, mean -591.1bp; owners ['KAMFAR RAMIN']: 1 trades, mean -545.9bp; owners ['KEATING NEAL J.']: 1 trades, mean +226.9bp; owners ['MINGE JOHN C']: 1 trades, mean +580.2bp; owners ['Manley Michael Mark']: 1 trades, mean -209.1bp; owners ['Meister Keith A.']: 1 trades, mean +49.2bp; owners ['Popenoe Smriti Laxman']: 1 trades, mean -111.5bp; owners ['Presley William T.']: 1 trades, mean -539.4bp; owners ['TRYFOROS THOMAS N']: 1 trades, mean -242.7bp; owners ['Wang Mark D']: 1 trades, mean +275.4bp; penalty_cost_side_bp 23.0: 25 trades, mean -246.4bp; penalty_roundtrip_bp 46.0: 25 trades, mean -246.4bp; price 10.96: 1 trades, mean -111.5bp; price 101.71: 1 trades, mean -197.6bp; price 105.66: 1 trades, mean -318.2bp; price 111.71: 1 trades, mean -394.9bp; price 118.38: 1 trades, mean -591.1bp; price 13.08: 1 trades, mean -545.9bp; price 138.54: 1 trades, mean +514.8bp; price 14.33: 1 trades, mean -31.9bp; price 17.61: 1 trades, mean -3308.0bp; price 183.47: 1 trades, mean -209.1bp; price 19.26: 1 trades, mean -581.9bp; price 24.14: 1 trades, mean -273.1bp; price 25.06: 1 trades, mean -1229.2bp; price 28.59: 1 trades, mean -539.4bp; price 31.02: 1 trades, mean +49.2bp; price 42.49: 1 trades, mean +536.6bp; price 43.48: 1 trades, mean +479.3bp; price 43.76: 1 trades, mean +275.4bp; price 498.68: 1 trades, mean -242.7bp; price 5.96: 1 trades, mean +14.2bp; price 52.1: 1 trades, mean -14.4bp; price 6.28: 1 trades, mean -116.6bp; price 78.01: 1 trades, mean +226.9bp; price 79.21: 1 trades, mean -129.8bp; price 9.11: 1 trades, mean +580.2bp; purchase_usd 1003684.5: 1 trades, mean -394.9bp; purchase_usd 1031023.75: 1 trades, mean -209.1bp; purchase_usd 117600.0: 1 trades, mean +14.2bp; purchase_usd 11999922.3: 1 trades, mean +536.6bp; purchase_usd 12178122.0: 1 trades, mean -129.8bp; purchase_usd 123490.0: 1 trades, mean -318.2bp; purchase_usd 130000.0: 1 trades, mean -539.4bp; purchase_usd 133350.0: 1 trades, mean +479.3bp; purchase_usd 138600.0: 1 trades, mean +580.2bp; purchase_usd 143550.0: 1 trades, mean -1229.2bp; purchase_usd 1455600.0: 1 trades, mean -242.7bp; purchase_usd 1537787.78: 1 trades, mean -14.4bp; purchase_usd 156560.0: 1 trades, mean -111.5bp; purchase_usd 223300.0: 1 trades, mean -3308.0bp; purchase_usd 242010.0: 1 trades, mean +226.9bp; purchase_usd 249508.26: 1 trades, mean -31.9bp; purchase_usd 28984169.74: 1 trades, mean -591.1bp; purchase_usd 400012.15: 1 trades, mean -273.1bp; purchase_usd 400030.0: 1 trades, mean -581.9bp; purchase_usd 493020.0: 1 trades, mean +514.8bp; purchase_usd 499224.0: 1 trades, mean +275.4bp; purchase_usd 51740827.48: 1 trades, mean +49.2bp; purchase_usd 8501526.6: 1 trades, mean -545.9bp; purchase_usd 991600.0: 1 trades, mean -197.6bp; purchase_usd 998364.0: 1 trades, mean -116.6bp; signal_date 2026-10-09: 1 trades, mean -31.9bp; signal_date 2026-10-12: 1 trades, mean -545.9bp; signal_date 2026-10-21: 1 trades, mean -111.5bp; signal_date 2026-10-22: 3 trades, mean -409.8bp; signal_date 2026-10-27: 1 trades, mean -539.4bp; signal_date 2026-10-28: 4 trades, mean +73.7bp; signal_date 2026-10-29: 2 trades, mean -1540.6bp; signal_date 2026-10-30: 2 trades, mean -257.9bp; signal_date 2026-11-04: 4 trades, mean -86.8bp; signal_date 2026-11-05: 4 trades, mean -112.4bp; signal_date 2026-11-06: 2 trades, mean +199.1bp; sleeve 0.05: 25 trades, mean -246.4bp; spec_sha256 798df554df966f92aa896d5dc63bfba0e8f8c02ea2447bb1111716ca36d88330: 25 trades, mean -246.4bp; title : 16 trades, mean -270.4bp; title CEO: 1 trades, mean -394.9bp; title CEO and Director: 1 trades, mean -209.1bp; title Chairman and CEO: 1 trades, mean -116.6bp; title Chief Executive Officer: 1 trades, mean +479.3bp; title Chief Financial Officer: 1 trades, mean -1229.2bp; title Co-CEO and President: 1 trades, mean -111.5bp; title President & CEO: 1 trades, mean -539.4bp; title See Remarks: 1 trades, mean +275.4bp; title Vice Chairman and President: 1 trades, mean +14.2bp.

## NQ_ORB15_2R, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 31. Mean -2.17 bp, total -67 bp, t -0.14.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 27 trades, mean 5.99 bp, total +162 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 4 trades, mean -57.26 bp, total -229 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: data yahoo_delayed: 31 trades, mean -2.2bp; exit flat: 14 trades, mean +27.5bp; exit stop: 14 trades, mean -63.1bp; exit target: 3 trades, mean +143.5bp; gamma na: 31 trades, mean -2.2bp; label RECONSTRUCTED: 4 trades, mean -57.3bp; net_r -0.0964: 1 trades, mean -12.3bp; net_r -0.0974: 1 trades, mean -6.4bp; net_r -0.1331: 1 trades, mean -7.0bp; net_r -0.4366: 1 trades, mean -25.5bp; net_r -0.5714: 1 trades, mean -31.9bp; net_r -0.7001: 1 trades, mean -108.3bp; net_r -1.0018: 1 trades, mean -126.2bp; net_r -1.002: 1 trades, mean -113.3bp; net_r -1.0025: 2 trades, mean -90.4bp; net_r -1.0031: 1 trades, mean -69.5bp; net_r -1.0032: 1 trades, mean -64.9bp; net_r -1.004: 1 trades, mean -51.2bp; net_r -1.0041: 1 trades, mean -51.7bp; net_r -1.0042: 1 trades, mean -48.1bp; net_r -1.0054: 1 trades, mean -38.2bp; net_r -1.0055: 1 trades, mean -38.9bp; net_r -1.0057: 1 trades, mean -34.4bp; net_r -1.0061: 1 trades, mean -34.0bp; net_r -1.0065: 1 trades, mean -31.8bp; net_r 0.2347: 1 trades, mean +20.4bp; net_r 0.237: 1 trades, mean +9.8bp; net_r 0.3418: 1 trades, mean +24.5bp; net_r 0.6188: 1 trades, mean +36.4bp; net_r 0.6962: 1 trades, mean +35.9bp; net_r 0.7155: 1 trades, mean +62.1bp; net_r 0.896: 1 trades, mean +121.7bp; net_r 1.2277: 1 trades, mean +265.7bp; net_r 1.9965: 1 trades, mean +129.5bp; net_r 1.9971: 1 trades, mean +150.0bp; net_r 1.9973: 1 trades, mean +151.0bp; net_usd_per_mnq -144.72: 1 trades, mean -25.5bp; net_usd_per_mnq -189.72: 1 trades, mean -31.8bp; net_usd_per_mnq -197.72: 1 trades, mean -31.9bp; net_usd_per_mnq -202.22: 1 trades, mean -34.0bp; net_usd_per_mnq -214.22: 1 trades, mean -34.4bp; net_usd_per_mnq -223.72: 1 trades, mean -38.9bp; net_usd_per_mnq -225.22: 1 trades, mean -38.2bp; net_usd_per_mnq -294.72: 1 trades, mean -48.1bp; net_usd_per_mnq -297.72: 1 trades, mean -51.7bp; net_usd_per_mnq -302.72: 1 trades, mean -51.2bp; net_usd_per_mnq -385.22: 1 trades, mean -64.9bp; net_usd_per_mnq -39.22: 1 trades, mean -6.4bp; net_usd_per_mnq -392.22: 1 trades, mean -69.5bp; net_usd_per_mnq -40.72: 1 trades, mean -7.0bp; net_usd_per_mnq -487.22: 1 trades, mean -87.4bp; net_usd_per_mnq -492.72: 1 trades, mean -93.5bp; net_usd_per_mnq -619.72: 1 trades, mean -113.3bp; net_usd_per_mnq -625.22: 1 trades, mean -108.3bp; net_usd_per_mnq -680.72: 1 trades, mean -126.2bp; net_usd_per_mnq -69.72: 1 trades, mean -12.3bp; net_usd_per_mnq 114.78: 1 trades, mean +20.4bp; net_usd_per_mnq 145.28: 1 trades, mean +24.5bp; net_usd_per_mnq 1468.28: 1 trades, mean +265.7bp; net_usd_per_mnq 213.78: 1 trades, mean +36.4bp; net_usd_per_mnq 214.78: 1 trades, mean +35.9bp; net_usd_per_mnq 341.28: 1 trades, mean +62.1bp; net_usd_per_mnq 60.78: 1 trades, mean +9.8bp; net_usd_per_mnq 673.78: 1 trades, mean +121.7bp; net_usd_per_mnq 703.78: 1 trades, mean +129.5bp; net_usd_per_mnq 828.78: 1 trades, mean +150.0bp; net_usd_per_mnq 900.78: 1 trades, mean +151.0bp; net_usd_sized -144.72: 1 trades, mean -25.5bp; net_usd_sized -189.72: 1 trades, mean -31.8bp; net_usd_sized -197.72: 1 trades, mean -31.9bp; net_usd_sized -202.22: 1 trades, mean -34.0bp; net_usd_sized -214.22: 1 trades, mean -34.4bp; net_usd_sized -223.72: 1 trades, mean -38.9bp; net_usd_sized -225.22: 1 trades, mean -38.2bp; net_usd_sized -294.72: 1 trades, mean -48.1bp; net_usd_sized -297.72: 1 trades, mean -51.7bp; net_usd_sized -302.72: 1 trades, mean -51.2bp; net_usd_sized -385.22: 1 trades, mean -64.9bp; net_usd_sized -39.22: 1 trades, mean -6.4bp; net_usd_sized -392.22: 1 trades, mean -69.5bp; net_usd_sized -40.72: 1 trades, mean -7.0bp; net_usd_sized -487.22: 1 trades, mean -87.4bp; net_usd_sized -492.72: 1 trades, mean -93.5bp; net_usd_sized -619.72: 1 trades, mean -113.3bp; net_usd_sized -625.22: 1 trades, mean -108.3bp; net_usd_sized -680.72: 1 trades, mean -126.2bp; net_usd_sized -69.72: 1 trades, mean -12.3bp; net_usd_sized 114.78: 1 trades, mean +20.4bp; net_usd_sized 145.28: 1 trades, mean +24.5bp; net_usd_sized 1468.28: 1 trades, mean +265.7bp; net_usd_sized 213.78: 1 trades, mean +36.4bp; net_usd_sized 214.78: 1 trades, mean +35.9bp; net_usd_sized 341.28: 1 trades, mean +62.1bp; net_usd_sized 60.78: 1 trades, mean +9.8bp; net_usd_sized 673.78: 1 trades, mean +121.7bp; net_usd_sized 703.78: 1 trades, mean +129.5bp; net_usd_sized 828.78: 1 trades, mean +150.0bp; net_usd_sized 900.78: 1 trades, mean +151.0bp; r_pts 100.5: 1 trades, mean -34.0bp; r_pts 106.5: 1 trades, mean -34.4bp; r_pts 111.25: 1 trades, mean -38.9bp; r_pts 112.0: 1 trades, mean -38.2bp; r_pts 128.25: 1 trades, mean +9.8bp; r_pts 146.75: 1 trades, mean -48.1bp; r_pts 148.25: 1 trades, mean -51.7bp; r_pts 150.75: 1 trades, mean -51.2bp; r_pts 153.0: 1 trades, mean -7.0bp; r_pts 154.25: 1 trades, mean +35.9bp; r_pts 165.75: 1 trades, mean -25.5bp; r_pts 172.75: 1 trades, mean +36.4bp; r_pts 173.0: 1 trades, mean -31.9bp; r_pts 176.25: 1 trades, mean +129.5bp; r_pts 192.0: 1 trades, mean -64.9bp; r_pts 195.5: 1 trades, mean -69.5bp; r_pts 201.25: 1 trades, mean -6.4bp; r_pts 207.5: 1 trades, mean +150.0bp; r_pts 212.5: 1 trades, mean +24.5bp; r_pts 225.5: 1 trades, mean +151.0bp; r_pts 238.5: 1 trades, mean +62.1bp; r_pts 243.0: 1 trades, mean -87.4bp; r_pts 244.5: 1 trades, mean +20.4bp; r_pts 245.75: 1 trades, mean -93.5bp; r_pts 309.25: 1 trades, mean -113.3bp; r_pts 339.75: 1 trades, mean -126.2bp; r_pts 361.5: 1 trades, mean -12.3bp; r_pts 376.0: 1 trades, mean +121.7bp; r_pts 446.5: 1 trades, mean -108.3bp; r_pts 598.0: 1 trades, mean +265.7bp; r_pts 94.25: 1 trades, mean -31.8bp; size 1: 31 trades, mean -2.2bp.

## BTC_SHOCK_FOLLOW_24H, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 9. Mean 127.61 bp, total +1148 bp, t 1.66.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 9 trades, mean 127.61 bp, total +1148 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 9 trades, mean +127.6bp; label POST_HOC_LEAD: 9 trades, mean +127.6bp; shock_ret -0.01204: 1 trades, mean +354.1bp; shock_ret -0.0125: 1 trades, mean -205.0bp; shock_ret -0.01348: 1 trades, mean +399.7bp; shock_ret -0.0141: 1 trades, mean +271.8bp; shock_ret -0.01593: 1 trades, mean -119.4bp; shock_ret -0.01762: 1 trades, mean +331.3bp; shock_ret 0.01236: 1 trades, mean +97.2bp; shock_ret 0.01374: 1 trades, mean +149.4bp; shock_ret 0.01389: 1 trades, mean -130.7bp; sigma 0.003338: 1 trades, mean +399.7bp; sigma 0.003541: 1 trades, mean +149.4bp; sigma 0.003571: 1 trades, mean +331.3bp; sigma 0.003578: 1 trades, mean +97.2bp; sigma 0.003628: 1 trades, mean -205.0bp; sigma 0.00383: 1 trades, mean -119.4bp; sigma 0.003831: 1 trades, mean +354.1bp; sigma 0.004004: 1 trades, mean +271.8bp; sigma 0.004514: 1 trades, mean -130.7bp; window BTC_SHOCK_FOLLOW_24H|20261012T22Z: 1 trades, mean +97.2bp; window BTC_SHOCK_FOLLOW_24H|20261014T22Z: 1 trades, mean -205.0bp; window BTC_SHOCK_FOLLOW_24H|20261019T22Z: 1 trades, mean +149.4bp; window BTC_SHOCK_FOLLOW_24H|20261028T23Z: 1 trades, mean +399.7bp; window BTC_SHOCK_FOLLOW_24H|20261104T23Z: 1 trades, mean +331.3bp; window BTC_SHOCK_FOLLOW_24H|20261109T23Z: 1 trades, mean -119.4bp; window BTC_SHOCK_FOLLOW_24H|20261112T12Z: 1 trades, mean +354.1bp; window BTC_SHOCK_FOLLOW_24H|20261113T23Z: 1 trades, mean +271.8bp; window BTC_SHOCK_FOLLOW_24H|20261116T23Z: 1 trades, mean -130.7bp.

## IBS_MULTI, stage PAPER since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 10. Mean 171.89 bp, total +1719 bp, t 4.5.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 10 trades, mean 171.89 bp, total +1719 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 10 trades, mean +171.9bp; ibs 0.0: 1 trades, mean +315.0bp; ibs 0.005: 1 trades, mean +415.1bp; ibs 0.019: 1 trades, mean +261.8bp; ibs 0.04: 1 trades, mean +106.5bp; ibs 0.041: 1 trades, mean +183.1bp; ibs 0.08: 1 trades, mean +47.4bp; ibs 0.116: 1 trades, mean +75.3bp; ibs 0.178: 1 trades, mean +96.5bp; ibs 0.181: 1 trades, mean +88.5bp; ibs 0.248: 1 trades, mean +129.7bp; r2 3.02: 1 trades, mean +129.7bp; r2 3.27: 1 trades, mean +88.5bp; r2 4.36: 1 trades, mean +96.5bp; r2 5.14: 1 trades, mean +75.3bp; r2 5.36: 1 trades, mean +106.5bp; r2 5.62: 1 trades, mean +47.4bp; r2 6.55: 1 trades, mean +183.1bp; r2 7.27: 1 trades, mean +261.8bp; r2 8.67: 1 trades, mean +315.0bp; r2 9.98: 1 trades, mean +415.1bp; share 0.05612: 1 trades, mean +315.0bp; share 0.06332: 1 trades, mean +261.8bp; share 0.07287: 1 trades, mean +415.1bp; share 0.07891: 1 trades, mean +106.5bp; share 0.08194: 1 trades, mean +75.3bp; share 0.10119: 1 trades, mean +96.5bp; share 0.10201: 1 trades, mean +88.5bp; share 0.11111: 3 trades, mean +120.1bp; signal_date 2026-10-14: 4 trades, mean +97.5bp; signal_date 2026-11-02: 3 trades, mean +112.3bp; signal_date 2026-11-05: 3 trades, mean +330.6bp; vol20 0.00712: 1 trades, mean +183.1bp; vol20 0.00761: 1 trades, mean +47.4bp; vol20 0.008: 1 trades, mean +129.7bp; vol20 0.01089: 1 trades, mean +88.5bp; vol20 0.01098: 1 trades, mean +96.5bp; vol20 0.01356: 1 trades, mean +75.3bp; vol20 0.01408: 1 trades, mean +106.5bp; vol20 0.01525: 1 trades, mean +415.1bp; vol20 0.01755: 1 trades, mean +261.8bp; vol20 0.0198: 1 trades, mean +315.0bp.

## w42_audjpy_vix_gate, stage TESTED since 2026-10-10
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 4.46 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## w42_btc_10d_extreme, stage TESTED since 2026-10-10
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 26.16 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## NOISE_STOP05, stage WATCH since 2026-10-15
* Evidence status from the latest evidence receipt: FORWARD_BUILDING (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 37. Mean 13.06 bp, total +483 bp, t 0.99.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 37 trades, mean 13.06 bp, total +483 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: band_width 104.1339: 1 trades, mean -18.3bp; band_width 105.9141: 1 trades, mean +31.8bp; band_width 106.4761: 1 trades, mean -19.0bp; band_width 107.2888: 1 trades, mean -41.7bp; band_width 107.4132: 1 trades, mean -42.8bp; band_width 108.1138: 1 trades, mean -22.8bp; band_width 110.2217: 1 trades, mean +166.3bp; band_width 114.0462: 1 trades, mean -21.8bp; band_width 117.0581: 1 trades, mean -23.6bp; band_width 135.2646: 1 trades, mean -26.5bp; band_width 135.6: 1 trades, mean -28.5bp; band_width 138.5399: 1 trades, mean +26.4bp; band_width 146.7274: 1 trades, mean -13.8bp; band_width 152.9925: 1 trades, mean -6.8bp; band_width 172.5781: 1 trades, mean +20.2bp; band_width 176.3626: 1 trades, mean +69.3bp; band_width 178.4768: 1 trades, mean -30.1bp; band_width 184.7532: 1 trades, mean +48.9bp; band_width 208.6193: 1 trades, mean +22.3bp; band_width 224.0947: 1 trades, mean +1.4bp; band_width 230.1191: 1 trades, mean +31.4bp; band_width 237.2002: 1 trades, mean -56.1bp; band_width 263.7357: 1 trades, mean +353.3bp; band_width 268.6642: 1 trades, mean -56.1bp; band_width 287.6288: 1 trades, mean +15.1bp; band_width 289.3208: 1 trades, mean -39.9bp; band_width 307.9033: 1 trades, mean +19.1bp; band_width 309.0082: 1 trades, mean +2.0bp; band_width 309.1864: 1 trades, mean -39.9bp; band_width 310.6502: 1 trades, mean +5.4bp; band_width 311.2515: 1 trades, mean -11.8bp; band_width 313.9022: 1 trades, mean -21.3bp; band_width 315.8268: 1 trades, mean -38.8bp; band_width 318.5024: 1 trades, mean -28.9bp; band_width 328.3712: 1 trades, mean +42.2bp; band_width 76.751: 1 trades, mean -14.4bp; band_width 76.887: 1 trades, mean +231.1bp; c30_day_net_pts -126.61: 1 trades, mean -42.8bp; c30_day_net_pts -15.91: 6 trades, mean -1.0bp; c30_day_net_pts -178.58: 3 trades, mean -16.9bp; c30_day_net_pts -180.86: 1 trades, mean -22.8bp; c30_day_net_pts -207.33: 3 trades, mean -21.9bp; c30_day_net_pts -217.83: 3 trades, mean -30.2bp; c30_day_net_pts -32.11: 1 trades, mean -21.8bp; c30_day_net_pts -48.72: 2 trades, mean -10.7bp; c30_day_net_pts -50.72: 2 trades, mean -8.8bp; c30_day_net_pts -69.11: 1 trades, mean -28.5bp; c30_day_net_pts -72.22: 2 trades, mean +6.2bp; c30_day_net_pts -95.11: 1 trades, mean -26.5bp; c30_day_net_pts 112.89: 1 trades, mean +42.2bp; c30_day_net_pts 244.39: 2 trades, mean +22.8bp; c30_day_net_pts 471.89: 3 trades, mean +44.5bp; c30_day_net_pts 636.39: 1 trades, mean +231.1bp; c30_day_net_pts 82.53: 2 trades, mean +13.9bp; c30_day_net_pts 920.39: 1 trades, mean +353.3bp; c30_day_net_pts 93.39: 1 trades, mean +31.8bp; data lse_vault_v1: 36 trades, mean +12.5bp; data yahoo_delayed: 1 trades, mean +31.8bp; exit stop: 13 trades, mean -30.9bp; exit time: 12 trades, mean +77.7bp; exit trail: 12 trades, mean -4.0bp; gamma na: 37 trades, mean +13.1bp; label POST_HOC_LEAD: 37 trades, mean +13.1bp; net_pts -107.61: 1 trades, mean -39.9bp; net_pts -108.61: 1 trades, mean -38.8bp; net_pts -114.36: 1 trades, mean -39.9bp; net_pts -119.61: 1 trades, mean -41.7bp; net_pts -127.86: 1 trades, mean -42.8bp; net_pts -151.11: 1 trades, mean -56.1bp; net_pts -153.61: 1 trades, mean -56.1bp; net_pts -20.36: 1 trades, mean -6.8bp; net_pts -33.11: 1 trades, mean -11.8bp; net_pts -41.36: 1 trades, mean -13.8bp; net_pts -43.11: 1 trades, mean -14.4bp; net_pts -54.61: 1 trades, mean -18.3bp; net_pts -54.86: 1 trades, mean -19.0bp; net_pts -59.61: 1 trades, mean -21.3bp; net_pts -62.36: 1 trades, mean -22.8bp; net_pts -63.86: 1 trades, mean -21.8bp; net_pts -65.61: 1 trades, mean -23.6bp; net_pts -78.86: 1 trades, mean -28.9bp; net_pts -79.36: 1 trades, mean -26.5bp; net_pts -81.11: 1 trades, mean -28.5bp; net_pts -90.61: 1 trades, mean -30.1bp; net_pts 112.89: 1 trades, mean +42.2bp; net_pts 137.39: 1 trades, mean +48.9bp; net_pts 14.64: 1 trades, mean +5.4bp; net_pts 192.89: 1 trades, mean +69.3bp; net_pts 4.14: 1 trades, mean +1.4bp; net_pts 42.39: 1 trades, mean +15.1bp; net_pts 496.64: 1 trades, mean +166.3bp; net_pts 5.64: 1 trades, mean +2.0bp; net_pts 52.39: 1 trades, mean +19.1bp; net_pts 57.89: 1 trades, mean +20.2bp; net_pts 63.64: 1 trades, mean +22.3bp; net_pts 636.39: 1 trades, mean +231.1bp; net_pts 78.39: 1 trades, mean +26.4bp; net_pts 88.64: 1 trades, mean +31.4bp; net_pts 920.39: 1 trades, mean +353.3bp; net_pts 93.39: 1 trades, mean +31.8bp; unit bp: 37 trades, mean +13.1bp; version H2: 37 trades, mean +13.1bp.

## w46_cmdty_preholiday, stage TESTED since 2026-11-14
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 18.32 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## Evidence counts
* Forward (settled intents and verified captures): 244 trades. Reconstructed after the fact (not forward evidence): 289 trades.
* Intents written by the genie: 174 (145 priced, 29 waiting for their entry or exit session).

## Haircut score, family wise counts and adjusted tests

Haircut score: The haircut score is a heuristic from the t statistic (the normal CDF of half the clustered t). It is not a calibrated probability that a selected strategy is real and it ignores how many variants were tried.

Variants tried in the ledger: 87 ids, 541 runs, 22 passed the harness gate. Adjusted test: Holm p at most 0.05 and deflated Sharpe at least 0.95.

| family | variants tried | runs | passed the gate | pass the adjusted test too |
|---|---|---|---|---|
| Connors rules | 3 | 30 | 3 | 3 |
| calendar and seasonal | 10 | 83 | 6 | 4 |
| crypto | 2 | 18 | 1 | 1 |
| event and earnings | 7 | 71 | 1 | 1 |
| intraday lab (NQ, ES, overnight ETFs) | 18 | 72 | 5 | 1 |
| other | 27 | 83 | 0 | 0 |
| overnight and dips | 4 | 41 | 4 | 4 |
| pairs | 2 | 20 | 1 | 1 |
| trend and momentum | 8 | 83 | 0 | 0 |
| volatility and gamma | 6 | 40 | 1 | 0 |
| QQQ 0DTE far OTM buys (outputs/robust/r14_100x.md), reported only | 264 | n/a | 0 | 0 |
| earnings wings (outputs/robust/r14_100x.md), reported only | 66 | n/a | 0 | 0 |
| chart breakouts (outputs/robust/breakouts.md), reported only | 232 | n/a | 3 | 1 |

| id | family | n | t | haircut score | Holm p | deflated Sharpe | gate | adjusted test |
|---|---|---|---|---|---|---|---|---|
| bk_connors_cumrsi | Connors rules | 419 | 5.23 | 0.996 | 0.000 | 1.00 | passed | passes |
| bk_connors_double7 | Connors rules | 521 | 4.63 | 0.990 | 0.000 | 1.00 | passed | passes |
| bk_connors_rsi2 | Connors rules | 417 | 5.53 | 0.997 | 0.000 | 1.00 | passed | passes |
| TOM_HOLD5_v1 | calendar and seasonal | 405 | 3.48 | 0.959 | 0.002 | 0.97 | passed | passes |
| g_turn_of_month | calendar and seasonal | 304 | 4.02 | 0.978 | 0.000 | 0.99 | passed | passes |
| monday_rebound_qqq | calendar and seasonal | 342 | 3.51 | 0.960 | 0.002 | 0.97 | passed | passes |
| tlt_monthend_lastday | calendar and seasonal | 286 | 3.04 | 0.936 | 0.007 | 0.93 | passed | FLAGGED FOR REVIEW |
| tom_spy | calendar and seasonal | 299 | 4.11 | 0.980 | 0.000 | 0.99 | passed | passes |
| w46_cmdty_preholiday | calendar and seasonal | 910 | 2.49 | 0.894 | 0.032 | 0.82 | passed | FLAGGED FOR REVIEW |
| w42_btc_10d_extreme | crypto | 1465 | 2.88 | 0.925 | 0.004 | 0.99 | passed | passes |
| g_earnings_gap_cont | event and earnings | 1394 | 3.41 | 0.956 | 0.002 | 0.98 | passed | passes |
| lab:ES_QUIET_ORB_NQ | intraday lab (NQ, ES, overnight ETFs) | 406 | 2.11 | 0.854 | 0.244 | 0.60 | passed | FLAGGED FOR REVIEW |
| lab:NOISE_BAND_NQ | intraday lab (NQ, ES, overnight ETFs) | 1894 | 3.26 | 0.948 | 0.009 | 0.92 | passed | FLAGGED FOR REVIEW |
| lab:ORB_LONG_1R_NQ | intraday lab (NQ, ES, overnight ETFs) | 1546 | 2.39 | 0.884 | 0.126 | 0.70 | passed | FLAGGED FOR REVIEW |
| lab:OVERNIGHT_QQQ | intraday lab (NQ, ES, overnight ETFs) | 6935 | 3.52 | 0.961 | 0.004 | 0.95 | passed | passes |
| lab:OVERNIGHT_SPY | intraday lab (NQ, ES, overnight ETFs) | 8477 | 2.96 | 0.931 | 0.025 | 0.87 | passed | FLAGGED FOR REVIEW |
| g_iwm_overnight_dip | overnight and dips | 1226 | 3.25 | 0.948 | 0.001 | 0.99 | passed | passes |
| g_spy_overnight_dip | overnight and dips | 1280 | 3.83 | 0.972 | 0.000 | 1.00 | passed | passes |
| overnight_dip_spy | overnight and dips | 1189 | 4.73 | 0.991 | 0.000 | 1.00 | passed | passes |
| w41_overnight_tug_sector | overnight and dips | 20247 | 4.23 | 0.983 | 0.000 | 1.00 | passed | passes |
| bk_chan_pairs_ewa_ewc | pairs | 472 | 4.40 | 0.986 | 0.000 | 1.00 | passed | passes |
| w42_audjpy_vix_gate | volatility and gamma | 2317 | 2.78 | 0.918 | 0.014 | 0.93 | passed | FLAGGED FOR REVIEW |

Flagged for review (passed the gate, fail the adjusted test, no automatic demotion): lab:ES_QUIET_ORB_NQ, lab:NOISE_BAND_NQ, lab:ORB_LONG_1R_NQ, lab:OVERNIGHT_SPY, tlt_monthend_lastday, w42_audjpy_vix_gate, w46_cmdty_preholiday.

## Promotions and demotions this week
* w46_cmdty_preholiday: IDEA to TESTED on 2026-11-14 because w46_cmdty_preholiday, n 910, haircut score 0.894, placebo p 0.001

## Summary
41 edges are on the ladder: 9 at PAPER, 1 at OFF, 14 at WATCH, 17 at TESTED. 1647 paper trades have settled in total. The best average so far is BTC_DROP10_BOUNCE at +1232.5 bp a trade. No edge is below its floor. 1 stage changes this week. Nothing here is live: promotion to small live is Rajiv's decision only.
