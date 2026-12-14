# Living algo scorecard, Wed 07 Oct 2026

## NOISE_NQ, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 2. Mean -11.73 bp, total -24 bp, t -0.35.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 4.7 bp per trade. Expected total 9.4 bp, 2 sigma floor -146.2 bp.
* Alarms: none.
* Results by regime: gamma pos: 2 trades, mean -11.7bp.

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
* Trades settled: 75. Mean 16.05 bp, total +1204 bp, t 0.6.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 2 trades, mean 85.86 bp, total +172 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 7 trades, mean 4.33 bp, total +30 bp. Replay rows (walk forward replay of history, not counted for small live): 66 trades, mean 15.18 bp, total +1002 bp.
* Test gate: passed.
* Backtest mean 39.5 bp per trade. Expected total 2962.5 bp, 2 sigma floor -4015.9 bp.
* Alarms: none.
* Results by regime: gamma neg: 20 trades, mean +85.6bp; gamma pos: 55 trades, mean -9.3bp; rates_shock no: 66 trades, mean +15.2bp; rates_shock yes: 9 trades, mean +22.4bp; term 0.9_to_1.0: 3 trades, mean -285.5bp; term below_0.9: 72 trades, mean +28.6bp; trend bull: 75 trades, mean +16.1bp; vol calm: 9 trades, mean +159.6bp; vol normal: 66 trades, mean -3.5bp.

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
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 400. Mean 7.52 bp, total +3009 bp, t 0.44.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 400 trades, mean 7.52 bp, total +3009 bp.
* Test gate: not passed.
* Backtest mean 4.43 bp per trade. Expected total 1772.0 bp, 2 sigma floor -8840.4 bp.
* Alarms: none.
* Results by regime: gamma neg: 192 trades, mean -10.3bp; gamma pos: 208 trades, mean +24.0bp; rates_shock no: 400 trades, mean +7.5bp; term 0.9_to_1.0: 112 trades, mean -37.4bp; term above_1.0: 24 trades, mean -62.0bp; term below_0.9: 264 trades, mean +32.9bp; trend bear: 16 trades, mean -49.0bp; trend bull: 384 trades, mean +9.9bp; vol calm: 80 trades, mean +33.3bp; vol high: 32 trades, mean -93.5bp; vol normal: 288 trades, mean +11.6bp.

## SPY_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 47. Mean 14.55 bp, total +684 bp, t 1.66.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 47 trades, mean 14.55 bp, total +684 bp.
* Test gate: passed.
* Backtest mean 6.14 bp per trade. Expected total 288.6 bp, 2 sigma floor -580.3 bp.
* Alarms: none.
* Results by regime: gamma neg: 29 trades, mean +14.4bp; gamma pos: 18 trades, mean +14.7bp; rates_shock no: 47 trades, mean +14.6bp; term 0.9_to_1.0: 21 trades, mean +21.1bp; term above_1.0: 6 trades, mean -0.3bp; term below_0.9: 20 trades, mean +12.1bp; trend bull: 47 trades, mean +14.6bp; vol calm: 1 trades, mean +53.6bp; vol high: 6 trades, mean -1.2bp; vol normal: 40 trades, mean +15.9bp.

## IWM_OVERNIGHT_DIP, stage PAPER since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 79. Mean 16.08 bp, total +1270 bp, t 1.83.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 79 trades, mean 16.08 bp, total +1270 bp.
* Test gate: passed.
* Backtest mean 6.43 bp per trade. Expected total 508.0 bp, 2 sigma floor -772.3 bp.
* Alarms: none.
* Results by regime: gamma neg: 39 trades, mean +17.1bp; gamma pos: 40 trades, mean +15.1bp; rates_shock no: 79 trades, mean +16.1bp; term 0.9_to_1.0: 24 trades, mean +24.9bp; term above_1.0: 7 trades, mean +0.8bp; term below_0.9: 48 trades, mean +13.9bp; trend bear: 3 trades, mean +77.7bp; trend bull: 76 trades, mean +13.6bp; vol calm: 7 trades, mean -12.0bp; vol high: 8 trades, mean +1.4bp; vol normal: 64 trades, mean +21.0bp.

