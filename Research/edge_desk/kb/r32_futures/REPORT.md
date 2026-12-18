# r32 futures: multi strategy backtest for prop and broker accounts

Research only. No orders, no broker calls, no algo/ARMED. Date 9 November 2026 (London).
Frozen spec: spec.json, sha256 3d8a7bac4d14f8fbae2d0173c6e6b2a3fdad6209fae460ec5f63112c14ee0487 (written before any strategy ran, nothing added later).

## Health check
- Disk free 3.0 GiB on / (above the 1 GB stop line). Swap used 5.9 of 7.2 GB at the start, so memory was kept light (RTH bars only, one instrument).
- LSE vault: used the cache first. One small pull of 17 daily futures series (about 1.6 MB, budget checked before each pull with mf.lse_budget.check, week total stayed near 0.1 GB of the 8 GB cap).
- The desk simulate() in algo/noise_stop05.py was reused as the reference. My engine (which adds pyramiding, latency and cost scaling) matched it on 1,178 sessions for both C30 and H2 with zero mismatches before any result was read. N1 reproduces the published holdout of +8.12 points a trade.

## Data deviations you must know about
1. The 30 year cross asset panel is a CSV under /Users/brain/hedge, which the run rules bar me from reading. I did not touch it. The daily tests instead use LSE vault daily front month futures for 19 markets (ES, NQ, YM, RTY, GC, SI, HG, PL, CL, NG, HO, ZC, ZW, LE, 6E, 6J, ZF, ZN, ZB). History is April 2017 to October 2026 (about 9.5 years, not 30), 6E starts October 2022, and soybean oil (ZL) is not in the vault. So the daily results rest on far less history than the original panel work.
2. The vault daily series are not back adjusted, so roll gaps sit inside returns. They are cut at UTC midnight (20:00 ET), with Sunday rows merged into Monday, so a daily close is the 20:00 ET close and includes the overnight session.
3. The economic calendar covers CPI and FOMC to mid 2026 but payrolls only to November 2025. N6 treats later payroll days as normal days.
4. Daily "true out of market" for T1 is the 17 markets that were not in the original 10 (ES and NQ shown only as a reference).
5. Interpretation choices I fixed in spec.json: N3 adds when price has moved 0.5 band widths from the most recent unit fill; N5 band width is the 14 session mean of the full day absolute move; sessions with under 250 prior values get size 1; IBS exits at the open after the first RSI2 above 50 close; T4 equal weights the markets that are active (252 days of history needed).

