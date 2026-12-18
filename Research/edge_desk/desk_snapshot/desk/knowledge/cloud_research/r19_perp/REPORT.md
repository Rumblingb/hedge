# R19 Perp prop research report

Date: 8 Oct 2026 (UK). Research only, no orders. Data: Binance USD-M futures public bulk data, BTCUSDT, ETHUSDT, SOLUSDT, 1 minute klines and funding, 1 Jan 2021 to 30 Sep 2026. Yahoo NQ=F and BTC=F for ideas 5 and 6 checks.

## Method in brief
- Costs: 0.05% fee plus 0.01% slippage per side, so 0.12% round trip. Stress case 0.08% fee, so 0.18% round trip (shown in the stress column of the second table).
- Funding cash flow is included in net returns (long pays positive funding). Funding is only paid if the position is open at a funding time, and funding signals enter one minute after the funding timestamp, so no lookahead.
- Net mean is per trade, as a percent of notional. Sharpe is annualised from the daily P&L series over the whole sample window (zero on idle days). t is clustered by calendar week. p is two sided t distribution on weekly clusters.
- Placebo: 500 random entry times, same trade count, same hold times, same side mix, same costs and funding. Percentile is the share of placebo means below the real mean.
- Holm correction across all 15 declared variants (every variant run is in the table; none dropped).
- Halves are split at the midpoint of each variant's data window. Last 2 years is entries from 1 Oct 2024.
- Label rules (fixed before looking at labels): EDGE CANDIDATE needs net mean above 0, Holm p below 0.10, placebo 95th percentile or more, both halves positive, last 2 years positive, at least 30 trades. WATCH needs net mean above 0, raw p below 0.05 or placebo 90th or more, and last 2 years positive. Everything else is DEAD.
- Frozen spec hash for the full set: `9875271f8c9e88c7335951bdf388518bffe58514da4a68d1f7f8d580a4f7483b`

## Verdict table

| Variant | Rule | Hash | Trades | Net mean/trade % | Sharpe | t (week clustered) | Holm p | Placebo pct | Last 2y net % (n) | Label | Reason |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V01 | FundPct5 fade 8h BTC | 5ccddf5a | 486 | 0.027 | 0.14 | 0.32 | 1.000 | 96 | -0.130 (181) | DEAD | Small gross edge that flips sign between halves and is negative in the last 2 years. |
| V02 | FundPct5 fade 24h BTC | 09f0868e | 340 | 0.121 | 0.29 | 0.71 | 1.000 | 90 | -0.303 (131) | DEAD | Positive only in 2021 to 2023, negative in the second half and the last 2 years. |
| V03 | FundPct5 fade 72h BTC | 8367af05 | 206 | 0.833 | 1.05 | 2.40 | 0.158 | 99 | -0.098 (79) | DEAD | Best declared rule but all of it came from 2021 to 2024; last 2 years negative and Holm p is 0.16. |
| V04 | FundAbs (>0.05% short, <-0.01% long) 24h BTC | fb94673d | 132 | -0.074 | -0.08 | -0.20 | 1.000 | 59 | 0.969 (8) | DEAD | Too rare (only 8 trades in the last 2 years) and no gross edge. |
| V05 | Funding carry: hold receiving side while pct5 extreme persists BTC | 3245b4a2 | 380 | 0.250 | 0.88 | 2.21 | 0.226 | 100 | -0.045 (149) | DEAD | Carry earned money to 2023, flat to negative since 2024; Holm p is 0.23. |
| V06 | FundPct5 fade 24h pooled BTC ETH SOL | 9b5cd565 | 923 | 0.034 | 0.08 | 0.18 | 1.000 | 71 | -0.348 (342) | DEAD | Adding ETH and SOL removes the edge; second half and last 2 years negative. |
| V07 | US open 15m ORB breakout 1R, stop other side, flat 4h | 06f64215 | 1494 | -0.123 | -2.21 | -5.64 | 0.000 | 45 | -0.118 (521) | DEAD | Gross return is zero, so the 0.12% round trip cost makes it a certain loser. |
| V08 | US open 15m ORB breakout 2R, stop other side, flat 4h | 46552bca | 1494 | -0.122 | -1.84 | -4.81 | 0.000 | 48 | -0.079 (521) | DEAD | Same as V07: no gross edge, costs decide the result. |
| V09 | US open 15m range fade to midpoint, stop 1R beyond, flat 4h | 83beecbb | 1494 | -0.129 | -3.19 | -7.63 | 0.000 | 23 | -0.132 (521) | DEAD | Fade to midpoint has no gross edge either; costs make it significantly negative. |
| V10 | 00:00 UTC 15m ORB breakout 1R, flat 4h | e81db263 | 2092 | -0.138 | -4.47 | -10.49 | 0.000 | 6 | -0.146 (728) | DEAD | No gross edge at the 00:00 UTC open; significantly negative after costs. |
| V11 | 00:00 UTC 15m range fade to midpoint, stop 1R beyond, flat 4h | 8d2e4633 | 2092 | -0.123 | -5.34 | -13.17 | 0.000 | 39 | -0.114 (728) | DEAD | No gross edge in the fade; significantly negative after costs. |
| V12 | Shock fade: 1h move >3x trailing 30d hourly sd, hold 4h BTC | 34f2c31d | 756 | -0.150 | -0.89 | -1.98 | 0.291 | 25 | -0.311 (273) | DEAD | No bounce within 4 hours of a 3 sigma hour; costs make it negative. |
| V13 | Shock fade: same signal, hold 24h BTC | 0b39db1d | 494 | -0.490 | -1.28 | -2.93 | 0.037 | 0 | -0.427 (179) | DEAD | Price keeps going after a shock, so fading loses on its own gross (sign flipped result is post hoc, see notes). |
| V14 | NQ=F 09:00-10:00 ET hourly bar direction, BTC follow 2h from 10:00 ET | b7288389 | 591 | -0.113 | -1.50 | -2.20 | 0.226 | 57 | -0.089 (499) | DEAD | NQ hour direction has no gross power on BTC (+0.007%); costs make it negative. |
| V15 | Monday gap fade: perp proxy of CME weekend gap >=0.5%, target Friday 16:00 CT level, stop 1x gap, max 48h | d6d6501d | 202 | -0.343 | -0.76 | -1.84 | 0.334 | 8 | -0.301 (67) | DEAD | Fading the weekend gap loses gross; gaps do not reliably fill within 48 hours. |

