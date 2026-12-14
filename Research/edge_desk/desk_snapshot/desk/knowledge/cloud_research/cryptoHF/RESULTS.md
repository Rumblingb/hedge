# Crypto majors, 1m and 5m microstructure research (BTC, ETH, SOL)

Research only. Public read only endpoints, no accounts, no orders, no credentials, no Reddit. Run 2026-09-28. All scripts are in this folder (dl_*.py download, t1 to t9 tests, lib.py stats). Raw outputs are in out/ and t5_out.txt.

## Bottom line

Every test is dead once costs are charged. No rule passes the 0.85 gate at taker cost (5bp per side, 10bp round trip). No rule passes at a realistic maker cost either (1 to 2bp per side, so 2 to 4bp round trip). The only rows that clear 0.85 do so at exactly zero fees on resting orders, with fills assumed free of adverse selection, and their gross edge is 0.4 to 4bp per trade, unstable across halves or below any real fee. That is not a business.

Real but tiny effects exist (t of 2.5 to 4 clustered by day): 1m lead lag, top of hour drift, UK hour 12 five minute reversal, Coinbase premium predicting OKX SOL for one minute, USDT premium mean reversion. Each is between 0.1 and 4bp gross. Costs are 10bp (taker) or 2 to 4bp (maker), or 20bp for the four leg venue spread.

## Data actually obtained

| item | coverage |
|---|---|
| OKX 1m candles, perp and spot, BTC ETH SOL | 364 days (2025-09-28 to 2026-09-28), about 525k bars each, complete |
| Coinbase 1m candles, BTC-USD ETH-USD SOL-USD | 364 days, complete (minutes with no trade forward filled) |
| Coinbase BTC-USD trades with taker side | 26 days (2026-09-02 to 09-28), aggregated to 1m |
| OKX spot BTC-USDT trades with taker side | 5.8 days (2026-09-22 to 09-28) |
| OKX BTC-USDT-SWAP trades with taker side | 0.9 day only. About 2,600 trades a minute and 100 per request, so a long history is not practical. Treat as anecdote. |
| OKX open interest | 1H bars: last 60 days. 5m bars: last 5 days. 1D bars: 1,003 days. All three coins. |
| OKX funding | 98 days (295 settlements) per coin. BitMEX XBTUSD funding 10 years, priced for the last 1,000 days. |

The history endpoint on OKX reaches back well over 400 days for candles. Trades on OKX only reach back about 3 months and are too dense for long pulls.

## Protocol used

* Halves: H1 is the older half of the sample, H2 the newer half. Reported separately everywhere.
* t stat: mean per trade over a standard error clustered by UTC day (sum of demeaned trade pnl per day). For the trade flow samples under 10 days I clustered by 4 hour block and say so.
* Costs per round trip: taker 10bp (5bp a side). Maker cases: RT 4bp (2bp a side), RT 2bp (1bp a side) and RT 0. Four leg venue spread trades pay double.
* P(edge>0) with 50% haircut = Normal CDF of (0.5 times net mean) divided by the clustered standard error. Gate is 0.85.
* Placebo: sign shuffle of the position against the same returns (300 to 500 draws), or for scans over hours, slots or windows, the permutation distribution of the maximum |t| across the whole grid.
* Signals use information known at the bar close. Entries are at that same close price unless a delay is stated. That is generous, since real fills come later.
* Candle closes on two venues are not perfectly synchronous. Cross venue effects at 1m can be partly stale last trade noise. That flatters lead lag and premium reversion.
* Maker numbers assume the resting order fills at the quoted price at no adverse selection. In practice fills happen when price moves against you, so treat maker rows as an upper bound.
* Multiple testing: roughly 600 rule variants were looked at. A t of 2.5 is expected to appear by chance many times.

## Test 1: 5 minute direction (last 5m or 15m return predicting the next 5m)

Data: OKX perp and Coinbase spot, 364 days, about 105k non overlapping 5m bars per coin. Trade at the close, hold 5 minutes.

