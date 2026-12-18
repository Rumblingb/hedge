# Paper tests: Zarattini noise breakout on crypto, same weekday momentum, Gengar Polymarket rule

Research only. No orders, no accounts, no credentials, no Reddit. Run 2026-09-28. Scripts: t1.py, t2.py in this folder (raw output t1_out.txt, t2_out.txt). Data for test 1 reused from /home/claude/research/cryptoHF/data (OKX perp, OKX spot, Coinbase spot 1m, 364 days, BTC ETH SOL, complete). Test 2 uses yfinance daily. Test 3 read only on the Mac.

## Bottom line

* Test 1 noise area breakout on crypto: DEAD at taker cost. Gross edge is 0 to 10bp per trade, cost is 10bp round trip. Nothing reaches the 0.85 gate at taker. The 13:30 UTC anchor looks alive gross in the older half (13 to 23bp per trade) and is negative or flat in the newer half for BTC and SOL. The SMA100 long only version has 50 to 140 trades, mostly negative.
* Test 2 same weekday momentum: DEAD. It adds nothing beyond time series momentum, and wrong weekday placebos do as well.
* Test 3 Gengar rule: CANNOT BE TESTED on this parquet. The file holds no priced or spot rows inside the 240s to 10s window, and the up price column is a 0.50 placeholder on all but 33 of 232,725 rows. So there is no verdict on the rule and no evidence for it. Unproven, not dead by data.

## Protocol

Halves: H1 older half of trades or days, H2 newer half, reported separately. t is mean over a standard error clustered by day (sum of demeaned trade pnl per day; entry day for test 1). Costs per round trip: taker 10bp (5bp a side). Maker columns: nM0 = 2bp round trip (1bp a side), nM4 = 4bp round trip (2bp a side). Maker rows assume fills with no adverse selection, so they are upper bounds. P = Normal CDF of (0.5 times net mean) over the clustered standard error, gate 0.85. Placebo p = share of 300 random entry runs with mean gross at or above the actual mean gross (same number of trades, same hold times, random day, random check time, random side for two sided runs). Entries are at the close of the check bar (generous). Perp funding ignored.

## Test 1: noise area breakout (ssrn_4729284), crypto port

Rules as coded. Day anchored at (a) 00:00 UTC with 24h session, or (b) 13:30 UTC (14:30 UK) with 6.5h session. Band at minute m = session open x (1 +/- mean over prior 14 sessions of |close_m / open - 1|). Check every 30 minutes. Long if close above upper band and above session VWAP, short if below lower band and below VWAP (entering on the wrong side of VWAP would stop out at once). Exit when close crosses back through max(upper, VWAP) for longs or min(lower, VWAP) for shorts, checked at the 30 minute marks, or at session end. Re-entry allowed later in the same session. Unit sizing (no vol target). SMA version: BTC daily close above its 100 day SMA (prior UTC day), long only, all three coins traded on the BTC regime. First 14 sessions are warmup, so about 350 sessions are used.

Key: g = gross bp per trade, nT = net at taker, nM0 and nM4 = net at maker, P(T/M0/M4) = haircut probability at taker, maker 1bp a side, maker 2bp a side, plc_p = random entry placebo p, hold_min = average hold in minutes.

Summary:
* Anchor (a) 00:00 UTC, both sides: n about 900 to 1000 per coin, gross between -2.4 and +3.1bp, t below 0.7. Dead.
* Anchor (a), SMA100 long only: BTC gross +13bp (n about 110, t 1.2, H1 -5bp, H2 +33bp), ETH H1 -21bp at t -3.7, SOL mixed. Taker P 0.56 at best. Dead.
* Anchor (b) 13:30 UTC, both sides: gross 5.4 to 11bp, t 1.2 to 1.8, placebo p 0.01 to 0.07 (gross better than random entry), n about 410 to 470. Taker net -4.7 to +0.9bp, P 0.30 to 0.53. Maker P 0.64 to 0.77. H1 gross 13 to 23bp, H2 gross -5.6 to +5.2bp; BTC and SOL flip negative in H2 on all three venues. Best taker half is SOL Coinbase H1 nT +13bp P 0.75, still under the gate, and H2 is -14bp. Dead at taker; maker rows are upper bounds and fail the halves test for BTC and SOL.
* Anchor (b), SMA100 long only: BTC was below its SMA most of the year, so only 50 to 72 trades. Gross -9 to +5bp, all net negative at taker. Dead.
* Venue (OKX perp, OKX spot, Coinbase) makes no difference.

Per line detail:

