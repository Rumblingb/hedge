# R17 Long term technical and fundamental patterns: RESULTS

Research only. No orders, no accounts, no credentials. Code in this folder: getx.py (SEC download), fac.py (factors), run17.py (39 variants), placebo17.py, analyze17.py. Cache of extracted XBRL values in cache/.

## Verdict
Nothing beats SPY risk adjusted after costs on a point in time universe. SPY returned 14.3% a year with Sharpe 1.01 over Oct 2013 to Sep 2026. The best long only book returns 14.0% with Sharpe 0.90 (ROE top quintile) and the best Sharpe is 0.94, both with market beta near 1 and alpha vs SPY between -4.2% and +0.6% a year, none significant. Across all 39 variants no Holm adjusted p is below 1.0 and the best deflated Sharpe is 0.13. Long short quality and value books earn between -5.4% and +1.9% a year net. Scale in the blackbox: zero. For an Alpaca core, hold SPY; the "quality at a sensible price" top 30 portfolio (14.8% net, Sharpe 0.79, max drawdown 42% vs 34%) is SPY with more risk and no extra return.

## Data and point in time method
- Fundamentals: SEC XBRL company facts for 631 tickers (those with a CIK in today's company_tickers.json). Annual 10-K values only, each used from its original filing date (earliest filed value for each fiscal year end, restatements ignored), plus one day. Records older than 16 months are dropped. Shares from the cover page (dei EntityCommonStockSharesOutstanding) on each 10-K or 10-Q, from its filed date, and adjusted for splits using yfinance split history. Market cap = split adjusted price x split adjusted shares. Raw close for price level, dividend adjusted prices for returns.
- Universe: point in time S&P 500 members (same engine as r16). Fundamentals exist for about 85% of members in 2013 and 79% to 84% in 2020 to 2026 (names that left the index and have no current ticker cannot be mapped, so this universe still leans toward survivors). Gross profit is available for only about 200 to 270 names (banks and insurers report none). Sample Oct 2013 to Sep 2026, 157 months.
- Definitions (higher is better): gross profits to assets; ROE (net income over year end equity, positive equity only); minus cash accruals ((net income minus operating cash flow) over assets); minus asset growth; minus net share issuance (log change in split adjusted cover shares over one year); earnings yield; book to market; FCF yield (operating cash flow minus capex over market cap). Composites are the average percentile rank across the members (quality needs 3 of 5, value 2 of 3). Quality plus value, quality plus 12-1 momentum, and all three are equal weight averages of those ranks.
- Portfolio: monthly rebalance at month end, trade next day close, top and bottom quintile (about 70 to 80 names a side), equal weight. L/S beta neutral (short leg scaled to the long leg's trailing beta), sector plus beta neutral (quintiles inside each GICS sector), and long only top quintile. Costs 5bp per side, borrow 0.5% a year, 3% for shorts in the top volatility decile.
- Controls: (1) own drift removed: each stock's average daily return over the sample times its weight is subtracted from the portfolio return. This is strict, because a stock's average includes the months it was held, so it also removes some real selection. (2) shuffled rank placebo (15 draws, same construction, no costs): share of shuffles with a gross Sharpe at or above the real one. (3) Holm and deflated Sharpe over all 39 variants, both on the own drift removed series (deflated Sharpe benchmark monthly SR 0.137). (4) halves and last 2 years.
- Correlations to the desk rules use my reconstructions of QQQ IBS (buy under 0.2, exit over 0.8) and BTC trend (long above the 200 day average). SPY correlates 0.18 and 0.22 with those.

## Ranked results (by net Sharpe)
| # | variant | net %/yr | Sharpe | maxDD % | worst month % | turnover %/yr | corr SPY / QQQ IBS / BTC trend | alpha vs SPY %/yr (t) | own drift removed %/yr (t) | Holm p | DSR | raw Sharpe H1 / H2 | last 2y %/yr | placebo p | names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | SPY buy and hold (benchmark) | 14.3 | 1.01 | -34 | -12.5 | 0 | 1 / 0.18 / 0.22 | 0 | n/a | n/a | n/a | n/a | 18.1 | n/a | 1 |
| 1 | 37 52w high proximity + quality long only | 12.6 | 0.94 | -30 | -11.3 | 371 | 0.89 / 0.13 / 0.24 | 0.6 (0.4) | -3.3 (-0.8) | 1.00 | 0.01 | 0.73 / 1.13 | 12.0 |  | 82+0 |
| 2 | 30 quality+momentum long only top quintile | 13.2 | 0.93 | -32 | -14.0 | 250 | 0.93 / 0.11 / 0.21 | 0.0 (0.0) | -3.7 (-0.9) | 1.00 | 0.01 | 0.67 / 1.17 | 15.3 | 0.00 | 82+0 |
| 3 | 06 ROE long only top quintile | 13.9 | 0.90 | -34 | -15.1 | 75 | 0.94 / 0.14 / 0.20 | -0.6 (-0.4) | -1.9 (-0.2) | 1.00 | 0.03 | 0.71 / 1.07 | 9.3 | 0.00 | 77+0 |
| 4 | 34 composite all, above 200d only, long only | 12.4 | 0.84 | -37 | -16.1 | 393 | 0.85 / 0.06 / 0.21 | -0.3 (-0.1) | -4.1 (-0.8) | 1.00 | 0.01 | 0.44 / 1.18 | 17.3 |  | 50+0 |
| 5 | 33 composite all long only top quintile | 12.7 | 0.83 | -38 | -19.7 | 253 | 0.88 / 0.04 / 0.18 | -1.0 (-0.5) | -3.2 (-0.5) | 1.00 | 0.01 | 0.38 / 1.25 | 19.2 | 0.00 | 78+0 |
| 6 | 38 composite all long only, per stock 12m trend switch (cash if negative) | 9.7 | 0.82 | -32 | -12.2 | 241 | 0.83 / 0.03 / 0.22 | -0.2 (-0.1) | -4.2 (-1.1) | 1.00 | 0.00 | 0.42 / 1.19 | 16.7 |  | 68+0 |
| 7 | 09 low accruals long only top quintile | 13.2 | 0.81 | -36 | -18.9 | 108 | 0.92 / 0.10 / 0.16 | -1.9 (-1.0) | -1.4 (0.0) | 1.00 | 0.04 | 0.49 / 1.10 | 12.7 | 0.33 | 77+0 |
| 8 | 39 buy and hold top 30 quality+value, yearly (June) | 14.8 | 0.79 | -42 | -21.6 | 71 | 0.77 / 0.03 / 0.24 | 0.3 (0.1) | 0.8 (0.5) | 1.00 | 0.11 | 0.43 / 1.11 | 15.0 |  | 30+0 |
| 9 | 15 buybacks (low issuance) long only top quintile | 13.2 | 0.79 | -41 | -22.4 | 137 | 0.89 / 0.04 / 0.19 | -1.9 (-0.9) | -1.6 (-0.0) | 1.00 | 0.04 | 0.44 / 1.12 | 16.0 | 0.40 | 80+0 |
| 10 | 12 low asset growth long only top quintile | 12.3 | 0.77 | -38 | -20.8 | 120 | 0.87 / 0.05 / 0.17 | -1.7 (-0.7) | 0.0 (0.4) | 1.00 | 0.08 | 0.40 / 1.12 | 14.7 | 0.73 | 82+0 |
| 11 | 27 quality+value long only top quintile | 12.5 | 0.73 | -41 | -22.8 | 145 | 0.85 / 0.05 / 0.18 | -2.4 (-0.9) | -1.3 (0.1) | 1.00 | 0.05 | 0.33 / 1.12 | 13.5 | 0.93 | 78+0 |
| 12 | 03 gross profit/assets long only top quintile | 11.2 | 0.73 | -32 | -15.5 | 68 | 0.90 / 0.13 / 0.18 | -3.0 (-1.5) | -2.8 (-0.4) | 1.00 | 0.02 | 0.63 / 0.81 | 1.9 | 1.00 | 51+0 |
| 13 | 24 FCF yield long only top quintile | 12.3 | 0.70 | -41 | -22.8 | 137 | 0.83 / 0.04 / 0.16 | -2.8 (-1.0) | -0.5 (0.3) | 1.00 | 0.07 | 0.31 / 1.05 | 13.7 | 1.00 | 64+0 |
| 14 | 21 book/market long only top quintile | 11.8 | 0.63 | -47 | -28.6 | 111 | 0.79 / 0.00 / 0.16 | -3.5 (-1.0) | -0.1 (0.4) | 1.00 | 0.09 | 0.17 / 1.05 | 17.3 | 1.00 | 75+0 |
| 15 | 18 earnings yield long only top quintile | 11.7 | 0.63 | -47 | -28.9 | 149 | 0.82 / 0.01 / 0.18 | -4.2 (-1.3) | -1.7 (0.1) | 1.00 | 0.05 | 0.21 / 1.03 | 14.7 | 1.00 | 78+0 |
| 16 | 04 ROE L/S beta neutral | 1.9 | 0.28 | -18 | -8.5 | 173 | -0.06 / 0.22 / 0.00 | 2.6 (1.2) | -2.4 (-1.0) | 1.00 | 0.00 | 0.55 / 0.05 | -6.4 | 0.00 | 77+77 |
| 17 | 23 FCF yield L/S sector+beta neutral | 1.2 | 0.19 | -20 | -6.4 | 313 | 0.07 / 0.00 / -0.08 | 1.0 (0.4) | 0.2 (0.3) | 1.00 | 0.07 | 0.26 / 0.15 | -5.8 |  | 56+56 |
| 18 | 35 composite all: long above 200d, short unfiltered, L/S beta neutral | 0.8 | 0.14 | -29 | -5.2 | 580 | -0.10 / -0.00 / -0.04 | 1.9 (0.9) | -3.8 (-1.7) | 1.00 | 0.00 | -0.26 / 0.49 | 7.8 |  | 78+78 |
| 19 | 28 quality+momentum L/S beta neutral | 0.9 | 0.13 | -25 | -6.4 | 537 | -0.21 / 0.17 / -0.02 | 3.7 (1.5) | -4.7 (-1.7) | 1.00 | 0.00 | 0.18 / 0.08 | 4.1 | 0.27 | 82+82 |
| 20 | 31 composite all L/S beta neutral | 0.6 | 0.12 | -34 | -5.2 | 514 | -0.06 / -0.05 / -0.09 | 1.4 (0.6) | -3.3 (-1.4) | 1.00 | 0.00 | -0.49 / 0.65 | 8.0 | 0.00 | 78+78 |
| 21 | 14 buybacks (low issuance) L/S sector+beta neutral | 0.5 | 0.11 | -24 | -5.2 | 310 | 0.08 / 0.00 / 0.02 | 0.2 (0.1) | -1.6 (-1.0) | 1.00 | 0.00 | -0.32 / 0.52 | 1.9 |  | 71+71 |
| 22 | 36 52w high proximity + quality L/S beta neutral | 0.6 | 0.11 | -19 | -7.6 | 649 | -0.21 / 0.15 / 0.07 | 3.2 (1.4) | -5.4 (-2.2) | 1.00 | 0.00 | 0.31 / -0.08 | -3.2 | 0.13 | 82+82 |
| 23 | 08 low accruals L/S sector+beta neutral | 0.3 | 0.08 | -18 | -3.8 | 239 | -0.10 / 0.19 / -0.05 | 1.0 (0.7) | 0.3 (0.3) | 1.00 | 0.08 | 0.21 / -0.06 | -3.0 |  | 68+68 |
| 24 | 26 quality+value L/S sector+beta neutral | 0.3 | 0.07 | -28 | -6.1 | 325 | 0.18 / -0.07 / -0.05 | -0.8 (-0.4) | -1.1 (-0.5) | 1.00 | 0.02 | -0.18 / 0.29 | -0.4 |  | 70+70 |
| 25 | 01 gross profit/assets L/S beta neutral | 0.2 | 0.07 | -36 | -7.3 | 144 | -0.07 / 0.12 / 0.01 | 1.4 (0.5) | -1.3 (-0.3) | 1.00 | 0.02 | 0.52 / -0.31 | -11.1 | 0.47 | 51+51 |
| 26 | 07 low accruals L/S beta neutral | 0.1 | 0.05 | -27 | -5.7 | 215 | -0.04 / 0.21 / -0.09 | 0.6 (0.4) | 0.5 (0.4) | 1.00 | 0.09 | 0.15 / -0.03 | -3.3 | 0.20 | 77+77 |
| 27 | 13 buybacks (low issuance) L/S beta neutral | -0.1 | 0.03 | -26 | -6.7 | 267 | 0.09 / -0.11 / 0.03 | -0.4 (-0.2) | -0.8 (-0.3) | 1.00 | 0.02 | -0.29 / 0.34 | -3.3 | 0.20 | 80+80 |
| 28 | 22 FCF yield L/S beta neutral | -0.2 | 0.03 | -26 | -7.7 | 257 | 0.07 / -0.05 / -0.07 | -0.4 (-0.1) | 1.1 (0.6) | 1.00 | 0.13 | -0.03 / 0.08 | -6.6 | 0.33 | 64+64 |
| 29 | 02 gross profit/assets L/S sector+beta neutral | -0.2 | 0.01 | -41 | -7.3 | 161 | -0.10 / 0.16 / 0.02 | 1.0 (0.4) | -0.7 (-0.2) | 1.00 | 0.03 | 0.98 / -0.74 | -15.3 |  | 41+41 |
| 30 | 25 quality+value L/S beta neutral | -0.9 | -0.03 | -40 | -8.1 | 287 | 0.17 / -0.10 / -0.04 | -2.1 (-0.8) | -0.8 (-0.1) | 1.00 | 0.04 | -0.53 / 0.41 | -0.9 | 0.47 | 78+78 |
| 31 | 11 low asset growth L/S sector+beta neutral | -0.3 | -0.04 | -31 | -4.6 | 250 | 0.01 / -0.11 / -0.03 | -0.3 (-0.1) | 0.3 (0.2) | 1.00 | 0.08 | -0.42 / 0.21 | 3.6 |  | 73+73 |
| 32 | 05 ROE L/S sector+beta neutral | -0.7 | -0.08 | -21 | -4.7 | 179 | -0.01 / 0.16 / 0.00 | -0.4 (-0.2) | -2.9 (-1.6) | 1.00 | 0.00 | 0.34 / -0.42 | -9.1 |  | 69+69 |
| 33 | 29 quality+momentum L/S sector+beta neutral | -1.2 | -0.11 | -36 | -6.4 | 556 | -0.15 / 0.07 / -0.04 | 0.3 (0.2) | -4.6 (-2.3) | 1.00 | 0.00 | 0.06 / -0.25 | 0.2 |  | 73+73 |
| 34 | 32 composite all L/S sector+beta neutral | -0.8 | -0.11 | -37 | -4.0 | 526 | -0.04 / -0.10 / -0.09 | -0.4 (-0.2) | -3.6 (-1.9) | 1.00 | 0.00 | -0.74 / 0.31 | 6.5 |  | 70+70 |
| 35 | 10 low asset growth L/S beta neutral | -1.3 | -0.13 | -37 | -6.0 | 234 | 0.04 / -0.11 / -0.06 | -1.3 (-0.5) | 0.7 (0.4) | 1.00 | 0.11 | -0.53 / 0.15 | 3.4 | 0.53 | 82+82 |
| 36 | 20 book/market L/S sector+beta neutral | -2.1 | -0.17 | -49 | -10.1 | 256 | 0.14 / -0.16 / -0.05 | -3.0 (-1.0) | 0.2 (0.2) | 1.00 | 0.07 | -0.89 / 0.32 | 12.1 |  | 67+67 |
| 37 | 16 earnings yield L/S beta neutral | -3.3 | -0.25 | -50 | -12.0 | 281 | 0.17 / -0.23 / -0.01 | -4.7 (-1.5) | -3.4 (-0.9) | 1.00 | 0.00 | -0.60 / 0.14 | -0.4 | 0.53 | 78+78 |
| 38 | 17 earnings yield L/S sector+beta neutral | -2.8 | -0.31 | -45 | -6.2 | 322 | 0.20 / -0.11 / -0.01 | -4.1 (-1.7) | -3.3 (-1.3) | 1.00 | 0.00 | -0.71 / 0.07 | 0.8 |  | 69+69 |
| 39 | 19 book/market L/S beta neutral | -5.4 | -0.33 | -68 | -16.6 | 214 | 0.13 / -0.24 / -0.04 | -6.4 (-1.5) | -0.6 (0.1) | 1.00 | 0.06 | -0.86 / 0.12 | 6.5 | 0.80 | 75+75 |

Capital needed is names times your minimum position: at $1,000 a name the 78+78 long short books need about $156,000 of positions, the long only quintiles about $78,000, the top 30 portfolio $30,000 ($15,000 at $500 a name). Yearly top 30 turnover is 71% a year, the monthly quintile books 70% to 650%.

## What each test says
1. Quality and profitability. Long short beta neutral: gross profits to assets +0.2%, ROE +1.9% (gross Sharpe 0.41 vs 0.01 for shuffled ranks, placebo p 0.00, but own drift removed it is -2.4%, t -0.3), low accruals +0.1%, low asset growth -1.3%, buybacks 0.0%. Sector neutral versions are -0.7% to +0.5%. Long only quintiles earn 11.3% to 13.9% with beta 1.0 to 1.1 and alpha -3.0% to -0.6%. ROE is the only single factor where picks clearly beat random picks in the same universe, and it still trails SPY.
2. Value. Earnings yield -3.3% (long short), book to market -5.4%, FCF yield -0.2%. Long only 11.7%, 11.8%, 12.3% with betas 1.1 to 1.2 and max drawdown 47% (2020). Value has lost to the market over this window. Placebo p is 0.80 to 1.00 for book to market and long only value.
3. Combinations. Quality plus value long short -0.9%, long only 12.5% (alpha -2.4%). Quality plus momentum long short +0.9%, long only 13.2% (Sharpe 0.93, alpha 0.0%, last 2 years 15.3%). Composite of all three long short +0.6% (placebo p 0.00 on gross Sharpe, own drift removed -3.3%), long only 12.7% (last 2 years 19.2% vs SPY 18.1%, one good stretch). Sharpe standard error here is about 0.28, so none of these differences are resolvable.
4. Long term technical. Requiring price above the 200 day average for the long side: long only 12.5% vs 12.7% without, long short +0.8% vs +0.6%. No gain. 52 week high proximity plus quality: long short +0.6% (low drawdown 19%), long only 12.6% Sharpe 0.94 (alpha +0.6%, t 0.4). Per stock 12 month trend switch (cash when the stock's 12 month return is negative): 9.7% net, Sharpe 0.82, worst month -12% vs -20%; it lowers risk by sitting in cash, not by adding return.
5. Buy and hold top 30 quality plus value, rebalanced each June: 14.8% net, Sharpe 0.79, max drawdown 42%, beta 1.07, alpha +0.3% (t 0.1), correlation to SPY 0.77. Against SPY it adds 0.5% a year, with more drawdown and a lower Sharpe. Taxes and the survivor tilt would make the real result worse.

## Limits
- 39 variants, one market, 13 years. A real Sharpe edge of 0.3 would not be visible.
- Survivor tilt: members that left the index and have no current ticker are missing from the fundamental universe. Quality and value results are flattered or hurt in unknown amounts; the shuffled placebo and own drift removal are the controls, and after own drift removal everything is at or below zero.
- Annual data only (no quarterly), so signals can be up to a year stale. Restated values are not used. Gross profit coverage is partial.
- The own drift removal is strict (see above). Judged without it, the best long short is ROE at +1.9% a year (Sharpe 0.28), which still fails any gate after 39 trials.
