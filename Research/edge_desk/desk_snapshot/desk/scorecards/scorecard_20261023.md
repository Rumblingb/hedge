# Living algo scorecard, Fri 23 Oct 2026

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
* Trades settled: 20. Mean 88.02 bp, total +1760 bp, t 3.21.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 2 trades, mean 55.11 bp, total +110 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean 51.78 bp, total +104 bp. Replay rows (walk forward replay of history, not counted for small live): 16 trades, mean 96.66 bp, total +1547 bp.
* Test gate: passed.
* Backtest mean 24.9 bp per trade. Expected total 498.0 bp, 2 sigma floor -1349.9 bp.
* Alarms: none.
* Results by regime: gamma na: 4 trades, mean +53.4bp; gamma neg: 12 trades, mean +120.7bp; gamma pos: 4 trades, mean +24.6bp; rates_shock no: 16 trades, mean +96.7bp; rates_shock yes: 4 trades, mean +53.4bp; term 0.9_to_1.0: 7 trades, mean +158.9bp; term above_1.0: 4 trades, mean +67.5bp; term below_0.9: 9 trades, mean +42.0bp; trend bear: 2 trades, mean +129.1bp; trend bull: 18 trades, mean +83.5bp; vol calm: 2 trades, mean +28.0bp; vol high: 5 trades, mean +76.0bp; vol normal: 13 trades, mean +101.9bp.

## BTC_TREND, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 104. Mean 0.87 bp, total +90 bp, t 0.04.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 16 trades, mean -18.13 bp, total -290 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 21 trades, mean -37.25 bp, total -782 bp. Replay rows (walk forward replay of history, not counted for small live): 67 trades, mean 17.36 bp, total +1163 bp.
* Test gate: passed.
* Backtest mean 39.5 bp per trade. Expected total 4108.0 bp, 2 sigma floor -4109.6 bp.
* Alarms: none.
* Results by regime: gamma na: 27 trades, mean -21.4bp; gamma neg: 20 trades, mean +85.6bp; gamma pos: 57 trades, mean -18.3bp; rates_shock no: 67 trades, mean +17.4bp; rates_shock yes: 37 trades, mean -29.0bp; term 0.9_to_1.0: 3 trades, mean -285.5bp; term below_0.9: 101 trades, mean +9.4bp; trend bull: 104 trades, mean +0.9bp; vol calm: 9 trades, mean +159.6bp; vol normal: 95 trades, mean -14.2bp.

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
* Trades settled: 7. Mean 113.13 bp, total +792 bp, t 4.11.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean -19.44 bp, total -19 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean 118.6 bp, total +119 bp. Replay rows (walk forward replay of history, not counted for small live): 5 trades, mean 138.56 bp, total +693 bp.
* Test gate: not passed.
* Backtest mean 36.85 bp per trade. Expected total 257.9 bp, 2 sigma floor -882.6 bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean +49.6bp; gamma neg: 4 trades, mean +134.7bp; gamma pos: 1 trades, mean +154.2bp; rates_shock no: 5 trades, mean +138.6bp; rates_shock yes: 2 trades, mean +49.6bp; term 0.9_to_1.0: 3 trades, mean +165.8bp; term above_1.0: 2 trades, mean +97.6bp; term below_0.9: 2 trades, mean +49.6bp; trend bull: 7 trades, mean +113.1bp; vol high: 2 trades, mean +97.6bp; vol normal: 5 trades, mean +119.3bp.

## MONDAY_PM_REBOUND, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 3. Mean 90.77 bp, total +272 bp, t 3.3.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean 137.11 bp, total +137 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean 67.61 bp, total +135 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 63 bp per trade. Expected total 189 bp, 2 sigma floor -503.8 bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean +115.2bp; gamma pos: 1 trades, mean +42.0bp; rates_shock yes: 3 trades, mean +90.8bp; term below_0.9: 3 trades, mean +90.8bp; trend bull: 3 trades, mean +90.8bp; vol normal: 3 trades, mean +90.8bp.

