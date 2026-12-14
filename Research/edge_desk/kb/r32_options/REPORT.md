# r32 Options as an expression of the desk's daily signals

Research only. No orders, no broker calls. Spec sha256 e6267be618433b242b74d156f90ebdb612667ff0b7b95c6eb84052b56667f934. Date 2026-11-09. Files: spec.json, run_r32.py, build_report.py, strategies.json, strategies_hs3.json, trades_O*.csv, O1.csv to O7.csv (daily P&L in percent of equity), run.log.

## Bottom line

Options are not a better way to express these daily signals at the desk's costs. In every paired test the shares earned more per 1% of risk than the option version (IBS: calls and put spreads lose to shares with t around -4 to -11). The one convex payoff that looks attractive, the D3a20 long call, has a positive skew (+1.8) and payoff ratio 1.97, but its average return is no better than buying a call on a random day (placebo p 0.51), and nearly all the profit comes from a handful of trades. The IBS bull put credit spread (O4) is the only options rule that clears the bar on its own (t 2.59, Holm p 0.067, Sharpe 0.93), but it is a short premium stream with negative skew, it falls to WATCH when spreads are three times wider, and it is still beaten by simply buying the shares on the same dates. The tail hedge costs about 2.4% of notional a year.

## What options data exists

The LSE vault ships option TRADES only. There is no bid, ask, implied vol, delta or open interest anywhere in the cache. What is cached:

* Daily option bars (open, high, low, close, volume of printed trades), SPY and QQQ, 2020-01-02 to 2026-10-02, in /Users/brain/lse-edge/options/cache/gamma (7.7 million SPY rows, 5.5 million QQQ rows; about 4,000 to 5,000 contracts a day, 30 to 35 expiries, out to 3 years; median 25 to 33 contracts traded per contract-day; 400 to 550 contracts a day in the 30 to 45 day band). Several files hit the 2.5 million row export cap and are patched by overlapping files; I merged and de-duplicated them. Spot (unadjusted close) comes from the gex files, which end on 2026-09-25, so the test window is 2020-01-02 to 2026-09-25 (1,690 sessions, no gap over 4 days).
* One minute option bars on the Seagate drive (/Volumes/Seagate Expansion Drive/lse-options/candles1m): QQQ 2022-11 to 2026-07 in about 6 week chunks (many chunks stopped at the 2.5 million row cap and were patched), SPY 2022-11 to 2026-06 with a few windows missing. Plus desk derived 1 minute marks with desk computed IV and delta (marks, marks_full), short windows only. Daily bars cover the same contracts for longer, so I used the daily bars.
* Single stock daily option files (earn1d) for earnings work, not used here. IWM options are not cached, so IWM was skipped.
* No pull was made. New data pulled: 0 GB. The LSE budget guard was not needed.

