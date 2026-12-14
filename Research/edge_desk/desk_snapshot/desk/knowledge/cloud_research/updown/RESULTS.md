# Up or Down short crypto markets: stale quote research

Research only. Public read only endpoints, no accounts, no orders. Run date 28 Sep 2026 (all times UTC unless stated; UK is BST = UTC+1 until 25 Oct).
Code and raw data are in this folder (pull_*.py, anaA.py, anaB.py, bt.py, lag.py, evbt.py, live_an.py; pm_*.json, tr_*.json, kr_ticks.json, live_*.json).

## 1. Mechanics (verified from gamma API market fields and Polymarket docs)

Polymarket BTC/ETH/SOL Up or Down (slugs btc-updown-5m-<start_unix>, btc-updown-15m-<start_unix>; series ids 10684 for BTC 5m, 10192 for BTC 15m; ETH and SOL 5m and 15m exist; 1H, 4H, daily also exist).
- Resolution: "Up" if the price at the END of the window is greater than or equal to the price at the START, else "Down". Ties go to Up.
- Source: Chainlink Data Streams BTC/USD (data.chain.link/streams/btc-usd). The rules text says explicitly it is NOT Coinbase or any spot venue.
- Start price: the Chainlink price at the window start, stored on the event as eventMetadata.priceToBeat, and the final as finalPrice. The end price of one window is the priceToBeat of the next (checked). In all 2098 windows I checked, resolution matched finalPrice >= priceToBeat exactly.
- Windows: 5 min and 15 min, back to back, 24/7. Market opens for trading well before the window starts (about an hour for 5m), so the market trades a priced expectation before the reference is even set.
- Fees (docs.polymarket.com/trading/fees, gamma feeSchedule): taker only. Crypto rate 0.07, fee = shares x 0.07 x p x (1 - p), paid in USDC. Example from docs: 100 shares at 0.50 costs 1.75 USDC, i.e. 3.5% of stake at 50c, falling to about 0.7% of stake at 90c. Makers pay 0 and get a 20% share of taker fees as daily rebate (pUSD, minimum 1 pUSD). History: fees started on 15m markets 5 Jan 2026 (older curve, exponent 2, rate 0.25, peak 1.56%), 5m markets launched 12 Feb 2026 with the same curve, all crypto timeframes from 6 Mar 2026. All 3100 windows in my sample carry the 0.07 schedule.
- Tick size 0.01 on the current live 5m market (0.001 shown on older April markets). Minimum order 5 shares. Typical quoted spread 0.01.
- Taker delay: Polymarket changelog says the taker delay on crypto markets was cut from 250ms to 50ms on 17 Aug 2026, then raised to 150ms on 4 Sep 2026. Marketable orders wait that long before matching, which lets makers cancel stale quotes.
- Kalshi equivalent: KXBTC15M exists (also other timeframes). Yes if the average of the 60 seconds of CF Benchmarks BRTI before the end time is at least the average of the 60 seconds before the start time. Different reference (CF Benchmarks, 60s average, not Chainlink spot). Fee type quadratic (standard Kalshi form about 0.07 x p x (1-p) per contract, rounded up to the cent, as far as I know), tick 0.001 below 0.10 and above 0.90, 0.01 between. Live example: 0.45 bid, 0.46 ask, about 3 million contracts traded per 15m market. Not analysed in depth because UK residents cannot use it (section 6).

## 2. Data

- Polymarket BTC 5m: 2100 resolved windows (21 Sep to 28 Sep 2026). BTC 15m: 1000 windows (about 10 days). CLOB prices-history at fidelity 1 gives only about 1 point per minute (9 per 5m window), sampled irregularly. Depth is limited: gamma offset cap stops at about 2100 events.
- Trade level data: data-api.polymarket.com/trades for 700 5m windows and 334 15m windows (every third window), roughly 1400 trades per 5m window, 1 second timestamps.
- Coinbase BTC-USD 1m candles, 13 days. Kraken tick trades (sub millisecond timestamps) for 350 of the 5m windows. A 14 minute live websocket recording of Polymarket books and Coinbase tickers (only one complete 5m window survived disconnects).
- IMPORTANT DATA TRAP: data-api trade timestamps are on chain block times. I matched 124 live websocket trades to their data-api rows by tx hash: data-api timestamp minus true match time is median 2.17 s (p10 1.6, p90 2.9). Without correcting this, the market looks 2 to 3 seconds slow. I subtract 2.2 s from all trade times below. Before this correction the stale quote backtest showed +19% to +49% edge per $1 with t of 2 to 3.6. After correction it vanished. This is a good example of how a fake latency edge shows up in public data.

