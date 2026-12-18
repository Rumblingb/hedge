# R15 Institutional buying detection: RESULTS

Research only. No orders, accounts, credentials. No Reddit. Data: SEC 13F structured data sets (2013 to Aug 2026), FINRA weekly ATS data (Dec 2021 to Sep 2026, published with a 3 week lag from the week start), yfinance prices, SSGA daily ETF shares outstanding, Wikipedia S&P 500 change table. Code and logs are in this folder (t1.py, t2.py, t3.py, t3b.py, t4.py, t5d.py, eng.py).

## Verdict
No rule passes the 0.85 gate on a clean test. No strategy survives, so there are no entry and exit rules to hand over. Details below.

## Protocol as run
- Universe: point in time S&P 500 membership rebuilt from the Wikipedia changes table (2013 on). Price coverage of true members is 74% in 2013 rising to 99% in 2026 (delisted names have no free price data). Survivorship is therefore still present in early years. Controls used: each stock's own mean H day beta adjusted return removed, a same date cross section control, and a volatility state matched control. Placebo = same stocks on random member dates (300 draws).
- Returns beta adjusted vs SPY (trailing 252 day beta, lagged), 5bp per side. Cost = 10bp round trip.
- t stats clustered by entry month. P(mean>0) = Phi(0.5 x net mean / clustered SE), gate 0.85. Correlation is monthly average event return vs QQQ monthly return.
- Entry is always the close after the information is public (13F: close of day after filing date; FINRA: close of day after publication date; price volume: close of the signal day).
- Multiple testing: about 60 variants were run. A single t of 2 would be expected by chance a few times.

## A bug I caught (worth knowing)
First pass showed huge "edges" (a weekly loser rebound of +237bp over 63 days, t 7.8, and an ATS signal with t 3.9). Cause: events were not restricted to dates when the stock was an index member, so stocks that later joined the S&P (ex post winners) leaked in. After the fix the loser rebound fell to +44bp (t 1.1) and the ATS effect flipped negative. Any earlier looking result in other notes built on "members at any time" universes should be rechecked.

## Test 1: 13F follow (27 funds, 1,371 fund filings, S&P stocks only)
Funds: Lone Pine, Viking, Tiger Global, Coatue, Maverick, Appaloosa (both CIKs), Pershing Square, Third Point, Baupost, Greenlight, Duquesne Family Office (Druckenmiller), Light Street, D1, Altimeter, Whale Rock, Glenview, Eminence, Corvex, Jana, Trian, Starboard, Sachem Head, Egerton, Lansdowne, Soros FM, Dragoneer, Lakewood. ValueAct missing (CIK mismatch). Positions mapped to tickers via OpenFIGI for each filing's top 60 holdings (2,104 of 3,363 CUSIPs mapped; mapping uses current tickers).

| Signal | Hold | n | gross bp vs own drift | t (net) | P after haircut | vol matched bp | corr QQQ |
|---|---|---|---|---|---|---|---|
| New position (weight 1% or more) | 1 month | 1,583 | +20 | 0.38 | 0.58 | +27 | 0.46 |
| New position (weight 1% or more) | 1 quarter | 1,547 | -23 | -0.74 | 0.36 | -8 | 0.45 |
| Top 3 adds per fund | 1 quarter | 1,155 | -22 | -0.76 | 0.35 | -22 | 0.41 |
| Each fund top 5 ideas | 1 quarter | 2,631 | -19 | -1.00 | 0.31 | -1 | 0.50 |
| Consensus (6+ funds hold in top 60) | 1 quarter | 474 | -101 | -1.43 | 0.24 | -101 | 0.42 |
| Consensus new buy (holders up 3+) | 1 quarter | 122 | -39 | -0.37 | 0.43 | -37 | 0.29 |

Since 2018 every quarter hold version is worse (top 5 ideas -55bp, new positions -49bp). Placebo p values 0.7 to 0.97 against us. Read: by the time a 13F is public (about 45 days stale) the move is priced. Dead.

## Test 2: FINRA dark pool (ATS) share
ATS share = weekly ATS shares / consolidated volume (yfinance). Z score vs trailing 26 weeks of the same stock. Duplicate rows removed. Entry day after FINRA's initial publish date. Cross sectional rank IC of share z vs forward 20 and 63 day returns: 0.0045 (t 0.7) and -0.003 (t -0.9). Zero.

| Signal | Hold | n | gross bp | t (net) | P | vol matched bp |
|---|---|---|---|---|---|---|
| ATS share z 2 or more | 4 weeks | 6,107 | -24 | -1.85 | 0.18 | -24 |
| ATS share z 2 or more | 12 weeks | 5,925 | -104 | -2.60 | 0.10 | -100 |
| ATS volume 2x but total volume under 1.5x | 12 weeks | 611 | -169 | -2.07 | 0.15 | -186 |
| Share jump plus up week | 12 weeks | 1,968 | -151 | -2.82 | 0.08 | -157 |
| Share jump plus down week | 12 weeks | 1,860 | -58 | -1.08 | 0.30 | -61 |