## SHORT_VOL_GATE, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: FORWARD_EARLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 245. Mean -0.24 bp, total -59 bp, t -0.02.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 2 trades, mean 50.12 bp, total +100 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 6 trades, mean 32.41 bp, total +194 bp. Replay rows (walk forward replay of history, not counted for small live): 237 trades, mean -1.49 bp, total -354 bp.
* Test gate: not passed.
* Backtest mean 11.4 bp per trade. Expected total 2793.0 bp, 2 sigma floor -6279.5 bp.
* Alarms: none.
* Results by regime: gamma neg: 118 trades, mean -9.2bp; gamma pos: 127 trades, mean +8.0bp; rates_shock no: 237 trades, mean -1.5bp; rates_shock yes: 8 trades, mean +36.8bp; term 0.9_to_1.0: 62 trades, mean +10.1bp; term below_0.9: 183 trades, mean -3.7bp; trend bear: 6 trades, mean -22.1bp; trend bull: 239 trades, mean +0.3bp; vol calm: 27 trades, mean -3.8bp; vol high: 5 trades, mean +92.9bp; vol normal: 213 trades, mean -2.0bp.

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
* Backtest mean 7.15 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Trades settled: 6. Mean -12.15 bp, total -73 bp, t -1.04.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 6 trades, mean -12.15 bp, total -73 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.29 bp per trade. Expected total 19.7 bp, 2 sigma floor -259.0 bp.
* Alarms: none.
* Results by regime: gamma pos: 6 trades, mean -12.1bp; lab intraday: 6 trades, mean -12.1bp; trades 1: 6 trades, mean -12.1bp.

## ES_QUIET_ORB_ES, stage WATCH since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 4.85 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## ES_QUIET_ORB_NQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 1. Mean -39.63 bp, total -40 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 1 trades, mean -39.63 bp, total -40 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 9.18 bp per trade. Expected total 9.2 bp, 2 sigma floor -168.8 bp.
* Alarms: none.
* Results by regime: gamma pos: 1 trades, mean -39.6bp; lab intraday: 1 trades, mean -39.6bp; trades 1: 1 trades, mean -39.6bp.

## OVERNIGHT_SPY, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: DEMOTED (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 8. Mean 20.47 bp, total +164 bp, t 1.63.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 8 trades, mean 20.47 bp, total +164 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 2.02 bp per trade. Expected total 16.2 bp, 2 sigma floor -360.8 bp.
* Alarms: none.
* Results by regime: gamma pos: 8 trades, mean +20.5bp; lab overnight: 8 trades, mean +20.5bp.

## OVERNIGHT_QQQ, stage TESTED since 2026-09-29
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 8. Mean 31.19 bp, total +250 bp, t 1.72.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 8 trades, mean 31.19 bp, total +250 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 3.57 bp per trade. Expected total 28.6 bp, 2 sigma floor -480.1 bp.
* Alarms: none.
* Results by regime: gamma pos: 8 trades, mean +31.2bp; lab overnight: 8 trades, mean +31.2bp.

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
* Backtest mean 56.14 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Backtest mean 3.78 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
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
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: not passed.
* Backtest mean 5.37 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## GLD_DONCHIAN55, stage TESTED since 2026-10-06
* Evidence status from the latest evidence receipt: REPLAY_ONLY (replay never counts as forward proof; desk/EVIDENCE.md has the table).
* Trades settled: 0. Mean n/a bp, total +0 bp, t n/a.
* FORWARD rows (intent written before the entry, or a capture proven by timestamps): 0 trades, mean n/a bp, total +0 bp. RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): 0 trades, mean n/a bp, total +0 bp. Replay rows (walk forward replay of history, not counted for small live): 0 trades, mean n/a bp, total +0 bp.
* Test gate: passed.
* Backtest mean 126.69 bp per trade. Expected total 0.0 bp, 2 sigma floor 0.0 bp.
* Alarms: none.
* Results by regime: no settled trades yet.

