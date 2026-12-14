# L2 Options: 0DTE selling and put writing (research and paper only)

Spec sha256: b6e0debba76eacecf2e93bf17e03d42d4f9f051ccc5974b7a4b95032d47e5278 (spec_L2.json, written before any test).
Code: run_L2.py. All numbers: results.csv. Data: free daily yfinance and CBOE CSVs, 8.7 MB.

## 1. Literature, 8 facts

1. Retail 0DTE buyers lose. Beckmeyer, Branger and Gayda (Jan 2021 to Feb 2023): retail lost about $184k a day, $358k a day since May 2022. Long positions lost about 53% of value on average, short positions returned about 48%, but retail was mostly long. About 60% of the loss was transaction cost. https://www.wealthmanagement.com/equities/retail-investors-are-in-love-with-same-day-options
2. Retail paid effective spreads of 6.1% (calls) and 4.9% (puts) on 0DTE, so spread is the main enemy of any seller who crosses it. Same source.
3. Almeida, Freire and Hizmeri (2025): the 0DTE variance risk premium is positive, 1.54% to 2.95% annualised depending on time of day, against 0.55% for 1DTE and 0.81% for 22DTE. Delta hedged ATM straddles have negative average returns, so selling them earns the premium before costs. About 94% of 0DTE flow is institutional on their attribution. https://fmai.memberclicks.net/assets/docs/Derivatives2025/Almeida.pdf
4. The same paper finds the trading edge from mispricing stagnated once daily 0DTE expiries began in May 2022, which they read as market efficiency.
5. Cboe: SPX 0DTE is roughly 50 to 60% retail, customer flow is "extremely balanced", over 95% of trades are limited risk and only about 4% are naked short. https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact
6. Bandi and Fusari (Johns Hopkins): 0DTE is over 43% of SPX option volume. Their paper prices the intraday risk premium but gives no seller return figures. https://carey.jhu.edu/articles/risk-reward-insights-0dte-option-trading
7. Cboe and Wilshire (mid 1986 to mid 2016): PUT and BXM both had higher absolute and risk adjusted returns than the S&P 500, and option index maximum drawdowns were on average 24% lower than the S&P 500. The pages give no point numbers (they sit in charts). https://ir.cboe.com/news/news-details/2016/New-Wilshire-Analytics-Study-Finds-Options-Indexes-Offered-Noteworthy-Returns-Over-30-Years-09-21-2016/default.aspx and https://www.cboe.com/insights/posts/key-cboe-benchmark-indexes-using-spx-options-offer-strong-risk-adjusted-returns/
8. Same Cboe page: implied volatility beat realised volatility in most years except 2008, which is exactly when put writers get hurt. Retail option losses are a global pattern (Agarwal, Ghosh, Prabhala, Zhao, NSE India: aggregate retail losses about $6.3bn, day trades flat to weakly positive, losses from positions held). https://www.aeaweb.org/conference/2026/program/paper/StD8aadb

## 2. 0DTE proxy test (25 Apr 2023 to 11 Dec 2026, 913 days, 798 after skipping 115 event days)

Method as in the spec. P&L is a percent of the index level. Premium = 0.8 x S x VIX1D/100 x sqrt(1/252). Condor credit from a Black Scholes normal approximation, 0.1496 x implied move, strikes at plus and minus 1x, wings 2x. Cost 5% of premium or credit. THE CONDOR IS A ROUGH PROXY: flat volatility, no skew, no bid or ask, close only (SPX is cash settled and European so the intraday path does not matter for the payoff, but it does matter for real stops and margin). S2 and S4 price at the open using the VIX1D open print, which is stale and noisy.

Primary variant: events skipped (FOMC, CPI_like, NFP_like). Per day figures in basis points of index level.

| Sleeve | mean bps | Sharpe | t | days lost | worst day | worst month | skew | thirds (bps) | mean at 10% cost | mean at 25% cost |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 straddle, prior close | 3.36 | 0.88 | 1.96 | 38% | -5.99% | -7.57% | -2.05 | 3.0 / 5.2 / 2.0 | -0.21 | -10.9 |
| S2 straddle, open priced | 0.59 | 0.19 | 0.32 | 41% | -6.78% | -6.22% | -4.33 | -0.2 / 0.1 / 1.8 | -2.19 | -10.5 |
| S3 condor, prior close | 2.16 | 1.25 | 2.78 | 21% | -3.98% | -2.60% | -5.50 | 1.7 / 2.3 / 2.5 | 1.50 | -0.50 |
| S4 condor, open priced | 1.82 | 1.31 | 2.40 | 20% | -3.52% | -1.83% | -6.70 | 0.8 / 2.2 / 2.5 | 1.30 | -0.27 |