## 3. Model versus market

Fair P(up) = Phi( ln(S_t / S_0) / (sigma x sqrt(tau)) ), sigma from previous 120 minutes of 1m Coinbase returns. Two versions: A uses Coinbase for both S_t and S_0; B anchors S_0 on the exact Chainlink priceToBeat and applies the recent average Chainlink minus Coinbase basis.

Chainlink versus Coinbase (the reference risk):
- Coinbase direction disagrees with actual resolution in 14.3% of 5m windows (85.7% agreement) and 6.3% of 15m windows (93.7%).
- By size of the window move: under 1bp, agreement about 56% (near coin flip); 1 to 2bp 62%; 2 to 5bp 84%; 5 to 10bp 97%; over 10bp 99.6%.
- Chainlink start price minus Coinbase at the same moment: mean minus 0.5bp, standard deviation 3.0bp (5m), absolute mean 2.1bp. The median absolute 5m move is only about 5bp, so proxy noise is large relative to the signal. One venue is a weak proxy for a multi venue aggregate; Kalshi uses yet another reference.

Calibration and gap (trade level prices at minute marks, no look ahead, Coinbase last completed minute close as spot):
| BTC 5m minute | market Brier | fair A Brier | fair B Brier | mean abs gap (B) |
|---|---|---|---|---|
| 1 | 0.2031 | 0.2205 | 0.2081 | 0.052 |
| 2 | 0.1569 | 0.1850 | 0.1655 | 0.063 |
| 3 | 0.1108 | 0.1407 | 0.1196 | 0.071 |
| 4 | 0.0593 | 0.1087 | 0.0757 | 0.097 |
- On the 1m history data over all 2100 windows, mean absolute gap market versus fair A is 0.114 (5m) and 0.066 (15m). Median 0.082 and 0.046.
- The market beats my model at every minute. Logistic regression of outcome on logit(market) and logit(fair): market coefficient about 1.0 to 1.3 (well calibrated), fair adds nothing (t between minus 2.1 and plus 1.2 across k, one 5m minute 4 result at t 2.0 out of about 60 tests, expected by chance). So the gap is mostly my proxy's noise, not market lag.
- Gap exceeds fee plus half a tick (0.005) in 83% of 5m minute mark observations and 74% of 15m ones. That sounds like opportunity but it is not: trading those signals loses money (section 4). Gaps exceeding fee plus 0.05: 45% and 29%.
- Lag at 1 minute resolution: cannot be measured; market and spot changes are contemporaneous at minute resolution.

Lag at second resolution (Kraken ticks vs trade prints, 350 windows, 5 second changes, timestamps corrected):
- Correlation between market change and spot fair change peaks at lag 0 (0.57) and is about 0 from 10 s onward. Event study: when fair value jumps by 0.06 or more in 2 s (n=1772), the market has already moved 5.8c of the 9.5c move by the trigger, and drifts a further 1.9c in the next second, 2.3c by 2 s, then flat. Sample resolution is 1 second with about plus or minus 0.7 s timestamp jitter, so this bounds the lag at roughly one second, no more.
- Live websocket, millisecond server timestamps (one complete 5m window, 22 jump events, so weak evidence): correlation of 1s changes peaks at a market lag of 0.0 to 0.1 s versus Coinbase mid; falls to 0.5 by plus 0.4 s and near 0 by plus 1.0 s. After a 3c or bigger fair jump the market drifts roughly 1c in 0.1 s, 1.5c in 0.2 s, 2c in 0.3 s and then stops (about 2c total).

## 4. Backtests