## Where the money comes from (gross price P&L vs funding vs costs), % per trade

| Variant | Gross price | Funding cash flow | Net at 0.12% cost | Net at 0.18% stress | First half | Second half | Win rate | Avg hold h |
|---|---|---|---|---|---|---|---|---|
| V01 | 0.139 | 0.0075 | 0.027 | -0.033 | 0.208 (n 206) | -0.106 (n 280) | 46% | 8.0 |
| V02 | 0.223 | 0.0182 | 0.121 | 0.061 | 0.661 (n 148) | -0.295 (n 192) | 47% | 24.0 |
| V03 | 0.916 | 0.0367 | 0.833 | 0.773 | 1.568 (n 93) | 0.228 (n 113) | 57% | 72.0 |
| V04 | -0.088 | 0.1336 | -0.074 | -0.134 | -0.005 (n 110) | -0.419 (n 22) | 53% | 24.0 |
| V05 | 0.354 | 0.0155 | 0.250 | 0.190 | 0.600 (n 164) | -0.016 (n 216) | 50% | 14.4 |
| V06 | 0.107 | 0.0475 | 0.034 | -0.026 | 0.356 (n 391) | -0.202 (n 532) | 50% | 24.0 |
| V07 | -0.003 | -0.0000 | -0.123 | -0.183 | -0.151 (n 745) | -0.095 (n 749) | 51% | 1.0 |
| V08 | -0.002 | 0.0003 | -0.122 | -0.182 | -0.164 (n 745) | -0.079 (n 749) | 38% | 1.6 |
| V09 | -0.009 | -0.0001 | -0.129 | -0.189 | -0.107 (n 745) | -0.152 (n 749) | 60% | 0.5 |
| V10 | -0.018 | 0.0000 | -0.138 | -0.198 | -0.138 (n 1045) | -0.139 (n 1047) | 43% | 0.9 |
| V11 | -0.003 | 0.0000 | -0.123 | -0.183 | -0.132 (n 1045) | -0.114 (n 1047) | 45% | 0.5 |
| V12 | -0.031 | 0.0009 | -0.150 | -0.210 | 0.017 (n 362) | -0.303 (n 394) | 45% | 4.0 |
| V13 | -0.376 | 0.0058 | -0.490 | -0.550 | -0.512 (n 234) | -0.470 (n 260) | 42% | 24.0 |
| V14 | 0.007 | 0.0003 | -0.113 | -0.173 | -0.180 (n 295) | -0.046 (n 296) | 46% | 2.0 |
| V15 | -0.230 | 0.0069 | -0.343 | -0.403 | -0.216 (n 102) | -0.473 (n 100) | 42% | 11.4 |

Funding income is small. On the funding rules it adds between 0.01% and 0.13% per trade, compared with a 0.12% cost, so funding does not rescue any rule on its own. Only V04 collects a meaningful amount (0.13%) because its trigger is rare and extreme, but its price leg loses it back.

## Prop evaluation simulation

Assumptions to replace with the real MyFundedPerpetuals rules: $50,000 account, profit target 8% ($54,000), daily loss limit 4% ($2,000, measured as a one day loss), trailing max loss 6% ($3,000 below the highest end of day equity, floor locks at $50,000 once equity has reached $53,000), 180 calendar day horizon, no minimum trading days. Checked on end of day equity only, so intraday drawdown is not captured and blow up rates are understated.