* All bars, sign of last 5m return (momentum): gross BTC -0.04bp (t -0.8), ETH -0.01 (t -0.3), SOL -0.02 (t -0.2). Last 15m: BTC -0.07 (t -1.8), ETH -0.02, SOL -0.14 (t -2.4, slight reversal). Cost is 10bp. Dead.
* Only after big moves (last 5m return above 3 trailing 1 day sigmas): BTC +0.55bp (n 1,971, t 0.8), ETH +1.17 (n 1,993, t 1.4), SOL +0.85 (n 1,803, t 0.7). Halves agree in sign but neither is significant. Coinbase spot: +0.8, +1.6, +1.1. Momentum of about 1bp on about 5 trades a day. Dead as taker, P at RT4 is 0.01 to 0.09.
* By UK hour: the strongest pocket is reversal in UK hour 12 (BTC gross +0.58bp, t 3.51, halves +0.65 and +0.51, both t 2.5, Coinbase replicates at +0.60, t 3.57). It beats the placebo max t across 24 hours (3.51 vs 3.10 at the 95th percentile) only barely. ETH peaks at UK hour 13 (+0.89, t 2.9, H2 only t 1.1) and SOL at UK hour 21 (+0.81, t 2.9). Effect is 0.6 to 0.9bp against 10bp. Dead. (Listed as C6 below.)
* By volatility regime (trailing 1h realised vol against its own 7 day terciles): no regime is above 0.2bp gross. BTC mid vol shows slight reversal (-0.17bp, t -2.8). Dead.
* 1 minute version: sign of last 1m return, next 1m, 525k trades per coin. Gross 0.01, 0.00 and -0.01bp (t below 1, Coinbase BTC t 2.2 at 0.02bp). Dead.

Verdict: dead.

## Test 2: Lead lag at 1 minute

* BTC leads ETH and SOL on the same venue? Barely. OKX perp: BTC to SOL next minute correlation 0.010, beta 0.016. BTC to ETH: beta -0.009, nothing. Coinbase: BTC to SOL beta 0.011. ETH to SOL on OKX beta 0.020 (corr 0.018). These betas mean a 10bp BTC minute moves SOL by about 0.1 to 0.2bp in the next minute. Gross per trade (all minutes, sign trade): 0.04bp (OKX BTC to SOL, t 2.3), 0.10bp (Coinbase, t 5.8), 0.07bp (ETH to SOL, t 3.9). Statistically real, economically 100 times too small.
* Only after extreme leader moves (over 4 sigma): OKX BTC to SOL +0.55bp (n 3,678, t 0.8, H1 -0.04, H2 +1.16), Coinbase +0.41bp. Over 5 sigma about +0.5bp on 5 trades a day. Dead as taker, P at RT4 0.00 to 0.08, at RT0 only 0.6.
* OKX perp against Coinbase spot: same minute correlation 0.98 to 0.99. At lag plus or minus 1 the correlation is between -0.02 and +0.005 for all three coins, so neither venue leads by a minute and where there is a sign it is negative (bounce). Perp to spot with over 4 sigma perp moves: +0.15bp (t 0.5). OKX perp to OKX spot the same, nothing.
* Size in bp against cost: best case 1bp gross against 10bp taker or 2 to 4bp maker.

Verdict: dead.

## Test 3: Cross venue premium (Coinbase USD against OKX USDT spot)

* Premium mean is -4.7bp (Coinbase cheaper, USDT trades a little rich), standard deviation 6 to 7bp for BTC and ETH (SOL is noisier at 12.9bp). It is very persistent: 1 minute autocorrelation 0.98, 1 day autocorrelation 0.83 for BTC.
* Mean reversion is real but small. When the premium is more than 2 sigma from its trailing 1 day mean, the spread closes by about 0.9bp (BTC, 1h hold, n 827, t 8.6, halves 0.84 and 0.99), 1.7bp (ETH), 1.6bp (SOL, t 2.2). A spread trade needs four fills (two venues, in and out): 20bp taker, 8bp at maker 2bp a side, 4bp at 1bp a side. Only passes at zero fee (P 1.00 for BTC, 0.86 for SOL). Also the 1m closes are asynchronous, so some of this reversion is measurement noise you cannot trade. Dead.
* Does the premium predict BTC, ETH or SOL direction? Rule: Coinbase rich (z above 2) means long OKX spot. With entry at the same close, hold 1h: BTC +2.0bp (t 2.4), ETH +1.5bp (t 1.4), SOL +4.4bp (n 5,445, t 3.7, placebo p 0.00, halves +6.2 and +2.8). Delay the entry by just one minute and BTC drops to +1.2bp (t 1.4), ETH +0.8bp and SOL to +3.0bp with H2 only +1.2bp (t 1.1). Horizons 4h and 1d: no stable sign (SOL 1d +33bp, t 1.8, H2 t 0.6, P at taker 0.73). Premium level against next 1h, 4h, 1d return correlation is 0.00 to 0.04. Net of taker cost negative for every horizon below 1d; the 1d rows have 350 events and unstable halves.