Tail: the straddle has a fat left tail (skew -2 to -4) and lost 6% to 7% of notional on the worst days (April 2025 style). The condor wins about 80% of days but skew is -5.5 to -6.7, a lot of small wins against capped large losses. Both condors die at about a 21% to 22% cost haircut (breakeven 21.2% S3, 22.4% S4). Real four leg 0DTE costs on a credit of about 0.15 x the implied move are very likely 10% to 25% of credit, so the cost assumption is the whole result. The Beckmeyer paper shows retail paid 5% to 6% effective spread on the option price, which on a thin condor credit is far more than a 5% haircut of credit.

Exploratory filters (not used for verdicts, 12 extra looks so treat as noise):
- VIX < VIX3M on prior close: S1 4.2 bps t 2.9 (n 854), S3 3.3 bps Sharpe 2.6, worst day -1.3%. Helps the tail most, since backwardation days are the crashes.
- VIX1D/VIX buckets: 0.8 to 1.0 is the best (S1 9.1 bps, S3 5.7 bps). Ratio of 1.2 or more (n 17) loses heavily: S3 -25.7 bps, S1 -12.6. Too few days to trust, but the sign is sensible: a high ratio means a known event day not in my list.

## 3. Longer history put selling

CBOE PUT file from the public Cboe CDN only has daily data from 2007 (a few sparse rows before), so 1990 onwards uses the Black Scholes proxy S6 (monthly ATM put at the close, sigma = VIX, T-bill collateral, 5% cost, 21 trading day blocks, 443 months). Statistics are monthly, excess over T-bills.

| Series | months | excess mean bps/month | Sharpe | t | months lost | worst month | skew | CAGR | max drawdown |
|---|---|---|---|---|---|---|---|---|---|
| PUT index 2007 on | 239 | 48 | 0.54 | 2.40 | 27% | -17.7% | -1.67 | 6.9% | -32.7% |
| BXM 2007 on | 239 | 38 | 0.42 | 1.86 | 31% | -15.0% | -1.34 | 5.6% | -35.8% |
| S&P 500 total return 2007 on | 239 | 80 | 0.62 | 2.78 | 35% | -16.8% | -0.53 | 10.4% | -51.0% |
| S6 put proxy 1990 on | 443 | 68 | 0.90 | 5.44 | 22% | -13.5% | -2.30 | 10.9% | -26.9% |
| S6 at double cost | 443 | 57 | 0.76 | 4.60 | 23% | -13.7% | -2.35 | 9.6% | -28.3% |
| SPX price only, same blocks | 442 | 57 | 0.45 | 2.70 | 37% | -17.7% | -0.56 | 8.7% | -54.5% |

Thirds of the sample are all positive for S6 (73 / 70 / 60 bps) and for PUT (41 / 33 / 71 bps).
The proxy's Sharpe is flattered: it prices at VIX (which includes the premium for index puts that are not at the money for a 30 day ATM put, plus no skew or spread) and uses a month end mark only, so intra month drawdowns are understated (2020: proxy -19% against PUT index -29%).

Drawdowns inside the window (daily index levels, PUT / BXM / S&P total return):
- 2008: -35.5% / -36.6% / -47.0%. Proxy monthly: -22.8%, worst month -12.7%.
- 2018 Q4: -15.5% / -15.2% / -19.4%. Proxy -5.9%.
- 2020 (Jan to Jun): -28.9% / -30.3% / -33.8%. Proxy -19.1%, worst month -13.4%.
- 2022: -16.0% / -18.2% / -24.5%. Proxy -11.8%.
Put writing keeps about 60% to 80% of the equity drawdown and earns a lower Sharpe than shares in the 2007 on window. It is equity beta with a rebate, not a separate edge.

## 4. Link to the desk book

Book: N2 plus signal c (FOMC skipped), long NQ, dollars of 1 micro, rebuilt from r38 trade files as r39 stats39.py does (8 Jul 2016 to 9 Dec 2026). Overlap with 0DTE sleeves is 712 days. The 20% worst book days average about -$235 a day.