```
a_0000UTC_24h perp both BTC | ALL n=961 g=0.35 t=0.10 nT=-9.65 nM0=-1.65 nM4=-3.65 P(T/M0/M4)=0.08/0.40/0.29 | plc_p=0.42 plc_mean=0.05 hold_min=180
    H1 n=475 g=-0.46 t=-0.08 nT=-10.46 nM0=-2.46 nM4=-4.46 P(T/M0/M4)=0.17/0.41/0.34
    H2 n=486 g=1.14 t=0.29 nT=-8.86 nM0=-0.86 nM4=-2.86 P(T/M0/M4)=0.13/0.46/0.36
a_0000UTC_24h perp both ETH | ALL n=913 g=3.05 t=0.65 nT=-6.95 nM0=1.05 nM4=-0.95 P(T/M0/M4)=0.23/0.54/0.46 | plc_p=0.17 plc_mean=-0.05 hold_min=186
    H1 n=428 g=3.81 t=0.49 nT=-6.19 nM0=1.81 nM4=-0.19 P(T/M0/M4)=0.34/0.55/0.50
    H2 n=485 g=2.37 t=0.42 nT=-7.63 nM0=0.37 nM4=-1.63 P(T/M0/M4)=0.25/0.51/0.44
a_0000UTC_24h perp both SOL | ALL n=1032 g=-2.41 t=-0.61 nT=-12.41 nM0=-4.41 nM4=-6.41 P(T/M0/M4)=0.06/0.29/0.21 | plc_p=0.74 plc_mean=-0.07 hold_min=174
    H1 n=483 g=-4.11 t=-0.63 nT=-14.11 nM0=-6.11 nM4=-8.11 P(T/M0/M4)=0.14/0.32/0.27
    H2 n=549 g=-0.91 t=-0.20 nT=-10.91 nM0=-2.91 nM4=-4.91 P(T/M0/M4)=0.12/0.38/0.30
a_0000UTC_24h perp filtSMA_long BTC | ALL n=108 g=13.47 t=1.20 nT=3.47 nM0=11.47 nM4=9.47 P(T/M0/M4)=0.56/0.70/0.66 | plc_p=0.02 plc_mean=-0.71 hold_min=185
    H1 n=55 g=-4.93 t=-0.68 nT=-14.93 nM0=-6.93 nM4=-8.93 P(T/M0/M4)=0.15/0.32/0.27
    H2 n=53 g=32.57 t=1.53 nT=22.57 nM0=30.57 nM4=28.57 P(T/M0/M4)=0.70/0.76/0.75
a_0000UTC_24h perp filtSMA_long ETH | ALL n=129 g=-3.98 t=-0.48 nT=-13.98 nM0=-5.98 nM4=-7.98 P(T/M0/M4)=0.20/0.36/0.32 | plc_p=0.60 plc_mean=-1.05 hold_min=159
    H1 n=56 g=-21.15 t=-3.69 nT=-31.15 nM0=-23.15 nM4=-25.15 P(T/M0/M4)=0.00/0.02/0.01
    H2 n=73 g=9.18 t=0.68 nT=-0.82 nM0=7.18 nM4=5.18 P(T/M0/M4)=0.49/0.60/0.58
a_0000UTC_24h perp filtSMA_long SOL | ALL n=143 g=4.57 t=0.44 nT=-5.43 nM0=2.57 nM4=0.57 P(T/M0/M4)=0.40/0.55/0.51 | plc_p=0.28 plc_mean=-1.06 hold_min=161
    H1 n=78 g=-10.96 t=-1.61 nT=-20.96 nM0=-12.96 nM4=-14.96 P(T/M0/M4)=0.06/0.17/0.14
    H2 n=65 g=23.20 t=1.08 nT=13.20 nM0=21.20 nM4=19.20 P(T/M0/M4)=0.62/0.69/0.67
a_0000UTC_24h spot both BTC | ALL n=982 g=-0.45 t=-0.14 nT=-10.45 nM0=-2.45 nM4=-4.45 P(T/M0/M4)=0.06/0.36/0.25 | plc_p=0.53 plc_mean=-0.11 hold_min=176
    H1 n=489 g=-1.59 t=-0.30 nT=-11.59 nM0=-3.59 nM4=-5.59 P(T/M0/M4)=0.14/0.37/0.30
    H2 n=493 g=0.69 t=0.17 nT=-9.31 nM0=-1.31 nM4=-3.31 P(T/M0/M4)=0.12/0.43/0.34
a_0000UTC_24h spot both ETH | ALL n=932 g=2.74 t=0.58 nT=-7.26 nM0=0.74 nM4=-1.26 P(T/M0/M4)=0.22/0.53/0.45 | plc_p=0.21 plc_mean=-0.04 hold_min=181
    H1 n=442 g=2.84 t=0.37 nT=-7.16 nM0=0.84 nM4=-1.16 P(T/M0/M4)=0.32/0.52/0.47
    H2 n=490 g=2.65 t=0.47 nT=-7.35 nM0=0.65 nM4=-1.35 P(T/M0/M4)=0.26/0.52/0.45
a_0000UTC_24h spot both SOL | ALL n=1017 g=-1.41 t=-0.35 nT=-11.41 nM0=-3.41 nM4=-5.41 P(T/M0/M4)=0.08/0.33/0.25 | plc_p=0.65 plc_mean=-0.28 hold_min=176
    H1 n=483 g=-4.06 t=-0.63 nT=-14.06 nM0=-6.06 nM4=-8.06 P(T/M0/M4)=0.14/0.32/0.27
    H2 n=534 g=0.99 t=0.21 nT=-9.01 nM0=-1.01 nM4=-3.01 P(T/M0/M4)=0.17/0.46/0.38
a_0000UTC_24h spot filtSMA_long BTC | ALL n=110 g=13.09 t=1.18 nT=3.09 nM0=11.09 nM4=9.09 P(T/M0/M4)=0.56/0.69/0.66 | plc_p=0.04 plc_mean=-0.43 hold_min=181
    H1 n=57 g=-4.45 t=-0.62 nT=-14.45 nM0=-6.45 nM4=-8.45 P(T/M0/M4)=0.16/0.33/0.28
    H2 n=53 g=31.95 t=1.49 nT=21.95 nM0=29.95 nM4=27.95 P(T/M0/M4)=0.70/0.76/0.74
a_0000UTC_24h spot filtSMA_long ETH | ALL n=132 g=-3.34 t=-0.39 nT=-13.34 nM0=-5.34 nM4=-7.34 P(T/M0/M4)=0.22/0.38/0.33 | plc_p=0.58 plc_mean=-1.03 hold_min=153
    H1 n=59 g=-20.36 t=-3.75 nT=-30.36 nM0=-22.36 nM4=-24.36 P(T/M0/M4)=0.00/0.02/0.01
    H2 n=73 g=10.42 t=0.73 nT=0.42 nM0=8.42 nM4=6.42 P(T/M0/M4)=0.51/0.62/0.59
a_0000UTC_24h spot filtSMA_long SOL | ALL n=139 g=7.55 t=0.70 nT=-2.45 nM0=5.55 nM4=3.55 P(T/M0/M4)=0.45/0.60/0.56 | plc_p=0.19 plc_mean=-0.56 hold_min=166
    H1 n=74 g=-9.67 t=-1.31 nT=-19.67 nM0=-11.67 nM4=-13.67 P(T/M0/M4)=0.09/0.22/0.18
    H2 n=65 g=27.14 t=1.26 nT=17.14 nM0=25.14 nM4=23.14 P(T/M0/M4)=0.65/0.72/0.70
a_0000UTC_24h cb both BTC | ALL n=972 g=-0.79 t=-0.24 nT=-10.79 nM0=-2.79 nM4=-4.79 P(T/M0/M4)=0.05/0.34/0.24 | plc_p=0.66 plc_mean=0.06 hold_min=179
    H1 n=482 g=-1.81 t=-0.34 nT=-11.81 nM0=-3.81 nM4=-5.81 P(T/M0/M4)=0.14/0.36/0.29
    H2 n=490 g=0.20 t=0.05 nT=-9.80 nM0=-1.80 nM4=-3.80 P(T/M0/M4)=0.11/0.41/0.32
a_0000UTC_24h cb both ETH | ALL n=917 g=2.33 t=0.49 nT=-7.67 nM0=0.33 nM4=-1.67 P(T/M0/M4)=0.21/0.51/0.43 | plc_p=0.23 plc_mean=-0.22 hold_min=186
    H1 n=429 g=2.61 t=0.34 nT=-7.39 nM0=0.61 nM4=-1.39 P(T/M0/M4)=0.32/0.52/0.46
    H2 n=488 g=2.08 t=0.37 nT=-7.92 nM0=0.08 nM4=-1.92 P(T/M0/M4)=0.24/0.50/0.43
a_0000UTC_24h cb both SOL | ALL n=1011 g=-0.99 t=-0.24 nT=-10.99 nM0=-2.99 nM4=-4.99 P(T/M0/M4)=0.09/0.36/0.27 | plc_p=0.58 plc_mean=-0.29 hold_min=179
    H1 n=473 g=-4.07 t=-0.61 nT=-14.07 nM0=-6.07 nM4=-8.07 P(T/M0/M4)=0.15/0.33/0.27
    H2 n=538 g=1.72 t=0.36 nT=-8.28 nM0=-0.28 nM4=-2.28 P(T/M0/M4)=0.20/0.49/0.41
a_0000UTC_24h cb filtSMA_long BTC | ALL n=112 g=12.49 t=1.15 nT=2.49 nM0=10.49 nM4=8.49 P(T/M0/M4)=0.55/0.69/0.65 | plc_p=0.04 plc_mean=-0.88 hold_min=179
    H1 n=59 g=-5.87 t=-0.83 nT=-15.87 nM0=-7.87 nM4=-9.87 P(T/M0/M4)=0.13/0.29/0.24
    H2 n=53 g=32.93 t=1.56 nT=22.93 nM0=30.93 nM4=28.93 P(T/M0/M4)=0.71/0.77/0.75
a_0000UTC_24h cb filtSMA_long ETH | ALL n=131 g=-2.44 t=-0.28 nT=-12.44 nM0=-4.44 nM4=-6.44 P(T/M0/M4)=0.24/0.40/0.36 | plc_p=0.58 plc_mean=-1.21 hold_min=157
    H1 n=60 g=-16.74 t=-2.49 nT=-26.74 nM0=-18.74 nM4=-20.74 P(T/M0/M4)=0.02/0.08/0.06
    H2 n=71 g=9.65 t=0.66 nT=-0.35 nM0=7.65 nM4=5.65 P(T/M0/M4)=0.50/0.60/0.58
a_0000UTC_24h cb filtSMA_long SOL | ALL n=143 g=7.00 t=0.66 nT=-3.00 nM0=5.00 nM4=3.00 P(T/M0/M4)=0.44/0.59/0.56 | plc_p=0.23 plc_mean=0.76 hold_min=164
    H1 n=75 g=-12.17 t=-1.68 nT=-22.17 nM0=-14.17 nM4=-16.17 P(T/M0/M4)=0.06/0.16/0.13
    H2 n=68 g=28.14 t=1.38 nT=18.14 nM0=26.14 nM4=24.14 P(T/M0/M4)=0.67/0.74/0.72
b_1330UTC_6.5h perp both BTC | ALL n=413 g=5.80 t=1.28 nT=-4.20 nM0=3.80 nM4=1.80 P(T/M0/M4)=0.32/0.66/0.58 | plc_p=0.04 plc_mean=-0.21 hold_min=107
    H1 n=218 g=14.26 t=2.00 nT=4.26 nM0=12.26 nM4=10.26 P(T/M0/M4)=0.62/0.81/0.76
    H2 n=195 g=-3.66 t=-0.71 nT=-13.66 nM0=-5.66 nM4=-7.66 P(T/M0/M4)=0.09/0.29/0.23
b_1330UTC_6.5h perp both ETH | ALL n=421 g=9.46 t=1.60 nT=-0.54 nM0=7.46 nM4=5.46 P(T/M0/M4)=0.48/0.74/0.68 | plc_p=0.03 plc_mean=0.18 hold_min=106
    H1 n=218 g=15.13 t=1.53 nT=5.13 nM0=13.13 nM4=11.13 P(T/M0/M4)=0.60/0.75/0.71
    H2 n=203 g=3.36 t=0.55 nT=-6.64 nM0=1.36 nM4=-0.64 P(T/M0/M4)=0.29/0.54/0.48
b_1330UTC_6.5h perp both SOL | ALL n=472 g=7.66 t=1.38 nT=-2.34 nM0=5.66 nM4=3.66 P(T/M0/M4)=0.42/0.69/0.63 | plc_p=0.07 plc_mean=0.01 hold_min=97
    H1 n=236 g=20.89 t=2.23 nT=10.89 nM0=18.89 nM4=16.89 P(T/M0/M4)=0.72/0.84/0.82
    H2 n=236 g=-5.58 t=-0.95 nT=-15.58 nM0=-7.58 nM4=-9.58 P(T/M0/M4)=0.09/0.26/0.21
b_1330UTC_6.5h perp filtSMA_long BTC | ALL n=52 g=-8.65 t=-1.02 nT=-18.65 nM0=-10.65 nM4=-12.65 P(T/M0/M4)=0.14/0.27/0.23 | plc_p=0.82 plc_mean=-0.66 hold_min=104
    H1 n=20
    H2 n=32 g=-5.46 t=-0.44 nT=-15.46 nM0=-7.46 nM4=-9.46 P(T/M0/M4)=0.27/0.38/0.35
b_1330UTC_6.5h perp filtSMA_long ETH | ALL n=53 g=-6.21 t=-0.57 nT=-16.21 nM0=-8.21 nM4=-10.21 P(T/M0/M4)=0.23/0.35/0.32 | plc_p=0.71 plc_mean=1.17 hold_min=105
    H1 n=23
    H2 n=30 g=-5.25 t=-0.30 nT=-15.25 nM0=-7.25 nM4=-9.25 P(T/M0/M4)=0.33/0.42/0.40
b_1330UTC_6.5h perp filtSMA_long SOL | ALL n=72 g=4.39 t=0.37 nT=-5.61 nM0=2.39 nM4=0.39 P(T/M0/M4)=0.41/0.54/0.51 | plc_p=0.32 plc_mean=-1.53 hold_min=91
    H1 n=35 g=2.51 t=0.22 nT=-7.49 nM0=0.51 nM4=-1.49 P(T/M0/M4)=0.37/0.51/0.47
    H2 n=37 g=6.16 t=0.30 nT=-3.84 nM0=4.16 nM4=2.16 P(T/M0/M4)=0.46/0.54/0.52
b_1330UTC_6.5h spot both BTC | ALL n=409 g=5.89 t=1.28 nT=-4.11 nM0=3.89 nM4=1.89 P(T/M0/M4)=0.33/0.66/0.58 | plc_p=0.03 plc_mean=0.08 hold_min=107
    H1 n=219 g=13.64 t=1.89 nT=3.64 nM0=11.64 nM4=9.64 P(T/M0/M4)=0.60/0.79/0.75
    H2 n=190 g=-3.05 t=-0.58 nT=-13.05 nM0=-5.05 nM4=-7.05 P(T/M0/M4)=0.11/0.32/0.25
b_1330UTC_6.5h spot both ETH | ALL n=419 g=10.85 t=1.84 nT=0.85 nM0=8.85 nM4=6.85 P(T/M0/M4)=0.53/0.77/0.72 | plc_p=0.01 plc_mean=0.15 hold_min=106
    H1 n=219 g=16.03 t=1.64 nT=6.03 nM0=14.03 nM4=12.03 P(T/M0/M4)=0.62/0.76/0.73
    H2 n=200 g=5.17 t=0.83 nT=-4.83 nM0=3.17 nM4=1.17 P(T/M0/M4)=0.35/0.60/0.54
b_1330UTC_6.5h spot both SOL | ALL n=476 g=7.56 t=1.35 nT=-2.44 nM0=5.56 nM4=3.56 P(T/M0/M4)=0.41/0.69/0.62 | plc_p=0.03 plc_mean=0.09 hold_min=97
    H1 n=235 g=20.11 t=2.12 nT=10.11 nM0=18.11 nM4=16.11 P(T/M0/M4)=0.70/0.83/0.80
    H2 n=241 g=-4.67 t=-0.78 nT=-14.67 nM0=-6.67 nM4=-8.67 P(T/M0/M4)=0.11/0.29/0.23
b_1330UTC_6.5h spot filtSMA_long BTC | ALL n=52 g=-7.37 t=-0.84 nT=-17.37 nM0=-9.37 nM4=-11.37 P(T/M0/M4)=0.16/0.30/0.26 | plc_p=0.77 plc_mean=-0.50 hold_min=104
    H1 n=20
    H2 n=32 g=-5.29 t=-0.42 nT=-15.29 nM0=-7.29 nM4=-9.29 P(T/M0/M4)=0.27/0.39/0.36
b_1330UTC_6.5h spot filtSMA_long ETH | ALL n=55 g=-7.33 t=-0.70 nT=-17.33 nM0=-9.33 nM4=-11.33 P(T/M0/M4)=0.20/0.33/0.29 | plc_p=0.73 plc_mean=0.67 hold_min=101
    H1 n=23
    H2 n=32 g=-7.13 t=-0.44 nT=-17.13 nM0=-9.13 nM4=-11.13 P(T/M0/M4)=0.30/0.39/0.37
b_1330UTC_6.5h spot filtSMA_long SOL | ALL n=72 g=5.30 t=0.43 nT=-4.70 nM0=3.30 nM4=1.30 P(T/M0/M4)=0.42/0.55/0.52 | plc_p=0.31 plc_mean=-1.63 hold_min=94
    H1 n=35 g=6.71 t=0.54 nT=-3.29 nM0=4.71 nM4=2.71 P(T/M0/M4)=0.45/0.58/0.54
    H2 n=37 g=3.97 t=0.19 nT=-6.03 nM0=1.97 nM4=-0.03 P(T/M0/M4)=0.44/0.52/0.50
b_1330UTC_6.5h cb both BTC | ALL n=411 g=5.35 t=1.18 nT=-4.65 nM0=3.35 nM4=1.35 P(T/M0/M4)=0.30/0.64/0.56 | plc_p=0.05 plc_mean=0.04 hold_min=107
    H1 n=221 g=12.97 t=1.84 nT=2.97 nM0=10.97 nM4=8.97 P(T/M0/M4)=0.58/0.78/0.74
    H2 n=190 g=-3.51 t=-0.66 nT=-13.51 nM0=-5.51 nM4=-7.51 P(T/M0/M4)=0.10/0.30/0.24
b_1330UTC_6.5h cb both ETH | ALL n=423 g=9.96 t=1.71 nT=-0.04 nM0=7.96 nM4=5.96 P(T/M0/M4)=0.50/0.75/0.70 | plc_p=0.02 plc_mean=0.53 hold_min=106
    H1 n=224 g=14.64 t=1.54 nT=4.64 nM0=12.64 nM4=10.64 P(T/M0/M4)=0.60/0.75/0.71
    H2 n=199 g=4.69 t=0.75 nT=-5.31 nM0=2.69 nM4=0.69 P(T/M0/M4)=0.34/0.58/0.52
b_1330UTC_6.5h cb both SOL | ALL n=462 g=9.62 t=1.69 nT=-0.38 nM0=7.62 nM4=5.62 P(T/M0/M4)=0.49/0.75/0.69 | plc_p=0.05 plc_mean=0.19 hold_min=100
    H1 n=232 g=22.99 t=2.43 nT=12.99 nM0=20.99 nM4=18.99 P(T/M0/M4)=0.75/0.87/0.84
    H2 n=230 g=-3.86 t=-0.63 nT=-13.86 nM0=-5.86 nM4=-7.86 P(T/M0/M4)=0.13/0.32/0.26
b_1330UTC_6.5h cb filtSMA_long BTC | ALL n=50 g=-8.74 t=-1.01 nT=-18.74 nM0=-10.74 nM4=-12.74 P(T/M0/M4)=0.14/0.27/0.23 | plc_p=0.84 plc_mean=-0.31 hold_min=106
    H1 n=20
    H2 n=30 g=-3.61 t=-0.27 nT=-13.61 nM0=-5.61 nM4=-7.61 P(T/M0/M4)=0.31/0.42/0.39
b_1330UTC_6.5h cb filtSMA_long ETH | ALL n=53 g=-5.26 t=-0.47 nT=-15.26 nM0=-7.26 nM4=-9.26 P(T/M0/M4)=0.25/0.37/0.34 | plc_p=0.69 plc_mean=1.21 hold_min=105
    H1 n=23
    H2 n=30 g=-4.39 t=-0.25 nT=-14.39 nM0=-6.39 nM4=-8.39 P(T/M0/M4)=0.34/0.43/0.41
b_1330UTC_6.5h cb filtSMA_long SOL | ALL n=72 g=3.48 t=0.29 nT=-6.52 nM0=1.48 nM4=-0.52 P(T/M0/M4)=0.39/0.52/0.49 | plc_p=0.35 plc_mean=-1.85 hold_min=93
    H1 n=35 g=3.09 t=0.27 nT=-6.91 nM0=1.09 nM4=-0.91 P(T/M0/M4)=0.38/0.52/0.48
    H2 n=37 g=3.86 t=0.19 nT=-6.14 nM0=1.86 nM4=-0.14 P(T/M0/M4)=0.44/0.52/0.50
```