Verdict: dead. SOL 1h with zero entry delay is the only thing to watch (see C7).

## Test 4: Order flow imbalance (taker side from public trades)

Contemporaneous check first: signed volume against the same minute return has correlation 0.32 (Coinbase), 0.38 (OKX spot), 0.51 (OKX perp), so the side labels are right and the flow is informative about the present, not the future.

* Coinbase BTC-USD, 26 days, 37.5k minutes, clustered by day. Next 1m from last 1m imbalance: slight reversal, gross -0.04bp (imbalance above 0), -0.10bp (above 0.6, t -2.8, placebo p 0.01). Large signed volume spikes (over 2 sigma) +0.55bp (n 1,244, t 2.0). Next 5m from last 5m: 0.07bp (t 0.7). Extreme 5m signed volume (over 3 sigma, n 174) +2.6bp (t 1.5, H1 +0.3, H2 +5.7).
* OKX spot BTC-USDT, 5.8 days, clustered by 4 hour block. Next 1m continuation: +0.20bp when imbalance is above 0.6 (n 3,435, t 2.9, placebo p 0.01). Next 5m: -0.7bp (t -1.6), no signal.
* OKX perp BTC, 0.9 day, n 1,319 minutes: 1m continuation +0.2 to +0.6bp, too short to trust.
* The two venues disagree in sign at 1 minute (Coinbase reversal, OKX continuation), which points to noise plus microstructure, not a stable edge. Every version is under 1bp except the tiny extreme buckets.

Verdict: dead. History is short (26 days at best) so absence is weakly informed, but the size is nowhere near the 10bp hurdle.

## Test 5: Open interest and funding changes (perp)

* Hourly OI (last 60 days): trade continuation when OI rises, fade when OI falls, lookbacks 1h and 4h, horizons 1h, 4h, 24h. BTC: OI down fade at 4h horizon -10.6bp gross (t -2.6, placebo p 0.02) means the opposite sign, and H1 -20.4, H2 -0.2, so unstable. ETH and SOL: all rows under 10bp with t under 1.4. The 24h horizon has 30 observations, no power. Quadrant means (OI up or down, price up or down) are inconsistent across the three coins.
* Daily OI (1,003 days, 3 coins): continuation and exhaustion rules at 1d and 3d horizons. BTC 3d continuation +43bp (t 1.5, H1 66, H2 20, placebo p 0.14), SOL 1d +22bp (t 1.3). ETH 1d fading OI rises -29bp (t -2.0, p 0.06). None consistent across coins or halves, all inside the daily noise. Uncond drift over the window is about +2 to +7bp a day.
* Funding change (this settlement minus last, 98 days OKX): next 8h and 24h. Correlation with next 8h return: BTC -0.10, ETH +0.09, SOL -0.05. Signs flip by coin. ETH fading funding rises for 24h gave +63bp (t 2.3, placebo p 0.02, n 97) but BTC gave +12 and SOL -8 for the same rule. BitMEX XBTUSD, 10 years of funding and 1,000 days of prices, n 2,963 at 8h: fade +1.3bp (t 0.6); at 24h fade -11.7bp (t -1.8). Dead. (Funding level fades are already known dead and were not retested.)

Verdict: dead.

## Test 6: Event windows

Times in UTC, since OKX funds at 00:00, 08:00 and 16:00 UTC. UK time is UTC+1 in summer.