Setup: at minute k after window start, spot = last completed Coinbase 1m close (known at that instant). Buy the side (Up or Down) whose fair value exceeds the executed price plus fee by more than a margin. Execution price = first real taker BUY print on that token at least 1 second later (a realistic ask proxy, includes spread). Hold to resolution. Fee 0.07 x p x (1-p) per share. Edge per $1 = profit / (price + fee). t uses independent windows. Halves = first half of sample in time / second half. P(mean>0 after 50% haircut) = Phi(0.5 x mean / se); gate 0.85.

A. Minute mark rule, 5m (margin 0.001, entry 1 s after mark):
| k | n | win | avg price | edge/$1 | t | halves | P(>0, haircut) |
|---|---|---|---|---|---|---|---|
| 1 | 557 | 0.411 | 0.418 | -0.076 | -1.31 | -0.054/-0.098 | 0.26 |
| 2 | 562 | 0.319 | 0.335 | -0.174 | -2.40 | -0.153/-0.195 | 0.12 |
| 3 | 504 | 0.250 | 0.252 | -0.094 | -0.90 | -0.202/+0.013 | 0.33 |
| 4 | 259 | 0.158 | 0.184 | -0.329 | -2.26 | -0.194/-0.463 | 0.13 |
| all | 1882 | 0.306 | 0.316 | -0.145 | -3.28 | -0.134/-0.156 | 0.05 |
(margin 0.01: pooled -0.148, t -3.11; entry 3 s later: similar.) Gross of fee the pooled edge is about -0.10 per $1 (t -2.3): the rule is wrong before costs, because it keeps buying cheap tails where the model is overconfident and the market is calibrated (win 0.306 versus price 0.316).

B. Same rule, 15m (margin 0.001, entry 1 s): pooled n=2913, win 0.387, price 0.408, edge/$1 -0.142, t -4.94, halves -0.119/-0.164, P 0.01. By minute: k=1 -0.164 (t -2.1); k=2 to 8 between -0.16 and +0.04, all |t| below 1.7; k=9 -0.265 (t -3.0); k=11 -0.342 (t -3.3). No minute is positive with t above 0.4. Adding a basis noise term to sigma (2 to 4bp) does not change this (pooled -0.16 to -0.19).

C. Favourites only (price 0.60 to 0.97): 5m k=3 n=50, edge +0.070, t 1.13, P 0.71; 15m k=10 n=60, +0.075, t 1.62, P 0.79; neighbouring minutes negative. Best cells cherry picked from many, under the 0.85 gate, not credible.

D. Second resolution event rule (Kraken spot jump then buy, timestamps corrected, 350 windows, one trade per window, jump 0.06 and gap 0.04): entry +1 s n=250 edge/$1 +0.058 t 0.46; +2 s +0.042 t 0.36; +5 s +0.134 t 0.95; pooled over thresholds and entry delays all t below 1.7, halves flip sign, and profit per share is about -0.01 to 0 (the positive per $1 figures come from averaging cheap contracts). P(>0 after haircut) 0.5 to 0.8, never above 0.85. Without the timestamp correction the same test gave +0.26 to +0.49 and P up to 0.96, which is the artefact described in section 2.

What the data can and cannot show: 1 minute history cannot see anything faster than a minute; trade prints at 1 second cannot see the 0 to 500 ms race that decides this trade; on chain timestamps are blurred by about 0.7 s. Only the live book plus a tick feed (my one recorded window, n=22 events) reaches millisecond scale, and it says the recoverable move is about 2c and takes under half a second. Any real edge needs co located speed and live order book data, and cannot be proven from public history.

## 5. Other checks

