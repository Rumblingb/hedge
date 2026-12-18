# R17 Insider buying and selling, proper test: RESULTS (2026-10-07)

Research only. No orders, no accounts, no credentials, no Reddit. Code in this folder: parse.py (Form 4 extract), getpx2.py (yfinance), getsic.py (SEC SIC codes), build.py, events.py (signals), engine.py (returns, peers, placebo matrices), analyze.py (all tests), profile.py, report.py. Raw output: results_all.csv (all 240 tests, every column).

## Verdict in plain words
1. The S&P 500 (point in time) shows no insider buying edge at any hold. Every buy signal is flat or negative after costs (any fresh buy: 5 day -10bp, t -1.6; CEO or CFO buys 120 day -185bp, t -1.6). The earlier small test was right, and the bigger one agrees.
2. In the broad universe (price over $5, 60 day average dollar volume over $5m) buys do beat size and sector matched peers. 18 of 240 tests pass Holm at 10 percent. All 18 are buy signals in the broad universe, none in the S&P 500.
3. The edge sits in smaller names. By average dollar volume bucket, a buy of $100k or more earns +50bp (5 to 15m), +30bp (15 to 50m), +28bp (50 to 200m) and -11bp (over 200m) net over 5 days. So it is strongest exactly where the 10bp per side cost assumption is least believable.
4. Long holds (60 and 120 days) show +100 to +240bp, but I do not trust the size. Price data only exists for companies still listed (see survivorship below), the gain is lumpy (2008 to 2009, 2016, 2020 to 2022 rebounds, near zero in 2023 to 2026), and overlapping holds overstate t. Treat 60 and 120 day results as an upper bound.
5. The one signal I would paper trade: officer or director open market buy of $100k or more, enter at the next open after the filing, exit at the close of trading day 5. Thin, cost sensitive, not proven for real money. Details below.
6. Insider selling: cluster sells in the S&P 500 are followed by 120 day underperformance (short side +150bp net, t 4.4 by month) but it does not survive Holm once t is clustered in blocks that respect overlapping holds (Holm 0.94). It is short only and the long only sleeve cannot use it except as a veto. The absence of selling after big gains is not significant.