* Pre funding drift (long the 30 minutes into funding, pooled over 3 settlements a day, n 1,092): BTC -0.76bp (t -0.7), ETH -1.92 (t -1.4), SOL -0.95 (t -0.6). Post funding 30 minutes: +0.21, -0.47, -1.37, all t under 0.8. Split by funding rate sign (98 days): SOL with the funding rate in the bottom quartile shows a pre funding fall of -14bp (t -3.2, n 73) but BTC and ETH show nothing in the same cell. One of 24 conditional cells. Dead.
* 30 minute slots across the UTC day: the largest is 13:00 to 13:30 UTC on BTC, mean -4.13bp (t -2.7). Placebo max t across the 48 slots is 3.2 (p 0.24), so it does not beat chance. It is also a regime effect: H1 (Sep 2025 to Mar 2026) is -0.3bp and H2 is +8.6bp when shorting, and it lives only in the 2026 daylight saving months (-6.5bp, t -3.2) against -1.1bp (t -0.5) in the winter months. Not reproduced in ETH or SOL (t -0.9, -1.3). (C1 below.)
* Top of the hour: shorting the first five minutes (:00 to :05) of every hour makes +0.41bp (BTC), +0.60 (ETH), +0.66 (SOL) per trade, t about 2.5 for all three, 24 trades a day, both halves positive. The best of 12 five minute windows in an hour has max |t| 2.5 to 2.6, which is right at the placebo 95th percentile (2.5 to 2.6). Other tested hour windows (buy :55 sell :05, buy :50 sell :00, buy :30 sell :00) are all inside 0.7bp. Half a bp is smaller than any fee. (C2 below.)

Verdict: dead.

## Test 7: Survivors table

Nothing survives at taker cost, and nothing survives at 1 to 2bp a side maker cost. Below are the rules that came closest, with the full protocol columns. P columns are for taker RT10 / maker RT4 / maker RT2 / maker RT0 (four leg rows use RT20 / 8 / 4 / 0). Turnover is trades per day in brackets after n.

| id | rule | n (per day) | gross bp | net taker RT10 | net maker RT4 / RT2 / RT0 | t (day clusters) | H1 g (t) | H2 g (t) | P(edge>0, 50% haircut) T / M4 / M2 / M0 | placebo | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | OKX BTC perp: short 13:00 to 13:30 UTC, daily | 364 (1.0) | 4.13 | -5.87 | 0.13 / 2.13 / 4.13 | 2.73 | -0.34 (-0.2) | 8.59 (4.3) | 0.03 / 0.52 / 0.76 / 0.91 | best of 48 slots; max|t| obs 2.72 vs placebo p95 3.20, p=0.24 | dead: H1 zero, only 2026 DST months |
| C2 | OKX BTC perp: short first 5 min of every hour (:00 to :05) | 8759 (24.1) | 0.41 | -9.59 | -3.59 / -1.59 / 0.41 | 2.48 | 0.31 (1.2) | 0.51 (2.4) | 0.00 / 0.00 / 0.00 / 0.89 | best of 12 windows; max|t| obs 2.48 vs placebo p95 2.58 | dead: gross under any fee |
| C2 | OKX ETH perp: short first 5 min of every hour (:00 to :05) | 8759 (24.1) | 0.60 | -9.40 | -3.40 / -1.40 / 0.60 | 2.57 | 0.46 (1.2) | 0.73 (2.7) | 0.00 / 0.00 / 0.00 / 0.90 | best of 12 windows; max|t| obs 2.57 vs placebo p95 2.49 | dead: gross under any fee |
| C2 | OKX SOL perp: short first 5 min of every hour (:00 to :05) | 8759 (24.1) | 0.66 | -9.34 | -3.34 / -1.34 / 0.66 | 2.59 | 0.51 (1.3) | 0.81 (2.6) | 0.00 / 0.00 / 0.00 / 0.90 | best of 12 windows; max|t| obs 2.59 vs placebo p95 2.63 | dead: gross under any fee |
| C6 | OKX BTC perp: fade last 5m return during UK hour 12 (5m hold) | 4380 (12.0) | 0.58 | -9.42 | -3.42 / -1.42 / 0.58 | 3.51 | 0.65 (2.5) | 0.51 (2.5) | 0.00 / 0.00 / 0.00 / 0.96 | shuffle p=0.003; best of 24 hours | dead: 0.6bp gross |
| C3 | OKX BTC 1m move > 4 sd, trade SOL perp same direction next 1m | 3678 (10.1) | 0.55 | -9.45 | -3.45 / -1.45 / 0.55 | 0.78 | -0.04 (-0.0) | 1.16 (1.9) | 0.00 / 0.01 / 0.15 / 0.65 | shuffle p=0.40 | dead |
| C7 | CB SOL premium z>2 vs OKX spot (long OKX if CB rich), 1h hold, entry delay 0m | 5445 (15.0) | 4.44 | -5.56 | 0.44 / 2.44 / 4.44 | 3.66 | 6.23 (2.9) | 2.77 (2.4) | 0.01 / 0.57 / 0.84 / 0.97 | shuffle p=0.00 | dead as taker; only delay 0, zero cost passes |
| C7 | CB SOL premium z>2 vs OKX spot (long OKX if CB rich), 1h hold, entry delay 1m | 5445 (15.0) | 3.00 | -7.00 | -1.00 / 1.00 / 3.00 | 2.28 | 4.89 (2.0) | 1.24 (1.1) | 0.00 / 0.35 / 0.65 / 0.87 | shuffle p=0.01 | dead as taker; only delay 0, zero cost passes |
| C7 | CB BTC premium z>2 vs OKX spot (long OKX if CB rich), 1h hold, entry delay 0m | 4114 (11.3) | 2.01 | -7.99 | -1.99 / 0.01 / 2.01 | 2.36 | 2.60 (1.8) | 1.45 (1.5) | 0.00 / 0.12 / 0.50 / 0.88 | shuffle p=0.01 | dead |
| C7 | CB BTC premium z>2 vs OKX spot (long OKX if CB rich), 1h hold, entry delay 1m | 4114 (11.3) | 1.20 | -8.80 | -2.80 / -0.80 / 1.20 | 1.39 | 1.39 (1.0) | 1.01 (1.1) | 0.00 / 0.05 / 0.32 / 0.76 | shuffle p=0.17 | dead |
| C4 | BTC: CB vs OKX spot premium |z|>2, trade the spread back, 1h hold (4 legs: taker RT20, maker RT8/4/0) | 827 (2.3) | 0.91 | -19.09 | -7.09 / -3.09 / 0.91 | 8.62 | 0.84 (7.6) | 0.99 (5.4) | 0.00 / 0.00 / 0.00 / 1.00 | n/a | dead: 1 to 2bp move, 4 fills |
| C4 | SOL: CB vs OKX spot premium |z|>2, trade the spread back, 1h hold (4 legs: taker RT20, maker RT8/4/0) | 612 (1.7) | 1.63 | -18.37 | -6.37 / -2.37 / 1.63 | 2.17 | 0.83 (0.6) | 2.52 (15.7) | 0.00 / 0.00 / 0.06 / 0.86 | n/a | dead: 1 to 2bp move, 4 fills |