## ODTE_QQQ, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: UNVERIFIED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## FUT_TREND, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 456. Mean 3.27 bp, total +1490 bp, t 0.21.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 24 trades, mean -40.4 bp, total -970 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 32 trades, mean -17.16 bp, total -549 bp. Replay rows (walk forward replay of history, not counted for small live): 400 trades, mean 7.52 bp, total +3009 bp.
* Test gate: not passed.
* Backtest mean 4.48 bp per trade. Expected total 2042.9 bp, 2 sigma floor -9291.9 bp.
* Alarms: none.
* Results by regime: gamma na: 32 trades, mean -54.1bp; gamma neg: 192 trades, mean -10.3bp; gamma pos: 232 trades, mean +22.4bp; rates_shock no: 400 trades, mean +7.5bp; rates_shock yes: 56 trades, mean -27.1bp; term 0.9_to_1.0: 112 trades, mean -37.4bp; term above_1.0: 24 trades, mean -62.0bp; term below_0.9: 320 trades, mean +22.4bp; trend bear: 16 trades, mean -49.0bp; trend bull: 440 trades, mean +5.2bp; vol calm: 80 trades, mean +33.3bp; vol high: 32 trades, mean -93.5bp; vol normal: 344 trades, mean +5.3bp.

## SPY_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 48. Mean 13.3 bp, total +638 bp, t 1.53.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 48 trades, mean 13.3 bp, total +638 bp.
* Test gate: passed.
* Backtest mean 6.1 bp per trade. Expected total 292.8 bp, 2 sigma floor -585.1 bp.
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
* Trades settled: 267. Mean -1.84 bp, total -491 bp, t -0.18.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 12 trades, mean -1.82 bp, total -22 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 17 trades, mean 2.79 bp, total +47 bp. Replay rows (walk forward replay of history, not counted for small live): 238 trades, mean -2.17 bp, total -517 bp.
* Test gate: not passed.
* Backtest mean 11.25 bp per trade. Expected total 3003.8 bp, 2 sigma floor -6452.6 bp.
* Alarms: none.
* Results by regime: gamma na: 20 trades, mean -23.9bp; gamma neg: 118 trades, mean -9.2bp; gamma pos: 129 trades, mean +8.3bp; rates_shock no: 238 trades, mean -2.2bp; rates_shock yes: 29 trades, mean +0.9bp; term 0.9_to_1.0: 62 trades, mean +10.1bp; term below_0.9: 205 trades, mean -5.4bp; trend bear: 6 trades, mean -22.1bp; trend bull: 261 trades, mean -1.4bp; vol calm: 27 trades, mean -3.8bp; vol high: 5 trades, mean +92.9bp; vol normal: 235 trades, mean -3.6bp.

## OPEX_WED, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 13. Mean -20.99 bp, total -273 bp, t -0.95.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 13 trades, mean -20.99 bp, total -273 bp.
* Test gate: not passed.
* Backtest mean -7.97 bp per trade. Expected total -103.6 bp, 2 sigma floor -965.5 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -110.1bp; gamma neg: 7 trades, mean -19.2bp; gamma pos: 5 trades, mean -5.6bp; rates_shock no: 13 trades, mean -21.0bp; term 0.9_to_1.0: 3 trades, mean -16.9bp; term above_1.0: 1 trades, mean +36.6bp; term below_0.9: 9 trades, mean -28.8bp; trend bull: 13 trades, mean -21.0bp; vol normal: 13 trades, mean -21.0bp.

## TURN_OF_MONTH, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 13. Mean 55.97 bp, total +728 bp, t 1.94.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean 69.19 bp, total +69 bp. Replay rows (walk forward replay of history, not counted for small live): 12 trades, mean 54.87 bp, total +658 bp.
* Test gate: passed.
* Backtest mean 36.57 bp per trade. Expected total 475.4 bp, 2 sigma floor -683.9 bp.
* Alarms: none.
* Results by regime: gamma neg: 5 trades, mean +64.5bp; gamma pos: 8 trades, mean +50.7bp; rates_shock no: 12 trades, mean +54.9bp; rates_shock yes: 1 trades, mean +69.2bp; term 0.9_to_1.0: 1 trades, mean -14.5bp; term below_0.9: 12 trades, mean +61.8bp; trend bull: 13 trades, mean +56.0bp; vol calm: 2 trades, mean +110.4bp; vol normal: 11 trades, mean +46.1bp.

