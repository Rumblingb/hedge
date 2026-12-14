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