## Evidence counts
* Forward (settled intents and verified captures): 4 trades. Reconstructed after the fact (not forward evidence): 41 trades.
* Intents written by the genie: 15 (4 priced, 11 waiting for their entry or exit session).

## Haircut score, family wise counts and adjusted tests

Haircut score: The haircut score is a heuristic from the t statistic (the normal CDF of half the clustered t). It is not a calibrated probability that a selected strategy is real and it ignores how many variants were tried.

Variants tried in the ledger: 55 ids, 190 runs, 18 passed the harness gate. Adjusted test: Holm p at most 0.05 and deflated Sharpe at least 0.95.

| family | variants tried | runs | passed the gate | pass the adjusted test too |
|---|---|---|---|---|
| Connors rules | 3 | 9 | 3 | 3 |
| calendar and seasonal | 8 | 25 | 4 | 3 |
| crypto | 1 | 4 | 0 | 0 |
| event and earnings | 7 | 22 | 1 | 1 |
| intraday lab (NQ, ES, overnight ETFs) | 18 | 72 | 5 | 1 |
| other | 1 | 2 | 0 | 0 |
| overnight and dips | 4 | 13 | 4 | 4 |
| pairs | 2 | 6 | 1 | 1 |
| trend and momentum | 8 | 27 | 0 | 0 |
| volatility and gamma | 3 | 10 | 0 | 0 |
| QQQ 0DTE far OTM buys (outputs/robust/r14_100x.md), reported only | 264 | n/a | 0 | 0 |
| earnings wings (outputs/robust/r14_100x.md), reported only | 66 | n/a | 0 | 0 |
| chart breakouts (outputs/robust/breakouts.md), reported only | 232 | n/a | 3 | 1 |

| id | family | n | t | haircut score | Holm p | deflated Sharpe | gate | adjusted test |
|---|---|---|---|---|---|---|---|---|
| bk_connors_cumrsi | Connors rules | 416 | 5.21 | 0.995 | 0.000 | 1.00 | passed | passes |
| bk_connors_double7 | Connors rules | 518 | 4.76 | 0.991 | 0.000 | 1.00 | passed | passes |
| bk_connors_rsi2 | Connors rules | 413 | 5.57 | 0.997 | 0.000 | 1.00 | passed | passes |
| g_turn_of_month | calendar and seasonal | 303 | 3.97 | 0.976 | 0.000 | 0.99 | passed | passes |
| monday_rebound_qqq | calendar and seasonal | 340 | 3.50 | 0.960 | 0.001 | 0.98 | passed | passes |
| tlt_monthend_lastday | calendar and seasonal | 285 | 3.01 | 0.934 | 0.006 | 0.94 | passed | FLAGGED FOR REVIEW |
| tom_spy | calendar and seasonal | 298 | 4.06 | 0.979 | 0.000 | 0.99 | passed | passes |
| g_earnings_gap_cont | event and earnings | 1390 | 3.45 | 0.958 | 0.002 | 0.98 | passed | passes |
| lab:ES_QUIET_ORB_NQ | intraday lab (NQ, ES, overnight ETFs) | 406 | 2.11 | 0.854 | 0.244 | 0.60 | passed | FLAGGED FOR REVIEW |
| lab:NOISE_BAND_NQ | intraday lab (NQ, ES, overnight ETFs) | 1894 | 3.26 | 0.948 | 0.009 | 0.92 | passed | FLAGGED FOR REVIEW |
| lab:ORB_LONG_1R_NQ | intraday lab (NQ, ES, overnight ETFs) | 1546 | 2.39 | 0.884 | 0.126 | 0.70 | passed | FLAGGED FOR REVIEW |
| lab:OVERNIGHT_QQQ | intraday lab (NQ, ES, overnight ETFs) | 6935 | 3.52 | 0.961 | 0.004 | 0.95 | passed | passes |
| lab:OVERNIGHT_SPY | intraday lab (NQ, ES, overnight ETFs) | 8477 | 2.96 | 0.931 | 0.025 | 0.87 | passed | FLAGGED FOR REVIEW |
| g_iwm_overnight_dip | overnight and dips | 1219 | 3.23 | 0.947 | 0.001 | 0.98 | passed | passes |
| g_spy_overnight_dip | overnight and dips | 1273 | 3.82 | 0.972 | 0.000 | 1.00 | passed | passes |
| overnight_dip_spy | overnight and dips | 1182 | 4.72 | 0.991 | 0.000 | 1.00 | passed | passes |
| w41_overnight_tug_sector | overnight and dips | 20163 | 4.25 | 0.983 | 0.000 | 1.00 | passed | passes |
| bk_chan_pairs_ewa_ewc | pairs | 468 | 4.37 | 0.986 | 0.000 | 1.00 | passed | passes |