## MOM_12_1, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 132. Mean 245.89 bp, total +32458 bp, t 1.69.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 132 trades, mean 245.89 bp, total +32458 bp.
* Test gate: not passed.
* Backtest mean 50 bp per trade. Expected total 6600 bp, 2 sigma floor -11782.6 bp.
* Alarms: none.
* Results by regime: gamma neg: 60 trades, mean -412.6bp; gamma pos: 72 trades, mean +794.6bp; rates_shock no: 132 trades, mean +245.9bp; term 0.9_to_1.0: 12 trades, mean -1043.5bp; term below_0.9: 120 trades, mean +374.8bp; trend bull: 132 trades, mean +245.9bp; vol calm: 24 trades, mean +1040.6bp; vol normal: 108 trades, mean +69.3bp.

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
* Trades settled: 15. Mean 6.64 bp, total +100 bp, t 0.58.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 15 trades, mean 6.64 bp, total +100 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.29 bp per trade. Expected total 49.4 bp, 2 sigma floor -391.4 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 7 trades, mean +26.5bp; gamma na: 9 trades, mean +19.2bp; gamma pos: 6 trades, mean -12.1bp; lab intraday: 15 trades, mean +6.6bp; trades 1: 15 trades, mean +6.6bp.

## ES_QUIET_ORB_ES, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 3. Mean -12.76 bp, total -38 bp, t -1.44.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 3 trades, mean -12.76 bp, total -38 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 4.85 bp per trade. Expected total 14.5 bp, 2 sigma floor -184.9 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 2 trades, mean -5.1bp; gamma na: 3 trades, mean -12.8bp; lab intraday: 3 trades, mean -12.8bp; trades 1: 3 trades, mean -12.8bp.

## ES_QUIET_ORB_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 4. Mean 6.48 bp, total +26 bp, t 0.39.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 4 trades, mean 6.48 bp, total +26 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 9.18 bp per trade. Expected total 36.7 bp, 2 sigma floor -319.2 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 2 trades, mean +13.4bp; gamma na: 3 trades, mean +21.9bp; gamma pos: 1 trades, mean -39.6bp; lab intraday: 4 trades, mean +6.5bp; trades 1: 4 trades, mean +6.5bp.

## OVERNIGHT_SPY, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 21. Mean -2.16 bp, total -45 bp, t -0.24.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 21 trades, mean -2.16 bp, total -45 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 2.02 bp per trade. Expected total 42.4 bp, 2 sigma floor -568.3 bp.
* Alarms: none.
* Results by regime: gamma na: 12 trades, mean -13.7bp; gamma pos: 9 trades, mean +13.2bp; lab overnight: 21 trades, mean -2.2bp.

## OVERNIGHT_QQQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 21. Mean -11.04 bp, total -232 bp, t -0.64.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 21 trades, mean -11.04 bp, total -232 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.57 bp per trade. Expected total 75.0 bp, 2 sigma floor -749.2 bp.
* Alarms: none.
* Results by regime: gamma na: 12 trades, mean -33.5bp; gamma pos: 9 trades, mean +18.9bp; lab overnight: 21 trades, mean -11.0bp.