## Test 2: same weekday momentum

Data: yfinance daily close, BTC-USD from 2014-09, ETH-USD from 2017-11, SOL-USD from 2020-04, last partial day dropped. Also BTC since 2022 alone. Feature: mean return on the same weekday over the prior 4 to 20 weeks (17 values). Position: sign of the feature, held the next day close to close. TSMOM benchmarks: sign of mean daily return over days 28 to 140 back, and sign of the last 30 day return. Costs: 5bp taker or 1bp maker per side on each position change. t is per day (each day its own cluster); regressions use Newey West, 7 lags.

Results (bp per day, gross unless stated):
* BTC full sample: SWM gross +3.7, t 0.70. Net taker -1.5 (P 0.44), net maker +2.6 (P 0.60). H1 +6.2, H2 +1.1. Regression: SWM t 0.51, and 0.09 once TSMOM is added. Wrong weekday placebos average +5.8 (range -1.1 to +10.5), so the true weekday is no better than a wrong one. Sign shuffle p 0.57.
* BTC since 2022: SWM gross -0.3, t -0.05. Dead.
* ETH: gross +9.3, t 1.22, H1 +21.7, H2 -3.0. Net taker +4.0 (P 0.60). Regression t 0.51, 0.09 with TSMOM. Placebo offsets average +4.3, sign shuffle p 0.25.
* SOL: gross +11.2, t 0.89, H1 +15.4, H2 +7.1. Net taker +6.4 (P 0.60). Regression t 0.48, 0.03 with TSMOM. Placebo offsets average +14.8 (higher than the real one), sign shuffle p 0.42.
* Beyond TSMOM: SWM pnl has zero alpha against TSMOM pnl (BTC -2.8, ETH +5.4, SOL +1.1 bp per day, NW t under 0.8). SWM only works when it agrees with TSMOM (BTC +15bp at t 2.3 when they agree, -18bp when they disagree). It is a noisy copy of trend and long drift.
* Single lags k=4..20 alone: mixed signs, no stable lag. Weekday pattern unstable.
* Side finding, not asked: plain 30 day TSMOM on BTC since 2014 shows +17bp per day net of taker at t 3.3, P 0.95, both halves positive (P 0.88 each). It is 12 years of a mostly rising asset, so treat as beta, not a new edge. Since 2022 it is 8.5bp at t 1.3 and H2 is 2bp.