ATS spikes, if anything, predict underperformance. Only 4.5 years of free history, so low power. Not a long signal.

## Test 3: price and volume accumulation (daily, 2013 on, first signal per stock per 20 days)
Rules (fixed in advance, not tuned): A run up = 4 of last 5 days up, 5 day volume above 1.2x prior 20 day, 5 day range below 0.9x prior range. B absorption = volume above 2x 20 day average, close in top quarter of range, absolute move under half the usual daily move. C = close above 20 day VWAP for 9 of last 10 days, up day volume share 65% or more, 10 day volume above 60 day volume.

| Signal | Hold | n | per month | gross bp | t (net) | P | date matched t |
|---|---|---|---|---|---|---|---|
| A run up | 5d | 4,905 | 31 | -4 | -1.90 | 0.17 | -2.5 |
| A run up | 20d | 4,866 | 31 | -20 | -1.91 | 0.17 | -2.6 |
| A run up | 40d | 4,845 | 31 | -26 | -1.63 | 0.21 | -1.6 |
| A run up, volume dry up or 3 ATR trailing stop exit (avg 17 days) | rule | 4,871 | 31 | -24 | -2.92 | 0.07 | n/a |
| B absorption | 5d | 1,743 | 11 | -1 | -0.85 | 0.34 | -0.7 |
| B absorption | 20d | 1,715 | 11 | +7 | -0.14 | 0.47 | 0.3 |
| B absorption | rule exit | 1,724 | 11 | -6 | -0.74 | 0.36 | n/a |
| C VWAP persistence | 5d | 14,149 | 88 | -6 | -2.60 | 0.10 | -4.3 |
| C VWAP persistence | 40d | 14,073 | 89 | -33 | -2.13 | 0.14 | -3.3 |
| C VWAP persistence, rule exit | rule | 14,132 | 88 | -29 | -3.80 | 0.03 | n/a |

All dead and A and C are reliably negative (chasing runs loses). 2018 on is worse. Shorting is out of scope and the fade does not clear the gate after costs either (C 40 day fade P about 0.72).

## Test 4: index and ETF flows
SPY daily shares outstanding from SSGA (2003 on), plus DIA, MDY and 9 sector SPDRs. QQQ share history was not obtainable (yfinance stops 2021, Invesco blocked), so no QQQ test. Weekly net creation z vs trailing 52 weeks, enter close of next trading day, hold 5 or 10 days, own drift removed.
- SPY: same week creation vs return correlation +0.14 (creations chase price), next week -0.03. Large creation (z 1.5 or more, n 39): next week -44bp (t -1.4), 2 weeks +56bp (t 1.1). Nothing.
- 11 other ETFs pooled, z 1.5 or more, relative to SPY: 5 days -13bp (t -2.1), 10 days -22bp (t -2.4). Creation weeks are followed by underperformance, again contrarian.
- Quarter end pension rebalancing proxy (prior quarter equity minus bond return vs last week of quarter): n 55, correlation +0.32, which is the wrong sign for the rebalancing story and too few points to trust.

## Test 5: S&P 500 additions (forced index fund buying, a clear mechanism)
285 additions since mid 2013, all with price data. Wikipedia date treated as effective date E (announcement about 5 trading days earlier, exact announcement date not available). The control must be the stock's own pre inclusion drift, because added stocks are ex post winners; first version using post inclusion drift was biased and discarded.
- Enter close E-4, exit close E-1 (3 days): +50bp gross, +40bp net, t 1.09, P 0.71, about 1.9 trades per month. Before 2020: -26bp (n 103). 2020 on: +127bp (n 100). Vs same date members it looks better (+90bp, P 0.86) but that benchmark is flattering because additions are higher beta momentum names.
- Other windows (E-4 to E+1, E-1 to E) all P 0.53 to 0.65 vs own drift. No clean pass. Closest thing to a survivor, but not one. The effect looks arbitraged out before 2020.
Options sweeps proxy and ETF holdings were not testable: no free history of daily option volume or ETF holdings.

## What this means
Free public data does not show an edge in detecting or following institutional buying in S&P 500 names after costs, on a clean test. Every positive looking result in this run came from universe leakage or volatility state bias, not from institutions. If the aim is to keep going, the only untested pieces that need paid data are: announcement dated index changes (S&P press releases), intraday signed volume or tape data, and daily option volume history.

## Files
eng.py (engine), lib.py, t1.py, t2.py, t3.py, t3b.py, t4.py, t5d.py, logs t*.log, CSVs t1.csv t2.csv t3_fixed.csv t3_rule.csv t4.csv t5d.csv, data px_*.pkl, mem.pkl, finra_ats.pkl, ats_panel.pkl, pos13f.pkl.