Data limits: 6.7 years only (it contains 2020, the 2022 bear and April 2025, but no 2008 style long bear). A daily bar close is the last print of the day, which for strikes with modest volume can be earlier than 16:00 and not synchronous with the underlying close. For IBS entries (spot at the day's low area) that bias works against the options (calls look dearer, puts cheaper than the true close), so it is conservative for O3 and O4. Delta had to be computed to choose strikes: I inverted Black Scholes from each contract's own close print only to select the strike. All P&L uses real printed prices, not model prices. No quotes exist, so half spread is an assumption: max(1 cent, 1% of price) per leg, drawn from Roll spread estimates on the prints (median 0.7% to 1.7% of price for 3 to 30 dollar options); a 3x stress is shown. If real spreads on these contracts are wider than 1% of price, every long option rule gets worse.

## Deviations to disclose

* O6 entry. The frozen text said the first session of each month with a 28 to 45 day standard monthly. A first run (kept in run1/) filled only 27 of 81 months because the 1st of the month is mostly more than 45 days from the next third Friday, and it showed Sharpe 0.72 on 27 trades. Entry was moved to the close of each third Friday (expiry day), on the next standard monthly, same 28 to 45 day window, then run once more. The result below is that final run (74 trades).
* Entry and exit are both at the daily close for options and shares, so the pairing is exact (the desk's D3a20 replay enters at the next open; here it enters at that day's close).
* Spot coverage ended 2026-09-25, not 2026-10-02.
* The O6 paired comparison is against holding 1 share per share of put strike over the same dates; the verdict rule's 'EDGE CANDIDATE' label is not used for O6 because it is a benchmark.

## Verdict table (base costs, 1% risk per trade, SPY and QQQ pooled except O6)

| Rule | Trades | Win % | Payoff | Return on risk per trade | Ann return % | Sharpe | Skew | Max DD % | t (month) | Placebo p | Holm p | DSR | Paired vs shares (risk sized), % equity per trade, t | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| O1 D3a20 long 0.40 call | 34 | 44 | 1.97 | 0.207 | 1.05 | 0.31 | 1.77 | 8.4 | 0.69 | 0.508 | 1.000 | 0.50 | -0.34 (t -1.9) | DEAD |
| O2 D3a20 call debit spread 0.50/0.25 | 34 | 56 | 1.12 | 0.111 | 0.56 | 0.22 | -0.04 | 5.7 | 0.76 | 0.444 | 1.000 | 0.41 | -0.43 (t -2.1) | DEAD |
| O3 IBS long 0.60 call | 129 | 59 | 0.93 | 0.050 | 0.97 | 0.31 | -0.72 | 5.3 | 1.05 | 0.136 | 1.000 | 0.50 | -0.23 (t -11.1) | DEAD |
| O4 IBS bull put credit spread 0.30/0.15 | 129 | 89 | 0.30 | 0.066 | 1.26 | 0.93 | -1.57 | 2.0 | 2.59 | 0.000 | 0.067 | 0.94 | -0.21 (t -4.9) | EDGE CANDIDATE as a stream, but worse than shares; WATCH at 3x spreads |
| O5 Turn of month long 0.50 call | 112 | 47 | 1.54 | 0.127 | 2.12 | 0.43 | 1.09 | 8.6 | 1.01 | 0.080 | 1.000 | 0.63 | 0.02 (t 0.3) | WATCH |
| O6 Monthly 0.30 delta cash secured put (SPY) | 74 | 88 | 0.29 | 0.005 | 5.22 | 0.59 | -7.54 | 25.7 | 1.28 | 0.418 | 1.000 | 0.75 | vs shares at equal notional -1.28 (t -3.2) | DEAD as alpha (benchmark only) |
| O6b O6 only when VIX below VIX3M | 72 | 88 | 0.27 | 0.004 | 4.28 | 0.49 | -7.65 | 25.5 | 1.06 | 0.512 | 1.000 | 0.67 | vs shares at equal notional -1.06 (t -3.2) | DEAD as alpha (benchmark only) |

Holm count 7 (O1 to O6b). Deflated Sharpe uses 7 trials. O6/O6b return on risk is per month on the strike as collateral, annual return is on 100% collateral, not 1% risk. Sample sizes are small: O1 and O2 are 34 trades (15 SPY, 19 QQQ, and SPY and QQQ events cluster on the same days), O3/O4 129 trades, O5 112. Pooled SPY and QQQ trades are highly correlated, which is why t is clustered by month.

## More detail per rule

| Rule | Avg win R | Avg loss R | Best R | Worst R | Top 5% share of profit | Half 1 R | Half 2 R | Last 2y n | Last 2y R | Shares risk sized: mean R, Sharpe | Shares equal notional: Sharpe | Paired vs equal notional % equity, t | Stale fills over 1 day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| O1 | 1.31 | -0.67 | 4.63 | -1.00 | 1.18 | -0.213 | 0.627 | 13 | 0.611 | 0.54, 0.53 | 0.55 | -0.90 (t -2.4) | 6% |
| O2 | 0.67 | -0.60 | 1.53 | -1.01 | 0.77 | -0.142 | 0.364 | 13 | 0.443 | 0.54, 0.53 | 0.58 | -1.01 (t -2.2) | 15% |
| O3 | 0.34 | -0.37 | 0.75 | -1.00 | 0.75 | 0.006 | 0.094 | 39 | 0.126 | 0.28, 1.08 | 1.06 | -0.31 (t -10.5) | 0% |
| O4 | 0.12 | -0.42 | 1.15 | -0.95 | 0.30 | 0.051 | 0.080 | 39 | 0.063 | 0.28, 1.08 | 0.94 | -0.31 (t -4.2) | 0% |
| O5 | 0.96 | -0.62 | 3.77 | -1.00 | 1.11 | -0.029 | 0.282 | 40 | 0.272 | 0.11, 0.46 | 0.32 | -0.06 (t -0.4) | 0% |
| O6 | 0.01 | -0.04 | 0.04 | -0.25 | 0.30 | 0.004 | 0.006 | 19 | 0.006 | n/a, n/a | 1.12 | -1.28 (t -3.2) | 0% |
| O6b | 0.01 | -0.04 | 0.02 | -0.25 | 0.26 | 0.002 | 0.006 | 19 | 0.006 | n/a, n/a | 1.01 | -1.06 (t -3.2) | 0% |

R means return on the risk unit (premium paid, or max loss for the credit spread). A top 5% share above 100% means the other trades lose money in total.

## Stress: half spread three times wider

| Rule | Return on risk | Sharpe | t | Verdict |
|---|---|---|---|---|
| O1 | 0.159 | 0.24 | 0.55 | DEAD |
| O2 | 0.021 | 0.04 | 0.16 | DEAD |
| O3 | 0.009 | 0.06 | 0.19 | DEAD |
| O4 | 0.043 | 0.63 | 1.75 | WATCH |
| O5 | 0.082 | 0.29 | 0.68 | WATCH |
| O6 | 0.004 | 0.54 | 1.15 | DEAD |
| O6b | 0.004 | 0.44 | 0.94 | DEAD |

O2 and O3 lose nearly all of their small edge, O1 and O5 shrink by a quarter to a third. O4 stays positive but its t falls to 1.75.

## O7 tail hedge: 60 to 90 day 0.10 delta SPY put, rolled at 30 days

* 53 rolls over 6.73 years, average hold 31.5 sessions, average ask premium 0.624% of notional per put.
* Net annual cost: 2.43% of notional a year (total -16.35% over the period). By year, P&L in % of notional: 2020: 1.156, 2021: -4.284, 2022: -2.646, 2023: -3.509, 2024: -2.454, 2025: -2.334, 2026: -2.283. Only 2020 paid; the hedge lost 2.3% to 4.3% in every other year including the 2022 bear market, as slow decay on a 10 delta put outweighed the smaller drops.
* Payoff on the 20 worst SPY days since 2020-01-02 (average SPY move -5.14%): the held put gained on average 2.451% of notional on the day, measured from real printed marks the day before and the day itself (a print existed on all 20 of 20 days). The best days: 2020-03-18 +7.3%, 2020-03-12 +6.9%, 2020-03-16 +5.3% (SPY -10.9%), 2025-04-04 +2.8%. Those gains are mark to market and mostly decay again, which is why the yearly cost is still 2% to 4% outside 2020. One put per 100% of equity notional; scale as needed.
* Honest reading: a 10 delta put protects well on the single worst days (on average about 0.5% of notional gained per 1% SPY fall on those days) but costs about 2.4% of notional a year. It is insurance, not an edge.

## Findings

1. Paired against shares, options lose. At the same dates and the same 1% risk, calls and the put spread on IBS earn 0.21% to 0.23% less equity per trade (t -4.9 to -11), D3a20 calls and spreads earn 0.34% to 0.43% less (t about -2), and TOM calls are level (+0.02%, t 0.3). Costs of 1% of price per leg and time decay eat the signal.
2. Convexity exists but is not an edge. O1 has skew +1.77, payoff 1.97 and a best trade of +4.6R, but the mean is within noise of random entry (placebo p 0.51), the first half is negative (-0.21R) and the top 5% of trades supply more than all the profit. The spread (O2) removes the convexity and the edge.
3. IBS with a credit spread (O4) is the cleanest options result: 89% win, payoff 0.30, worst loss -0.95R (the 50% stop and defined risk hold), both halves and the last two years positive. It is still a negative skew stream that earns 1.3% a year at 1% risk, Sharpe 0.93 against 1.08 for the shares on the same days.
4. Benchmark premium selling (O6) earns 5.2% a year on cash collateral with Sharpe 0.59, skew -7.5 and a 25.7% drawdown (worst trade lost 25.5% of the strike), and trails buying the shares by 1.3% a trade (t -3.2). The VIX below VIX3M filter (O6b) does not help (Sharpe 0.49).

## What I could not test
* No quotes, so the real spread and any quote based fill is unknown. * IWM options. * Intraday option entry timing (the 1 minute bars exist for QQQ and SPY from 2022-11 but only 3.5 years). * Short history: 34 D3a20 events. * Earnings wings (preregistered, no events yet) were not part of this run.