## BTC_SUNDAY_REOPEN, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 4. Mean -77.24 bp, total -309 bp, t -1.61.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 4 trades, mean -77.24 bp, total -309 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 8.88 bp per trade. Expected total 35.5 bp, 2 sigma floor -505.6 bp.
* Alarms: none.
* Results by regime: exit stop: 2 trades, mean -160.0bp; exit time: 2 trades, mean +5.5bp; gamma na: 1 trades, mean -1.0bp; gamma pos: 3 trades, mean -102.7bp; weekend_move_pct 0.8: 1 trades, mean -160.0bp; weekend_move_pct 1.37: 1 trades, mean -160.0bp; weekend_move_pct 1.45: 1 trades, mean -1.0bp; weekend_move_pct 1.87: 1 trades, mean +12.0bp.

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
* Backtest mean 55.03 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_cumrsi, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 56.42 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_double7, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 63.75 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_chan_pairs_ewa_ewc, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 30.87 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Trades settled: 6. Mean 21.07 bp, total +126 bp, t 1.28.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 6 trades, mean 21.07 bp, total +126 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 5.37 bp per trade. Expected total 32.2 bp, 2 sigma floor -280.1 bp.
* Alarms: none.
* Results by regime: atr 329.5833333333333: 1 trades, mean -2.0bp; atr 330.75: 1 trades, mean +48.1bp; atr 347.05555555555554: 1 trades, mean +24.2bp; atr 367.1875000000006: 1 trades, mean -12.8bp; atr 383.11538461538515: 1 trades, mean +86.1bp; atr 461.2857142857148: 1 trades, mean -17.2bp; data yahoo_delayed: 4 trades, mean +20.1bp; exit 15:10 CT: 3 trades, mean +52.8bp; exit stop or trail: 3 trades, mean -10.7bp; gamma na: 6 trades, mean +21.1bp; net_usd_per_mnq -102.72: 1 trades, mean -17.2bp; net_usd_per_mnq -12.72: 1 trades, mean -2.0bp; net_usd_per_mnq -76.22: 1 trades, mean -12.8bp; net_usd_per_mnq 149.78: 1 trades, mean +24.2bp; net_usd_per_mnq 299.78: 1 trades, mean +48.1bp; net_usd_per_mnq 510.28: 1 trades, mean +86.1bp.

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
* Trades settled: 2. Mean -288.91 bp, total -578 bp, t -1.12.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 2 trades, mean -288.91 bp, total -578 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: accepted_et 2026-10-08T16:05:06-04:00: 1 trades, mean -31.9bp; accepted_et 2026-10-09T21:07:26-04:00: 1 trades, mean -545.9bp; accession 0001201917-26-000004: 1 trades, mean -31.9bp; accession 0001398344-26-018110: 1 trades, mean -545.9bp; adv_usd 12311964: 1 trades, mean -545.9bp; adv_usd 68405909: 1 trades, mean -31.9bp; concurrent 1: 1 trades, mean -31.9bp; concurrent 2: 1 trades, mean -545.9bp; cost_side_bp 10.0: 2 trades, mean -288.9bp; entry_day 2026-10-12: 1 trades, mean -31.9bp; entry_day 2026-10-13: 1 trades, mean -545.9bp; exit_day 2026-10-16: 1 trades, mean -31.9bp; exit_day 2026-10-19: 1 trades, mean -545.9bp; gamma na: 2 trades, mean -288.9bp; issuer Bluerock Private Real Estate Fund: 1 trades, mean -545.9bp; issuer PIMCO Dynamic Income Fund: 1 trades, mean -31.9bp; issuer_cik 0001510599: 1 trades, mean -31.9bp; issuer_cik 0001551047: 1 trades, mean -545.9bp; owners ['FLATTUM DAVID C']: 1 trades, mean -31.9bp; owners ['KAMFAR RAMIN']: 1 trades, mean -545.9bp; penalty_cost_side_bp 23.0: 2 trades, mean -288.9bp; penalty_roundtrip_bp 46.0: 2 trades, mean -288.9bp; price 13.08: 1 trades, mean -545.9bp; price 14.33: 1 trades, mean -31.9bp; purchase_usd 249508.26: 1 trades, mean -31.9bp; purchase_usd 8501526.6: 1 trades, mean -545.9bp; signal_date 2026-10-09: 1 trades, mean -31.9bp; signal_date 2026-10-12: 1 trades, mean -545.9bp; sleeve 0.05: 2 trades, mean -288.9bp; spec_sha256 798df554df966f92aa896d5dc63bfba0e8f8c02ea2447bb1111716ca36d88330: 2 trades, mean -288.9bp; title : 2 trades, mean -288.9bp.

