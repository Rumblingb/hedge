# W5b: do QQQ option gamma proxies pick the days NQ trend rules work?

Spec sha256 (spec_W5b.json): 07ffef126999fa2a09871f84b7c93175852963a290a96bbd7a1c0162a12b4526

## Verdict
No. No proxy gives a Sharpe improvement that survives Holm, the placebo and double costs.
The Baltussen link (trend works best when dealers are short gamma) is not visible in this desk P&L.

## Data and method
- QQQ option daily bars 2020-01-02 to 2026-09-25 (5.5m rows, 1,690 days). Spot, VIX, VIX9D, VIX3M from yfinance daily.
- Desk P&L: N2, SIGC_exFOMC (called sigc), book = N2 + sigc. Overlap 1,690 days. Flat days kept.
- Every proxy is from day t-1 close and applied to P&L on day t. Tercile cuts from 2020 to 2022 only.
- Holdout 2023 onward (about 930 days). 24 rule tests (8 proxies x 3 targets). Rule: x2 in the predicted best tercile, x0.5 in the opposite.
- Predicted best: high 0DTE share, high 0+1DTE share, high put/call (all and near), low near money call minus put, ATM IV above 20d realised vol, high VIX9D/VIX, high VIX/VIX3M.
- Double costs: an extra 5 USD per size unit per active day. This cost level is my assumption, as the P&L file has no cost field.
- One data fix after the first run: volume was unsigned, so proxy c underflowed. Fixed before reading any result.

## Main finding: the 0DTE share is a time trend, not a day filter
2023 onward the 0DTE and 0+1DTE share sits above the 2020 to 2022 top cut on 930 of 935 days.
So the "best" bucket is the whole holdout and the rule just doubles size. Mean P&L rises 30 USD per day on the book,
but Sharpe is unchanged (book 1.393 to 1.396). That is leverage, not selection.
Placebo p for a0/a01 book is 0.39 and 0.38. In sample 2020 to 2022 the same rule lowers Sharpe (1.99 to 1.50 for a0).

## Bucket tables (book, mean USD per day / Sharpe, best vs worst bucket)
- a01 2020-22: best 35.6 / 2.51, worst 27.7 / 2.22. 2023+: best 30.6 / 1.40, others almost empty.
- c (near money call minus put) 2020-22: predicted best 14.8 / 1.02, predicted worst 48.7 / 3.15. Wrong way round.
  2023+: best 51.2 / 1.39 vs worst 29.6 / 1.73 (rolling cuts). Sign unstable.
- Full tables for all proxies and targets are in buckets.csv.

## Rule results, holdout, fixed 2020-22 cuts (book; full list in results.csv)
| proxy | Sharpe base | Sharpe rule | p | Holm | placebo p |
|---|---|---|---|---|---|
| a0 | 1.393 | 1.396 | 0.007 | 0.171 | 0.39 |
| a01 | 1.393 | 1.396 | 0.007 | 0.171 | 0.38 |
| b_all | 1.393 | 1.515 | 0.029 | 0.58 | 0.40 |
| b_near | 1.393 | 1.541 | 0.125 | 1.0 | 0.52 |
| c | 1.393 | 0.988 | 0.67 | 1.0 | 0.25 |
| d (IV minus RV) | 1.365 | 1.096 | 0.26 | 1.0 | 0.09 |
| e1 VIX9D/VIX | 1.393 | 0.919 | 0.80 | 1.0 | 0.63 |
| e2 VIX/VIX3M | 1.393 | 0.952 | 0.69 | 1.0 | 0.41 |

- The small raw p values for a0/a01 are the mechanical size increase above, and none passes Holm (best 0.17).
- b_all and b_near go the opposite way to the literature: the put heavy bucket is rare in the holdout and the rule
  has negative mean difference (about -12 USD per day on the book) even if Sharpe rises a little. Not significant after Holm.
- d on sigc has placebo p 0.04, but its Sharpe falls (1.085 to 1.041) and Holm is 1.0. A single unadjusted hit among 24 tests.
- Double costs: no change in conclusion; the cost drag is small next to the effects. Holm stays at or above 0.42 for every test.
- Net: VIX term structure (e1, e2) and IV against realised vol (d) cut holdout Sharpe, which is the opposite of the claim.

## Supplementary (post hoc, not pre-registered): rolling 252 day tercile cuts
This removes the 0DTE trend. a01 then looks better: book Sharpe 1.393 to 1.645, N2 1.384 to 1.632 (p 0.003, Holm 0.07 for N2, 0.15 for book),
placebo p 0.12 (N2) and 0.39 (book). Best bucket 2023+ book Sharpe 2.17 vs mid 0.70 and worst 1.34, which is not monotonic.
Closest thing to a signal but it is a one off, post hoc, and fails Holm. It deserves a second sample before any use.
All other rolling variants have Holm of 1.0. Files with suffix _rolling hold these.

## Caveats
- Traded close only: no open interest, no bid/ask, so these are volume proxies, not true dealer gamma.
  Stale closes make ATM IV noisy (1,656 usable d days).
- QQQ options proxy NQ conditions; the desk P&L is sparse (many flat days), so Sharpe by bucket on a few hundred days is wide.
- Only about 4 years of holdout and strong regime change (0DTE growth) mean stationary buckets are hard to get.

## Files
spec_W5b.json, run_W5b.py, proxies_daily.csv, results.csv, results_rolling.csv, buckets.csv, buckets_rolling.csv, out_fixed.txt, out_roll.txt
