# Living algo scorecard, Sat 10 Oct 2026

## NOISE_NQ, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 3. Mean -7.97 bp, total -24 bp, t -0.4.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 4.7 bp per trade. Expected total 14.1 bp, 2 sigma floor -176.4 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -0.4bp; gamma pos: 2 trades, mean -11.7bp.

## IBS_QQQ, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 16. Mean 96.66 bp, total +1547 bp, t 2.94.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 16 trades, mean 96.66 bp, total +1547 bp.
* Test gate: passed.
* Backtest mean 24.9 bp per trade. Expected total 398.4 bp, 2 sigma floor -1254.4 bp.
* Alarms: none.
* Results by regime: gamma neg: 12 trades, mean +120.7bp; gamma pos: 4 trades, mean +24.6bp; rates_shock no: 16 trades, mean +96.7bp; term 0.9_to_1.0: 7 trades, mean +158.9bp; term above_1.0: 4 trades, mean +67.5bp; term below_0.9: 5 trades, mean +32.9bp; trend bear: 2 trades, mean +129.1bp; trend bull: 14 trades, mean +92.0bp; vol calm: 2 trades, mean +28.0bp; vol high: 5 trades, mean +76.0bp; vol normal: 9 trades, mean +123.4bp.

## BTC_TREND, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 81. Mean 6.01 bp, total +487 bp, t 0.23.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 5 trades, mean -37.37 bp, total -187 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 10 trades, mean -32.79 bp, total -328 bp. Replay rows (walk forward replay of history, not counted for small live): 66 trades, mean 15.18 bp, total +1002 bp.
* Test gate: passed.
* Backtest mean 39.5 bp per trade. Expected total 3199.5 bp, 2 sigma floor -4052.7 bp.
* Alarms: none.
* Results by regime: gamma na: 4 trades, mean -44.9bp; gamma neg: 20 trades, mean +85.6bp; gamma pos: 57 trades, mean -18.3bp; rates_shock no: 66 trades, mean +15.2bp; rates_shock yes: 15 trades, mean -34.3bp; term 0.9_to_1.0: 3 trades, mean -285.5bp; term below_0.9: 78 trades, mean +17.2bp; trend bull: 81 trades, mean +6.0bp; vol calm: 9 trades, mean +159.6bp; vol normal: 72 trades, mean -13.2bp.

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
* Trades settled: 424. Mean 7.6 bp, total +3223 bp, t 0.47.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 8 trades, mean 21.31 bp, total +170 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 16 trades, mean 2.71 bp, total +43 bp. Replay rows (walk forward replay of history, not counted for small live): 400 trades, mean 7.52 bp, total +3009 bp.
* Test gate: not passed.
* Backtest mean 4.47 bp per trade. Expected total 1895.3 bp, 2 sigma floor -9028.0 bp.
* Alarms: none.
* Results by regime: gamma neg: 192 trades, mean -10.3bp; gamma pos: 232 trades, mean +22.4bp; rates_shock no: 400 trades, mean +7.5bp; rates_shock yes: 24 trades, mean +8.9bp; term 0.9_to_1.0: 112 trades, mean -37.4bp; term above_1.0: 24 trades, mean -62.0bp; term below_0.9: 288 trades, mean +30.9bp; trend bear: 16 trades, mean -49.0bp; trend bull: 408 trades, mean +9.8bp; vol calm: 80 trades, mean +33.3bp; vol high: 32 trades, mean -93.5bp; vol normal: 312 trades, mean +11.4bp.

## SPY_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 47. Mean 14.55 bp, total +684 bp, t 1.66.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 47 trades, mean 14.55 bp, total +684 bp.
* Test gate: passed.
* Backtest mean 6.11 bp per trade. Expected total 287.2 bp, 2 sigma floor -581.6 bp.
* Alarms: none.
* Results by regime: gamma neg: 29 trades, mean +14.4bp; gamma pos: 18 trades, mean +14.7bp; rates_shock no: 47 trades, mean +14.6bp; term 0.9_to_1.0: 21 trades, mean +21.1bp; term above_1.0: 6 trades, mean -0.3bp; term below_0.9: 20 trades, mean +12.1bp; trend bull: 47 trades, mean +14.6bp; vol calm: 1 trades, mean +53.6bp; vol high: 6 trades, mean -1.2bp; vol normal: 40 trades, mean +15.9bp.