Reading the table:
* Survives as a taker (P at RT10 at or above 0.85): none. The best taker P is 0.03.
* Survives only as a maker: none at RT4 or RT2. At RT0 (zero fee resting orders, free fills) C1, C2, C4, C6 and C7 (SOL, BTC delay 0) pass 0.85 or come close. That needs a fee rebate that cancels the whole spread crossing, plus fills that ignore adverse selection. Not a realistic case, so call them dead.
* Closest to a real maker candidate: C7 SOL (Coinbase premium leads OKX SOL for an hour). It needs entry inside the same minute, P 0.84 at RT2, then decays once you are one minute late (P 0.65 at RT2, H2 only t 1.1).

## What I would do next (only if you want to continue)

1. Real quote data (L2 books) for the two or three effects that are real but tiny: C7, C2, C6. Candle closes hide the spread and the fill problem, and quotes would tell whether a resting order could catch them.
2. Cross exchange futures basis and perp funding spread across OKX, Deribit and BitMEX as a carry structure, not a direction bet. Costs are lower per unit of edge for carry than for 1m direction.
3. Do not spend more time on 1m or 5m direction at taker cost. The typical move is 8 to 14bp per 5 minutes and predictable content is under 1bp.

## Files

* data/ raw and aggregated pulls (candles, trades aggregated to 1m, OI, funding).
* t1.py 5m direction, t2.py lead lag, t3.py premium, t4.py flow, t5.py OI and funding, t6.py t6b.py events, t8.py robustness (entry delay, UK hour, hour windows), t9.py survivors table, lib.py stats and placebo.
* out/ printed outputs. t5_out.txt OI and funding.
