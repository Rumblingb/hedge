# Living algo scorecard, Sat 17 Oct 2026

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
* Trades settled: 18. Mean 92.29 bp, total +1661 bp, t 3.09.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean 129.66 bp, total +130 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean -15.03 bp, total -15 bp. Replay rows (walk forward replay of history, not counted for small live): 16 trades, mean 96.66 bp, total +1547 bp.
* Test gate: passed.
* Backtest mean 24.9 bp per trade. Expected total 448.2 bp, 2 sigma floor -1304.9 bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean +57.3bp; gamma neg: 12 trades, mean +120.7bp; gamma pos: 4 trades, mean +24.6bp; rates_shock no: 16 trades, mean +96.7bp; rates_shock yes: 2 trades, mean +57.3bp; term 0.9_to_1.0: 7 trades, mean +158.9bp; term above_1.0: 4 trades, mean +67.5bp; term below_0.9: 7 trades, mean +39.9bp; trend bear: 2 trades, mean +129.1bp; trend bull: 16 trades, mean +87.7bp; vol calm: 2 trades, mean +28.0bp; vol high: 5 trades, mean +76.0bp; vol normal: 11 trades, mean +111.4bp.

## BTC_TREND, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 92. Mean 6.13 bp, total +564 bp, t 0.27.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 10 trades, mean -5.51 bp, total -55 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 15 trades, mean -36.24 bp, total -544 bp. Replay rows (walk forward replay of history, not counted for small live): 67 trades, mean 17.36 bp, total +1163 bp.
* Test gate: passed.
* Backtest mean 39.5 bp per trade. Expected total 3634.0 bp, 2 sigma floor -4095.0 bp.
* Alarms: none.
* Results by regime: gamma na: 15 trades, mean -6.8bp; gamma neg: 20 trades, mean +85.6bp; gamma pos: 57 trades, mean -18.3bp; rates_shock no: 67 trades, mean +17.4bp; rates_shock yes: 25 trades, mean -23.9bp; term 0.9_to_1.0: 3 trades, mean -285.5bp; term below_0.9: 89 trades, mean +16.0bp; trend bull: 92 trades, mean +6.1bp; vol calm: 9 trades, mean +159.6bp; vol normal: 83 trades, mean -10.5bp.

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
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 5. Mean 138.56 bp, total +693 bp, t 5.89.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 5 trades, mean 138.56 bp, total +693 bp.
* Test gate: not passed.
* Backtest mean 36.85 bp per trade. Expected total 184.2 bp, 2 sigma floor -779.7 bp.
* Alarms: none.
* Results by regime: gamma neg: 4 trades, mean +134.7bp; gamma pos: 1 trades, mean +154.2bp; rates_shock no: 5 trades, mean +138.6bp; term 0.9_to_1.0: 3 trades, mean +165.8bp; term above_1.0: 2 trades, mean +97.6bp; trend bull: 5 trades, mean +138.6bp; vol high: 2 trades, mean +97.6bp; vol normal: 3 trades, mean +165.8bp.