| Sleeve | corr with book | sleeve mean bps, all days | sleeve mean bps, worst 20% book days | sleeve worst day inside those days |
|---|---|---|---|---|
| S1 | -0.55 | 2.5 | +16.6 | -3.6% |
| S2 | -0.69 | -0.4 | +12.8 | -0.9% |
| S3 | -0.59 | 1.8 | +7.1 | -1.4% |
| S4 | -0.72 | 1.4 | +8.3 | -0.5% |
| PUT index (monthly) | -0.19 | 69 | 79 | -13.4% |
| S6 proxy (monthly) | -0.03 | 80 | 64 | -6.5% |

Reading: the book is a trend and range expansion book, so it wins on big move days, which are exactly the days a short volatility sleeve loses. Hence the strong negative correlation. That makes the sleeves a natural offset on the book's bad (quiet, choppy) days, but it also means the sleeve gives back some of the book's best days. This was measured on the overlap of 2023 to 2026 only, so the sleeve and book both rest on one regime. Monthly put writing is nearly uncorrelated with the book (-0.03 to -0.19).

## 5. Verdicts and size

Gates: mean above 0, weekly clustered t above 2, positive in all three thirds, positive at double cost, and a liveable tail (at the sized leverage the worst day is no worse than -5% and the worst month no worse than -10% of the account).

Sizing: leverage L in units of index notional per unit of account, so that the worst of the single day and the five day loss in Feb to Apr 2020 costs 15%. That 2020 run uses VIX in place of VIX1D (VIX1D does not exist then), over 2007 to 2026. I then also capped L so the worst day in the real sample is no more than 5% of the account (added after seeing S2 and S4, which otherwise sized to 1.9x and 6.3x).

| Sleeve | 2020 shock per unit notional (5 day) | L final | Sized worst day / month | Sized return a year (vol) | Verdict |
|---|---|---|---|---|---|
| S1 straddle close | -26.8% | 0.56 | -3.4% / -4.2% | 4.7% (5.4%) | DEAD (fails t 1.96, double cost) |
| S2 straddle open | -7.7% | 0.74 | -5.0% / -4.6% | 1.1% (5.9%) | DEAD (fails t, thirds, double cost) |
| S3 condor close | -12.4% | 1.21 | -4.8% / -3.1% | 6.6% (5.3%) | EDGE on proxy gates, see caveats |
| S4 condor open | -2.4% | 1.42 | -5.0% / -2.6% | 6.5% (5.0%) | EDGE on proxy gates, see caveats |
| PUT index or S6 | 2020 drawdown -28.9% | 0.52 | n.a. | about 3% over cash | DEAD as an edge. A beta wrapper |

Per £10k of account (IBKR, XSP or SPX, cash settled):
- S3 and S4: index notional about £12k to £14k per £10k. One XSP condor has about £50k of notional, so you cannot size faithfully on £10k. Practical version: one XSP condor a day with wing width capped near 4 points (about £265 max loss, 2.7% of the account; five straight max loss days is 13%). Do not scale the width with VIX, that is how 2020 hurts.
- Straddle: do not run. Naked short, unlimited loss, and the 5 day 2020 proxy loss of 27% of notional means about £5.6k notional per £10k, which is below one contract anyway.
- Put writing: about £5k of cash secured notional per £10k if you insisted. It returns less per unit of drawdown than holding the shares (PUT excess Sharpe 0.54, S&P 0.62), so skip it.

Why I would not trade S3 or S4 yet:
1. EDGE is on a proxy: no real bid or ask, flat volatility, no skew. It dies at a 21% to 22% cost haircut and the true cost of a four leg 0DTE fill is probably in that zone.
2. Three and a half years, one regime, one big down day (April 2025). Mean is 2 bps a day with skew of -5.5 to -6.7.
3. The edge sits where the prior desk finding says it does not: the straddle (naked premium) is dead, and the defined risk condor works only because wing cost is modelled cheaply.
4. 0DTE variance premium is small (1.5% to 3% annualised, Almeida et al) and the edge stagnated after May 2022.
Treat S3 as WATCH in practice: need two weeks of live bid and ask snapshots of real SPX 0DTE condors to measure the true credit and cost before paper trading it.

## Method notes and limits
- No broker API was called and no orders were placed. Reads were public CSVs and public web pages only.
- PUT index daily data before 2007 is not in the free Cboe CSV, so the 1986 to 2007 stretch rests on the proxy and the Cboe/Wilshire text.
- t statistics use weekly clustering. Exploratory filters were not corrected for multiple tests.
- I removed four 169 byte redirect stub files from my own data folder (my first curl saved redirect pages, then I re-downloaded with redirects followed).