Full output:

```
BTC 2014-09-18 to 2026-09-27 n=4393 used=4253
  reg swm: swm: b=3.3bp/sd t=0.51
  reg ts: ts: b=5.9bp/sd t=0.84
  reg ts30: ts30: b=8.4bp/sd t=1.21
  reg swm+ts: swm: b=0.6bp/sd t=0.09 ts: b=5.6bp/sd t=0.76
  reg swm+ts30: swm: b=2.4bp/sd t=0.38 ts30: b=8.1bp/sd t=1.17
  SWM4-20 gross: n=4253 mean=3.7bp/day t=0.70 P50=0.64 | H1 6.2 t=0.76 P=0.65 | H2 1.1 t=0.17 P=0.53
  SWM4-20 taker5: n=4253 mean=-1.5bp/day t=-0.28 P50=0.44 | H1 1.0 t=0.12 P=0.52 | H2 -3.9 t=-0.61 P=0.38
  SWM4-20 maker1: n=4253 mean=2.6bp/day t=0.50 P50=0.60 | H1 5.2 t=0.63 P=0.62 | H2 0.1 t=0.01 P=0.50
  TSMOM28-140 gross: n=4253 mean=16.1bp/day t=3.08 P50=0.94 | H1 23.8 t=2.88 P=0.93 | H2 8.5 t=1.31 P=0.74
  TSMOM28-140 taker5: n=4253 mean=15.8bp/day t=3.01 P50=0.93 | H1 23.4 t=2.84 P=0.92 | H2 8.1 t=1.25 P=0.73
  TSMOM28-140 maker1: n=4253 mean=16.1bp/day t=3.06 P50=0.94 | H1 23.7 t=2.88 P=0.92 | H2 8.4 t=1.30 P=0.74
  TSMOM30d gross: n=4253 mean=17.8bp/day t=3.40 P50=0.96 | H1 19.9 t=2.41 P=0.89 | H2 15.8 t=2.44 P=0.89
  TSMOM30d taker5: n=4253 mean=17.1bp/day t=3.26 P50=0.95 | H1 19.2 t=2.33 P=0.88 | H2 15.0 t=2.31 P=0.88
  TSMOM30d maker1: n=4253 mean=17.7bp/day t=3.37 P50=0.95 | H1 19.7 t=2.39 P=0.88 | H2 15.7 t=2.41 P=0.89
  SWM pnl alpha vs TSMOM pnl: alpha=-2.8bp/day (NW t~-0.57) beta=0.40 corr=0.40 (gross)
  SWM when agree with TSMOM (gross, no cost): n=2787 mean=15.1 t=2.25
  SWM when disagree with TSMOM (gross, no cost): n=1466 mean=-18.1 t=-2.17
  placebo: actual gross 3.7; wrong-weekday offsets mean 5.8 range [-1.1,10.5]; sign-shuffle p(|sim|>=|act|)=0.574
  single lag k=4..20 gross bp/day: 6 2 8 0 19 4 6 3 10 6 -3 -4 -1 -3 5 -7 -4
  SWM gross by weekday Mon..Sun: 15 11 -4 27 2 2 -26
BTC_since2022 2022-01-01 to 2026-09-27 n=1731 used=1591
  reg swm: swm: b=8.8bp/sd t=1.24
  reg ts: ts: b=2.2bp/sd t=0.37
  reg ts30: ts30: b=4.0bp/sd t=0.67
  reg swm+ts: swm: b=9.4bp/sd t=1.26 ts: b=-1.6bp/sd t=-0.25
  reg swm+ts30: swm: b=8.5bp/sd t=1.20 ts30: b=3.4bp/sd t=0.56
  SWM4-20 gross: n=1591 mean=-0.3bp/day t=-0.05 P50=0.49 | H1 0.5 t=0.05 P=0.51 | H2 -1.2 t=-0.14 P=0.47
  SWM4-20 taker5: n=1591 mean=-5.7bp/day t=-0.88 P50=0.33 | H1 -4.7 t=-0.48 P=0.40 | H2 -6.6 t=-0.78 P=0.35
  SWM4-20 maker1: n=1591 mean=-1.4bp/day t=-0.22 P50=0.46 | H1 -0.5 t=-0.05 P=0.49 | H2 -2.3 t=-0.27 P=0.45
  TSMOM28-140 gross: n=1591 mean=8.4bp/day t=1.30 P50=0.74 | H1 16.6 t=1.71 P=0.80 | H2 0.2 t=0.02 P=0.50
  TSMOM28-140 taker5: n=1591 mean=7.9bp/day t=1.23 P50=0.73 | H1 16.2 t=1.67 P=0.80 | H2 -0.3 t=-0.03 P=0.49
  TSMOM28-140 maker1: n=1591 mean=8.3bp/day t=1.28 P50=0.74 | H1 16.5 t=1.70 P=0.80 | H2 0.1 t=0.01 P=0.50
  TSMOM30d gross: n=1591 mean=9.3bp/day t=1.45 P50=0.77 | H1 15.9 t=1.64 P=0.79 | H2 2.8 t=0.33 P=0.57
  TSMOM30d taker5: n=1591 mean=8.5bp/day t=1.32 P50=0.75 | H1 15.2 t=1.57 P=0.78 | H2 1.9 t=0.22 P=0.54
  TSMOM30d maker1: n=1591 mean=9.2bp/day t=1.43 P50=0.76 | H1 15.8 t=1.63 P=0.79 | H2 2.6 t=0.31 P=0.56
  SWM pnl alpha vs TSMOM pnl: alpha=-2.9bp/day (NW t~-0.48) beta=0.30 corr=0.30 (gross)
  SWM when agree with TSMOM (gross, no cost): n=1015 mean=6.3 t=0.77
  SWM when disagree with TSMOM (gross, no cost): n=576 mean=-12.0 t=-1.14
  placebo: actual gross -0.3; wrong-weekday offsets mean 3.8 range [0.1,11.4]; sign-shuffle p(|sim|>=|act|)=0.961
  single lag k=4..20 gross bp/day: 8 -2 -5 -5 10 -8 3 15 4 5 3 -12 8 -5 5 -1 -9
  SWM gross by weekday Mon..Sun: -13 42 -25 6 18 -9 -21
ETH 2017-11-10 to 2026-09-27 n=3244 used=3104
  reg swm: swm: b=4.2bp/sd t=0.51
  reg ts: ts: b=8.3bp/sd t=0.90
  reg ts30: ts30: b=9.6bp/sd t=1.14
  reg swm+ts: swm: b=0.8bp/sd t=0.09 ts: b=7.9bp/sd t=0.79
  reg swm+ts30: swm: b=3.4bp/sd t=0.41 ts30: b=9.3bp/sd t=1.11
  SWM4-20 gross: n=3104 mean=9.3bp/day t=1.22 P50=0.73 | H1 21.7 t=1.73 P=0.81 | H2 -3.0 t=-0.35 P=0.43
  SWM4-20 taker5: n=3104 mean=4.0bp/day t=0.52 P50=0.60 | H1 16.6 t=1.32 P=0.75 | H2 -8.7 t=-0.99 P=0.31
  SWM4-20 maker1: n=3104 mean=8.3bp/day t=1.08 P50=0.71 | H1 20.7 t=1.65 P=0.80 | H2 -4.2 t=-0.47 P=0.41
  TSMOM28-140 gross: n=3104 mean=14.0bp/day t=1.82 P50=0.82 | H1 34.2 t=2.73 P=0.91 | H2 -6.2 t=-0.71 P=0.36
  TSMOM28-140 taker5: n=3104 mean=13.8bp/day t=1.80 P50=0.82 | H1 34.0 t=2.71 P=0.91 | H2 -6.5 t=-0.73 P=0.36
  TSMOM28-140 maker1: n=3104 mean=13.9bp/day t=1.82 P50=0.82 | H1 34.1 t=2.72 P=0.91 | H2 -6.3 t=-0.71 P=0.36
  TSMOM30d gross: n=3104 mean=21.9bp/day t=2.86 P50=0.92 | H1 31.8 t=2.54 P=0.90 | H2 12.0 t=1.36 P=0.75
  TSMOM30d taker5: n=3104 mean=21.2bp/day t=2.76 P50=0.92 | H1 31.2 t=2.49 P=0.89 | H2 11.1 t=1.26 P=0.74
  TSMOM30d maker1: n=3104 mean=21.8bp/day t=2.84 P50=0.92 | H1 31.7 t=2.53 P=0.90 | H2 11.8 t=1.34 P=0.75
  SWM pnl alpha vs TSMOM pnl: alpha=5.4bp/day (NW t~0.70) beta=0.28 corr=0.28 (gross)
  SWM when agree with TSMOM (gross, no cost): n=1938 mean=18.7 t=1.90
  SWM when disagree with TSMOM (gross, no cost): n=1166 mean=-6.2 t=-0.50
  placebo: actual gross 9.3; wrong-weekday offsets mean 4.3 range [-9.2,16.3]; sign-shuffle p(|sim|>=|act|)=0.251
  single lag k=4..20 gross bp/day: 3 14 12 2 7 -11 6 16 11 6 1 2 8 -0 12 -5 9
  SWM gross by weekday Mon..Sun: 33 17 9 -13 3 6 10
SOL 2020-04-11 to 2026-09-27 n=2361 used=2221
  reg swm: swm: b=6.6bp/sd t=0.48
  reg ts: ts: b=12.1bp/sd t=0.89
  reg ts30: ts30: b=38.8bp/sd t=2.42
  reg swm+ts: swm: b=0.5bp/sd t=0.03 ts: b=11.9bp/sd t=0.75
  reg swm+ts30: swm: b=1.8bp/sd t=0.13 ts30: b=38.6bp/sd t=2.36
  SWM4-20 gross: n=2221 mean=11.2bp/day t=0.89 P50=0.67 | H1 15.4 t=0.71 P=0.64 | H2 7.1 t=0.54 P=0.61
  SWM4-20 taker5: n=2221 mean=6.4bp/day t=0.51 P50=0.60 | H1 10.4 t=0.48 P=0.59 | H2 2.4 t=0.19 P=0.54
  SWM4-20 maker1: n=2221 mean=10.3bp/day t=0.81 P50=0.66 | H1 14.4 t=0.66 P=0.63 | H2 6.2 t=0.47 P=0.59
  TSMOM28-140 gross: n=2221 mean=23.5bp/day t=1.85 P50=0.82 | H1 21.0 t=0.97 P=0.69 | H2 25.9 t=1.99 P=0.84
  TSMOM28-140 taker5: n=2221 mean=23.1bp/day t=1.82 P50=0.82 | H1 20.6 t=0.95 P=0.68 | H2 25.5 t=1.96 P=0.84
  TSMOM28-140 maker1: n=2221 mean=23.4bp/day t=1.85 P50=0.82 | H1 20.9 t=0.96 P=0.68 | H2 25.8 t=1.99 P=0.84
  TSMOM30d gross: n=2221 mean=27.7bp/day t=2.19 P50=0.86 | H1 38.0 t=1.75 P=0.81 | H2 17.4 t=1.34 P=0.75
  TSMOM30d taker5: n=2221 mean=26.9bp/day t=2.13 P50=0.86 | H1 37.2 t=1.71 P=0.80 | H2 16.6 t=1.28 P=0.74
  TSMOM30d maker1: n=2221 mean=27.5bp/day t=2.17 P50=0.86 | H1 37.8 t=1.74 P=0.81 | H2 17.2 t=1.32 P=0.75
  SWM pnl alpha vs TSMOM pnl: alpha=1.1bp/day (NW t~0.11) beta=0.43 corr=0.43 (gross)
  SWM when agree with TSMOM (gross, no cost): n=1498 mean=25.7 t=1.62
  SWM when disagree with TSMOM (gross, no cost): n=723 mean=-18.8 t=-0.91
  placebo: actual gross 11.2; wrong-weekday offsets mean 14.8 range [-3.0,28.7]; sign-shuffle p(|sim|>=|act|)=0.423
  single lag k=4..20 gross bp/day: 4 -6 23 18 -5 -7 14 9 13 10 18 4 -4 -1 1 7 1
  SWM gross by weekday Mon..Sun: -10 19 36 -1 29 2 5
```