## MONDAY_PM_REBOUND, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 1. Mean 41.99 bp, total +42 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean 41.99 bp, total +42 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 63 bp per trade. Expected total 63 bp, 2 sigma floor -337.0 bp.
* Alarms: none.
* Results by regime: gamma pos: 1 trades, mean +42.0bp; rates_shock yes: 1 trades, mean +42.0bp; term below_0.9: 1 trades, mean +42.0bp; trend bull: 1 trades, mean +42.0bp; vol normal: 1 trades, mean +42.0bp.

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
* Trades settled: 440. Mean 5.32 bp, total +2341 bp, t 0.34.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 16 trades, mean -23.3 bp, total -373 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 24 trades, mean -12.29 bp, total -295 bp. Replay rows (walk forward replay of history, not counted for small live): 400 trades, mean 7.52 bp, total +3009 bp.
* Test gate: not passed.
* Backtest mean 4.49 bp per trade. Expected total 1975.6 bp, 2 sigma floor -9151.4 bp.
* Alarms: none.
* Results by regime: gamma na: 16 trades, mean -55.1bp; gamma neg: 192 trades, mean -10.3bp; gamma pos: 232 trades, mean +22.4bp; rates_shock no: 400 trades, mean +7.5bp; rates_shock yes: 40 trades, mean -16.7bp; term 0.9_to_1.0: 112 trades, mean -37.4bp; term above_1.0: 24 trades, mean -62.0bp; term below_0.9: 304 trades, mean +26.4bp; trend bear: 16 trades, mean -49.0bp; trend bull: 424 trades, mean +7.4bp; vol calm: 80 trades, mean +33.3bp; vol high: 32 trades, mean -93.5bp; vol normal: 328 trades, mean +8.1bp.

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
* Trades settled: 259. Mean -3.62 bp, total -937 bp, t -0.34.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 8 trades, mean -30.52 bp, total -244 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 13 trades, mean -13.54 bp, total -176 bp. Replay rows (walk forward replay of history, not counted for small live): 238 trades, mean -2.17 bp, total -517 bp.
* Test gate: not passed.
* Backtest mean 11.4 bp per trade. Expected total 2952.6 bp, 2 sigma floor -6364.2 bp.
* Alarms: none.
* Results by regime: gamma na: 12 trades, mean -77.0bp; gamma neg: 118 trades, mean -9.2bp; gamma pos: 129 trades, mean +8.3bp; rates_shock no: 238 trades, mean -2.2bp; rates_shock yes: 21 trades, mean -20.0bp; term 0.9_to_1.0: 62 trades, mean +10.1bp; term below_0.9: 197 trades, mean -7.9bp; trend bear: 6 trades, mean -22.1bp; trend bull: 253 trades, mean -3.2bp; vol calm: 27 trades, mean -3.8bp; vol high: 5 trades, mean +92.9bp; vol normal: 227 trades, mean -5.7bp.

## OPEX_WED, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 13. Mean -20.99 bp, total -273 bp, t -0.95.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 13 trades, mean -20.99 bp, total -273 bp.
* Test gate: not passed.
* Backtest mean -7.72 bp per trade. Expected total -100.4 bp, 2 sigma floor -962.5 bp.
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
* Trades settled: 10. Mean -1.89 bp, total -19 bp, t -0.15.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 10 trades, mean -1.89 bp, total -19 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.29 bp per trade. Expected total 32.9 bp, 2 sigma floor -327.0 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 2 trades, mean +33.4bp; gamma na: 4 trades, mean +13.5bp; gamma pos: 6 trades, mean -12.1bp; lab intraday: 10 trades, mean -1.9bp; trades 1: 10 trades, mean -1.9bp.

## ES_QUIET_ORB_ES, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 2. Mean -20.43 bp, total -41 bp, t -2.66.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean -20.43 bp, total -41 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 4.85 bp per trade. Expected total 9.7 bp, 2 sigma floor -153.2 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 1 trades, mean -12.7bp; gamma na: 2 trades, mean -20.4bp; lab intraday: 2 trades, mean -20.4bp; trades 1: 2 trades, mean -20.4bp.

## ES_QUIET_ORB_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 3. Mean 2.98 bp, total +9 bp, t 0.13.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 3 trades, mean 2.98 bp, total +9 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 9.18 bp per trade. Expected total 27.5 bp, 2 sigma floor -280.7 bp.
* Alarms: none.
* Results by regime: data lse_vault_v1: 1 trades, mean +9.8bp; gamma na: 2 trades, mean +24.3bp; gamma pos: 1 trades, mean -39.6bp; lab intraday: 3 trades, mean +3.0bp; trades 1: 3 trades, mean +3.0bp.

## OVERNIGHT_SPY, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 16. Mean 2.07 bp, total +33 bp, t 0.23.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 16 trades, mean 2.07 bp, total +33 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 2.02 bp per trade. Expected total 32.3 bp, 2 sigma floor -500.8 bp.
* Alarms: none.
* Results by regime: gamma na: 7 trades, mean -12.3bp; gamma pos: 9 trades, mean +13.2bp; lab overnight: 16 trades, mean +2.1bp.