## Plain conclusions
1. **The NQ noise breakout is real on real futures, and the stop version is a little better.** N1 (C30) holdout +8.12 points a trade, N2 (H2) +8.80, with Sharpe 1.32 against 1.08 and a smaller drawdown (1,075 against 1,183 points). It survives random direction flips (p near 0), one extra minute of delay and double costs (N2 still +4.7 points a day, t 3.3). But the whole edge sits in the 2022 to 2026 period. Design period mean is only +2.96 points a trade, and 2016, 2017 and 2019 were flat or negative. Profit is also very tail heavy: the top 5 percent of days make 180 percent of N2 profit, the single best day (9 April 2025) is 11 percent of total, and after dropping the best 20 days N2 is +2.5 points a day (t 2.4) while N1 falls to t 1.3.
2. **Leaning into winners by pyramiding adds profit on paper but is not a real improvement.** N3 and N4 add +0.8 and +1.8 points a day over N2 (t 0.5 and 1.2, neither significant). They cost up to three times the drawdown (3,060 and 2,307 points against 1,075) and per unit of average exposure they are worse than N2 (4.6 and 4.95 against 5.65 points a trade). Dropping the best 20 days takes N4 down to +0.3 a day. Not recommended for a prop account where drawdown is the constraint.
3. **Size and filters.** Volatility conditioned size (N5) is the best overlay: +0.86 points a day over N2 (t 1.46, p 0.07), same drawdown, and +6.38 per unit of average exposure against 5.65. It is a WATCH grade overlay, not proven. Event sizing (N6) adds only +0.26 a day (t 1.3). The daily circuit breaker (N7) clearly hurts: minus 2.16 points a day against N2 (t minus 2.3, holdout minus 4.2) because the big winners often come right after losers.
4. **D3a20 does not replicate out of market.** On the 17 markets outside the original 10, T1 made +0.34 percent a trade (525 trades, t 0.78), 11 of 17 markets positive, and random entry dates did as well (placebo p 0.80). The same rule on ES and NQ in this data gives +1.8 percent a trade, so the original result looks tied to the equity index and ETF names. The mirror short (T1s) loses 0.72 percent a trade. The 5 day hold (T2) is nothing. Verdict: DEAD as a general rule.
5. **The one daily survivor is IBS mean reversion on the equity index futures (T3).** 345 trades, +0.53 percent net a trade, t 3.0, Holm p 0.008, holds under double costs (t 3.0) and one day delay (t 2.1), positive in 9 of 10 calendar years. Caveats: deflated Sharpe is only 0.70 inside a weak family of five, four correlated markets in a long bull run, and the top 5 percent of days make over three times the total profit.
6. **Futures time series trend (T4) is weak, as before.** Sharpe 0.40, t 1.2, Holm 0.46 over 2018 to 2026. DEAD as a stand alone edge, kept as the benchmark.
7. **Overfitting.** PBO is 0.02 for the intraday family (the 7 variants are close cousins, so the ranking is stable) and 0.54 for the daily family (no stable winner, as expected with one real edge and four dead ones).
8. **Verdict labels follow the frozen rule**, which tests each strategy against zero with Holm over 12. By that rule N1 to N7 and T3 are EDGE CANDIDATES. That does not mean each one improves on N2. The paired table below is the right test of the improvements, and none of N3 to N6 clears it.