## IWM_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 79. Mean 16.08 bp, total +1270 bp, t 1.83.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 79 trades, mean 16.08 bp, total +1270 bp.
* Test gate: not passed.
* Backtest mean 6.43 bp per trade. Expected total 508.0 bp, 2 sigma floor -772.3 bp.
* Alarms: none.
* Results by regime: gamma neg: 39 trades, mean +17.1bp; gamma pos: 40 trades, mean +15.1bp; rates_shock no: 79 trades, mean +16.1bp; term 0.9_to_1.0: 24 trades, mean +24.9bp; term above_1.0: 7 trades, mean +0.8bp; term below_0.9: 48 trades, mean +13.9bp; trend bear: 3 trades, mean +77.7bp; trend bull: 76 trades, mean +13.6bp; vol calm: 7 trades, mean -12.0bp; vol high: 8 trades, mean +1.4bp; vol normal: 64 trades, mean +21.0bp.

## SHORT_VOL_GATE, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 250. Mean -0.52 bp, total -130 bp, t -0.05.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 4 trades, mean 25.52 bp, total +102 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 9 trades, mean 13.56 bp, total +122 bp. Replay rows (walk forward replay of history, not counted for small live): 237 trades, mean -1.49 bp, total -354 bp.
* Test gate: not passed.
* Backtest mean 11.43 bp per trade. Expected total 2857.5 bp, 2 sigma floor -6299.8 bp.
* Alarms: none.
* Results by regime: gamma na: 3 trades, mean -39.1bp; gamma neg: 118 trades, mean -9.2bp; gamma pos: 129 trades, mean +8.3bp; rates_shock no: 237 trades, mean -1.5bp; rates_shock yes: 13 trades, mean +17.2bp; term 0.9_to_1.0: 62 trades, mean +10.1bp; term below_0.9: 188 trades, mean -4.0bp; trend bear: 6 trades, mean -22.1bp; trend bull: 244 trades, mean +0.0bp; vol calm: 27 trades, mean -3.8bp; vol high: 5 trades, mean +92.9bp; vol normal: 218 trades, mean -2.3bp.

## OPEX_WED, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 12. Mean -13.57 bp, total -163 bp, t -0.6.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 12 trades, mean -13.57 bp, total -163 bp.
* Test gate: not passed.
* Backtest mean -7.72 bp per trade. Expected total -92.6 bp, 2 sigma floor -921.0 bp.
* Alarms: none.
* Results by regime: gamma neg: 7 trades, mean -19.2bp; gamma pos: 5 trades, mean -5.6bp; rates_shock no: 12 trades, mean -13.6bp; term 0.9_to_1.0: 3 trades, mean -16.9bp; term above_1.0: 1 trades, mean +36.6bp; term below_0.9: 8 trades, mean -18.6bp; trend bull: 12 trades, mean -13.6bp; vol normal: 12 trades, mean -13.6bp.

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
* Backtest mean 38.22 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Backtest mean 37.88 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## ORB_LONG_1R_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 8. Mean -10.73 bp, total -86 bp, t -1.01.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 8 trades, mean -10.73 bp, total -86 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.29 bp per trade. Expected total 26.3 bp, 2 sigma floor -295.6 bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean -6.5bp; gamma pos: 6 trades, mean -12.1bp; lab intraday: 8 trades, mean -10.7bp; trades 1: 8 trades, mean -10.7bp.

## ES_QUIET_ORB_ES, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 1. Mean -28.12 bp, total -28 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean -28.12 bp, total -28 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 4.85 bp per trade. Expected total 4.8 bp, 2 sigma floor -110.3 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean -28.1bp; lab intraday: 1 trades, mean -28.1bp; trades 1: 1 trades, mean -28.1bp.

