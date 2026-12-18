# INSIDER_BUY_100K historical replay (8 Oct 2026)

Spec sha256 prefix 798df554df966f92. Verdict: REPLAY_WEAK.

Data: SEC Insider Transactions Data Sets 2006 to 2026, acceptance times from EDGAR .hdr.sgml (99.9% of signals have one, the rest use filing date), yfinance daily prices from the r17 cache. Headline sample is signals from 1 Jan 2010 (earlier years have poor price coverage, shown separately). Per trade file: replay_trades.csv (4,941 trades). Full stats: stats.csv, summary.json, out_acc.log.

## Headline (2010 to Oct 2026)
- Qualified filings that reach the price panel and pass the rules: 7,791 signals, of which 4,941 traded and 2,850 skipped because 10 positions were already open.
- Gross mean per 5 day trade: +31.8 bp (median +32.5 bp, winsorised 1/99 +32.0 bp, so not driven by outliers).
- Net at 10 bp per side: +11.8 bp, t 0.93 (clustered by entry week), hit rate 51.0%.
- Net at the spec penalty 23 bp per side: -14.2 bp, t -1.11, hit 48.6%.
- Net at 33 bp per side: -34.2 bp, t -2.68, hit 46.6%.
- Break even cost: 15.9 bp per side.

## Splits (net at 10 bp / 33 bp, bp per trade)
- First half (to 15 Mar 2019), 2,470 trades: +22.1 (t 1.59) / -23.9
- Second half, 2,471 trades: +1.6 (t 0.08) / -44.4
- Last 2 years (signals from 1 Jul 2024), 713 trades: +7.5 (t 0.22) / -38.5
- 2020 onward, 2,225 trades: -1.9 / -47.9
- 2006 to 2009 (thin, biased coverage), 996 trades: +45.2 / -0.8

By year, net at 10 bp (trades): 2010 +37 (193), 2011 -1 (253), 2012 +15 (233), 2013 +59 (246), 2014 +46 (259), 2015 -10 (326), 2016 +79 (276), 2017 -14 (295), 2018 -14 (334), 2019 +54 (301), 2020 +46 (330), 2021 +21 (336), 2022 -66 (353), 2023 -12 (332), 2024 -24 (321), 2025 -1 (361), 2026 to Oct +48 (192). Only 2013 has t above 2.

## Sleeve and book (daily series, 2010 to Oct 2026, 16.5 years)
| | Annual return (CAGR) | Sharpe | Max drawdown |
|---|---|---|---|
| 5% sleeve, 10 bp | +0.49% | 0.31 | -3.8% |
| 5% sleeve, 33 bp | -0.75% | -0.45 | -13.3% |
| 100% book, 10 bp | +4.9% (arith +10.1%) | 0.31 | -60.8% |
| 100% book, 33 bp | -18.3% | -0.45 | -97.3% |

Weights follow the spec (sleeve / number open at entry, fixed after entry), so the 100% book averages 1.08x gross and peaks at 2.9x. The sleeve daily series is sleeve5_daily_10bp in out_acc.

## Placebo
Random eligible issuers (same price and dollar volume universe, same entry and exit dates, same count), 500 draws, gross mean: real 31.8 bp, placebo mean 17.0 bp (sd 8.3). Real sits at the 95.8th percentile (4.2% of draws are as good). For 2020 onward: real 18.1, placebo 7.8 (sd 14.7), 76th percentile. The placebo shares the same survivor biased price panel, so it removes market drift and bias in the universe but not bias in which insider names exist.

## Survivorship and coverage
Of qualified filings (officer or director, 100k or more, no 10b5-1) from 2010, 38.6% have no usable price data (34.6% ticker absent from the panel, 4.0% price failed the identity check). By year: 60% in 2010, 40% in 2018, 35% in 2020, 8% in 2026. Dead and delisted names are the likely missing ones, and these probably fell more, so the results above are likely flattering. Some of the missing are also micro caps the universe filter would have removed, so the true share lost among eligible signals is unknown.

## Capacity
Median 20 day dollar volume of traded names $31m (10th percentile $7.1m). Median purchase $257k. Median participation of the 20 day ADV for a sleeve position: 0.05% on a $100k book, 0.5% on $1m, 2.5% on $5m (90th percentile 11%), 10% on $20m (90th percentile 45%). Practical limit is about $1m to $5m sleeve size before impact matters, and costs at that size are mostly spread, not impact.

## Caveats
- Entry and exit prices are split adjusted Yahoo opens and closes, not tick data. No trade needed an exit close fill (all 5,937 accepted trades had an exit close).
- The 10 concurrent cap skips 37% of signals, because filings cluster (March 2020, earnings windows).
- Costs: 10 bp per side is 20 bp round trip, 33 bp per side is 66 bp round trip.
- Prior r17 broad small cap result (+27 bp per 5 days) is consistent with the gross figure here, which means costs are the whole issue.

## Verdict: REPLAY_WEAK
Gross edge is real against the placebo (96th percentile) but it is thin. Net at 10 bp is +11.8 bp with t 0.93, it has decayed to about zero since 2019, the last two years are +7.5 bp (under the 10 bp kill line), the 23 bp penalty column is negative, and survivorship bias flatters everything. It should move from NO_EVIDENCE to REPLAY_ONLY at best, with the forward kill rule kept.