## Suggested use for the portfolio study
Prop book: N2 as the core, optionally N5 sizing. Do not add the pyramid or the circuit breaker. Broker book: T3 as the only daily sleeve with evidence, T4 only as a benchmark. Daily and intraday P&L series are in series/*.csv (date, pnl, units held), summary in strategies.json.

## Verdict table

Intraday: points per 1 unit (1 MNQ is $2 a point). Daily: percent. Net per trade is per position; Holm over 12 tests (count printed), deflated Sharpe within each family (7 intraday, 5 daily).

| Strategy | Type | Trades | Net per trade | Net per day | Sharpe | Max DD | Holdout or 2nd half per day | t (clustered) | p (1 sided) | Holm p | Deflated Sharpe | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N1 | prop legal | 2168 | 5.62 pts | 5.18 pts | 1.08 | -1183 pts | 7.52 pts | 3.56 | 0.0002 | 0.0017 | 0.997 | EDGE CANDIDATE |
| N2 | prop legal | 2477 | 5.65 pts | 5.95 pts | 1.32 | -1075 pts | 9.20 pts | 4.25 | 0.0000 | 0.0001 | 1.000 | EDGE CANDIDATE |
| N3 | prop legal | 2273 | 6.98 pts | 6.74 pts | 0.79 | -3060 pts | 9.71 pts | 2.60 | 0.0047 | 0.0236 | 0.964 | EDGE CANDIDATE |
| N4 | prop legal | 2563 | 7.10 pts | 7.74 pts | 0.94 | -2307 pts | 10.94 pts | 3.04 | 0.0012 | 0.0082 | 0.994 | EDGE CANDIDATE |
| N5 | prop legal | 2477 | 6.46 pts | 6.80 pts | 1.21 | -1108 pts | 10.53 pts | 3.92 | 0.0000 | 0.0004 | 1.000 | EDGE CANDIDATE |
| N6 | prop legal | 2477 | 5.90 pts | 6.21 pts | 1.33 | -1049 pts | 9.63 pts | 4.36 | 0.0000 | 0.0001 | 1.000 | EDGE CANDIDATE |
| N7 | prop legal | 2119 | 4.21 pts | 3.79 pts | 1.00 | -1486 pts | 5.01 pts | 3.13 | 0.0009 | 0.0069 | 0.991 | EDGE CANDIDATE |
| T1 | broker only | 525 | 0.342% | 0.0060% | 0.31 | -18.9% | 0.0010% | 1.07 | 0.1416 | 0.4577 | 0.371 | DEAD |
| T1s | broker only | 479 | -0.717% | -0.0079% | -0.34 | -36.1% | -0.0131% | -1.07 | 0.8572 | 0.8572 | 0.010 | DEAD |
| T2 | broker only | 619 | 0.125% | 0.0021% | 0.19 | -10.7% | 0.0003% | 0.71 | 0.2401 | 0.4802 | 0.246 | DEAD |
| T3 | broker only | 345 | 0.528% | 0.0197% | 0.57 | -10.5% | 0.0198% | 3.04 | 0.0012 | 0.0082 | 0.702 | EDGE CANDIDATE |
| T4 | broker only | n/a | n/a | 0.0059% | 0.40 | -7.2% | 0.0059% | 1.20 | 0.1144 | 0.4577 | 0.483 | DEAD |

Holm test count: 12. Intraday sessions 2354 (2016-06-28 to 2026-10-09). Daily calendar 2017-04-03 to 2026-10-09 (2474 days).

## Robustness (placebo, latency, double costs, bootstrap)

| Strategy | Placebo p | Placebo 95th pct of mean | +1 bar latency per day | latency t | Double costs per day | double cost t | Bootstrap 95% CI of mean per day |
|---|---|---|---|---|---|---|---|
| N1 | 0.000 | 1.734 | 3.950 | 2.83 | 4.155 | 2.85 | [2.376, 8.098] |
| N2 | 0.000 | 1.279 | 4.654 | 3.42 | 4.673 | 3.33 | [3.269, 8.995] |
| N3 | 0.000 | 2.838 | 5.377 | 2.15 | 5.065 | 1.95 | [2.002, 11.914] |
| N4 | 0.000 | 2.574 | 5.613 | 2.26 | 5.846 | 2.30 | [2.903, 12.972] |
| N5 | 0.000 | 1.884 | 5.596 | 3.37 | 5.512 | 3.18 | [3.492, 10.775] |
| N6 | 0.000 | 1.306 | 4.936 | 3.55 | 4.888 | 3.42 | [3.507, 9.382] |
| N7 | 0.000 | 1.034 | 3.000 | 2.53 | 2.703 | 2.23 | [1.596, 6.004] |
| T1 | 0.796 | 1.183 | 0.008 | 1.30 | 0.005 | 0.97 | [-0.006, 0.018] |
| T1s | 0.472 | -0.169 | -0.009 | -1.15 | -0.008 | -1.13 | [-0.022, 0.007] |
| T2 | 0.458 | 0.381 | -0.001 | -0.53 | 0.001 | 0.49 | [-0.004, 0.009] |
| T3 | 0.000 | 0.350 | 0.013 | 2.11 | 0.019 | 2.99 | [0.003, 0.036] |
| T4 | 0.024 | 0.005 | 0.007 | 1.51 | 0.005 | 1.02 | [-0.003, 0.016] |

Intraday numbers in points per day, daily numbers in percent per day. The placebo for intraday flips each trade's direction at random (1,000 draws, mean per trade). For daily it draws random entry dates with the same count and hold (T4: random sign per market per month).

## Shape and risk

| Strategy | Skew (daily) | Top 5% of days share of profit | Worst day | Best day | Max DD | MAR | Design or 1st half per day | Last 2 years per day |
|---|---|---|---|---|---|---|---|---|
| N1 | 4.90 | 215% | -345.22 pts | 1568.17 pts | -1183 pts | 1.24 | 3.148 | 6.849 |
| N2 | 6.64 | 180% | -288.05 pts | 1624.81 pts | -1075 pts | 1.57 | 3.132 | 9.490 |
| N3 | 7.02 | 309% | -572.35 pts | 2944.20 pts | -3060 pts | 0.68 | 4.163 | 5.044 |
| N4 | 8.01 | 258% | -545.60 pts | 3000.84 pts | -2307 pts | 1.05 | 4.959 | 8.731 |
| N5 | 9.81 | 193% | -432.07 pts | 2437.22 pts | -1108 pts | 1.43 | 3.572 | 10.398 |
| N6 | 5.98 | 179% | -432.07 pts | 1624.81 pts | -1049 pts | 1.69 | 3.241 | 10.164 |
| N7 | 2.66 | 258% | -225.97 pts | 764.14 pts | -1486 pts | 0.70 | 2.721 | 2.712 |
| T1 | -0.37 | 622% | -3.67% | 2.35% | -18.9% | 0.08 | 0.011 | 0.017 |
| T1s | 0.80 | n/a% | -3.67% | 4.49% | -36.1% | -0.06 | -0.003 | -0.026 |
| T2 | 0.18 | 1047% | -1.81% | 2.00% | -10.7% | 0.05 | 0.004 | 0.007 |
| T3 | 5.35 | 336% | -6.13% | 11.34% | -10.5% | 0.46 | 0.019 | 0.035 |
| T4 | -0.41 | 419% | -1.40% | 1.60% | -7.2% | 0.20 | 0.006 | 0.003 |

MAR is CAGR over the worst peak to trough fall. Intraday: $50,000 notional, 1 unit = 1 MNQ ($2 a point), so the equity line is $50,000 plus $2 times the cumulative points. Daily: the equal weight portfolio, capital split across available markets, each market at 1 unit of notional when in a trade (so exposure is low most days and MAR is for that diluted book).

## Intraday: sized variants per unit of average exposure, and per $300 risk

| Strategy | Avg units per trade | Net per trade raw | Net per trade per unit | Net per day raw | Net per day per unit | $ per trade at $300 risk | $ total at $300 risk |
|---|---|---|---|---|---|---|---|
| N1 | 1.000 | 5.62 | 5.62 | 5.177 | 5.177 | 54.2 | 117516 |
| N2 | 1.000 | 5.65 | 5.65 | 5.948 | 5.948 | 45.3 | 112243 |
| N3 | 1.504 | 6.98 | 4.64 | 6.738 | 4.479 | 72.3 | 164290 |
| N4 | 1.434 | 7.10 | 4.95 | 7.735 | 5.395 | 69.3 | 177626 |
| N5 | 1.013 | 6.46 | 6.38 | 6.803 | 6.717 | 51.0 | 126224 |
| N6 | 1.033 | 5.90 | 5.71 | 6.205 | 6.008 | 48.9 | 121147 |
| N7 | 1.000 | 4.21 | 4.21 | 3.785 | 3.785 | 43.7 | 92700 |

$ at $300 risk: contracts sized so that 0.5 band widths of stop distance on the first unit equals $300 (MNQ, fractional contracts allowed), applied to every variant for comparison including those with no stop. Sized variants include their size multiplier.

## Design vs holdout (intraday)

| Strategy | Trades design | Net per trade design | t design | Trades holdout | Net per trade holdout | t holdout |
|---|---|---|---|---|---|---|
| N1 | 1156 | 3.43 | 2.88 | 1012 | 8.12 | 2.63 |
| N2 | 1335 | 2.96 | 3.03 | 1142 | 8.80 | 3.34 |
| N3 | 1220 | 4.30 | 2.31 | 1053 | 10.08 | 1.87 |
| N4 | 1385 | 4.51 | 2.69 | 1178 | 10.15 | 2.17 |
| N5 | 1335 | 3.37 | 3.06 | 1142 | 10.08 | 3.03 |
| N6 | 1335 | 3.06 | 3.08 | 1142 | 9.21 | 3.44 |
| N7 | 1111 | 3.09 | 2.69 | 1008 | 5.44 | 2.16 |

## Paired comparison against N2 (daily P&L difference, clustered by week)

| Pair | Mean per day | t | p (1 sided) | Design per day | Holdout per day | Holdout t | 95% CI per day | Max DD variant | Max DD reference |
|---|---|---|---|---|---|---|---|---|---|
| N3-N2 | 0.790 | 0.50 | 0.310 | 1.031 | 0.512 | 0.16 | [-2.15, 3.82] | -3060 | -1075 |
| N4-N2 | 1.787 | 1.21 | 0.114 | 1.827 | 1.741 | 0.60 | [-0.91, 4.67] | -2307 | -1075 |
| N5-N2 | 0.855 | 1.46 | 0.073 | 0.440 | 1.332 | 1.14 | [-0.16, 2.15] | -1108 | -1075 |
| N6-N2 | 0.258 | 1.26 | 0.104 | 0.110 | 0.428 | 1.15 | [-0.14, 0.67] | -1049 | -1075 |
| N7-N2 | -2.163 | -2.34 | 0.990 | -0.410 | -4.184 | -2.17 | [-4.34, -0.59] | -1486 | -1075 |
| N3-N1 | 1.560 | 1.04 | 0.149 | 1.015 | 2.190 | 0.74 | [-1.14, 4.43] | -3060 | -1183 |

The N3 minus N1 line is extra context (the pyramid on the unstopped base). It is not one of the 12 tests.

## PBO (combinatorially symmetric cross validation, 10 blocks, Sharpe score)

- Intraday family of 7 variants: PBO 0.02 over 252 splits (days used 2354).
- Daily family of 5 variants: PBO 0.54 over 252 splits (days used 2221).
- A PBO above 0.5 means the variant that wins in sample tends to rank below the middle out of sample. With only 5 or 7 variants that are all close cousins, the intraday figure mostly measures whether the ranking among near copies is stable. Treat both as rough.

## T1 out of market replication of D3a20 (17 markets not in the original 10)

- T1 long: 525 trades, mean 0.342% net per trade, win rate 53%, median 0.156%, trade t (month clusters) 0.78, markets with positive mean 11 of 17, average hold 20 days.
- Reference, ES and NQ (inside the original 10, same rule, same data): 53 trades, mean 1.821% per trade.

| Market | Trades | Mean net per trade (T1) |
|---|---|---|
| 6E | 18 | 0.40% |
| 6J | 36 | -0.19% |
| CL | 22 | -1.15% |
| GC | 35 | 1.25% |
| HG | 32 | 0.34% |
| HO | 25 | 1.34% |
| LE | 35 | 0.70% |
| NG | 41 | -0.16% |
| PL | 24 | -0.03% |
| RTY | 29 | 1.20% |
| SI | 32 | 1.75% |
| YM | 32 | 1.06% |
| ZB | 25 | 0.10% |
| ZC | 39 | 0.59% |
| ZF | 29 | 0.09% |
| ZN | 26 | -0.00% |
| ZW | 45 | -1.20% |
## Diagnostics (best day sensitivity, see diagnostics.txt)
Dropping the best 1, 5 and 20 days: N1 t 3.49, 2.94, 1.31. N2 t 4.35, 3.98, 2.40. N4 t 2.89, 2.23, 0.17. N5 t 4.19, 3.74, 1.79. N2 mean per day by year: 2016 minus 1.2, 2017 0.1, 2018 7.6, 2019 minus 0.7, 2020 5.5, 2021 5.4, 2022 13.7, 2023 8.2, 2024 2.5, 2025 14.6, 2026 6.5.

## Files
spec.json, strategies.json, series/N1..N7.csv (date, pnl_points_per_unit, units_held), series/T1,T1s,T2,T3,T4.csv (date, pnl_pct_of_notional, units_held), series/trades_N*.parquet, code/, raw/ (17 pulled daily series), logs intraday.log and daily.log.