## ES_QUIET_ORB_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 2. Mean -0.41 bp, total -1 bp, t -0.01.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 2 trades, mean -0.41 bp, total -1 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 9.18 bp per trade. Expected total 18.4 bp, 2 sigma floor -233.3 bp.
* Alarms: none.
* Results by regime: gamma na: 1 trades, mean +38.8bp; gamma pos: 1 trades, mean -39.6bp; lab intraday: 2 trades, mean -0.4bp; trades 1: 2 trades, mean -0.4bp.

## OVERNIGHT_SPY, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 11. Mean 10.42 bp, total +115 bp, t 0.9.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 11 trades, mean 10.42 bp, total +115 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 2.02 bp per trade. Expected total 22.2 bp, 2 sigma floor -419.8 bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean -2.3bp; gamma pos: 9 trades, mean +13.2bp; lab overnight: 11 trades, mean +10.4bp.

## OVERNIGHT_QQQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 11. Mean 16.65 bp, total +183 bp, t 0.92.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 11 trades, mean 16.65 bp, total +183 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.57 bp per trade. Expected total 39.3 bp, 2 sigma floor -557.2 bp.
* Alarms: none.
* Results by regime: gamma na: 2 trades, mean +6.4bp; gamma pos: 9 trades, mean +18.9bp; lab overnight: 11 trades, mean +16.6bp.

## BTC_SUNDAY_REOPEN, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 3. Mean -102.66 bp, total -308 bp, t -1.79.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 3 trades, mean -102.66 bp, total -308 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 8.88 bp per trade. Expected total 26.6 bp, 2 sigma floor -442.0 bp.
* Alarms: none.
* Results by regime: exit stop: 2 trades, mean -160.0bp; exit time: 1 trades, mean +12.0bp; gamma pos: 3 trades, mean -102.7bp; weekend_move_pct 0.8: 1 trades, mean -160.0bp; weekend_move_pct 1.37: 1 trades, mean -160.0bp; weekend_move_pct 1.87: 1 trades, mean +12.0bp.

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
* Backtest mean 56.09 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_cumrsi, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 57.19 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## bk_connors_double7, stage TESTED since 2026-10-02
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 65.11 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Backtest mean 3.77 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Trades settled: 2. Mean 23.05 bp, total +46 bp, t 0.92.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 2 trades, mean 23.05 bp, total +46 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 5.37 bp per trade. Expected total 10.7 bp, 2 sigma floor -169.6 bp.
* Alarms: none.
* Results by regime: atr 329.5833333333333: 1 trades, mean -2.0bp; atr 330.75: 1 trades, mean +48.1bp; exit 15:10 CT: 1 trades, mean +48.1bp; exit stop or trail: 1 trades, mean -2.0bp; gamma na: 2 trades, mean +23.0bp; net_usd_per_mnq -12.72: 1 trades, mean -2.0bp; net_usd_per_mnq 299.78: 1 trades, mean +48.1bp.