## OVERNIGHT_QQQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 16. Mean -11.77 bp, total -188 bp, t -0.67.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 16 trades, mean -11.77 bp, total -188 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.57 bp per trade. Expected total 57.1 bp, 2 sigma floor -662.2 bp.
* Alarms: none.
* Results by regime: gamma na: 7 trades, mean -51.2bp; gamma pos: 9 trades, mean +18.9bp; lab overnight: 16 trades, mean -11.8bp.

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
* Trades settled: 5. Mean 28.72 bp, total +144 bp, t 1.61.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 5 trades, mean 28.72 bp, total +144 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 5.37 bp per trade. Expected total 26.9 bp, 2 sigma floor -258.2 bp.
* Alarms: none.
* Results by regime: atr 329.5833333333333: 1 trades, mean -2.0bp; atr 330.75: 1 trades, mean +48.1bp; atr 347.05555555555554: 1 trades, mean +24.2bp; atr 367.1875000000006: 1 trades, mean -12.8bp; atr 383.11538461538515: 1 trades, mean +86.1bp; data yahoo_delayed: 3 trades, mean +32.5bp; exit 15:10 CT: 3 trades, mean +52.8bp; exit stop or trail: 2 trades, mean -7.4bp; gamma na: 5 trades, mean +28.7bp; net_usd_per_mnq -12.72: 1 trades, mean -2.0bp; net_usd_per_mnq -76.22: 1 trades, mean -12.8bp; net_usd_per_mnq 149.78: 1 trades, mean +24.2bp; net_usd_per_mnq 299.78: 1 trades, mean +48.1bp; net_usd_per_mnq 510.28: 1 trades, mean +86.1bp.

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
* Trades settled: 1. Mean -31.91 bp, total -32 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean -31.91 bp, total -32 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: accepted_et 2026-10-08T16:05:06-04:00: 1 trades, mean -31.9bp; accession 0001201917-26-000004: 1 trades, mean -31.9bp; adv_usd 68405909: 1 trades, mean -31.9bp; concurrent 1: 1 trades, mean -31.9bp; cost_side_bp 10.0: 1 trades, mean -31.9bp; entry_day 2026-10-12: 1 trades, mean -31.9bp; exit_day 2026-10-16: 1 trades, mean -31.9bp; gamma na: 1 trades, mean -31.9bp; issuer PIMCO Dynamic Income Fund: 1 trades, mean -31.9bp; issuer_cik 0001510599: 1 trades, mean -31.9bp; owners ['FLATTUM DAVID C']: 1 trades, mean -31.9bp; penalty_cost_side_bp 23.0: 1 trades, mean -31.9bp; penalty_roundtrip_bp 46.0: 1 trades, mean -31.9bp; price 14.33: 1 trades, mean -31.9bp; purchase_usd 249508.26: 1 trades, mean -31.9bp; signal_date 2026-10-09: 1 trades, mean -31.9bp; sleeve 0.05: 1 trades, mean -31.9bp; spec_sha256 798df554df966f92aa896d5dc63bfba0e8f8c02ea2447bb1111716ca36d88330: 1 trades, mean -31.9bp; title : 1 trades, mean -31.9bp.

## NQ_ORB15_2R, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 7. Mean -3.54 bp, total -25 bp, t -0.13.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 5 trades, mean 11.53 bp, total +58 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean -41.23 bp, total -82 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: data yahoo_delayed: 7 trades, mean -3.5bp; exit flat: 3 trades, mean -9.5bp; exit stop: 3 trades, mean -49.1bp; exit target: 1 trades, mean +151.0bp; gamma na: 7 trades, mean -3.5bp; label RECONSTRUCTED: 2 trades, mean -41.2bp; net_r -0.0974: 1 trades, mean -6.4bp; net_r -0.5714: 1 trades, mean -31.9bp; net_r -1.0032: 1 trades, mean -64.9bp; net_r -1.0042: 1 trades, mean -48.1bp; net_r -1.0057: 1 trades, mean -34.4bp; net_r 0.237: 1 trades, mean +9.8bp; net_r 1.9973: 1 trades, mean +151.0bp; net_usd_per_mnq -197.72: 1 trades, mean -31.9bp; net_usd_per_mnq -214.22: 1 trades, mean -34.4bp; net_usd_per_mnq -294.72: 1 trades, mean -48.1bp; net_usd_per_mnq -385.22: 1 trades, mean -64.9bp; net_usd_per_mnq -39.22: 1 trades, mean -6.4bp; net_usd_per_mnq 60.78: 1 trades, mean +9.8bp; net_usd_per_mnq 900.78: 1 trades, mean +151.0bp; net_usd_sized -197.72: 1 trades, mean -31.9bp; net_usd_sized -214.22: 1 trades, mean -34.4bp; net_usd_sized -294.72: 1 trades, mean -48.1bp; net_usd_sized -385.22: 1 trades, mean -64.9bp; net_usd_sized -39.22: 1 trades, mean -6.4bp; net_usd_sized 60.78: 1 trades, mean +9.8bp; net_usd_sized 900.78: 1 trades, mean +151.0bp; r_pts 106.5: 1 trades, mean -34.4bp; r_pts 128.25: 1 trades, mean +9.8bp; r_pts 146.75: 1 trades, mean -48.1bp; r_pts 173.0: 1 trades, mean -31.9bp; r_pts 192.0: 1 trades, mean -64.9bp; r_pts 201.25: 1 trades, mean -6.4bp; r_pts 225.5: 1 trades, mean +151.0bp; size 1: 7 trades, mean -3.5bp.

