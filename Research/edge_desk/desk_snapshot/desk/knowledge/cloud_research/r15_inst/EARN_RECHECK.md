# Earnings gap continuation recheck (research only)
Rule: reaction day open gap vs prior close minus beta x SPY gap beyond +/-5%, trade in gap direction from reaction day close to close of reaction day +9 (days 2 to 10). Net of 10bp round trip. t clustered by reaction week. Window 2013-10 to 2026-09 (prices start 2012-09), earnings dates from r14_movers/er.parquet. Code earn_recheck.py, earn_rc2.py, output earn_recheck.csv.

| variant | n | per month | mean net bp | t | P(50% haircut) | H1 bp (t) | H2 bp (t) | placebo p |
|---|---|---|---|---|---|---|---|---|
| a today's 503 members, beta only | 4,843 | 31 | +6 | 0.68 | 0.63 | +19 (1.5) | -6 (-0.4) | 0.05 (placebo +2bp) |
| b point in time members, beta only | 3,791 | 25 | +3 | 0.29 | 0.56 | +26 (1.9) | -20 (-1.3) | not run |
| c point in time, own drift removed | 3,791 | 25 | -1 | -0.10 | 0.48 | +23 (1.7) | -25 (-1.6) | 0.18 |
| d1 desk 63 names, today's members, beta only | 663 | 4.4 | +77 | 3.78 | 0.97 | +66 (2.4) | +88 (2.9) | 0.00 |
| d2 desk 63 names, point in time, own drift removed | 637 | 4.3 | +61 | 2.98 | 0.93 | +45 (1.6) | +78 (2.6) | 0.00 |

Broad S&P since 2018, point in time, drift removed: -10bp (t -0.9), second half -41bp (t -2.3).
Desk names, d2: long +27bp (t 0.9), short +106bp (t 3.4). Excluding top 5 names (GE, INTC, TSLA, NVDA, AAPL): +26bp, t 1.3. Excluding 2020: +59bp (t 2.8). 2018+: +73bp (t 3.0, P 0.93). Years 2013 and 2017 negative. Gap size 8 to 12%: +118bp (t 3.1); 5 to 8%: +28bp (t 1.1). Non desk S&P names: -14bp (t -1.2). Random 63 name draws from the S&P: mean 0bp, 99th percentile 45bp, only 0.2% reach the desk's +61bp.
Verdict: WATCH.