## Data and method
- Form 4 data: SEC insider transactions data sets 2006q1 to 2026q2 (82 quarters; the SEC has not published 2026q3 yet, that URL returns 404). Form 4 only (amendments dropped). Kept non derivative transaction code P (buy) and S (sale) where the first listed reporting owner is an officer or director (one owner per filing). 573,051 buy rows and 2,315,560 sale rows before filters.
- Signal date is the FILING date. Entry is the open of the next trading day. (Filing day close entry is also computed, see below.) Exit is the close of trading day H after the signal day (H = 5, 20, 60, 120).
- 10b5-1 trades: flagged from footnote text (all years) and the AFF10B5ONE checkbox (2023 on) and dropped. Flagged share: 6.6 percent of buy rows and about 40 percent of all rows (mostly sales). Unflagged plans before 2023 still leak in.
- Price data: yfinance daily, unadjusted and adjusted, 2005 to 2026. A Form 4 row is accepted only if the insider's trade price is within 35 percent of the split adjusted close on the trade date (identity check, guards against reused tickers). 292,004 of 573,051 buy rows pass (51 percent).
- Universes. SP500: point in time members from the r15 engine (Wikipedia current list with the change table backed out), 2013 to 2026 only. BROAD: raw price at least $5 and 60 day average dollar volume at least $5m on the signal day, among 6,868 tickers with yfinance data (the S&P names are inside it).
- Abnormal return (primary): the stock's H day return minus the average H day return of peers (same SEC SIC sector, same dollar volume tercile on that date, at least 5 peers, stock excluded), then minus the stock's own average abnormal return over all its eligible days (own drift removed). Size is proxied by dollar volume because point in time shares are not available for 6,000 names. Peers are not matched on volatility or beta. Also computed: versus SPY with a lagged 252 day beta, own drift removed; a state matched version (also removes the stock's own average abnormal return in the same prior 63 day return bucket); raw return; filing day close entry. Returns winsorized to -95 percent and +200 percent.
- Costs: 10bp per side, 20bp round trip, subtracted from every trade (sales are tested as shorts, borrow cost not modelled).
- Events: every signal is de duplicated so one issuer cannot repeat inside 60 days (except the labelled all issuer days variant B1a). Cluster = distinct insiders (owner id) filing buys inside the window, event on the first day the count is reached.
- t: clustered by calendar month of the signal date, as asked. Because holds of 60 and 120 days overlap across months, that t is too high for them, so the Holm column uses t clustered in blocks of ceil(H/21) months (1, 1, 3, 6 months). Both are shown. Holm is one sided over all 240 tests (30 signal variants x 2 universes x 4 holds). Deflated Sharpe uses the monthly series of cohort net returns (scaled to a monthly equivalent for holds over 21 days, an approximation) and the Sharpe variance across the 240 trials; best value is 0.82, so nothing clears 0.95.
- Placebo: 200 random dates per event stock drawn from its own eligible days (for S&P tests, while a member), same measure. p = share of placebo means at or above the real GROSS mean. Halves split at the median signal date. Last 2y = signals from 2024-10-07. "2019 on" is an extra window where price coverage is better (see below).

## Survivorship limits of yfinance (state plainly)
yfinance keeps almost nothing for delisted companies. Only companies that are still listed (or that Yahoo still serves) have prices. Share of insider buy filings with trade price of $5 or more that I could price, by filing year: 2006 33 percent, 2008 37, 2010 46, 2012 52, 2014 51, 2016 57, 2018 62, 2020 67, 2022 75, 2024 83, 2026 88. The missing events are bankruptcies, buyouts and ticker changes with no history. Effect: the event set is tilted to winners, so long hold results are inflated most, and 2006 to 2012 most of all. Peers are survivors too, which offsets part of it, but insiders buy troubled names that fail more often than the average peer, so the offset is partial. The S&P 500 universe has the same problem (past members that were later removed and delisted have no price). For the broad 5 day signals the bias should be small (a stock rarely dies within 5 days of the buy), which is why I rank them above the long holds. Break even for the roughly quarter of events since 2019 with no price: they would need to average about 3 times the negative of the measured gain to cancel it (for the 5 day $100k signal, about -80bp over 5 days).

## Ranked by Holm p (all tests with Holm 10 percent or better, then the next best)
net bp = mean abnormal return net of 20bp round trip, per trade.

| signal | universe | hold | n | net bp per trade | t (month) | t (block) | Holm p (block t) | Holm p (month t) | halves net bp | last 2y bp | 2019 on bp | placebo p | DSR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B3c buy >=10% of prior holdings | BROAD | 120d | 9938 | +171 | 5.1 | 4.8 | 0.000 | 0.000 | +151 / +191 | +139 | +200 | <0.005 | 0.00 |
| B3c buy >=10% of prior holdings | BROAD | 60d | 10122 | +108 | 4.2 | 4.5 | 0.001 | 0.003 | +86 / +131 | +95 | +128 | <0.005 | 0.00 |
| B3b buy >=$100k | BROAD | 5d | 10573 | +27 | 4.3 | 4.3 | 0.002 | 0.002 | +32 / +22 | +34 | +22 | <0.005 | 0.41 |
| B7 B3b buy >=$100k AND above 200d | BROAD | 120d | 3743 | +171 | 4.0 | 4.1 | 0.005 | 0.006 | +110 / +232 | +22 | +241 | <0.005 | 0.00 |
| B3a CEO/CFO buy | BROAD | 60d | 5261 | +113 | 4.0 | 4.0 | 0.009 | 0.009 | +135 / +91 | +86 | +90 | <0.005 | 0.00 |
| B1b any buy, fresh (60d gap) | BROAD | 120d | 17608 | +115 | 4.6 | 3.9 | 0.010 | 0.001 | +106 / +125 | +41 | +124 | <0.005 | 0.00 |
| B2 cluster buy >=3 insiders in 30d | BROAD | 120d | 2811 | +237 | 4.2 | 3.9 | 0.010 | 0.003 | +247 / +227 | +259 | +211 | <0.005 | 0.00 |
| B1b any buy, fresh (60d gap) | BROAD | 60d | 17940 | +68 | 3.7 | 3.9 | 0.013 | 0.021 | +59 / +76 | +36 | +73 | <0.005 | 0.00 |
| B7 B3b buy >=$100k AND below 200d | BROAD | 5d | 6754 | +34 | 3.6 | 3.6 | 0.033 | 0.032 | +50 / +18 | +26 | +16 | <0.005 | 0.82 |
| B2 cluster buy >=3 insiders in 10d | BROAD | 60d | 2404 | +172 | 3.1 | 3.6 | 0.034 | 0.176 | +154 / +189 | +102 | +174 | <0.005 | 0.00 |
| B2 cluster buy >=3 insiders in 30d | BROAD | 60d | 2872 | +154 | 3.1 | 3.6 | 0.044 | 0.189 | +159 / +149 | +58 | +145 | <0.005 | 0.00 |
| B2 cluster buy >=3 insiders in 10d | BROAD | 120d | 2347 | +239 | 3.6 | 3.5 | 0.050 | 0.039 | +222 / +255 | +234 | +242 | <0.005 | 0.00 |
| B3b buy >=$100k | BROAD | 60d | 10544 | +77 | 3.3 | 3.5 | 0.052 | 0.089 | +89 / +66 | -11 | +66 | <0.005 | 0.00 |
| B2 cluster buy >=2 insiders in 30d | BROAD | 60d | 6048 | +104 | 3.3 | 3.5 | 0.052 | 0.107 | +93 / +114 | +45 | +103 | <0.005 | 0.00 |
| B3b buy >=$100k | BROAD | 120d | 10321 | +115 | 3.5 | 3.5 | 0.054 | 0.054 | +107 / +122 | -45 | +122 | <0.005 | 0.00 |
| B1b any buy, fresh (60d gap) | BROAD | 5d | 17986 | +17 | 3.5 | 3.5 | 0.060 | 0.059 | +19 / +15 | +36 | +16 | <0.005 | 0.05 |
| B7 B1b any buy, fresh (60d gap) AND below 200d | BROAD | 60d | 10525 | +87 | 3.2 | 3.4 | 0.073 | 0.126 | +94 / +79 | +32 | +74 | <0.005 | 0.00 |
| B2 cluster buy >=2 insiders in 10d | BROAD | 120d | 5163 | +157 | 3.7 | 3.4 | 0.086 | 0.026 | +151 / +164 | +125 | +152 | <0.005 | 0.00 |
| B5a buy after >=20% drop (63d) | BROAD | 60d | 3536 | +207 | 3.2 | 3.3 | 0.105 | 0.124 | +270 / +143 | -5 | +139 | <0.005 | 0.00 |
| B1a any buy (all issuer-days) | BROAD | 120d | 31346 | +134 | 4.4 | 3.3 | 0.110 | 0.001 | +151 / +117 | +51 | +118 | <0.005 | 0.00 |
| B3c buy >=10% of prior holdings | BROAD | 5d | 10144 | +21 | 3.3 | 3.3 | 0.116 | 0.114 | +20 / +21 | +54 | +23 | <0.005 | 0.01 |
| B7 B1b any buy, fresh (60d gap) AND below 200d | BROAD | 5d | 10551 | +27 | 3.3 | 3.3 | 0.116 | 0.114 | +37 / +16 | +32 | +17 | <0.005 | 0.17 |
| B2 cluster buy >=2 insiders in 30d | BROAD | 120d | 5928 | +146 | 3.8 | 3.3 | 0.124 | 0.015 | +130 / +163 | +111 | +151 | <0.005 | 0.00 |
| B3a CEO/CFO buy | BROAD | 5d | 5276 | +37 | 3.3 | 3.3 | 0.125 | 0.123 | +50 / +24 | +66 | +24 | <0.005 | 0.31 |

Sorted by Holm p. DSR over 240 trials. Placebo p is against the gross mean.

## Other results worth seeing (the failures)

| signal | universe | hold | n | net bp per trade | t (month) | t (block) | Holm p (block t) | Holm p (month t) | halves net bp | last 2y bp | 2019 on bp | placebo p | DSR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B5a buy after >=20% drop (63d) | BROAD | 60d | 3536 | +207 | 3.2 | 3.3 | 0.105 | 0.124 | +270 / +143 | -5 | +139 | <0.005 | 0.00 |
| B4a opportunistic buy | BROAD | 120d | 10544 | +105 | 3.7 | 2.6 | 0.796 | 0.026 | +108 / +103 | +25 | +99 | <0.005 | 0.00 |
| B4b routine buy | BROAD | 60d | 716 | -79 | -1.6 | -1.4 | 1.000 | 1.000 | -16 / -142 | -86 | -118 | 0.850 | 0.00 |
| B1b any buy, fresh (60d gap) | SP500 | 5d | 3286 | -10 | -1.6 | -1.6 | 1.000 | 1.000 | -8 / -11 | -4 | -9 | 0.005 | 0.00 |
| B1b any buy, fresh (60d gap) | SP500 | 60d | 3286 | -24 | -0.8 | -0.9 | 1.000 | 1.000 | -1 / -48 | -123 | -44 | <0.005 | 0.00 |
| B3a CEO/CFO buy | SP500 | 60d | 677 | -66 | -1.2 | -1.2 | 1.000 | 1.000 | +11 / -143 | -371 | -71 | 0.105 | 0.00 |
| S6a cluster sell >=3 insiders in 30d (short) | SP500 | 120d | 5431 | +150 | 4.4 | 2.6 | 0.942 | 0.002 | +68 / +233 | +343 | +230 | <0.005 | 0.03 |
| S6a cluster sell >=3 insiders in 30d (short) | BROAD | 120d | 21532 | +64 | 2.9 | 1.9 | 1.000 | 0.320 | +56 / +71 | +208 | +81 | <0.005 | 0.00 |
| S6c big gain (126d>=40%), NO insider selling 90d | BROAD | 120d | 6125 | +180 | 2.8 | 1.9 | 1.000 | 0.558 | +157 / +203 | +240 | +307 | <0.005 | 0.00 |

## All 240 tests in one table
Cell = net bp per trade (t with block clustering). n shown is for the 20 day hold.

| signal | universe | n (20d) | 5d | 20d | 60d | 120d |
|---|---|---|---|---|---|---|
| B1a any buy (all issuer-days) | SP500 | 4815 | -17 (-2.6) | -17 (-1.0) | -52 (-1.7) | -83 (-1.6) |
| B1b any buy, fresh (60d gap) | SP500 | 3286 | -10 (-1.6) | -10 (-0.7) | -24 (-0.9) | -43 (-1.0) |
| B2 cluster buy >=2 insiders in 10d | SP500 | 749 | -30 (-2.1) | -49 (-1.7) | -113 (-1.8) | -148 (-1.9) |
| B2 cluster buy >=2 insiders in 30d | SP500 | 877 | -26 (-2.0) | -54 (-2.1) | -100 (-1.8) | -162 (-2.1) |
| B2 cluster buy >=3 insiders in 10d | SP500 | 311 | -38 (-1.6) | -67 (-1.8) | -77 (-1.0) | -94 (-0.9) |
| B2 cluster buy >=3 insiders in 30d | SP500 | 383 | -29 (-1.3) | -41 (-1.2) | -70 (-0.9) | -83 (-0.8) |
| B3a CEO/CFO buy | SP500 | 677 | +12 (0.7) | -28 (-0.9) | -66 (-1.2) | -185 (-1.6) |
| B3b buy >=$100k | SP500 | 2345 | -5 (-0.7) | -7 (-0.4) | -27 (-0.9) | -45 (-0.9) |
| B3c buy >=10% of prior holdings | SP500 | 1821 | -8 (-0.9) | -14 (-0.7) | -15 (-0.4) | -24 (-0.4) |
| B3d CEO/CFO and >=$100k | SP500 | 551 | +20 (1.0) | -25 (-0.7) | -59 (-0.9) | -218 (-1.7) |
| B4a opportunistic buy | SP500 | 2460 | -14 (-2.0) | -21 (-1.3) | -34 (-1.1) | -44 (-0.8) |
| B4b routine buy | SP500 | 164 | -24 (-1.0) | -64 (-1.2) | -161 (-2.0) | -193 (-1.5) |
| B4c opportunistic and >=$100k | SP500 | 1851 | -8 (-1.0) | -10 (-0.5) | -16 (-0.5) | -30 (-0.5) |
| S6a cluster sell >=3 insiders in 30d (short) | SP500 | 5486 | -10 (-1.8) | +9 (0.6) | +82 (2.6) | +150 (2.6) |
| S6b cluster sell >=2 insiders in 10d (short) | SP500 | 7406 | -13 (-2.7) | +8 (0.5) | +80 (2.4) | +153 (2.7) |
| B5a buy after >=20% drop (63d) | SP500 | 445 | +5 (0.2) | +69 (1.2) | -9 (-0.1) | -198 (-1.4) |
| B5b buy near 52w high (>=90%) | SP500 | 1249 | -18 (-2.2) | -34 (-1.9) | -19 (-0.5) | -34 (-0.5) |
| B5c buy mid (neither) | SP500 | 1574 | -7 (-0.8) | -12 (-0.5) | -33 (-0.7) | -13 (-0.2) |
| B7 B1b any buy, fresh (60d gap) AND above 200d | SP500 | 1513 | -12 (-1.6) | -32 (-1.7) | -21 (-0.5) | -45 (-0.7) |
| B7 B1b any buy, fresh (60d gap) AND below 200d | SP500 | 1773 | -7 (-0.8) | +8 (0.3) | -28 (-0.7) | -42 (-0.7) |
| B7 B2 cluster buy >=2 insiders in 30d AND above 200d | SP500 | 280 | -29 (-1.7) | -80 (-2.4) | -32 (-0.5) | -44 (-0.4) |
| B7 B2 cluster buy >=2 insiders in 30d AND below 200d | SP500 | 597 | -25 (-1.4) | -41 (-1.3) | -131 (-2.0) | -220 (-2.4) |
| B7 B3a CEO/CFO buy AND above 200d | SP500 | 198 | -5 (-0.3) | -36 (-1.0) | +38 (0.5) | +26 (0.2) |
| B7 B3a CEO/CFO buy AND below 200d | SP500 | 479 | +19 (0.8) | -24 (-0.6) | -109 (-1.6) | -275 (-1.9) |
| B7 B4a opportunistic buy AND above 200d | SP500 | 1044 | -15 (-1.7) | -30 (-1.5) | -16 (-0.4) | -15 (-0.2) |
| B7 B4a opportunistic buy AND below 200d | SP500 | 1416 | -12 (-1.2) | -14 (-0.6) | -47 (-1.1) | -66 (-0.9) |
| B7 B3b buy >=$100k AND above 200d | SP500 | 946 | -5 (-0.6) | -17 (-0.8) | -2 (-0.0) | -6 (-0.1) |
| B7 B3b buy >=$100k AND below 200d | SP500 | 1399 | -5 (-0.5) | -1 (-0.0) | -44 (-1.1) | -71 (-1.0) |
| S6c big gain (126d>=40%), NO insider selling 90d | SP500 | 535 | +7 (0.3) | -4 (-0.1) | +80 (0.9) | +225 (1.3) |
| S6d big gain (126d>=40%), insider selling 90d | SP500 | 2603 | -23 (-1.1) | -60 (-1.6) | -107 (-1.4) | -148 (-1.1) |
| B1a any buy (all issuer-days) | BROAD | 32001 | +13 (2.2) | +33 (2.3) | +82 (3.1) | +134 (3.3) |
| B1b any buy, fresh (60d gap) | BROAD | 17969 | +17 (3.5) | +30 (2.7) | +68 (3.9) | +115 (3.9) |
| B2 cluster buy >=2 insiders in 10d | BROAD | 5274 | +30 (2.4) | +39 (1.8) | +101 (3.1) | +157 (3.4) |
| B2 cluster buy >=2 insiders in 30d | BROAD | 6061 | +22 (2.0) | +27 (1.4) | +104 (3.5) | +146 (3.3) |
| B2 cluster buy >=3 insiders in 10d | BROAD | 2411 | +35 (2.7) | +64 (2.4) | +172 (3.6) | +239 (3.5) |
| B2 cluster buy >=3 insiders in 30d | BROAD | 2881 | +37 (2.7) | +76 (2.9) | +154 (3.6) | +237 (3.9) |
| B3a CEO/CFO buy | BROAD | 5272 | +37 (3.3) | +55 (2.8) | +113 (4.0) | +147 (2.7) |
| B3b buy >=$100k | BROAD | 10563 | +27 (4.3) | +38 (2.9) | +77 (3.5) | +115 (3.5) |
| B3c buy >=10% of prior holdings | BROAD | 10139 | +21 (3.3) | +38 (2.8) | +108 (4.5) | +171 (4.8) |
| B3d CEO/CFO and >=$100k | BROAD | 3445 | +47 (3.1) | +64 (2.9) | +92 (2.8) | +45 (0.7) |
| B4a opportunistic buy | BROAD | 10802 | +12 (1.9) | +22 (1.6) | +65 (2.9) | +105 (2.6) |
| B4b routine buy | BROAD | 716 | -8 (-0.6) | -24 (-0.8) | -79 (-1.4) | -69 (-0.8) |
| B4c opportunistic and >=$100k | BROAD | 6933 | +15 (2.0) | +24 (1.6) | +66 (2.4) | +96 (2.3) |
| S6a cluster sell >=3 insiders in 30d (short) | BROAD | 21868 | -10 (-3.2) | +2 (0.2) | +33 (1.7) | +64 (1.9) |
| S6b cluster sell >=2 insiders in 10d (short) | BROAD | 29940 | -8 (-2.9) | +8 (1.1) | +32 (1.9) | +61 (2.1) |
| B5a buy after >=20% drop (63d) | BROAD | 3544 | +58 (2.9) | +110 (3.1) | +207 (3.3) | +247 (2.5) |
| B5b buy near 52w high (>=90%) | BROAD | 5172 | -2 (-0.4) | +5 (0.4) | +19 (0.9) | +51 (1.5) |
| B5c buy mid (neither) | BROAD | 8864 | +12 (2.1) | +13 (1.0) | +37 (1.4) | +98 (2.1) |
| B7 B1b any buy, fresh (60d gap) AND above 200d | BROAD | 7428 | +4 (0.7) | +16 (1.4) | +41 (1.9) | +96 (3.2) |
| B7 B1b any buy, fresh (60d gap) AND below 200d | BROAD | 10541 | +27 (3.3) | +39 (2.4) | +87 (3.4) | +129 (3.0) |
| B7 B2 cluster buy >=2 insiders in 30d AND above 200d | BROAD | 1813 | +19 (1.7) | +42 (2.3) | +85 (2.5) | +182 (2.8) |
| B7 B2 cluster buy >=2 insiders in 30d AND below 200d | BROAD | 4248 | +23 (1.5) | +21 (0.8) | +112 (2.8) | +131 (2.6) |
| B7 B3a CEO/CFO buy AND above 200d | BROAD | 1588 | +30 (2.3) | +61 (2.7) | +108 (1.9) | +192 (2.8) |
| B7 B3a CEO/CFO buy AND below 200d | BROAD | 3684 | +41 (2.7) | +52 (2.1) | +115 (3.1) | +128 (1.8) |
| B7 B4a opportunistic buy AND above 200d | BROAD | 4220 | +9 (1.3) | +21 (1.5) | +50 (1.8) | +99 (2.0) |
| B7 B4a opportunistic buy AND below 200d | BROAD | 6582 | +15 (1.4) | +23 (1.1) | +74 (2.4) | +110 (2.2) |
| B7 B3b buy >=$100k AND above 200d | BROAD | 3817 | +14 (1.9) | +34 (2.2) | +64 (2.3) | +171 (4.1) |
| B7 B3b buy >=$100k AND below 200d | BROAD | 6746 | +34 (3.6) | +40 (2.2) | +85 (2.6) | +83 (2.0) |
| S6c big gain (126d>=40%), NO insider selling 90d | BROAD | 6562 | -34 (-2.7) | +22 (0.9) | +120 (1.8) | +180 (1.9) |
| S6d big gain (126d>=40%), insider selling 90d | BROAD | 20978 | -20 (-1.4) | -19 (-0.8) | -27 (-0.6) | +1 (0.0) |

## Answers by test
1. Any insider buy. BROAD fresh buys: +17bp (5d, t 3.5), +30 (20d), +68 (60d), +115 (120d). SP500: -10, -10, -24, -43, all insignificant. Entering at the filing day close instead of the next open gives much larger gross numbers (any fresh buy, 5 days: +84bp net vs +17bp net) because part of the move is the overnight gap after the filing; it is not capturable unless the filing comes in before about 3:30pm and you trade at once. The data set has no acceptance time, so I cannot verify that. Use the next open.
2. Cluster buys. BROAD 3 or more insiders within 30 days: +37 (5d), +76 (20d), +154 (60d, Holm 0.04), +237 (120d, Holm 0.01), only 11.7 events a month. 2 or more within 10 days is similar but weaker. SP500 clusters are negative (2 or more in 30 days: 120d -162bp, t -2.1).
3. CEO or CFO, large, or $100k plus. BROAD $100k or more: +27 (5d, t 4.3, Holm 0.002), +38, +77, +115. CEO or CFO: +37, +55, +113 (60d, Holm 0.01), +147. Buys of 10 percent or more of the insider's prior holdings: +21, +38, +108, +171 (120d, t 4.8). CEO or CFO and $100k plus gets the largest short hold number (+47 at 5d) but fades by 120d (+45). SP500: none work.
4. Opportunistic vs routine (Cohen, Malloy, Pomorski). Routine needs the same calendar month trade in each of the 3 prior years, so classification only starts in 2009 and leaves 73,073 of 150,204 buy insider days unclassified (short history). BROAD opportunistic buys: +12, +22, +65, +105 (Holm 0.80 at 120d), no better than all fresh buys. Routine buys are negative (n 716, -79bp at 60d). The split separates bad from good, but it does not improve the good side.
5. Dip vs highs. BROAD buys after a drop of 20 percent or more over 63 days: +58 (5d, t 2.9), +110 (20d, t 3.1), +207 (60d, t 3.3, Holm 0.105 but last 2 years -5bp), +247. Buys within 10 percent of the 52 week high: -2, +5, +19, +51, all zero. The premium comes from beaten down names. The state matched control keeps most of it (for example $100k buys at 5 days: +23bp state matched vs +27).
6. Selling. Cluster sells (3 or more insiders in 30 days, 10b5-1 dropped): short side BROAD -10bp (5d), +2, +33, +64 (120d, t 1.9 block); SP500 -10, +9, +82, +150 (120d, month t 4.4, block t 2.6, Holm 0.94, halves +68 / +233, last 2y +343). Short only, borrow not modelled, overlap heavy. No selling after a 40 percent gain over 126 days (no sale in 90 days but sold in the prior 2 years): BROAD +120 (60d), +180 (120d), both t about 1.9; with selling: -27, +1. The difference (no selling minus selling) is +131bp at 60d (t 1.9) and +89bp at 120d (t 0.8). Not significant. At 5 days the no selling group is -34bp.
7. Combining with trend. For short holds the best insider signal is better BELOW the 200 day average: $100k buys 5d +34bp (t 3.6, Holm 0.03, DSR 0.82, the highest DSR in the run) vs +14 above; any fresh buy +27 vs +4. For 120 day holds above is better ($100k buys +171 vs +83). That is the dip effect again. Quality was not tested (no point in time fundamentals for the broad universe; r17_fund covers only about 630 names).

## The survivor I would paper trade
Signal: open market purchase by an officer or director, code P, 10b5-1 not flagged, total value $100k or more in one filing, one signal per issuer per 60 days. Variant that tested best on DSR: also below the 200 day average (+34bp, 27 trades a month).
- Universe: US stocks, raw price at least $5, 60 day average dollar volume at least $5m. Skip S&P 500 names (negative there) and names over $200m a day (net -11bp).
- Entry: next trading day open after the Form 4 filing date (watch EDGAR in the evening and morning; a filing dated today is tradeable at tomorrow's open). Do not chase if the open gaps far above the prior close (not tested).
- Exit: close of the 5th trading day after the filing day. No stop tested.
- Result (all trades, BROAD): n 10,573 over 2006 to 2026, +47bp gross, +27bp net per trade at 20bp round trip, t 4.3, Holm 0.002, halves +32 / +22, last 2 years +34, 2019 on +22, placebo p below 0.005, state matched +23, versus SPY +29, hit rate 50 percent (a few big winners). DSR only 0.41, so this is not proven after selection.
- Trades per month: about 43 (27 with the trend filter), about 10 positions open at once. Capital per position: sleeve / 10 (for example $1,000 to $2,500 on a $10k to $25k sleeve), under 0.1 percent of a $5m a day stock's volume.
- Worst month (equal weighted average abnormal net return of that month's trades): -333bp; worst month raw (includes market): -886bp. 65 percent of months are positive. Years: positive in 17 of 21 (2018 flat, 2017, 2020 and 2023 slightly negative).
- Cost fragility: break even is about 23bp per side. The $5 to 15m bucket makes the most (+50bp net) and is where real spreads are widest. At 25bp per side the signal is about zero.
- Alpaca fit: long only, commission free, fractional shares, market on open orders work, extended hours possible for after hours filings (untested, wide spreads). The edge is measured against peers; a long only book also carries market exposure (the raw net return of the trades averaged +34bp over 5 days against +27bp abnormal), so it is not a hedged alpha. Fits a small sleeve in size and turnover, but only as a paper trade until real fills on $5 to 50m names are measured.
- Longer hold alternative (not a clean survivor because of survivorship and overlap): 3 or more insiders within 30 days, hold 60 days, about 11.7 trades a month, about 33 positions open, +154bp net, t 3.6 block, Holm 0.04, last 2 years +58bp, worst month -1,921bp abnormal. Too many positions for a small sleeve and the size is inflated.

## Bottom line for the Alpaca sleeve
S&P 500 only insider buying: do not trade. Broad small and mid cap insider buys: a small real effect at 5 days, a larger but survivorship inflated effect at 60 to 120 days. Suggested next step: paper trade the 5 day $100k signal for 3 months, log fill price versus the tested open, and drop it if net per trade is under 10bp.

## Caveats
- Survivorship (above) is the largest uncontrolled bias and cannot be fixed with yfinance.
- Peer matching uses dollar volume terciles and SIC sectors, not market cap, volatility or beta. Insiders buy beaten down higher volatility names, so some long hold excess may be risk, not skill.
- Own drift removal is strict (it also strips some real selection) but it conditions on the sample, and the state matched check shows it matters little for short holds.
- One owner per filing (first officer or director), so joint filings count once. Titles come from the form text, so CEO and CFO detection is by regex.
- Month t is too high for 60 and 120 day holds; use the block t and Holm columns for those.
- Opens used for entry are yfinance adjusted opens, which carry the usual small cap print noise.
- Winsorizing at +200 percent trims a few big winners (the tail that drives long hold means).
- Form 4 data through 2026-06-30. Holds that end after 2026-10-05 are not in the sample, so last 2 years at 120 days has few trades.