## BTC_SHOCK_FOLLOW_24H, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 2. Mean -53.88 bp, total -108 bp, t -0.36.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 2 trades, mean -53.88 bp, total -108 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean -53.9bp; label POST_HOC_LEAD: 2 trades, mean -53.9bp; shock_ret -0.0125: 1 trades, mean -205.0bp; shock_ret 0.01236: 1 trades, mean +97.2bp; sigma 0.003578: 1 trades, mean +97.2bp; sigma 0.003628: 1 trades, mean -205.0bp; window BTC_SHOCK_FOLLOW_24H|20261012T22Z: 1 trades, mean +97.2bp; window BTC_SHOCK_FOLLOW_24H|20261014T22Z: 1 trades, mean -205.0bp.

## IBS_MULTI, stage PAPER since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 1. Mean 129.74 bp, total +130 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean 129.74 bp, total +130 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean +129.7bp; ibs 0.248: 1 trades, mean +129.7bp; r2 3.02: 1 trades, mean +129.7bp; share 0.11111: 1 trades, mean +129.7bp; signal_date 2026-10-14: 1 trades, mean +129.7bp; vol20 0.008: 1 trades, mean +129.7bp.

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
* Trades settled: 3. Mean 44.52 bp, total +134 bp, t 0.73.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 3 trades, mean 44.52 bp, total +134 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: band_width 104.1339: 1 trades, mean -18.3bp; band_width 110.2217: 1 trades, mean +166.3bp; band_width 76.751: 1 trades, mean -14.4bp; c30_day_net_pts 471.89: 3 trades, mean +44.5bp; data lse_vault_v1: 3 trades, mean +44.5bp; exit stop: 2 trades, mean -16.4bp; exit time: 1 trades, mean +166.3bp; gamma na: 3 trades, mean +44.5bp; label POST_HOC_LEAD: 3 trades, mean +44.5bp; net_pts -43.11: 1 trades, mean -14.4bp; net_pts -54.61: 1 trades, mean -18.3bp; net_pts 496.64: 1 trades, mean +166.3bp; unit bp: 3 trades, mean +44.5bp; version H2: 3 trades, mean +44.5bp.

## Evidence counts
* Forward (settled intents and verified captures): 52 trades. Reconstructed after the fact (not forward evidence): 108 trades.
* Intents written by the genie: 50 (36 priced, 14 waiting for their entry or exit session).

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
* w42_audjpy_vix_gate: IDEA to TESTED on 2026-10-10 because w42_audjpy_vix_gate, n 2315, haircut score 0.918, placebo p 0.001
* w42_btc_10d_extreme: IDEA to TESTED on 2026-10-10 because w42_btc_10d_extreme, n 1447, haircut score 0.931, placebo p 0.0

## Summary
40 edges are on the ladder: 8 at PAPER, 1 at OFF, 14 at WATCH, 17 at TESTED. 1274 paper trades have settled in total. The best average so far is BTC_DROP10_BOUNCE at +1232.5 bp a trade. No edge is below its floor. 2 stage changes this week. Nothing here is live: promotion to small live is Rajiv's decision only.