Sizing: risk 0.5% or 1% of the account per trade. ORB style rules use their own range stop as 1R. Rules without a stop use one standard deviation of the rule's trade return as 1R. Leverage capped at 5x. Daily P&L from the real trade list, resampled with 5,000 stationary block bootstrap paths (mean block 10 days).

| Rule | Sample | Risk per trade | Trades | Net mean/trade % | Account return per year % | Pass % | Blow up % | Unresolved % | Median days to pass |
|---|---|---|---|---|---|---|---|---|---|
| V03 FundPct5 fade 72h (declared) | full | 0.5% | 206 | 0.833 | 3.19 | 0.5 | 54.7 | 44.8 | 146 |
| V03 FundPct5 fade 72h (declared) | full | 1.0% | 206 | 0.833 | 6.37 | 7.2 | 79.6 | 13.1 | 119 |
| V03 FundPct5 fade 72h (declared) | last2y | 0.5% | 79 | -0.098 | -0.41 | 0.0 | 43.8 | 56.2 | n/a |
| V03 FundPct5 fade 72h (declared) | last2y | 1.0% | 79 | -0.098 | -0.83 | 0.7 | 82.1 | 17.1 | 142 |
| V13 reversed = follow 24h shock (POST HOC) | full | 0.5% | 494 | 0.250 | 3.05 | 2.0 | 84.8 | 13.2 | 142 |
| V13 reversed = follow 24h shock (POST HOC) | full | 1.0% | 494 | 0.250 | 6.10 | 4.9 | 93.0 | 2.1 | 82 |
| V13 reversed = follow 24h shock (POST HOC) | last2y | 0.5% | 179 | 0.187 | 2.38 | 0.3 | 62.0 | 37.7 | 161 |
| V13 reversed = follow 24h shock (POST HOC) | last2y | 1.0% | 179 | 0.187 | 4.75 | 8.4 | 79.1 | 12.4 | 118 |
| V03 demeaned zero edge control | full | 1.0% | 206 | 0.000 | 0.00 | 2.0 | 90.5 | 7.4 | 110 |
| V10 00:00 UTC ORB 1R (declared, negative edge) | full | 1.0% | 2092 | -0.139 | -104.16 | 1.3 | 98.7 | 0.0 | 5 |

The zero edge control (V03 trades with the mean removed) shows what pure variance does under these limits: about 90% blow up. A rule has to beat that, and none beats it by enough to make a 6% trailing limit safe.

## Descriptive checks (not variants, not in Holm)

- Weekend vs weekday volatility: hourly BTC return standard deviation on Saturday and Sunday (UTC) is 0.63 of weekday in the last 2 years (0.3325% vs 0.5258%) and 0.72 over the full sample. Weekends are quieter every year. This is a risk sizing fact, not a signal.
- Monday gap proxy: CME is closed Friday 16:00 CT to Sunday 17:00 CT. The perp price change across that window matches the real CME gap from Yahoo BTC=F with correlation 0.983 over 111 weeks. Gaps of 0.5% or more occurred in 68% of those weeks. Fading them (V15) lost.
- NQ 15 minute test (Yahoo 5m, only 44 usable days from 30 Jul to 30 Sep 2026): correlation of NQ first 15 minutes with BTC next 2 hours is 0.045, direction hit rate 61%, mean gross follow return 0.146% per trade. Far too few days to say anything; it would not beat a 0.12% cost with any confidence.
- Post hoc lead (not part of the 15, not Holm tested): reversing V13, so following a 3 sigma hourly move for 24 hours, gives gross +0.38% and net +0.25% per trade after costs, positive in every year 2021 to 2026 (0.11% to 0.38% a year), positive in the last 2 years (+0.19%, 179 trades). Top 5 trades make up 38% of the gross sum, median net is +0.15%. Because the sign was picked after seeing the result it needs fresh out of sample data (paper trade from now) before anyone treats it as an edge. Sim rows for it are labelled POST HOC.

## Data notes and failures

- Binance bulk downloads worked for all 414 monthly files (no failures). October 2026 is a partial month and was not downloaded, so data ends 30 Sep 2026.
- BTC and ETH have no missing minutes. SOL has two gaps totalling 7,200 minutes (5 days); trades touching them are skipped.
- Yahoo returned HTTP 429 on first try and worked after a short wait. NQ=F 1h history only reaches back to May 2024 (not 2021), so V14 covers about 2.4 years. NQ 1h bars start on the hour in New York time, so V14 uses the 09:00 to 10:00 ET bar (30 minutes pre open, 30 minutes of cash session), entering BTC at 10:00 ET. The exact 15 minute version has only 44 days.
- US market holidays were not removed from the ORB days (perp trades on them). Funding history for SOL has 75 extra records versus BTC (some shorter funding intervals); signals use only 00, 08 and 16 UTC records.
- ORB and gap fills assume stops and targets fill at their level (or the bar open if it gapped through), stop wins if both are hit in one minute, entry bar itself is not used for exits.
- Prop sim ignores intraday drawdown, overnight financing beyond funding, and exchange specific rules such as consistency or news restrictions.