## Test 3: Gengar Polymarket BTC 5m oracle lag rule (Mac, read only)

Access: read only, python3 with pandas and pyarrow. Nothing written, moved or deleted, no config, env, auth or key files opened, /Users/brain/hedge not touched. The sibling parquet files in the same folder were checked for row counts only.

File: btc_5m_resolved_all_features.parquet, 232,725 rows, 616 markets (312 resolved Up, 304 Down). Window ends run from 2026-04-07 00:35 UTC to 2026-04-09 03:50 UTC, so this is about 2 days of 5 minute markets.

Columns (dtype): market_id str; ts int64 (unix seconds); up_price, down_price, up_price_delta, down_price_delta float; question str; volume float; resolution int8; start_ts, end_ts int64; target_up_win, target_down_win int32; parsed_strike, spot_distance_to_strike, spot_distance_to_strike_pct, seconds_to_expiry_bucket, avg_spread, up_ob_mid, down_ob_mid, up_bid_depth, up_ask_depth, down_bid_depth, down_ask_depth, up_depth_imbalance, down_depth_imbalance float; ob_rows, trade_count int64; trade_usdc, buy_usdc, sell_usdc, trade_flow_imbalance, avg_trade_price, spot_price, spot_delta, spot_ret_1bar, spot_mom_3bar, spot_mom_12bar, spot_vol_12bar, spot_vol_48bar float.
There is no ask price column, only avg_spread and the mid.

