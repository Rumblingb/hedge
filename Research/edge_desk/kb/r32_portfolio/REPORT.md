# r32 portfolio: books, prop accounts and the path from nothing to six figures

Research only. No orders, no broker calls, no desk file edited except one dated block appended to desk/HANDOFF.md. Date 9 November 2026 (London).
Frozen spec: spec.json, sha256 6a41be1b46dc10c3afbefea3d9e4529bfae9590f2e2c6ca26a7194de8afcfbf2. Seeds 3201 (Part 1), 3202 (Part 2 single account), 3203 (fleet and Part 3). Code: p1_books.py, engine.py, p2_prop.py, p3_path.py.

## Read this first: three cautions

1. **The prop payout engine is generous and drives Part 3.** I reused the desk's Topstep mechanics (mf/topstep.py, public rules of 24 Sep 2026). In that engine a payout takes up to half the balance out as cash, resets the floor to zero, and the account can then only lose what is left. That makes a prop account behave like a cheap option. The proof is that even the zero edge series (mean removed from every trade) shows positive net cash at 40 percent risk. So the absolute dollar figures in Parts 2 and 3 describe the rules as coded, not what you will bank. Not modelled: monthly subscription fees (Topstep bills a combine by the month; I used one fee per attempt, 95 and 200 from run_legends_prop3.py), activation fees, the intraday tick path (breach is tested after each trade close only), slippage on stop outs, payout approval delays, firm discretion, and any rule change. I also did not check the rules myself against Topstep. Treat Part 3 numbers as an upper bound and use the stage gates at the end to find out how much is real.
2. **Prop results are driven by the R-multiple conversion.** N2 points are not stationary: the median band width was 12 points in 2016 and 108 points over the last two years. I therefore converted every trade to R (net points divided by 0.5 band width) and re-priced at the current band median, **108 points** (last two years; the all history median is 54). One MNQ with a 0.5 band stop is then about $107 of risk, so 10 percent of a 50K max loss limit ($200) is 2 contracts and 40 percent ($800) is 7. In R terms the design period is not weak (mean R per trade 0.13 in 2016 to 2021, 0.18 in 2022 to 2026), which is why "design only" lands close to "backtest" below. The weak design period in the futures report is a points effect.
3. **Combining does not beat N2 on Sharpe.** On the same window (2021 on) N2 alone has Sharpe 1.64, B_ALL 1.29. The book gains are lower drawdown and a smoother path, not a higher Sharpe than the best sleeve. N2 can only be run on a prop account or a futures broker; ETF and option sleeves cannot replace it.

## Part 1: books