## NQ_ORB15_2R, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 12. Mean -3.64 bp, total -44 bp, t -0.22.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 9 trades, mean 8.56 bp, total +77 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 3 trades, mean -40.23 bp, total -121 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: data yahoo_delayed: 12 trades, mean -3.6bp; exit flat: 6 trades, mean +4.2bp; exit stop: 5 trades, mean -43.9bp; exit target: 1 trades, mean +151.0bp; gamma na: 12 trades, mean -3.6bp; label RECONSTRUCTED: 3 trades, mean -40.2bp; net_r -0.0974: 1 trades, mean -6.4bp; net_r -0.1331: 1 trades, mean -7.0bp; net_r -0.5714: 1 trades, mean -31.9bp; net_r -1.0032: 1 trades, mean -64.9bp; net_r -1.0042: 1 trades, mean -48.1bp; net_r -1.0054: 1 trades, mean -38.2bp; net_r -1.0057: 1 trades, mean -34.4bp; net_r -1.0061: 1 trades, mean -34.0bp; net_r 0.237: 1 trades, mean +9.8bp; net_r 0.3418: 1 trades, mean +24.5bp; net_r 0.6962: 1 trades, mean +35.9bp; net_r 1.9973: 1 trades, mean +151.0bp; net_usd_per_mnq -197.72: 1 trades, mean -31.9bp; net_usd_per_mnq -202.22: 1 trades, mean -34.0bp; net_usd_per_mnq -214.22: 1 trades, mean -34.4bp; net_usd_per_mnq -225.22: 1 trades, mean -38.2bp; net_usd_per_mnq -294.72: 1 trades, mean -48.1bp; net_usd_per_mnq -385.22: 1 trades, mean -64.9bp; net_usd_per_mnq -39.22: 1 trades, mean -6.4bp; net_usd_per_mnq -40.72: 1 trades, mean -7.0bp; net_usd_per_mnq 145.28: 1 trades, mean +24.5bp; net_usd_per_mnq 214.78: 1 trades, mean +35.9bp; net_usd_per_mnq 60.78: 1 trades, mean +9.8bp; net_usd_per_mnq 900.78: 1 trades, mean +151.0bp; net_usd_sized -197.72: 1 trades, mean -31.9bp; net_usd_sized -202.22: 1 trades, mean -34.0bp; net_usd_sized -214.22: 1 trades, mean -34.4bp; net_usd_sized -225.22: 1 trades, mean -38.2bp; net_usd_sized -294.72: 1 trades, mean -48.1bp; net_usd_sized -385.22: 1 trades, mean -64.9bp; net_usd_sized -39.22: 1 trades, mean -6.4bp; net_usd_sized -40.72: 1 trades, mean -7.0bp; net_usd_sized 145.28: 1 trades, mean +24.5bp; net_usd_sized 214.78: 1 trades, mean +35.9bp; net_usd_sized 60.78: 1 trades, mean +9.8bp; net_usd_sized 900.78: 1 trades, mean +151.0bp; r_pts 100.5: 1 trades, mean -34.0bp; r_pts 106.5: 1 trades, mean -34.4bp; r_pts 112.0: 1 trades, mean -38.2bp; r_pts 128.25: 1 trades, mean +9.8bp; r_pts 146.75: 1 trades, mean -48.1bp; r_pts 153.0: 1 trades, mean -7.0bp; r_pts 154.25: 1 trades, mean +35.9bp; r_pts 173.0: 1 trades, mean -31.9bp; r_pts 192.0: 1 trades, mean -64.9bp; r_pts 201.25: 1 trades, mean -6.4bp; r_pts 212.5: 1 trades, mean +24.5bp; r_pts 225.5: 1 trades, mean +151.0bp; size 1: 12 trades, mean -3.6bp.

## BTC_SHOCK_FOLLOW_24H, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 3. Mean 13.89 bp, total +42 bp, t 0.13.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 3 trades, mean 13.89 bp, total +42 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 3 trades, mean +13.9bp; label POST_HOC_LEAD: 3 trades, mean +13.9bp; shock_ret -0.0125: 1 trades, mean -205.0bp; shock_ret 0.01236: 1 trades, mean +97.2bp; shock_ret 0.01374: 1 trades, mean +149.4bp; sigma 0.003541: 1 trades, mean +149.4bp; sigma 0.003578: 1 trades, mean +97.2bp; sigma 0.003628: 1 trades, mean -205.0bp; window BTC_SHOCK_FOLLOW_24H|20261012T22Z: 1 trades, mean +97.2bp; window BTC_SHOCK_FOLLOW_24H|20261014T22Z: 1 trades, mean -205.0bp; window BTC_SHOCK_FOLLOW_24H|20261019T22Z: 1 trades, mean +149.4bp.