## GLD_DONCHIAN55, stage TESTED since 2026-10-06
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 126.69 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## INSIDER_BUY_100K, stage PAPER since 2026-10-08
* Evidence status from the latest evidence receipt: NO_EVIDENCE (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## NQ_ORB15_2R, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 2. Mean -33.12 bp, total -66 bp, t -26.74.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 1 trades, mean -31.88 bp, total -32 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean -34.36 bp, total -34 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: data yahoo_delayed: 2 trades, mean -33.1bp; exit flat: 1 trades, mean -31.9bp; exit stop: 1 trades, mean -34.4bp; gamma na: 2 trades, mean -33.1bp; label RECONSTRUCTED: 1 trades, mean -34.4bp; net_r -0.5714: 1 trades, mean -31.9bp; net_r -1.0057: 1 trades, mean -34.4bp; net_usd_per_mnq -197.72: 1 trades, mean -31.9bp; net_usd_per_mnq -214.22: 1 trades, mean -34.4bp; net_usd_sized -197.72: 1 trades, mean -31.9bp; net_usd_sized -214.22: 1 trades, mean -34.4bp; r_pts 106.5: 1 trades, mean -34.4bp; r_pts 173.0: 1 trades, mean -31.9bp; size 1: 2 trades, mean -33.1bp.

## BTC_SHOCK_FOLLOW_24H, stage WATCH since 2026-10-08
* Evidence status from the latest evidence receipt: NO_EVIDENCE (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## IBS_MULTI, stage PAPER since 2026-10-08
* Evidence status from the latest evidence receipt: NO_EVIDENCE (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean n/a bp per trade. Expected total n/a bp, 2 sigma floor n/a bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## w42_audjpy_vix_gate, stage TESTED since 2026-10-10
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 4.48 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## w42_btc_10d_extreme, stage TESTED since 2026-10-10
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 27.22 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## Evidence counts
* Forward (settled intents and verified captures): 20 trades. Reconstructed after the fact (not forward evidence): 74 trades.
* Intents written by the genie: 30 (17 priced, 13 waiting for their entry or exit session).

## Haircut score, family wise counts and adjusted tests

Haircut score: The haircut score is a heuristic from the t statistic (the normal CDF of half the clustered t). It is not a calibrated probability that a selected strategy is real and it ignores how many variants were tried.

Variants tried in the ledger: 62 ids, 234 runs, 20 passed the harness gate. Adjusted test: Holm p at most 0.05 and deflated Sharpe at least 0.95.

| family | variants tried | runs | passed the gate | pass the adjusted test too |
|---|---|---|---|---|
| Connors rules | 3 | 12 | 3 | 3 |
| calendar and seasonal | 9 | 34 | 5 | 4 |
| crypto | 2 | 6 | 1 | 1 |
| event and earnings | 7 | 29 | 1 | 1 |
| intraday lab (NQ, ES, overnight ETFs) | 18 | 72 | 5 | 1 |
| other | 5 | 7 | 0 | 0 |
| overnight and dips | 4 | 17 | 3 | 3 |
| pairs | 2 | 8 | 1 | 1 |
| trend and momentum | 8 | 35 | 0 | 0 |
| volatility and gamma | 4 | 14 | 1 | 1 |
| QQQ 0DTE far OTM buys (outputs/robust/r14_100x.md), reported only | 264 | n/a | 0 | 0 |
| earnings wings (outputs/robust/r14_100x.md), reported only | 66 | n/a | 0 | 0 |
| chart breakouts (outputs/robust/breakouts.md), reported only | 232 | n/a | 3 | 1 |

| id | family | n | t | haircut score | Holm p | deflated Sharpe | gate | adjusted test |
|---|---|---|---|---|---|---|---|---|
| bk_connors_cumrsi | Connors rules | 416 | 5.21 | 0.995 | 0.000 | 1.00 | passed | passes |
| bk_connors_double7 | Connors rules | 518 | 4.76 | 0.991 | 0.000 | 1.00 | passed | passes |
| bk_connors_rsi2 | Connors rules | 413 | 5.56 | 0.997 | 0.000 | 1.00 | passed | passes |
| TOM_HOLD5_v1 | calendar and seasonal | 405 | 3.48 | 0.959 | 0.002 | 0.97 | passed | passes |
| g_turn_of_month | calendar and seasonal | 303 | 3.97 | 0.976 | 0.000 | 0.99 | passed | passes |
| monday_rebound_qqq | calendar and seasonal | 340 | 3.50 | 0.960 | 0.002 | 0.97 | passed | passes |
| tlt_monthend_lastday | calendar and seasonal | 285 | 3.01 | 0.934 | 0.006 | 0.93 | passed | FLAGGED FOR REVIEW |
| tom_spy | calendar and seasonal | 298 | 4.06 | 0.979 | 0.000 | 0.99 | passed | passes |
| w42_btc_10d_extreme | crypto | 1447 | 2.97 | 0.931 | 0.003 | 0.99 | passed | passes |
| g_earnings_gap_cont | event and earnings | 1390 | 3.45 | 0.958 | 0.002 | 0.98 | passed | passes |
| lab:ES_QUIET_ORB_NQ | intraday lab (NQ, ES, overnight ETFs) | 406 | 2.11 | 0.854 | 0.244 | 0.60 | passed | FLAGGED FOR REVIEW |
| lab:NOISE_BAND_NQ | intraday lab (NQ, ES, overnight ETFs) | 1894 | 3.26 | 0.948 | 0.009 | 0.92 | passed | FLAGGED FOR REVIEW |
| lab:ORB_LONG_1R_NQ | intraday lab (NQ, ES, overnight ETFs) | 1546 | 2.39 | 0.884 | 0.126 | 0.70 | passed | FLAGGED FOR REVIEW |
| lab:OVERNIGHT_QQQ | intraday lab (NQ, ES, overnight ETFs) | 6935 | 3.52 | 0.961 | 0.004 | 0.95 | passed | passes |
| lab:OVERNIGHT_SPY | intraday lab (NQ, ES, overnight ETFs) | 8477 | 2.96 | 0.931 | 0.025 | 0.87 | passed | FLAGGED FOR REVIEW |
| g_spy_overnight_dip | overnight and dips | 1274 | 3.81 | 0.972 | 0.000 | 1.00 | passed | passes |
| overnight_dip_spy | overnight and dips | 1183 | 4.71 | 0.991 | 0.000 | 1.00 | passed | passes |
| w41_overnight_tug_sector | overnight and dips | 20172 | 4.23 | 0.983 | 0.000 | 1.00 | passed | passes |
| bk_chan_pairs_ewa_ewc | pairs | 468 | 4.37 | 0.986 | 0.000 | 1.00 | passed | passes |
| w42_audjpy_vix_gate | volatility and gamma | 2315 | 2.79 | 0.918 | 0.008 | 0.96 | passed | passes |

Flagged for review (passed the gate, fail the adjusted test, no automatic demotion): lab:ES_QUIET_ORB_NQ, lab:NOISE_BAND_NQ, lab:ORB_LONG_1R_NQ, lab:OVERNIGHT_SPY, tlt_monthend_lastday.

## Promotions and demotions this week
* w41_overnight_tug_sector: IDEA to TESTED on 2026-10-03 because w41_overnight_tug_sector, n 20157, P 0.983, placebo p 0.005
* SPY_NEG_GAMMA_5D: IDEA to TESTED on 2026-10-03 because r15 gamma proxy: long SPY at a negative gamma close, 5 sessions, n 734 after burn in, net of 2bp; headline +57bp n 765 P 0.94 included 31 burn in days. Overlaps the dip edges. Registered by the Round 15 setup, not by the harness card
* NQ_PDH_PDL_BREAK: IDEA to WATCH on 2026-10-06 because breakouts.md 6 Oct 2026 A1|t0=30|stop=open|exit=TR|on=0 (sha256 b3ee30d50fad7353): n 1274, mean 5.37 bp per trade, haircut score 0.94, Holm p 0.066, DSR 0.686, study verdict KEEP TESTING. REPLAY_ONLY, flagged for review: best variant of 24 in its family, chosen after the fact; Holm p 0.066 is above 0.05 (adjusted test not passed)
* GLD_DONCHIAN55: IDEA to TESTED on 2026-10-06 because breakouts.md 6 Oct 2026 B1|N=55|k=2 (sha256 da12a6cd62aa3c31): n 77, mean 126.69 bp per trade, haircut score 0.915, Holm p 0.018, DSR 0.987, study verdict PROMOTE. REPLAY_ONLY, flagged for review: best of 6 variants in the GLD family, chosen after the fact; a gold bull run sample: the last two years average +268 bp a trade, and buy and hold gold made 3.9 bp a day
* NQ_ORB15_2R: PAPER to WATCH on 2026-10-08 because fails cross market replication r21: 0/7 markets, pooled -0.118R; cost story
* w42_audjpy_vix_gate: IDEA to TESTED on 2026-10-10 because w42_audjpy_vix_gate, n 2315, haircut score 0.918, placebo p 0.001
* w42_btc_10d_extreme: IDEA to TESTED on 2026-10-10 because w42_btc_10d_extreme, n 1447, haircut score 0.931, placebo p 0.0

## Summary
39 edges are on the ladder: 8 at PAPER, 1 at OFF, 13 at WATCH, 17 at TESTED. 1202 paper trades have settled in total. The best average so far is BTC_DROP10_BOUNCE at +1232.5 bp a trade. No edge is below its floor. 7 stage changes this week. Nothing here is live: promotion to small live is Rajiv's decision only.