- Base rate: Up 49.5% of 5m windows (n=2100, se 1.1pt), 51.8% of 15m (n=1000, se 1.6pt). Not different from 50%. After an Up window, P(Up next) 0.499 versus 0.490 after Down (5m); 15m 0.497 vs 0.535 (n=976, not significant).
- First minute: at start plus 10 s the market price is already 0.505 on average with a standard deviation of 0.136, and it correlates 0.28 with the outcome, so the first seconds are priced actively. At minute 1 market Brier 0.203 versus 0.208 for the model; market coefficient about 1.1. No measurable mispricing. Buying a coin flip at 50c costs 1.75c fee plus about 0.5c half spread and has zero expected gain.
- End of window (5m, first buy print in the last 45 s): at 0.95 to 0.99 the win rate is 98.3% versus price 98.0% (n=119); at 8 s left, 0.95 to 0.99 won 94.7% versus 98.7% paid (n=19, small). Pennies at 0.98 pay about 2c minus about 0.14c fee; one reversal of 2% wipes 50 wins. Cheap tails (under 0.05) win 0.6% to 1.2% at prices of 1.0% to 1.7%: no edge. Chainlink end price can differ from Coinbase by 3bp, so the last 10 s is a coin flip on windows within 3bp of the strike (about 23% of 5m windows moved less than 2bp).
- Spread: buy Up ask plus buy Down ask minus 1 gives median 0.01 (mean 0.006 for 5m) from non simultaneous prints; consistent with the 0.01 tick and quoted spread 0.01.
- Cost of a round trip taker: at 50c about 3.5% fee plus about 1% spread; the market only has to be within about 4c of fair to be unbeatable for a taker.

## 6. Verdict and risks

Edge for a UK retail trader with about 100ms latency: none that I can find, and practically none exists to find. Reasons: (1) the market already prices Chainlink in real time and beats a Coinbase or Kraken based fair value; the residual lag is well under 1 second and worth about 2c at most, while taker cost is 1.75c fee at 50c plus about 0.5c half spread; (2) taker orders wait 150ms after submission, on top of your own 100ms plus signal time; makers can cancel in that window, so the stale side is usually gone; (3) reference basis risk: Coinbase disagrees with Chainlink on resolution in 14% of 5m windows, up to 44% when the window move is under 1bp.

What it would take: a server in the same cloud region as the Polymarket matching engine (I did not verify where it is), websocket feeds from several venues (Coinbase, Kraken, OKX and ideally Binance level data, or the paid Chainlink Data Streams feed itself) with a model of the Chainlink aggregate, the Polymarket CLOB websocket for live book and cancels, sub 50 ms end to end. Taker route needs the 2c move to exceed about 2.5 to 3c of costs, so it only works on rare large jumps. The maker route (quote both sides, cancel on spot jumps, collect spread plus 20% fee rebate, pay zero fee) is the realistic business but it is a market making game against faster firms: adverse selection, inventory to resolution, and it needs live book data to size. Capital: minimum order is only 5 shares, and windows trade about $0.6M each, so capital is not the constraint; speed is. Expect the competition to be professional market makers.

Legal and terms (not legal advice):
- Polymarket: the UK (GB) is listed as close only in the official geoblock docs (docs.polymarket.com/api-reference/geoblock). Users can close existing positions but cannot open new ones on the site or the API. The event objects also show restricted: true. Blocking is IP based; using a VPN to get around it breaches Polymarket's terms and risks frozen funds. Secondary sources say the UK Gambling Commission treats prediction markets as betting exchanges (operating without a licence is an offence for operators) and the FCA binary options ban (2019) is cited as relevant. I did not verify those regulator statements at source.
- Kalshi: US persons only, UK address or phone number fails KYC, not FCA authorised (secondary sources). VPN use breaches its terms.
- So a UK resident cannot legally or contractually open new positions on either venue today. The realistic use of this work is as an infrastructure or market data study, or for someone based in a permitted jurisdiction.

## Sources
- https://docs.polymarket.com/trading/fees
- https://docs.polymarket.com/changelog/predictions
- https://docs.polymarket.com/programs/maker-rebates.md
- https://docs.polymarket.com/api-reference/geoblock
- https://pineanalytics.substack.com/p/polymarket-fee-rollout
- https://startpolymarket.com/countries/united-kingdom/
- https://kalshi-uk.co.uk/
- https://help.kalshi.com/en/articles/13823838-crypto-markets
- gamma-api.polymarket.com events (rules text, feeSchedule, eventMetadata), api.elections.kalshi.com/trade-api/v2 series and markets KXBTC15M
