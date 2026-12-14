# Living algo scorecard, Fri 06 Nov 2026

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
* Trades settled: 24. Mean 80.52 bp, total +1933 bp, t 3.41.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 4 trades, mean 21.26 bp, total +85 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 4 trades, mean 75.24 bp, total +301 bp. Replay rows (walk forward replay of history, not counted for small live): 16 trades, mean 96.66 bp, total +1547 bp.
* Test gate: passed.
* Backtest mean 24.9 bp per trade. Expected total 597.6 bp, 2 sigma floor -1426.7 bp.
* Alarms: none.
* Results by regime: gamma na: 8 trades, mean +48.2bp; gamma neg: 12 trades, mean +120.7bp; gamma pos: 4 trades, mean +24.6bp; rates_shock no: 16 trades, mean +96.7bp; rates_shock yes: 8 trades, mean +48.2bp; term 0.9_to_1.0: 7 trades, mean +158.9bp; term above_1.0: 4 trades, mean +67.5bp; term below_0.9: 13 trades, mean +42.4bp; trend bear: 2 trades, mean +129.1bp; trend bull: 22 trades, mean +76.1bp; vol calm: 2 trades, mean +28.0bp; vol high: 5 trades, mean +76.0bp; vol normal: 17 trades, mean +88.0bp.

## BTC_TREND, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 122. Mean -11.09 bp, total -1353 bp, t -0.55.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 25 trades, mean -43.28 bp, total -1082 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 30 trades, mean -47.8 bp, total -1434 bp. Replay rows (walk forward replay of history, not counted for small live): 67 trades, mean 17.36 bp, total +1163 bp.
* Test gate: passed.
* Backtest mean 39.5 bp per trade. Expected total 4819.0 bp, 2 sigma floor -4081.4 bp.
* Alarms: none.
* Results by regime: gamma na: 45 trades, mean -44.9bp; gamma neg: 20 trades, mean +85.6bp; gamma pos: 57 trades, mean -18.3bp; rates_shock no: 67 trades, mean +17.4bp; rates_shock yes: 55 trades, mean -45.7bp; term 0.9_to_1.0: 3 trades, mean -285.5bp; term below_0.9: 119 trades, mean -4.2bp; trend bull: 122 trades, mean -11.1bp; vol calm: 9 trades, mean +159.6bp; vol normal: 113 trades, mean -24.7bp.