Why the rule cannot run:
* Rows with any spot or order book data: only 1,193 of 232,725 (612 markets), about 2 per market. They sit at 300s and 0s before the end (565 and 536 rows), a few earlier. Zero fall in the 240s to 10s window.
* The 126,940 rows inside 10 to 240 seconds before the end carry only up_price and down_price, and those equal 0.500 on all but 33 rows (13 markets in the whole file), so it is a default fill, not a live quote. up_ob_mid, spot_price, spot momentum, depth and flow are null there.
* parsed_strike and distance to strike are entirely null. start_ts is the market creation time (up to a day before the window), so the window open must be end_ts minus 300.
* The spot move, the Brownian probability and the ask cannot be built. Borrowing an outside BTC price would still leave no real price to buy at, so I did not fake it.
* The two top25 files hold 55 and 38 spot rows, none in the window.
Result: n = 0. No win rate, PnL, t, halves or P. Needed: best ask and spot every second or so inside each window, over many days. Even then 616 markets over 2 days is too short for a P of 0.85 across two halves. Fee reference: 0.07 x p x (1-p) per share is 1.75 cents at p 0.50 and 1.0 cent at p 0.85.

Timestamp bias check: ts is integer unix seconds and the price rows are event stamped (about one per second in busy stretches), which looks like a public trade or book feed, so the 2.2 second late print bias could be present in up_price and trade timing. It cannot be confirmed from the file because there is no capture time column beside the source time. The spot column is stamped on 300 second boundaries, so a 2 second lag moves the window end spot by about 1 to 2bp, small against the 6bp trigger but large against a 5 cent edge measured in the last 10 seconds. A backtest on such stamps would see prices later than a live bot did, and lag rules would look better than they trade. Flagged as likely, unverified.

Verdict: untestable here. Not proven, not dead by data. Do not fund it on this file.