## IBS_MULTI, stage PAPER since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 4. Mean 97.53 bp, total +390 bp, t 8.41.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 4 trades, mean 97.53 bp, total +390 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 4 trades, mean +97.5bp; ibs 0.116: 1 trades, mean +75.3bp; ibs 0.178: 1 trades, mean +96.5bp; ibs 0.181: 1 trades, mean +88.5bp; ibs 0.248: 1 trades, mean +129.7bp; r2 3.02: 1 trades, mean +129.7bp; r2 3.27: 1 trades, mean +88.5bp; r2 4.36: 1 trades, mean +96.5bp; r2 5.14: 1 trades, mean +75.3bp; share 0.08194: 1 trades, mean +75.3bp; share 0.10119: 1 trades, mean +96.5bp; share 0.10201: 1 trades, mean +88.5bp; share 0.11111: 1 trades, mean +129.7bp; signal_date 2026-10-14: 4 trades, mean +97.5bp; vol20 0.008: 1 trades, mean +129.7bp; vol20 0.01089: 1 trades, mean +88.5bp; vol20 0.01098: 1 trades, mean +96.5bp; vol20 0.01356: 1 trades, mean +75.3bp.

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
* Backtest mean 27.24 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## NOISE_STOP05, stage WATCH since 2026-10-15
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 9. Mean -0.91 bp, total -8 bp, t -0.04.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 9 trades, mean -0.91 bp, total -8 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: band_width 104.1339: 1 trades, mean -18.3bp; band_width 107.4132: 1 trades, mean -42.8bp; band_width 110.2217: 1 trades, mean +166.3bp; band_width 114.0462: 1 trades, mean -21.8bp; band_width 135.2646: 1 trades, mean -26.5bp; band_width 146.7274: 1 trades, mean -13.8bp; band_width 152.9925: 1 trades, mean -6.8bp; band_width 178.4768: 1 trades, mean -30.1bp; band_width 76.751: 1 trades, mean -14.4bp; c30_day_net_pts -126.61: 1 trades, mean -42.8bp; c30_day_net_pts -178.58: 3 trades, mean -16.9bp; c30_day_net_pts -32.11: 1 trades, mean -21.8bp; c30_day_net_pts -95.11: 1 trades, mean -26.5bp; c30_day_net_pts 471.89: 3 trades, mean +44.5bp; data lse_vault_v1: 9 trades, mean -0.9bp; exit stop: 6 trades, mean -25.7bp; exit time: 1 trades, mean +166.3bp; exit trail: 2 trades, mean -10.3bp; gamma na: 9 trades, mean -0.9bp; label POST_HOC_LEAD: 9 trades, mean -0.9bp; net_pts -127.86: 1 trades, mean -42.8bp; net_pts -20.36: 1 trades, mean -6.8bp; net_pts -41.36: 1 trades, mean -13.8bp; net_pts -43.11: 1 trades, mean -14.4bp; net_pts -54.61: 1 trades, mean -18.3bp; net_pts -63.86: 1 trades, mean -21.8bp; net_pts -79.36: 1 trades, mean -26.5bp; net_pts -90.61: 1 trades, mean -30.1bp; net_pts 496.64: 1 trades, mean +166.3bp; unit bp: 9 trades, mean -0.9bp; version H2: 9 trades, mean -0.9bp.

## Evidence counts
* Forward (settled intents and verified captures): 89 trades. Reconstructed after the fact (not forward evidence): 147 trades.
* Intents written by the genie: 73 (58 priced, 15 waiting for their entry or exit session).

## Haircut score, family wise counts and adjusted tests

Haircut score: The haircut score is a heuristic from the t statistic (the normal CDF of half the clustered t). It is not a calibrated probability that a selected strategy is real and it ignores how many variants were tried.

Variants tried in the ledger: 67 ids, 323 runs, 21 passed the harness gate. Adjusted test: Holm p at most 0.05 and deflated Sharpe at least 0.95.

| family | variants tried | runs | passed the gate | pass the adjusted test too |
|---|---|---|---|---|
| Connors rules | 3 | 18 | 3 | 3 |
| calendar and seasonal | 9 | 50 | 5 | 4 |
| crypto | 2 | 10 | 1 | 1 |
| event and earnings | 7 | 43 | 1 | 1 |
| intraday lab (NQ, ES, overnight ETFs) | 18 | 72 | 5 | 1 |
| other | 10 | 20 | 0 | 0 |
| overnight and dips | 4 | 25 | 4 | 4 |
| pairs | 2 | 12 | 1 | 1 |
| trend and momentum | 8 | 51 | 0 | 0 |
| volatility and gamma | 4 | 22 | 1 | 1 |
| QQQ 0DTE far OTM buys (outputs/robust/r14_100x.md), reported only | 264 | n/a | 0 | 0 |
| earnings wings (outputs/robust/r14_100x.md), reported only | 66 | n/a | 0 | 0 |
| chart breakouts (outputs/robust/breakouts.md), reported only | 232 | n/a | 3 | 1 |