## EARNINGS_GAP_CONT, stage OFF since 2026-10-02
* Evidence status from the latest evidence receipt: OFF (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 98. Mean 1.78 bp, total +174 bp, t 0.02.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 98 trades, mean 1.78 bp, total +174 bp.
* Test gate: passed.
* Backtest mean 46.67 bp per trade. Expected total 4573.7 bp, 2 sigma floor -8622.2 bp.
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
* Evidence status from the latest evidence receipt: FORWARD_BUILDING (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 488. Mean -5.74 bp, total -2799 bp, t -0.38.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 40 trades, mean -77.32 bp, total -3093 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 48 trades, mean -56.57 bp, total -2715 bp. Replay rows (walk forward replay of history, not counted for small live): 400 trades, mean 7.52 bp, total +3009 bp.
* Test gate: not passed.
* Backtest mean 4.48 bp per trade. Expected total 2186.2 bp, 2 sigma floor -9539.5 bp.
* Alarms: none.
* Results by regime: gamma na: 64 trades, mean -94.1bp; gamma neg: 192 trades, mean -10.3bp; gamma pos: 232 trades, mean +22.4bp; rates_shock no: 400 trades, mean +7.5bp; rates_shock yes: 88 trades, mean -66.0bp; term 0.9_to_1.0: 112 trades, mean -37.4bp; term above_1.0: 24 trades, mean -62.0bp; term below_0.9: 352 trades, mean +8.2bp; trend bear: 16 trades, mean -49.0bp; trend bull: 472 trades, mean -4.3bp; vol calm: 80 trades, mean +33.3bp; vol high: 32 trades, mean -93.5bp; vol normal: 376 trades, mean -6.6bp.

## SPY_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 48. Mean 13.3 bp, total +638 bp, t 1.53.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 48 trades, mean 13.3 bp, total +638 bp.
* Test gate: passed.
* Backtest mean 6.1 bp per trade. Expected total 292.8 bp, 2 sigma floor -584.7 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -45.5bp; gamma neg: 29 trades, mean +14.4bp; gamma pos: 18 trades, mean +14.7bp; rates_shock no: 48 trades, mean +13.3bp; term 0.9_to_1.0: 21 trades, mean +21.1bp; term above_1.0: 6 trades, mean -0.3bp; term below_0.9: 21 trades, mean +9.3bp; trend bull: 48 trades, mean +13.3bp; vol calm: 1 trades, mean +53.6bp; vol high: 6 trades, mean -1.2bp; vol normal: 41 trades, mean +14.4bp.

## IWM_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 81. Mean 13.66 bp, total +1107 bp, t 1.56.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 81 trades, mean 13.66 bp, total +1107 bp.
* Test gate: passed.
* Backtest mean 6.28 bp per trade. Expected total 508.7 bp, 2 sigma floor -787.9 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -51.7bp; gamma neg: 39 trades, mean +17.1bp; gamma pos: 41 trades, mean +12.0bp; rates_shock no: 81 trades, mean +13.7bp; term 0.9_to_1.0: 24 trades, mean +24.9bp; term above_1.0: 7 trades, mean +0.8bp; term below_0.9: 50 trades, mean +10.1bp; trend bear: 3 trades, mean +77.7bp; trend bull: 78 trades, mean +11.2bp; vol calm: 7 trades, mean -12.0bp; vol high: 8 trades, mean +1.4bp; vol normal: 66 trades, mean +17.9bp.

## SHORT_VOL_GATE, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 283. Mean -13.08 bp, total -3703 bp, t -1.05.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 20 trades, mean -79.69 bp, total -1594 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 25 trades, mean -63.69 bp, total -1592 bp. Replay rows (walk forward replay of history, not counted for small live): 238 trades, mean -2.17 bp, total -517 bp.
* Test gate: not passed.
* Backtest mean 11.25 bp per trade. Expected total 3183.8 bp, 2 sigma floor -6551.8 bp.
* Alarms: none.
* Results by regime: gamma na: 36 trades, mean -102.5bp; gamma neg: 118 trades, mean -9.2bp; gamma pos: 129 trades, mean +8.3bp; rates_shock no: 238 trades, mean -2.2bp; rates_shock yes: 45 trades, mean -70.8bp; term 0.9_to_1.0: 62 trades, mean +10.1bp; term below_0.9: 221 trades, mean -19.6bp; trend bear: 6 trades, mean -22.1bp; trend bull: 277 trades, mean -12.9bp; vol calm: 27 trades, mean -3.8bp; vol high: 5 trades, mean +92.9bp; vol normal: 251 trades, mean -16.2bp.

## OPEX_WED, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 13. Mean -20.99 bp, total -273 bp, t -0.95.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 13 trades, mean -20.99 bp, total -273 bp.
* Test gate: not passed.
* Backtest mean -7.97 bp per trade. Expected total -103.6 bp, 2 sigma floor -965.5 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -110.1bp; gamma neg: 7 trades, mean -19.2bp; gamma pos: 5 trades, mean -5.6bp; rates_shock no: 13 trades, mean -21.0bp; term 0.9_to_1.0: 3 trades, mean -16.9bp; term above_1.0: 1 trades, mean +36.6bp; term below_0.9: 9 trades, mean -28.8bp; trend bull: 13 trades, mean -21.0bp; vol normal: 13 trades, mean -21.0bp.

## TURN_OF_MONTH, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 15. Mean 64.48 bp, total +967 bp, t 2.51.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean 94.91 bp, total +95 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean 106.97 bp, total +214 bp. Replay rows (walk forward replay of history, not counted for small live): 12 trades, mean 54.87 bp, total +658 bp.
* Test gate: passed.
* Backtest mean 36.57 bp per trade. Expected total 548.5 bp, 2 sigma floor -696.8 bp.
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
* Backtest mean 38.0 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## overnight_dip_spy, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 7.1 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## tom_spy, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 37.88 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## ORB_LONG_1R_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 22. Mean 1.87 bp, total +41 bp, t 0.18.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 22 trades, mean 1.87 bp, total +41 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.29 bp per trade. Expected total 72.4 bp, 2 sigma floor -461.4 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 13 trades, mean +5.3bp; data yahoo_delayed: 1 trades, mean +58.5bp; gamma na: 16 trades, mean +7.1bp; gamma pos: 6 trades, mean -12.1bp; lab intraday: 22 trades, mean +1.9bp; trades 1: 22 trades, mean +1.9bp.

## ES_QUIET_ORB_ES, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 6. Mean -9.08 bp, total -54 bp, t -0.83.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 6 trades, mean -9.08 bp, total -54 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 4.85 bp per trade. Expected total 29.1 bp, 2 sigma floor -253.0 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 5 trades, mean -5.3bp; gamma na: 6 trades, mean -9.1bp; lab intraday: 6 trades, mean -9.1bp; trades 1: 6 trades, mean -9.1bp.

## ES_QUIET_ORB_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 6. Mean -21.66 bp, total -130 bp, t -0.95.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 6 trades, mean -21.66 bp, total -130 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 9.18 bp per trade. Expected total 55.1 bp, 2 sigma floor -380.8 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 4 trades, mean -32.3bp; gamma na: 5 trades, mean -18.1bp; gamma pos: 1 trades, mean -39.6bp; lab intraday: 6 trades, mean -21.7bp; trades 1: 6 trades, mean -21.7bp.

## OVERNIGHT_SPY, stage PAPER since 2026-11-05
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 31. Mean 1.41 bp, total +44 bp, t 0.17.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 31 trades, mean 1.41 bp, total +44 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 2.02 bp per trade. Expected total 62.6 bp, 2 sigma floor -679.5 bp.
* Alarms: none.
* Results by regime: gamma na: 22 trades, mean -3.4bp; gamma pos: 9 trades, mean +13.2bp; lab overnight: 31 trades, mean +1.4bp.

## OVERNIGHT_QQQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 31. Mean -9.69 bp, total -300 bp, t -0.57.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 31 trades, mean -9.69 bp, total -300 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.57 bp per trade. Expected total 110.7 bp, 2 sigma floor -890.6 bp.
* Alarms: none.
* Results by regime: gamma na: 22 trades, mean -21.4bp; gamma pos: 9 trades, mean +18.9bp; lab overnight: 31 trades, mean -9.7bp.

## BTC_SUNDAY_REOPEN, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 6. Mean -36.09 bp, total -216 bp, t -0.9.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 6 trades, mean -36.09 bp, total -216 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 8.88 bp per trade. Expected total 53.3 bp, 2 sigma floor -609.5 bp.
* Alarms: none.
* Results by regime: exit stop: 2 trades, mean -160.0bp; exit time: 4 trades, mean +25.9bp; gamma na: 3 trades, mean +30.5bp; gamma pos: 3 trades, mean -102.7bp; weekend_move_pct -1.02: 1 trades, mean +35.2bp; weekend_move_pct 0.8: 1 trades, mean -160.0bp; weekend_move_pct 1.3: 1 trades, mean +57.2bp; weekend_move_pct 1.37: 1 trades, mean -160.0bp; weekend_move_pct 1.45: 1 trades, mean -1.0bp; weekend_move_pct 1.87: 1 trades, mean +12.0bp.

## tlt_monthend_lastday, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 15.18 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_rsi2, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 55.72 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_cumrsi, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 56.92 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_double7, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 63.97 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_chan_pairs_ewa_ewc, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 30.59 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## w41_overnight_tug_sector, stage TESTED since 2026-10-03
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.76 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Trades settled: 11. Mean 21.12 bp, total +232 bp, t 1.55.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 11 trades, mean 21.12 bp, total +232 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 5.37 bp per trade. Expected total 59.1 bp, 2 sigma floor -363.8 bp.
* Alarms: none.
* Results by regime: atr 329.5833333333333: 1 trades, mean -2.0bp; atr 330.75: 1 trades, mean +48.1bp; atr 347.05555555555554: 1 trades, mean +24.2bp; atr 367.1875000000006: 1 trades, mean -12.8bp; atr 383.11538461538515: 1 trades, mean +86.1bp; atr 461.2857142857148: 1 trades, mean -17.2bp; atr 493.5357142857148: 1 trades, mean -13.5bp; atr 499.7678571428577: 1 trades, mean +34.8bp; atr 512.0178571428577: 1 trades, mean +73.5bp; atr 596.8571428571431: 1 trades, mean -56.0bp; atr 609.5178571428571: 1 trades, mean +67.1bp; data yahoo_delayed: 9 trades, mean +20.7bp; exit 15:10 CT: 5 trades, mean +53.3bp; exit stop or trail: 6 trades, mean -5.7bp; gamma na: 11 trades, mean +21.1bp; net_usd_per_mnq -102.72: 1 trades, mean -17.2bp; net_usd_per_mnq -12.72: 1 trades, mean -2.0bp; net_usd_per_mnq -323.72: 1 trades, mean -56.0bp; net_usd_per_mnq -76.22: 1 trades, mean -12.8bp; net_usd_per_mnq -79.72: 1 trades, mean -13.5bp; net_usd_per_mnq 149.78: 1 trades, mean +24.2bp; net_usd_per_mnq 204.28: 1 trades, mean +34.8bp; net_usd_per_mnq 299.78: 1 trades, mean +48.1bp; net_usd_per_mnq 369.24: 1 trades, mean +67.1bp; net_usd_per_mnq 434.78: 1 trades, mean +73.5bp; net_usd_per_mnq 510.28: 1 trades, mean +86.1bp.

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
* Trades settled: 15. Mean -384.01 bp, total -5760 bp, t -1.61.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 15 trades, mean -384.01 bp, total -5760 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: accepted_et 2026-10-08T16:05:06-04:00: 1 trades, mean -31.9bp; accepted_et 2026-10-09T21:07:26-04:00: 1 trades, mean -545.9bp; accepted_et 2026-10-20T17:49:19-04:00: 1 trades, mean -111.5bp; accepted_et 2026-10-21T17:00:47-04:00: 1 trades, mean +14.2bp; accepted_et 2026-10-21T17:46:54-04:00: 1 trades, mean -1229.2bp; accepted_et 2026-10-21T19:24:01-04:00: 1 trades, mean -14.4bp; accepted_et 2026-10-26T17:34:49-04:00: 1 trades, mean -539.4bp; accepted_et 2026-10-27T16:33:05-04:00: 1 trades, mean +479.3bp; accepted_et 2026-10-27T17:21:12-04:00: 1 trades, mean -591.1bp; accepted_et 2026-10-27T19:47:37-04:00: 1 trades, mean +536.6bp; accepted_et 2026-10-27T19:50:49-04:00: 1 trades, mean -129.8bp; accepted_et 2026-10-28T16:24:40-04:00: 1 trades, mean -3308.0bp; accepted_et 2026-10-28T17:30:03-04:00: 1 trades, mean +226.9bp; accepted_et 2026-10-29T16:41:11-04:00: 1 trades, mean -197.6bp; accepted_et 2026-10-30T14:46:30-04:00: 1 trades, mean -318.2bp; accession 0000826675-26-000121: 1 trades, mean -111.5bp; accession 0000950142-26-002870: 1 trades, mean -591.1bp; accession 0001191473-26-000008: 1 trades, mean -14.4bp; accession 0001193125-26-428018: 1 trades, mean -1229.2bp; accession 0001193125-26-432207: 1 trades, mean -539.4bp; accession 0001193125-26-436418: 1 trades, mean +226.9bp; accession 0001201917-26-000004: 1 trades, mean -31.9bp; accession 0001213900-26-113031: 1 trades, mean -129.8bp; accession 0001219004-26-000004: 1 trades, mean -197.6bp; accession 0001253170-26-000014: 1 trades, mean +536.6bp; accession 0001398344-26-018110: 1 trades, mean -545.9bp; accession 0001398344-26-018542: 1 trades, mean +14.2bp; accession 0001614143-26-000006: 1 trades, mean -318.2bp; accession 0001628280-26-067616: 1 trades, mean +479.3bp; accession 0001628280-26-067906: 1 trades, mean -3308.0bp; adv_usd 112351885: 1 trades, mean -197.6bp; adv_usd 116646105: 1 trades, mean +226.9bp; adv_usd 12311964: 1 trades, mean -545.9bp; adv_usd 130243323: 1 trades, mean -591.1bp; adv_usd 22929602: 1 trades, mean +479.3bp; adv_usd 25773161: 1 trades, mean -1229.2bp; adv_usd 28377671: 1 trades, mean -14.4bp; adv_usd 58589102: 1 trades, mean -318.2bp; adv_usd 68405909: 1 trades, mean -31.9bp; adv_usd 73112194: 1 trades, mean -129.8bp; adv_usd 77548391: 1 trades, mean +536.6bp; adv_usd 7765574: 1 trades, mean +14.2bp; adv_usd 80213225: 1 trades, mean -3308.0bp; adv_usd 83200303: 1 trades, mean -539.4bp; adv_usd 92495628: 1 trades, mean -111.5bp; concurrent 1: 2 trades, mean -71.7bp; concurrent 2: 2 trades, mean -265.9bp; concurrent 3: 1 trades, mean -1229.2bp; concurrent 4: 1 trades, mean -14.4bp; concurrent 5: 2 trades, mean -30.0bp; concurrent 6: 2 trades, mean -1949.6bp; concurrent 7: 2 trades, mean +381.7bp; concurrent 8: 2 trades, mean -163.7bp; concurrent 9: 1 trades, mean -318.2bp; cost_side_bp 10.0: 15 trades, mean -384.0bp; entry_day 2026-10-12: 1 trades, mean -31.9bp; entry_day 2026-10-13: 1 trades, mean -545.9bp; entry_day 2026-10-22: 1 trades, mean -111.5bp; entry_day 2026-10-23: 3 trades, mean -409.8bp; entry_day 2026-10-28: 1 trades, mean -539.4bp; entry_day 2026-10-29: 4 trades, mean +73.7bp; entry_day 2026-10-30: 2 trades, mean -1540.6bp; entry_day 2026-11-02: 2 trades, mean -257.9bp; exit_day 2026-10-16: 1 trades, mean -31.9bp; exit_day 2026-10-19: 1 trades, mean -545.9bp; exit_day 2026-10-28: 1 trades, mean -111.5bp; exit_day 2026-10-29: 3 trades, mean -409.8bp; exit_day 2026-11-03: 1 trades, mean -539.4bp; exit_day 2026-11-04: 4 trades, mean +73.7bp; exit_day 2026-11-05: 2 trades, mean -1540.6bp; exit_day 2026-11-06: 2 trades, mean -257.9bp; gamma na: 15 trades, mean -384.0bp; issuer BREAD FINANCIAL HOLDINGS, INC.: 1 trades, mean -318.2bp; issuer Bluerock Private Real Estate Fund: 1 trades, mean -545.9bp; issuer CORNERSTONE TOTAL RETURN FUND INC: 1 trades, mean +14.2bp; issuer DYNEX CAPITAL INC: 1 trades, mean -111.5bp; issuer FB Financial Corp: 1 trades, mean -14.4bp; issuer Gentherm Inc: 1 trades, mean -539.4bp; issuer HEXCEL CORP /DE/: 1 trades, mean +226.9bp; issuer Liberty Energy Inc.: 1 trades, mean -3308.0bp; issuer MSC INDUSTRIAL DIRECT CO INC: 1 trades, mean -591.1bp; issuer PIMCO Dynamic Income Fund: 1 trades, mean -31.9bp; issuer Pinnacle Financial Partners, Inc.: 1 trades, mean -197.6bp; issuer Rapport Therapeutics, Inc.: 1 trades, mean -1229.2bp; issuer STEWART INFORMATION SERVICES CORP: 1 trades, mean +479.3bp; issuer Scholar Rock Holding Corp: 1 trades, mean +536.6bp; issuer Stride, Inc.: 1 trades, mean -129.8bp; issuer_cik 0000033934: 1 trades, mean +14.2bp; issuer_cik 0000094344: 1 trades, mean +479.3bp; issuer_cik 0000717605: 1 trades, mean +226.9bp; issuer_cik 0000826675: 1 trades, mean -111.5bp; issuer_cik 0000903129: 1 trades, mean -539.4bp; issuer_cik 0001003078: 1 trades, mean -591.1bp; issuer_cik 0001101215: 1 trades, mean -318.2bp; issuer_cik 0001157408: 1 trades, mean -129.8bp; issuer_cik 0001510599: 1 trades, mean -31.9bp; issuer_cik 0001551047: 1 trades, mean -545.9bp; issuer_cik 0001649749: 1 trades, mean -14.4bp; issuer_cik 0001694028: 1 trades, mean -3308.0bp; issuer_cik 0001727196: 1 trades, mean +536.6bp; issuer_cik 0002012593: 1 trades, mean -1229.2bp; issuer_cik 0002082866: 1 trades, mean -197.6bp; owners ['AKKARAJU SRINIVAS']: 1 trades, mean +536.6bp; owners ['Babcock Ken']: 1 trades, mean -3308.0bp; owners ['Bradshaw Joshua']: 1 trades, mean +14.2bp; owners ['EPPINGER FREDERICK H']: 1 trades, mean +479.3bp; owners ['FLATTUM DAVID C']: 1 trades, mean -31.9bp; owners ['Fawcett John J.']: 1 trades, mean -318.2bp; owners ['Haggart Dylan G.', 'Fivespan Partners, LP']: 1 trades, mean -129.8bp; owners ['INGRAM DAVID B']: 1 trades, mean -197.6bp; owners ['INGRAM ORRIN H II']: 1 trades, mean -14.4bp; owners ['Ignelzi Troy A.']: 1 trades, mean -1229.2bp; owners ['JACOBSON MITCHELL']: 1 trades, mean -591.1bp; owners ['KAMFAR RAMIN']: 1 trades, mean -545.9bp; owners ['KEATING NEAL J.']: 1 trades, mean +226.9bp; owners ['Popenoe Smriti Laxman']: 1 trades, mean -111.5bp; owners ['Presley William T.']: 1 trades, mean -539.4bp; penalty_cost_side_bp 23.0: 15 trades, mean -384.0bp; penalty_roundtrip_bp 46.0: 15 trades, mean -384.0bp; price 10.96: 1 trades, mean -111.5bp; price 101.71: 1 trades, mean -197.6bp; price 105.66: 1 trades, mean -318.2bp; price 118.38: 1 trades, mean -591.1bp; price 13.08: 1 trades, mean -545.9bp; price 14.33: 1 trades, mean -31.9bp; price 17.61: 1 trades, mean -3308.0bp; price 25.06: 1 trades, mean -1229.2bp; price 28.59: 1 trades, mean -539.4bp; price 42.49: 1 trades, mean +536.6bp; price 43.48: 1 trades, mean +479.3bp; price 5.96: 1 trades, mean +14.2bp; price 52.1: 1 trades, mean -14.4bp; price 78.01: 1 trades, mean +226.9bp; price 79.21: 1 trades, mean -129.8bp; purchase_usd 117600.0: 1 trades, mean +14.2bp; purchase_usd 11999922.3: 1 trades, mean +536.6bp; purchase_usd 12178122.0: 1 trades, mean -129.8bp; purchase_usd 123490.0: 1 trades, mean -318.2bp; purchase_usd 130000.0: 1 trades, mean -539.4bp; purchase_usd 133350.0: 1 trades, mean +479.3bp; purchase_usd 143550.0: 1 trades, mean -1229.2bp; purchase_usd 1537787.78: 1 trades, mean -14.4bp; purchase_usd 156560.0: 1 trades, mean -111.5bp; purchase_usd 223300.0: 1 trades, mean -3308.0bp; purchase_usd 242010.0: 1 trades, mean +226.9bp; purchase_usd 249508.26: 1 trades, mean -31.9bp; purchase_usd 28984169.74: 1 trades, mean -591.1bp; purchase_usd 8501526.6: 1 trades, mean -545.9bp; purchase_usd 991600.0: 1 trades, mean -197.6bp; signal_date 2026-10-09: 1 trades, mean -31.9bp; signal_date 2026-10-12: 1 trades, mean -545.9bp; signal_date 2026-10-21: 1 trades, mean -111.5bp; signal_date 2026-10-22: 3 trades, mean -409.8bp; signal_date 2026-10-27: 1 trades, mean -539.4bp; signal_date 2026-10-28: 4 trades, mean +73.7bp; signal_date 2026-10-29: 2 trades, mean -1540.6bp; signal_date 2026-10-30: 2 trades, mean -257.9bp; sleeve 0.05: 15 trades, mean -384.0bp; spec_sha256 798df554df966f92aa896d5dc63bfba0e8f8c02ea2447bb1111716ca36d88330: 15 trades, mean -384.0bp; title : 10 trades, mean -437.4bp; title Chief Executive Officer: 1 trades, mean +479.3bp; title Chief Financial Officer: 1 trades, mean -1229.2bp; title Co-CEO and President: 1 trades, mean -111.5bp; title President & CEO: 1 trades, mean -539.4bp; title Vice Chairman and President: 1 trades, mean +14.2bp.

## NQ_ORB15_2R, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 21. Mean -7.73 bp, total -162 bp, t -0.42.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 17 trades, mean 3.93 bp, total +67 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 4 trades, mean -57.26 bp, total -229 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: data yahoo_delayed: 21 trades, mean -7.7bp; exit flat: 10 trades, mean +19.3bp; exit stop: 10 trades, mean -50.7bp; exit target: 1 trades, mean +151.0bp; gamma na: 21 trades, mean -7.7bp; label RECONSTRUCTED: 4 trades, mean -57.3bp; net_r -0.0974: 1 trades, mean -6.4bp; net_r -0.1331: 1 trades, mean -7.0bp; net_r -0.4366: 1 trades, mean -25.5bp; net_r -0.5714: 1 trades, mean -31.9bp; net_r -0.7001: 1 trades, mean -108.3bp; net_r -1.002: 1 trades, mean -113.3bp; net_r -1.0032: 1 trades, mean -64.9bp; net_r -1.004: 1 trades, mean -51.2bp; net_r -1.0041: 1 trades, mean -51.7bp; net_r -1.0042: 1 trades, mean -48.1bp; net_r -1.0054: 1 trades, mean -38.2bp; net_r -1.0055: 1 trades, mean -38.9bp; net_r -1.0057: 1 trades, mean -34.4bp; net_r -1.0061: 1 trades, mean -34.0bp; net_r -1.0065: 1 trades, mean -31.8bp; net_r 0.237: 1 trades, mean +9.8bp; net_r 0.3418: 1 trades, mean +24.5bp; net_r 0.6188: 1 trades, mean +36.4bp; net_r 0.6962: 1 trades, mean +35.9bp; net_r 1.2277: 1 trades, mean +265.7bp; net_r 1.9973: 1 trades, mean +151.0bp; net_usd_per_mnq -144.72: 1 trades, mean -25.5bp; net_usd_per_mnq -189.72: 1 trades, mean -31.8bp; net_usd_per_mnq -197.72: 1 trades, mean -31.9bp; net_usd_per_mnq -202.22: 1 trades, mean -34.0bp; net_usd_per_mnq -214.22: 1 trades, mean -34.4bp; net_usd_per_mnq -223.72: 1 trades, mean -38.9bp; net_usd_per_mnq -225.22: 1 trades, mean -38.2bp; net_usd_per_mnq -294.72: 1 trades, mean -48.1bp; net_usd_per_mnq -297.72: 1 trades, mean -51.7bp; net_usd_per_mnq -302.72: 1 trades, mean -51.2bp; net_usd_per_mnq -385.22: 1 trades, mean -64.9bp; net_usd_per_mnq -39.22: 1 trades, mean -6.4bp; net_usd_per_mnq -40.72: 1 trades, mean -7.0bp; net_usd_per_mnq -619.72: 1 trades, mean -113.3bp; net_usd_per_mnq -625.22: 1 trades, mean -108.3bp; net_usd_per_mnq 145.28: 1 trades, mean +24.5bp; net_usd_per_mnq 1468.28: 1 trades, mean +265.7bp; net_usd_per_mnq 213.78: 1 trades, mean +36.4bp; net_usd_per_mnq 214.78: 1 trades, mean +35.9bp; net_usd_per_mnq 60.78: 1 trades, mean +9.8bp; net_usd_per_mnq 900.78: 1 trades, mean +151.0bp; net_usd_sized -144.72: 1 trades, mean -25.5bp; net_usd_sized -189.72: 1 trades, mean -31.8bp; net_usd_sized -197.72: 1 trades, mean -31.9bp; net_usd_sized -202.22: 1 trades, mean -34.0bp; net_usd_sized -214.22: 1 trades, mean -34.4bp; net_usd_sized -223.72: 1 trades, mean -38.9bp; net_usd_sized -225.22: 1 trades, mean -38.2bp; net_usd_sized -294.72: 1 trades, mean -48.1bp; net_usd_sized -297.72: 1 trades, mean -51.7bp; net_usd_sized -302.72: 1 trades, mean -51.2bp; net_usd_sized -385.22: 1 trades, mean -64.9bp; net_usd_sized -39.22: 1 trades, mean -6.4bp; net_usd_sized -40.72: 1 trades, mean -7.0bp; net_usd_sized -619.72: 1 trades, mean -113.3bp; net_usd_sized -625.22: 1 trades, mean -108.3bp; net_usd_sized 145.28: 1 trades, mean +24.5bp; net_usd_sized 1468.28: 1 trades, mean +265.7bp; net_usd_sized 213.78: 1 trades, mean +36.4bp; net_usd_sized 214.78: 1 trades, mean +35.9bp; net_usd_sized 60.78: 1 trades, mean +9.8bp; net_usd_sized 900.78: 1 trades, mean +151.0bp; r_pts 100.5: 1 trades, mean -34.0bp; r_pts 106.5: 1 trades, mean -34.4bp; r_pts 111.25: 1 trades, mean -38.9bp; r_pts 112.0: 1 trades, mean -38.2bp; r_pts 128.25: 1 trades, mean +9.8bp; r_pts 146.75: 1 trades, mean -48.1bp; r_pts 148.25: 1 trades, mean -51.7bp; r_pts 150.75: 1 trades, mean -51.2bp; r_pts 153.0: 1 trades, mean -7.0bp; r_pts 154.25: 1 trades, mean +35.9bp; r_pts 165.75: 1 trades, mean -25.5bp; r_pts 172.75: 1 trades, mean +36.4bp; r_pts 173.0: 1 trades, mean -31.9bp; r_pts 192.0: 1 trades, mean -64.9bp; r_pts 201.25: 1 trades, mean -6.4bp; r_pts 212.5: 1 trades, mean +24.5bp; r_pts 225.5: 1 trades, mean +151.0bp; r_pts 309.25: 1 trades, mean -113.3bp; r_pts 446.5: 1 trades, mean -108.3bp; r_pts 598.0: 1 trades, mean +265.7bp; r_pts 94.25: 1 trades, mean -31.8bp; size 1: 21 trades, mean -7.7bp.

## BTC_SHOCK_FOLLOW_24H, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 5. Mean 154.54 bp, total +773 bp, t 1.46.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 5 trades, mean 154.54 bp, total +773 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 5 trades, mean +154.5bp; label POST_HOC_LEAD: 5 trades, mean +154.5bp; shock_ret -0.0125: 1 trades, mean -205.0bp; shock_ret -0.01348: 1 trades, mean +399.7bp; shock_ret -0.01762: 1 trades, mean +331.3bp; shock_ret 0.01236: 1 trades, mean +97.2bp; shock_ret 0.01374: 1 trades, mean +149.4bp; sigma 0.003338: 1 trades, mean +399.7bp; sigma 0.003541: 1 trades, mean +149.4bp; sigma 0.003571: 1 trades, mean +331.3bp; sigma 0.003578: 1 trades, mean +97.2bp; sigma 0.003628: 1 trades, mean -205.0bp; window BTC_SHOCK_FOLLOW_24H|20261012T22Z: 1 trades, mean +97.2bp; window BTC_SHOCK_FOLLOW_24H|20261014T22Z: 1 trades, mean -205.0bp; window BTC_SHOCK_FOLLOW_24H|20261019T22Z: 1 trades, mean +149.4bp; window BTC_SHOCK_FOLLOW_24H|20261028T23Z: 1 trades, mean +399.7bp; window BTC_SHOCK_FOLLOW_24H|20261104T23Z: 1 trades, mean +331.3bp.

## IBS_MULTI, stage PAPER since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 7. Mean 103.86 bp, total +727 bp, t 6.35.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 7 trades, mean 103.86 bp, total +727 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 7 trades, mean +103.9bp; ibs 0.04: 1 trades, mean +106.5bp; ibs 0.041: 1 trades, mean +183.1bp; ibs 0.08: 1 trades, mean +47.4bp; ibs 0.116: 1 trades, mean +75.3bp; ibs 0.178: 1 trades, mean +96.5bp; ibs 0.181: 1 trades, mean +88.5bp; ibs 0.248: 1 trades, mean +129.7bp; r2 3.02: 1 trades, mean +129.7bp; r2 3.27: 1 trades, mean +88.5bp; r2 4.36: 1 trades, mean +96.5bp; r2 5.14: 1 trades, mean +75.3bp; r2 5.36: 1 trades, mean +106.5bp; r2 5.62: 1 trades, mean +47.4bp; r2 6.55: 1 trades, mean +183.1bp; share 0.07891: 1 trades, mean +106.5bp; share 0.08194: 1 trades, mean +75.3bp; share 0.10119: 1 trades, mean +96.5bp; share 0.10201: 1 trades, mean +88.5bp; share 0.11111: 3 trades, mean +120.1bp; signal_date 2026-10-14: 4 trades, mean +97.5bp; signal_date 2026-11-02: 3 trades, mean +112.3bp; vol20 0.00712: 1 trades, mean +183.1bp; vol20 0.00761: 1 trades, mean +47.4bp; vol20 0.008: 1 trades, mean +129.7bp; vol20 0.01089: 1 trades, mean +88.5bp; vol20 0.01098: 1 trades, mean +96.5bp; vol20 0.01356: 1 trades, mean +75.3bp; vol20 0.01408: 1 trades, mean +106.5bp.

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
* Backtest mean 26.66 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## NOISE_STOP05, stage WATCH since 2026-10-15
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 19. Mean 11.69 bp, total +222 bp, t 0.72.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 19 trades, mean 11.69 bp, total +222 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: band_width 104.1339: 1 trades, mean -18.3bp; band_width 105.9141: 1 trades, mean +31.8bp; band_width 106.4761: 1 trades, mean -19.0bp; band_width 107.2888: 1 trades, mean -41.7bp; band_width 107.4132: 1 trades, mean -42.8bp; band_width 108.1138: 1 trades, mean -22.8bp; band_width 110.2217: 1 trades, mean +166.3bp; band_width 114.0462: 1 trades, mean -21.8bp; band_width 135.2646: 1 trades, mean -26.5bp; band_width 135.6: 1 trades, mean -28.5bp; band_width 138.5399: 1 trades, mean +26.4bp; band_width 146.7274: 1 trades, mean -13.8bp; band_width 152.9925: 1 trades, mean -6.8bp; band_width 172.5781: 1 trades, mean +20.2bp; band_width 178.4768: 1 trades, mean -30.1bp; band_width 224.0947: 1 trades, mean +1.4bp; band_width 230.1191: 1 trades, mean +31.4bp; band_width 76.751: 1 trades, mean -14.4bp; band_width 76.887: 1 trades, mean +231.1bp; c30_day_net_pts -126.61: 1 trades, mean -42.8bp; c30_day_net_pts -178.58: 3 trades, mean -16.9bp; c30_day_net_pts -180.86: 1 trades, mean -22.8bp; c30_day_net_pts -32.11: 1 trades, mean -21.8bp; c30_day_net_pts -48.72: 2 trades, mean -10.7bp; c30_day_net_pts -69.11: 1 trades, mean -28.5bp; c30_day_net_pts -72.22: 2 trades, mean +6.2bp; c30_day_net_pts -95.11: 1 trades, mean -26.5bp; c30_day_net_pts 471.89: 3 trades, mean +44.5bp; c30_day_net_pts 636.39: 1 trades, mean +231.1bp; c30_day_net_pts 82.53: 2 trades, mean +13.9bp; c30_day_net_pts 93.39: 1 trades, mean +31.8bp; data lse_vault_v1: 18 trades, mean +10.6bp; data yahoo_delayed: 1 trades, mean +31.8bp; exit stop: 10 trades, mean -26.6bp; exit time: 6 trades, mean +80.4bp; exit trail: 3 trades, mean +1.9bp; gamma na: 19 trades, mean +11.7bp; label POST_HOC_LEAD: 19 trades, mean +11.7bp; net_pts -119.61: 1 trades, mean -41.7bp; net_pts -127.86: 1 trades, mean -42.8bp; net_pts -20.36: 1 trades, mean -6.8bp; net_pts -41.36: 1 trades, mean -13.8bp; net_pts -43.11: 1 trades, mean -14.4bp; net_pts -54.61: 1 trades, mean -18.3bp; net_pts -54.86: 1 trades, mean -19.0bp; net_pts -62.36: 1 trades, mean -22.8bp; net_pts -63.86: 1 trades, mean -21.8bp; net_pts -79.36: 1 trades, mean -26.5bp; net_pts -81.11: 1 trades, mean -28.5bp; net_pts -90.61: 1 trades, mean -30.1bp; net_pts 4.14: 1 trades, mean +1.4bp; net_pts 496.64: 1 trades, mean +166.3bp; net_pts 57.89: 1 trades, mean +20.2bp; net_pts 636.39: 1 trades, mean +231.1bp; net_pts 78.39: 1 trades, mean +26.4bp; net_pts 88.64: 1 trades, mean +31.4bp; net_pts 93.39: 1 trades, mean +31.8bp; unit bp: 19 trades, mean +11.7bp; version H2: 19 trades, mean +11.7bp.

## Evidence counts
* Forward (settled intents and verified captures): 169 trades. Reconstructed after the fact (not forward evidence): 233 trades.
* Intents written by the genie: 141 (110 priced, 31 waiting for their entry or exit session).

## Haircut score, family wise counts and adjusted tests

Haircut score: The haircut score is a heuristic from the t statistic (the normal CDF of half the clustered t). It is not a calibrated probability that a selected strategy is real and it ignores how many variants were tried.

Variants tried in the ledger: 77 ids, 422 runs, 21 passed the harness gate. Adjusted test: Holm p at most 0.05 and deflated Sharpe at least 0.95.

| family | variants tried | runs | passed the gate | pass the adjusted test too |
|---|---|---|---|---|
| Connors rules | 3 | 24 | 3 | 3 |
| calendar and seasonal | 9 | 66 | 5 | 4 |
| crypto | 2 | 14 | 1 | 1 |
| event and earnings | 7 | 57 | 1 | 1 |
| intraday lab (NQ, ES, overnight ETFs) | 18 | 72 | 5 | 1 |
| other | 20 | 43 | 0 | 0 |
| overnight and dips | 4 | 33 | 4 | 4 |
| pairs | 2 | 16 | 1 | 1 |
| trend and momentum | 8 | 67 | 0 | 0 |
| volatility and gamma | 4 | 30 | 1 | 1 |
| QQQ 0DTE far OTM buys (outputs/robust/r14_100x.md), reported only | 264 | n/a | 0 | 0 |
| earnings wings (outputs/robust/r14_100x.md), reported only | 66 | n/a | 0 | 0 |
| chart breakouts (outputs/robust/breakouts.md), reported only | 232 | n/a | 3 | 1 |

| id | family | n | t | haircut score | Holm p | deflated Sharpe | gate | adjusted test |
|---|---|---|---|---|---|---|---|---|
| bk_connors_cumrsi | Connors rules | 417 | 5.20 | 0.995 | 0.000 | 1.00 | passed | passes |
| bk_connors_double7 | Connors rules | 520 | 4.67 | 0.990 | 0.000 | 1.00 | passed | passes |
| bk_connors_rsi2 | Connors rules | 415 | 5.55 | 0.997 | 0.000 | 1.00 | passed | passes |
| TOM_HOLD5_v1 | calendar and seasonal | 405 | 3.48 | 0.959 | 0.002 | 0.97 | passed | passes |
| g_turn_of_month | calendar and seasonal | 303 | 3.97 | 0.976 | 0.000 | 0.99 | passed | passes |
| monday_rebound_qqq | calendar and seasonal | 341 | 3.49 | 0.960 | 0.002 | 0.97 | passed | passes |
| tlt_monthend_lastday | calendar and seasonal | 285 | 3.01 | 0.934 | 0.006 | 0.93 | passed | FLAGGED FOR REVIEW |
| tom_spy | calendar and seasonal | 298 | 4.06 | 0.979 | 0.000 | 0.99 | passed | passes |
| w42_btc_10d_extreme | crypto | 1458 | 2.92 | 0.928 | 0.004 | 0.99 | passed | passes |
| g_earnings_gap_cont | event and earnings | 1390 | 3.45 | 0.958 | 0.002 | 0.98 | passed | passes |
| lab:ES_QUIET_ORB_NQ | intraday lab (NQ, ES, overnight ETFs) | 406 | 2.11 | 0.854 | 0.244 | 0.60 | passed | FLAGGED FOR REVIEW |
| lab:NOISE_BAND_NQ | intraday lab (NQ, ES, overnight ETFs) | 1894 | 3.26 | 0.948 | 0.009 | 0.92 | passed | FLAGGED FOR REVIEW |
| lab:ORB_LONG_1R_NQ | intraday lab (NQ, ES, overnight ETFs) | 1546 | 2.39 | 0.884 | 0.126 | 0.70 | passed | FLAGGED FOR REVIEW |
| lab:OVERNIGHT_QQQ | intraday lab (NQ, ES, overnight ETFs) | 6935 | 3.52 | 0.961 | 0.004 | 0.95 | passed | passes |
| lab:OVERNIGHT_SPY | intraday lab (NQ, ES, overnight ETFs) | 8477 | 2.96 | 0.931 | 0.025 | 0.87 | passed | FLAGGED FOR REVIEW |
| g_iwm_overnight_dip | overnight and dips | 1222 | 3.16 | 0.943 | 0.001 | 0.98 | passed | passes |
| g_spy_overnight_dip | overnight and dips | 1277 | 3.81 | 0.972 | 0.000 | 1.00 | passed | passes |
| overnight_dip_spy | overnight and dips | 1186 | 4.71 | 0.991 | 0.000 | 1.00 | passed | passes |
| w41_overnight_tug_sector | overnight and dips | 20217 | 4.24 | 0.983 | 0.000 | 1.00 | passed | passes |
| bk_chan_pairs_ewa_ewc | pairs | 472 | 4.37 | 0.986 | 0.000 | 1.00 | passed | passes |
| w42_audjpy_vix_gate | volatility and gamma | 2317 | 2.78 | 0.918 | 0.008 | 0.96 | passed | passes |

Flagged for review (passed the gate, fail the adjusted test, no automatic demotion): lab:ES_QUIET_ORB_NQ, lab:NOISE_BAND_NQ, lab:ORB_LONG_1R_NQ, lab:OVERNIGHT_SPY, tlt_monthend_lastday.

## Promotions and demotions this week
* OVERNIGHT_SPY: TESTED to PAPER on 2026-11-05 because test passed; 30 settled trades (0 replay, 0 forward), mean +0.7bp, cumulative +21bp above the floor -669bp

## Summary
40 edges are on the ladder: 9 at PAPER, 1 at OFF, 14 at WATCH, 16 at TESTED. 1516 paper trades have settled in total. The best average so far is BTC_DROP10_BOUNCE at +1232.5 bp a trade. No edge is below its floor. 1 stage changes this week. Nothing here is live: promotion to small live is Rajiv's decision only.