Flagged for review (passed the gate, fail the adjusted test, no automatic demotion): lab:ES_QUIET_ORB_NQ, lab:NOISE_BAND_NQ, lab:ORB_LONG_1R_NQ, lab:OVERNIGHT_SPY, tlt_monthend_lastday.

## Promotions and demotions this week
* EARNINGS_GAP_CONT: PAPER to OFF on 2026-10-02 because listed as off in ladder_human.json
* bk_connors_rsi2: IDEA to TESTED on 2026-10-02 because bk_connors_rsi2, n 413, P 0.997, placebo p 0.001
* bk_connors_cumrsi: IDEA to TESTED on 2026-10-02 because bk_connors_cumrsi, n 416, P 0.995, placebo p 0.0
* bk_connors_double7: IDEA to TESTED on 2026-10-02 because bk_connors_double7, n 518, P 0.991, placebo p 0.002
* bk_chan_pairs_ewa_ewc: IDEA to TESTED on 2026-10-02 because bk_chan_pairs_ewa_ewc, n 468, P 0.986, placebo p 0.035
* w41_overnight_tug_sector: IDEA to TESTED on 2026-10-03 because w41_overnight_tug_sector, n 20157, P 0.983, placebo p 0.005
* SPY_NEG_GAMMA_5D: IDEA to TESTED on 2026-10-03 because r15 gamma proxy: long SPY at a negative gamma close, 5 sessions, n 734 after burn in, net of 2bp; headline +57bp n 765 P 0.94 included 31 burn in days. Overlaps the dip edges. Registered by the Round 15 setup, not by the harness card
* NQ_PDH_PDL_BREAK: IDEA to WATCH on 2026-10-06 because breakouts.md 6 Oct 2026 A1|t0=30|stop=open|exit=TR|on=0 (sha256 b3ee30d50fad7353): n 1274, mean 5.37 bp per trade, haircut score 0.94, Holm p 0.066, DSR 0.686, study verdict KEEP TESTING. REPLAY_ONLY, flagged for review: best variant of 24 in its family, chosen after the fact; Holm p 0.066 is above 0.05 (adjusted test not passed)
* GLD_DONCHIAN55: IDEA to TESTED on 2026-10-06 because breakouts.md 6 Oct 2026 B1|N=55|k=2 (sha256 da12a6cd62aa3c31): n 77, mean 126.69 bp per trade, haircut score 0.915, Holm p 0.018, DSR 0.987, study verdict PROMOTE. REPLAY_ONLY, flagged for review: best of 6 variants in the GLD family, chosen after the fact; a gold bull run sample: the last two years average +268 bp a trade, and buy and hold gold made 3.9 bp a day

## Summary
33 edges are on the ladder: 6 at PAPER, 1 at OFF, 11 at WATCH, 15 at TESTED. 1152 paper trades have settled in total. The best average so far is BTC_DROP10_BOUNCE at +1232.5 bp a trade. No edge is below its floor. 9 stage changes this week. Nothing here is live: promotion to small live is Rajiv's decision only.