| id | family | n | t | haircut score | Holm p | deflated Sharpe | gate | adjusted test |
|---|---|---|---|---|---|---|---|---|
| bk_connors_cumrsi | Connors rules | 417 | 5.14 | 0.995 | 0.000 | 1.00 | passed | passes |
| bk_connors_double7 | Connors rules | 520 | 4.65 | 0.990 | 0.000 | 1.00 | passed | passes |
| bk_connors_rsi2 | Connors rules | 415 | 5.45 | 0.997 | 0.000 | 1.00 | passed | passes |
| TOM_HOLD5_v1 | calendar and seasonal | 405 | 3.48 | 0.959 | 0.002 | 0.97 | passed | passes |
| g_turn_of_month | calendar and seasonal | 303 | 3.97 | 0.976 | 0.000 | 0.99 | passed | passes |
| monday_rebound_qqq | calendar and seasonal | 341 | 3.49 | 0.960 | 0.002 | 0.97 | passed | passes |
| tlt_monthend_lastday | calendar and seasonal | 285 | 3.01 | 0.934 | 0.006 | 0.93 | passed | FLAGGED FOR REVIEW |
| tom_spy | calendar and seasonal | 298 | 4.06 | 0.979 | 0.000 | 0.99 | passed | passes |
| w42_btc_10d_extreme | crypto | 1448 | 2.97 | 0.931 | 0.003 | 0.99 | passed | passes |
| g_earnings_gap_cont | event and earnings | 1390 | 3.45 | 0.958 | 0.002 | 0.98 | passed | passes |
| lab:ES_QUIET_ORB_NQ | intraday lab (NQ, ES, overnight ETFs) | 406 | 2.11 | 0.854 | 0.244 | 0.60 | passed | FLAGGED FOR REVIEW |
| lab:NOISE_BAND_NQ | intraday lab (NQ, ES, overnight ETFs) | 1894 | 3.26 | 0.948 | 0.009 | 0.92 | passed | FLAGGED FOR REVIEW |
| lab:ORB_LONG_1R_NQ | intraday lab (NQ, ES, overnight ETFs) | 1546 | 2.39 | 0.884 | 0.126 | 0.70 | passed | FLAGGED FOR REVIEW |
| lab:OVERNIGHT_QQQ | intraday lab (NQ, ES, overnight ETFs) | 6935 | 3.52 | 0.961 | 0.004 | 0.95 | passed | passes |
| lab:OVERNIGHT_SPY | intraday lab (NQ, ES, overnight ETFs) | 8477 | 2.96 | 0.931 | 0.025 | 0.87 | passed | FLAGGED FOR REVIEW |
| g_iwm_overnight_dip | overnight and dips | 1222 | 3.16 | 0.943 | 0.001 | 0.98 | passed | passes |
| g_spy_overnight_dip | overnight and dips | 1274 | 3.80 | 0.971 | 0.000 | 1.00 | passed | passes |
| overnight_dip_spy | overnight and dips | 1183 | 4.70 | 0.991 | 0.000 | 1.00 | passed | passes |
| w41_overnight_tug_sector | overnight and dips | 20187 | 4.22 | 0.982 | 0.000 | 1.00 | passed | passes |
| bk_chan_pairs_ewa_ewc | pairs | 468 | 4.37 | 0.986 | 0.000 | 1.00 | passed | passes |
| w42_audjpy_vix_gate | volatility and gamma | 2317 | 2.78 | 0.918 | 0.008 | 0.96 | passed | passes |

Flagged for review (passed the gate, fail the adjusted test, no automatic demotion): lab:ES_QUIET_ORB_NQ, lab:NOISE_BAND_NQ, lab:ORB_LONG_1R_NQ, lab:OVERNIGHT_SPY, tlt_monthend_lastday.

## Promotions and demotions this week
* none

## Summary
40 edges are on the ladder: 8 at PAPER, 1 at OFF, 14 at WATCH, 17 at TESTED. 1350 paper trades have settled in total. The best average so far is BTC_DROP10_BOUNCE at +1232.5 bp a trade. No edge is below its floor. No stage changes this week. Nothing here is live: promotion to small live is Rajiv's decision only.