Every sleeve is scaled to 10 percent annual volatility using only past data (expanding volatility, one day lag). Weights are refitted monthly on the past 756 days (minimum 252). Books are compared as sleeve mixes, so volatility differs (see the vol column). N2 and its variants are converted to a fraction of NQ notional (points divided by the day's entry price), so the Sharpe of 1.44 here differs from the 1.32 in points per unit in the futures report. Options history starts 2020, so options and B_ALL start in late 2020 and 2021 (first year of data is needed for weights). The B_ETF 12 rule book is the r27 P2 list including NOISE_NQ.

| book | from | CAGR | vol | Sharpe | 95% CI | Sortino | skew | max DD | Calmar | last 2y CAGR | last 2y Sharpe | DSR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B_PROP N2 | 2017-01-12 | 17.1% | 11.5% | 1.44 | 0.90 to 1.94 | 3.04 | 3.8 | -12.6% | 1.37 | 14.8% | 1.23 | 1.0 |
| B_PROP N2+N5 | 2017-01-12 | 16.3% | 12.0% | 1.32 | 0.82 to 1.85 | 2.92 | 5.5 | -14.4% | 1.14 | 13.6% | 1.05 | 1.0 |
| B_PROP N2+N5+N6 | 2017-01-12 | 17.0% | 11.8% | 1.39 | 0.90 to 1.92 | 3.05 | 5.1 | -12.1% | 1.41 | 14.1% | 1.11 | 1.0 |
| B_FUT N2+T3 | 2017-12-01 | 9.5% | 8.9% | 1.06 | 0.55 to 1.69 | 1.81 | 3.3 | -10.7% | 0.89 | 11.4% | 1.1 | 0.94 |
| B_OPT O4+O5 | 2020-11-02 | 6.0% | 6.7% | 0.9 | 0.02 to 1.70 | 1.45 | 1.0 | -8.9% | 0.67 | 9.3% | 1.3 | 0.69 |
| B_OPT O4+O5 + O7 hedge 0.25 | 2020-11-02 | 5.1% | 6.5% | 0.8 | -0.14 to 1.64 | 1.3 | 1.2 | -9.4% | 0.55 | 8.6% | 1.25 | 0.59 |
| B_OPT O4+O5 + O7 hedge 0.5 | 2020-11-02 | 4.3% | 6.4% | 0.68 | -0.25 to 1.48 | 1.12 | 1.4 | -10.4% | 0.41 | 7.9% | 1.17 | 0.48 |
| B_ETF 3 rules RP | 2001-08-01 | 5.0% | 6.3% | 0.81 | 0.47 to 1.14 | 1.22 | 0.5 | -12.1% | 0.41 | 12.8% | 1.55 | 0.99 |
| B_ETF 12 rules RP | 2001-08-01 | 5.8% | 4.4% | 1.3 | 0.94 to 1.65 | 2.06 | 1.1 | -5.4% | 1.07 | 7.2% | 1.49 | 1.0 |
| B_ALL ERC | 2021-01-04 | 7.9% | 6.1% | 1.29 | 0.68 to 2.00 | 2.49 | 6.1 | -6.3% | 1.27 | 10.7% | 1.42 | 0.96 |
| B_ALL HRP | 2021-01-04 | 7.4% | 6.5% | 1.13 | 0.48 to 1.78 | 2.21 | 6.6 | -7.0% | 1.07 | 11.1% | 1.4 | 0.9 |
| B_ALL ERC + 10% vol target + governor | 2021-03-29 | 14.0% | 11.4% | 1.21 | 0.36 to 1.92 | 2.11 | 2.8 | -14.3% | 0.98 | 18.7% | 1.38 | 0.9 |
| B_ALL ERC + 10% vol target no governor | 2021-03-29 | 14.6% | 12.0% | 1.19 | 0.47 to 1.90 | 2.18 | 4.7 | -14.5% | 1.0 | 20.0% | 1.34 | 0.91 |

DSR is the deflated Sharpe probability with 13 book variants as the number of trials. Second table:

| book | worst day | worst month | % up months | Sharpe half 1 | Sharpe half 2 | avg sleeve Sharpe |
|---|---|---|---|---|---|---|
| B_PROP N2 | -5.3% | -4.9% | 62% | 1.27 | 1.62 | nan |
| B_PROP N2+N5 | -6.2% | -5.5% | 64% | 1.19 | 1.47 | nan |
| B_PROP N2+N5+N6 | -5.9% | -5.3% | 64% | 1.29 | 1.5 | nan |
| B_FUT N2+T3 | -9.9% | -6.8% | 68% | 0.98 | 1.18 | 0.9 |
| B_OPT O4+O5 | -2.6% | -5.5% | 59% | 0.21 | 1.47 | 0.6 |
| B_OPT O4+O5 + O7 hedge 0.25 | -2.6% | -5.5% | 58% | 0.04 | 1.42 | nan |
| B_OPT O4+O5 + O7 hedge 0.5 | -2.5% | -5.5% | 58% | -0.13 | 1.34 | nan |
| B_ETF 3 rules RP | -6.2% | -7.3% | 71% | 0.92 | 0.71 | 0.61 |
| B_ETF 12 rules RP | -3.0% | -3.8% | 69% | 1.24 | 1.36 | 0.55 |
| B_ALL ERC | -2.3% | -4.1% | 76% | 1.21 | 1.37 | 0.89 |
| B_ALL HRP | -2.4% | -5.3% | 73% | 0.9 | 1.34 | 0.89 |
| B_ALL ERC + 10% vol target + governor | -5.5% | -10.3% | 75% | 0.92 | 1.46 | nan |
| B_ALL ERC + 10% vol target no governor | -5.5% | -10.0% | 75% | 0.93 | 1.42 | nan |

Weights (mean over time): B_ALL ERC {'N2': 0.195, 'T3': 0.176, 'O4': 0.221, 'O5': 0.238, 'ETF3': 0.257}; HRP {'N2': 0.196, 'T3': 0.124, 'O4': 0.212, 'O5': 0.328, 'ETF3': 0.247}. Latest ERC {'N2': 0.195, 'T3': 0.158, 'O4': 0.238, 'O5': 0.19, 'ETF3': 0.219}. Latest ETF 3 rule risk parity {'IBS_MULTI': 0.294, 'IBS_QQQ': 0.356, 'TURN_OF_MONTH': 0.35}.

### Correlations (daily, normalised sleeves)

```
B_ALL sleeves (2020+)
        N2    T3    O4    O5  ETF3
N2    1.00  0.27  0.08  0.01  0.19
T3    0.27  1.00  0.55  0.04  0.60
O4    0.08  0.55  1.00  0.04  0.66
O5    0.01  0.04  0.04  1.00  0.38
ETF3  0.19  0.60  0.66  0.38  1.00

B_FUT
      N2    T3
N2  1.00  0.08
T3  0.08  1.00

B_OPT
      O4    O5
O4  1.00  0.04
O5  0.04  1.00

ETF3 rules
               IBS_MULTI  IBS_QQQ  TURN_OF_MONTH
IBS_MULTI           1.00     0.72           0.12
IBS_QQQ             0.72     1.00           0.07
TURN_OF_MONTH       0.12     0.07           1.00

```

O4 (the IBS put spread) is 0.66 correlated with the ETF IBS rules and 0.55 with T3, because all three use the same IBS signal. B_ALL looks like five sleeves but behaves like about three. N2 is the only sleeve with low correlation to everything (0.01 to 0.27).

### What the tables say

* **N2 alone is the best book on every ratio** (Sharpe 1.44, Calmar 1.37). N5 volatility sizing and N6 event sizing do not help in the Sharpe or Calmar sense once converted to percent terms (N2+N5 1.33, N2+N5+N6 1.39). Keep plain N2.
* **B_FUT (N2 plus T3)** Sharpe 1.06 against 0.90 for the average sleeve: combining gains 0.17 Sharpe over the average but loses to N2 alone, because T3 (Sharpe 0.57) is much weaker.
* **B_OPT** has a Sharpe of 0.90 but the 95 percent interval runs from 0.02 to 1.70 and DSR is 0.69, so it is not proven. The first half Sharpe was 0.21 and the second 1.47.
* **Tail hedge: it only costs return.** Calmar falls from 0.67 to 0.55 at 0.25 notional hedge and 0.41 at 0.5, and max drawdown does not improve (8.9 percent to 9.4 and 10.4). The 2020 to 2026 window has no crash large enough to repay it.
* **B_ETF:** the 3 rule book is Sharpe 0.81 over 25 years, the 12 rule book 1.30 with an 5.4 percent max drawdown. Diversification across the 12 is real (average sleeve Sharpe 0.55, book 1.30).
* **B_ALL:** ERC beats HRP (1.29 against 1.13, Calmar 1.27 against 1.07). Adding the 10 percent vol target and drawdown governor takes CAGR from 7.9 to 14.0 percent at 11.4 percent vol, Sharpe 1.21, max drawdown 14.3 percent. The governor did not help here (Calmar 0.98 with, 1.00 without), because the sample had no deep drawdown to protect against. Keep it as insurance, not as an edge.

### Kelly sizing for B_ALL (from 1,000 block bootstrap paths of 5 years)

Leverage is a multiple of the 10 percent vol B_ALL book (no financing cost modelled).

| Sharpe case | Kelly | leverage on 10% vol book | annual vol | median max DD | p95 worst max DD | median CAGR | p5 CAGR |
|---|---|---|---|---|---|---|---|
| backtest | full | 10.75 | 107.5% | -87.6% | -98.6% | 116.6% | -8.3% |
| backtest | half | 5.38 | 53.8% | -58.7% | -81.5% | 78.6% | 15.4% |
| backtest | quarter | 2.69 | 26.9% | -34.3% | -53.2% | 40.3% | 12.5% |
| half Sharpe | full | 5.5 | 55.0% | -67.8% | -87.1% | 20.9% | -2.5% |
| half Sharpe | half | 2.75 | 27.5% | -40.2% | -60.0% | 15.6% | 3.7% |
| half Sharpe | quarter | 1.38 | 13.8% | -21.9% | -35.2% | 9.0% | 3.0% |

Full Kelly on the backtest Sharpe is about 10.8 times the book (107 percent vol) and would have a median 88 percent drawdown. That is a statistic of a short sample with Sharpe 1.2, not a plan. Under the half Sharpe case, quarter Kelly is 1.4 times (14 percent vol, median drawdown 22 percent) which is close to the 12 percent vol cap used in Part 3 (1.2 times).

## Part 2: prop accounts (5,000 paths, 5 day blocks, 312 trading days, money counted over 12 months = 252 days)

Rules used (from mf/topstep.py): combine target $3,000 (50K) or $9,000 (150K); trailing end of day maximum loss $2,000 or $4,500 that locks at zero; daily loss limit $1,000 or $3,000 applied as a cap on the daily loss; 55 percent consistency (target rises to best day divided by 0.55); funded account standard path needs 5 winning days of $150 or more and positive net, payout is the smaller of the cap ($4,000 or $10,000), half the balance, and balance minus half the max loss; minimum $125; split 90/10; floor $0 after a payout; no trading for the rest of that week after a payout. Fees per combine attempt $95 and $200 (assumption from run_legends_prop3.py; no activation fee). A failed account is replaced at once with a new combine, all at your cost, for 12 months. Breach test uses the lowest point after any trade close. Edge cases: backtest, design period only (2016 to 2021 trades), zero edge (mean R removed from every trade), half edge (half the mean R removed). Variants: base N2; (a) N7 trade list (stop after 2 losing trades); (b) daily stop at half the daily loss limit, applied after each trade close; (a)+(b). The grid is risk per trade 10, 15, 25, 40 percent of the max loss limit. The full grid (128 cells) is in p2_single.csv.

"Best setting" means the highest expected net cash per account per month under the half edge case (the planning case). Both sizes choose **40 percent risk, base N2, no circuit breaker**, the edge of the grid, so even higher risk might pay more in this model. The survival best setting is the opposite end (10 percent risk), as the half edge table below shows.

### Best setting by account size

| account | edge | P(pass) | median days | P(blow in 60d) | payouts 12m $ | fees 12m $ | net $/month | net p10 12m $ | P(payout) |
|---|---|---|---|---|---|---|---|---|---|
| 50K | back | 38.8% | 21 | 72.2% | 15082 | 672 | 1200 | -855 | 86.2% |
| 50K | design | 37.1% | 21 | 68.5% | 14984 | 671 | 1192 | -950 | 85.8% |
| 50K | half | 32.4% | 21 | 76.3% | 11158 | 830 | 860 | -1235 | 77.1% |
| 50K | zero | 27.2% | 22 | 80.9% | 7975 | 1006 | 580 | -1520 | 66.0% |
| 150K | back | 30.2% | 20 | 79.3% | 29235 | 1987 | 2270 | -3000 | 77.8% |
| 150K | design | 29.8% | 19 | 76.7% | 29772 | 1943 | 2319 | -3000 | 78.1% |
| 150K | half | 25.1% | 21 | 82.8% | 20585 | 2394 | 1515 | -3600 | 66.3% |
| 150K | zero | 20.3% | 22 | 87.3% | 13772 | 2800 | 914 | -4200 | 54.0% |

(50K: 7 MNQ per trade, $800 risk. 150K: 17 MNQ, $1,800 risk.) The profile is a lottery: only about a third of combines pass, about three quarters of funded accounts are blown inside 60 days, and the 12 month chance of at least one payout is 66 to 77 percent at the half edge. This is the cheap option shape described in caution 1.

### The circuit breaker question

Averaged over the grid, both circuit breakers lower net cash and do not raise survival. Selected cells (full set in the CSV):

| account | edge | variant | net $/m at 40% | P(pass) 40% | P(blow 60d) 40% | P(payout) 40% | net $/m at 10% | P(pass) 10% | P(blow 60d) 10% | P(payout) 10% |
|---|---|---|---|---|---|---|---|---|---|---|
| 50K | back | base | 1200 | 38.8% | 72.2% | 86.2% | 215 | 43.1% | 66.8% | 73.8% |
| 50K | back | a_N7 | 889 | 34.0% | 75.6% | 78.4% | 158 | 38.6% | 66.1% | 65.7% |
| 50K | back | b_daily_stop | 337 | 24.2% | 81.9% | 54.2% | 173 | 39.5% | 68.0% | 68.0% |
| 50K | back | a+b | 332 | 24.2% | 82.3% | 53.8% | 160 | 38.9% | 65.9% | 66.0% |
| 50K | half | base | 860 | 32.4% | 76.3% | 77.1% | 104 | 31.6% | 75.6% | 57.1% |
| 50K | half | a_N7 | 623 | 29.0% | 79.7% | 68.9% | 76 | 28.3% | 75.7% | 51.1% |
| 50K | half | b_daily_stop | 203 | 19.5% | 84.4% | 43.7% | 75 | 28.2% | 77.0% | 51.5% |
| 50K | half | a+b | 201 | 19.7% | 84.4% | 43.6% | 77 | 28.6% | 75.7% | 51.3% |
| 150K | back | base | 2270 | 30.2% | 79.3% | 77.8% | 329 | 40.5% | 64.4% | 67.6% |
| 150K | back | a_N7 | 1578 | 26.4% | 82.3% | 68.3% | 263 | 38.2% | 63.5% | 61.0% |
| 150K | back | b_daily_stop | 684 | 20.3% | 84.5% | 49.2% | 322 | 41.0% | 63.2% | 66.9% |
| 150K | back | a+b | 665 | 20.2% | 85.0% | 48.3% | 263 | 38.2% | 63.5% | 61.0% |
| 150K | half | base | 1515 | 25.1% | 82.8% | 66.3% | 139 | 28.4% | 74.6% | 50.3% |
| 150K | half | a_N7 | 1027 | 21.7% | 85.8% | 57.3% | 112 | 26.9% | 73.0% | 45.1% |
| 150K | half | b_daily_stop | 327 | 15.2% | 88.2% | 37.3% | 133 | 28.1% | 74.1% | 49.2% |
| 150K | half | a+b | 329 | 15.4% | 87.3% | 37.1% | 112 | 26.9% | 73.0% | 45.1% |

**Answer: no.** The stop after 2 losing trades (a) cuts net cash by roughly a quarter to a third at 40 percent risk and lowers P(pass) and P(payout). It does not reduce the chance of blowing a funded account (it rises slightly, 76 to 80 percent for the 50K at half edge). The daily stop at half the daily loss limit (b) is neutral at 10 percent risk and very damaging at 40 percent (net falls from $861 to $204 a month for the 50K, half edge) because it cuts the days that start with a loss and then recover, which is exactly where N2 makes money (the same reason N7 loses 2.16 points a day in the futures study). A low risk setting is the only thing that helps survival, and it costs most of the cash. Note the desk fleet policy currently carries a daily stop at 50 percent of the daily loss limit and a maximum of 2 losses a day (fleet.py DEFAULT_POLICY "sizing"). This study says both lower net cash for N2. I did not change anything.

### Fleet (up to 5 accounts copied, 3,000 paths, half edge best settings for 50K and 150K)

Rules: start with one combine paid from own money; own money pays only four combine purchases in total (the first plus three restarts, only when nothing is alive); payouts go 100 percent to the fee fund until it holds 2 fees, then 20 percent; a new combine is bought when the fund holds 2 fees. "Switch" means combines bought after the third payout are 150K. Net cash = payouts after the 90/10 split minus all fees. All accounts trade the same days, so failures cluster.

| edge | mode | month | p10 $ | median $ | p90 $ | mean $ | P(net>0) | accounts alive |
|---|---|---|---|---|---|---|---|---|
| back | 50K only | 12 | -380 | -380 | 96344 | 25752 | 45.2% | 2.2 |
| back | 50K only | 24 | -380 | -380 | 261785 | 81927 | 45.6% | 2.2 |
| back | 50K only | 36 | -380 | -380 | 429834 | 147915 | 45.6% | 2.2 |
| back | switch to 150K after 3 payouts | 12 | -380 | -380 | 108537 | 28463 | 45.2% | 2.0 |
| back | switch to 150K after 3 payouts | 24 | -380 | -380 | 327227 | 100469 | 45.6% | 2.0 |
| back | switch to 150K after 3 payouts | 36 | -380 | -380 | 601847 | 190839 | 45.6% | 2.0 |
| half | 50K only | 12 | -380 | -380 | 59482 | 14528 | 33.5% | 1.6 |
| half | 50K only | 24 | -380 | -380 | 200119 | 46437 | 33.9% | 1.5 |
| half | 50K only | 36 | -380 | -380 | 347921 | 84441 | 33.9% | 1.5 |
| half | switch to 150K after 3 payouts | 12 | -380 | -380 | 63983 | 15686 | 33.5% | 1.4 |
| half | switch to 150K after 3 payouts | 24 | -380 | -380 | 234632 | 52722 | 33.8% | 1.3 |
| half | switch to 150K after 3 payouts | 36 | -380 | -380 | 418795 | 99287 | 33.8% | 1.3 |
| zero | 50K only | 12 | -380 | -380 | 26642 | 7594 | 24.0% | 1.1 |
| zero | 50K only | 24 | -380 | -380 | 101944 | 23471 | 23.8% | 1.0 |
| zero | 50K only | 36 | -380 | -380 | 208030 | 42534 | 23.9% | 0.9 |
| zero | switch to 150K after 3 payouts | 12 | -380 | -380 | 21999 | 7990 | 23.9% | 1.0 |
| zero | switch to 150K after 3 payouts | 24 | -380 | -380 | 84908 | 25474 | 23.7% | 0.8 |
| zero | switch to 150K after 3 payouts | 36 | -380 | -380 | 187725 | 47165 | 23.8% | 0.8 |

The median is always minus $380 (four combines, no payout): 55 to 76 percent of paths end with negative net cash (the four own money attempts produce no payout). Everything positive comes from the tail. Switching to 150K raises the mean and p90 in all three edge cases and costs more in fees. The mean and p90 figures carry caution 1.

## Part 3: from $0 to $100,000 (3,000 paths, monthly steps, 5 years)

Stage rules as specified: prop fleet is the fleet above (50K, switching to 150K after 3 payouts; best settings from Part 2). Payouts go to the fee fund until it holds 2 combine fees, then 20 percent to the fee fund and 80 percent to the broker account. Budget $0 means a one off $500 pays fees; $300 and $1,000 a month pay fees when the fund cannot, and anything above 2 fees at each month end goes into the broker account. The broker account runs B_ALL (base book, 10 percent vol, monthly returns from 3 month block bootstrap of its 69 months). Planning case: Sharpe haircut to half, half Kelly of that is far above the cap, so the 12 percent vol cap binds (1.2 times the base book, within an assumed 1.5 times limit from futures margin, fractional sizing, no financing cost). The drawdown governor runs on the broker index. The edge factor (backtest, half, zero) multiplies the mean of both the prop returns and the B_ALL returns. Wealth = broker account + fee fund + any unspent wallet. Shares are the ratio of mean components to mean final wealth: contributions = own cash in minus fees it paid, prop payouts = payouts after the split minus fees the fund paid, broker compounding = the rest.

| edge | budget $/m | P($100k by 2y) | by 3y | by 5y | median months to $100k | median wealth y1 | y2 | y3 | y4 | y5 | own cash in $ | share contributions | share prop payouts | share broker compounding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| back | 0 | 41.1% | 46.6% | 47.9% | 15.0 | 3834 | 10691 | 13940 | 16323 | 19817 | 500 | 0.0% | 73.8% | 26.2% |
| back | 300 | 65.0% | 86.4% | 98.6% | 20.0 | 21240 | 181778 | 435753 | 743385 | 1100915 | 18000 | 1.4% | 74.1% | 24.4% |
| back | 1000 | 69.0% | 90.7% | 99.8% | 19.0 | 30589 | 202172 | 469458 | 793284 | 1169240 | 60000 | 4.7% | 70.2% | 25.0% |
| half | 0 | 24.0% | 30.1% | 32.6% | 17.0 | 25 | 25 | 25 | 25 | 25 | 500 | 0.0% | 87.0% | 13.0% |
| half | 300 | 43.0% | 67.2% | 90.5% | 25.0 | 10027 | 68193 | 216450 | 430011 | 667995 | 18000 | 2.3% | 86.2% | 11.5% |
| half | 1000 | 47.2% | 74.0% | 95.5% | 25.0 | 18932 | 89013 | 249979 | 471778 | 726530 | 60000 | 7.7% | 80.3% | 12.0% |
| zero | 0 | 12.2% | 15.9% | 19.1% | 20.0 | 25 | 25 | 25 | 25 | 25 | 500 | 0.1% | 100.2% | -0.3% |
| zero | 300 | 24.0% | 43.0% | 72.7% | 32.0 | 4844 | 25480 | 70043 | 159167 | 270825 | 18000 | 4.2% | 95.9% | -0.1% |
| zero | 1000 | 26.9% | 49.4% | 81.7% | 32.0 | 13270 | 43069 | 96634 | 194616 | 320448 | 60000 | 13.8% | 86.4% | -0.2% |

SPY benchmark: the same cash flows into SPY, monthly bootstrap of 1995 to 2026 (budget $0 invests the $500 once). SPY never reaches $100,000 except $1,000 a month in about 15 percent of paths by year 5; its median wealth is shown below and is the realistic comparison.

| budget $/m | own cash in $ | SPY P($100k by 2y) | by 3y | by 5y | median wealth y1 | y3 | y5 |
|---|---|---|---|---|---|---|---|
| 0 | 500 | 0.0% | 0.0% | 0.0% | 566 | 694 | 864 |
| 300 | 18000 | 0.0% | 0.0% | 0.0% | 3857 | 12884 | 24152 |
| 1000 | 60000 | 0.0% | 0.0% | 15.7% | 12856 | 42947 | 80507 |

Sensitivity, combine fees three times higher (a rough stand in for monthly subscriptions):

| edge | budget $/m | P($100k by 2y) | by 3y | by 5y | median months to $100k | median wealth y1 | y2 | y3 | y4 | y5 | own cash in $ | share contributions | share prop payouts | share broker compounding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| back | 0 | 7.8% | 8.7% | 9.5% | 14.0 | 215 | 215 | 215 | 215 | 215 | 500 | 0.2% | 74.7% | 25.1% |
| back | 300 | 48.1% | 72.6% | 92.1% | 24.0 | 7539 | 87224 | 324735 | 628873 | 969252 | 18000 | 1.5% | 75.1% | 23.4% |
| back | 1000 | 56.4% | 81.8% | 98.1% | 22.0 | 19457 | 135826 | 401810 | 729647 | 1114995 | 60000 | 4.9% | 70.7% | 24.4% |
| half | 0 | 3.7% | 4.5% | 5.5% | 17.0 | 215 | 215 | 215 | 215 | 215 | 500 | 0.5% | 85.1% | 14.4% |
| half | 300 | 26.4% | 46.2% | 73.2% | 30.0 | 2961 | 21145 | 71937 | 217533 | 428898 | 18000 | 2.6% | 86.3% | 11.2% |
| half | 1000 | 33.6% | 57.5% | 88.0% | 30.0 | 13191 | 46265 | 136250 | 314825 | 557047 | 60000 | 8.7% | 79.5% | 11.8% |
| zero | 0 | 1.7% | 2.0% | 2.5% | 20.0 | 215 | 215 | 215 | 215 | 215 | 500 | 1.4% | 99.1% | -0.5% |
| zero | 300 | 12.5% | 23.5% | 45.4% | 36.0 | 1405 | 7179 | 17925 | 39456 | 75035 | 18000 | 4.9% | 95.2% | -0.1% |
| zero | 1000 | 18.0% | 33.0% | 64.7% | 36.0 | 10172 | 26535 | 52922 | 96223 | 162202 | 60000 | 16.4% | 83.7% | -0.2% |

Charts: books_cumulative.png (books from January 2020, log scale), path_fans_300.png (p10 to p90 fans for the three edge cases at $300 a month; path_fans_300_fee3x.png is the fee sensitivity).

### Reading Part 3

* With no income budget the plan is a coin flip at best: the $500 pays about five combines, and in the backtest case 48 percent of paths reach $100,000 in five years, half edge 33 percent, zero edge 19 percent. Most of the rest end with about $25 left.
* With $300 a month the model says 86 percent (backtest), 67 percent (half) and 43 percent (zero) reach $100,000 inside three years. Those are the engine's numbers. The fee three times sensitivity cuts the half edge three year figure from 67 to 46 percent and the zero edge from 43 to 24 percent, so the answer is not robust to the cost of the combines.
* Prop payouts supply 70 to 100 percent of final wealth in every case. Broker compounding is 11 to 26 percent in the backtest and half cases and zero by construction in the zero edge case. The broker account is a place to park money, not the source of six figures, at least for five years.
* Contributions are a small share of wealth (under 15 percent) even at $1,000 a month ($60,000 in), because the prop engine dwarfs them. SPY at $1,000 a month reaches a median $80,000 after five years on $60,000 paid in, which is the honest, boring benchmark.

## The recommended system (one page)

**Principle:** one proven sleeve (N2) carries the prop fleet; broker money is run as B_ALL at a modest size; nothing is sized by Kelly beyond quarter Kelly of the half Sharpe case; nothing here is live until the stage gates are passed.

| where | what | size | risk rules |
|---|---|---|---|
| Topstep 50K combines and funded accounts | N2 only, on MNQ, flat by 15:55 ET | model best is 40 percent of the max loss limit ($800, about 7 MNQ at the 107 point band). Start at 25 percent ($500, 5 MNQ) until the first payout. | no stop after 2 losers, no half DLL daily stop (both lower cash); keep the platform's daily loss limit; payout as soon as eligible; do not trade the rest of the week after a payout request (in the engine) |
| Topstep 150K | same N2, from the 4th payout only | 40 percent ($1,800, 17 MNQ) | same |
| Fleet | up to 5 copied accounts, bought only from the fee fund (2 fees at hand) | own money for the first combine and at most three restarts | pause after 2 failures in 30 days (desk policy) |
| Broker, futures | N2 and T3 at equal risk (B_FUT) | T3 stays small: Sharpe 0.57 | N2 here is the broker version of the same rule |
| Broker, shares | IBS_MULTI, IBS_QQQ, TURN_OF_MONTH first, then the 12 rule risk parity book | risk parity (latest weights above) | desk drawdown governor 10 to 25 percent |
| Broker, options | O4 and O5 only after the shares book is live; no O7 tail hedge | 1 percent risk per trade | O4 lost to shares in the paired test and is 0.66 correlated with the IBS rules; treat as optional |
| Broker, total | B_ALL ERC with a 10 percent vol target, up to 12 percent | 1.0 to 1.2 times the base book. Never above quarter Kelly of the half Sharpe case (1.4 times) | governor: cut from 10 percent drawdown to 0.25 times at 25 percent |

**Stage gates**
1. Gate 0 (now): confirm in writing with Topstep the copy trading, MNQ automation and payout rules (the desk already has TOPSTEP-QUESTIONS-20261002.md). Re-check the combine fee structure (monthly or per attempt), since the results above depend on it. No money before this.
2. Gate 1: one 50K combine at 25 percent risk. Pass test: 40 sessions of live fills with mean R per trade above zero and fills within one point of the replay. Expected pass chance per combine is only 30 to 40 percent; budget for 4 attempts ($380).
3. Gate 2: first payout received and matched to the engine. Only then raise to 40 percent and add accounts, to a maximum of 3 until two payouts have cleared. Compare every payout with the model; if payouts come in below half of the half edge column, stop adding accounts.
4. Gate 3: fee fund holds 2 fees. From then 20 percent of each payout stays in the fund and 80 percent goes to the broker account. The broker book starts with shares sleeves only.
5. Gate 4: switch new combines to 150K after the third payout, add futures and options sleeves to the broker only when the account passes about $10,000, and add the volatility target after that.
6. Kill rules: stop new combines if two combines in a row fail within 10 days, or if cumulative fees exceed twice cumulative payouts after 6 months.

Open items for you: (1) verify the Topstep fee structure and payout rules, which move every dollar figure here; (2) decide whether to review the desk fleet policy daily stop and 2 loss rule; (3) the options sleeves have only 6 years and the paired test says O4 does not beat shares.
