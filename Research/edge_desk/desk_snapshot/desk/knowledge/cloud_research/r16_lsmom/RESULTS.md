# R16 Long short equities and momentum: RESULTS

Research only. No orders, no accounts, no credentials. Code: core.py (engine), strat.py (signals and portfolios), run.py (32 variants), placebo.py, analyze.py. Data: yfinance adjusted prices 2002 to 2 Oct 2026, 862 tickers that were ever in the S&P 500 since mid 2002, point in time membership from the Wikipedia changes table, GICS from today's Wikipedia list.

## Verdict
Nothing here earns a place in the blackbox system. Across 32 variants no long short or hedged strategy has a t above 0.92 after costs, no Holm adjusted p is below 1.0, and the best deflated Sharpe is 0.30. The two long only versions that look good (14.9% a year and 12.8% a year) are just the market: beta 1.06 and 0.84, alpha +0.3% and +0.9% a year, alpha t 0.1 and 0.5. Recommended scale: zero. Do not pay borrow and margin for any of this. If the Alpaca sleeve wants momentum exposure it can have SPY.

## Protocol (frozen before running, all 32 variants reported)
- Universe: point in time S&P 500 members with a price. S&P 400 was not testable (no membership history). Primary sample Oct 2013 to Sep 2026 (157 months, member price coverage 74% in 2013 rising to 99% in 2026). Crash years 2009 and 2005 on use a thinner universe (coverage 60 to 70%, delisted names missing), so those columns are indicative only.
- Monthly rebalance on the last trading day, trade at the next day close. Deciles of about 44 names per side (average eligible 449). Equal weight. Short leg scaled so trailing 252 day beta matches the long leg (beta neutral). Realised beta vs SPY still came out between minus 0.34 and minus 0.02 for the momentum long short versions (and +0.3 for reversal), so beta neutral by trailing beta did not hold up.
- Costs: 5bp per side on all traded notional, short borrow 0.5% a year, 3% for shorts in the top volatility decile (60 day vol). Returns are per 1.0 of long notional (short leg about 1.0 on top).
- Stats on monthly net returns: Sharpe, t with Newey West lag 3, one sided p, Holm across all 32, deflated Sharpe (Bailey and Lopez de Prado, 32 trials, benchmark monthly Sharpe 0.105). For variants with correlation to SPY above 0.5 (the long only ones) the test is on alpha vs SPY, not on the raw mean.
- Placebo: same construction with ranks shuffled each month (25 draws, 10 for the weekly one), no costs, compared with real gross Sharpe. Placebo p is the share of shuffles at or above the real gross Sharpe.
- Desk rule correlations use my reconstructions: QQQ IBS (buy at close when IBS under 0.2, exit when over 0.8) and BTC trend (long when above the 200 day average). They are proxies, not the desk's exact rules.
- SPY buy and hold over the same months: 14.3% a year, Sharpe 1.01.

## Ranked results (by net Sharpe, Oct 2013 to Sep 2026)
| # | variant | net %/yr | gross %/yr | Sharpe net | maxDD % | worst month % | turnover %/yr | t (NW) | Holm p | DSR | H1 / H2 Sharpe | last 2y %/yr | corr SPY / QQQ IBS / BTC trend | 2009 / 2020 / 2022 % | placebo p | names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 31 sector ETFs 12-1: long top3 only | 12.8 | 13.1 | 0.94 | -29 | -10.0 | 266 | 0.53 | 1.00 | 0.20 | 0.54 / 1.29 | 19.9 | 0.87 / 0.17 / 0.22 | 21 / 15 / 8 |  | 3 ETFs |
| 2 | 26 long only top decile 12-1 (unhedged) | 14.9 | 15.3 | 0.86 | -34 | -14.8 | 384 | 0.11 | 1.00 | 0.11 | 0.50 / 1.13 | 35.2 | 0.84 / 0.12 / 0.18 | 14 / 15 / -3 | 0.04 | 44 long |
| 3 | 22 mom 12-1 + 1m reversal composite | 2.4 | 5.6 | 0.22 | -38 | -10.7 | 1919 | 0.92 | 1.00 | 0.30 | -0.02 / 0.39 | 13.9 | 0.06 / 0.08 / -0.05 | -29 / 10 / 14 | 0.08 | 44+44 |
| 4 | 24 desk 63 only: mom 12-1 quintile | 2.3 | 4.0 | 0.21 | -49 | -26.3 | 692 | 0.80 | 1.00 | 0.29 | 0.22 / 0.21 | 22.2 | -0.14 / 0.23 / -0.06 | -23 / 44 / 28 | 0.12 | 12+12 |
| 5 | 25 desk 63 only: mom + earnings gap flag | 1.9 | 3.7 | 0.19 | -52 | -23.9 | 837 | 0.70 | 1.00 | 0.27 | 0.34 / 0.09 | 10.4 | -0.12 / 0.25 / -0.05 | -23 / 46 / 16 | 0.16 | 12+12 |
| 6 | 09 residual mom (market+sector) | 1.0 | 3.0 | 0.14 | -29 | -10.9 | 1002 | 0.55 | 1.00 | 0.21 | -0.12 / 0.34 | 15.3 | -0.06 / -0.05 / -0.07 | -29 / -7 / 16 | 0.16 | 44+44 |
| 7 | 23 mom 12-1 + low volatility composite | 0.8 | 2.8 | 0.14 | -43 | -24.8 | 658 | 0.63 | 1.00 | 0.21 | 0.32 / 0.02 | 8.1 | -0.13 / 0.02 / 0.06 | -36 / -14 / 8 | 0.24 | 44+44 |
| 8 | 18 mom12-1 vol scaled (Barroso Santa Clara, 12% target, cap 2x) | 0.9 | 2.4 | 0.14 | -27 | -8.7 | 515 | 0.65 | 1.00 | 0.21 | 0.16 / 0.11 | 10.0 | -0.19 / 0.12 / 0.07 | -14 / 6 / 10 |  | 44+44 |
| 9 | 20 mom12-1 off when SPY 24m return negative (bear) | 0.5 | 2.7 | 0.13 | -52 | -26.4 | 781 | 0.59 | 1.00 | 0.20 | 0.15 / 0.12 | 18.1 | -0.14 / 0.11 / 0.02 | 0 / -2 / 15 |  | 44+44 |
| 10 | 02 mom 6-1 | 0.5 | 3.0 | 0.13 | -47 | -25.9 | 1134 | 0.62 | 1.00 | 0.20 | 0.43 / -0.05 | 9.7 | -0.13 / 0.14 / 0.13 | -51 / -1 / -2 | 0.08 | 44+44 |
| 11 | 05 mom 6-0 (no skip) | 0.4 | 2.8 | 0.13 | -49 | -25.9 | 1011 | 0.62 | 1.00 | 0.20 | 0.37 / -0.04 | 14.8 | -0.18 / 0.24 / 0.11 | -57 / 11 / -6 |  | 44+44 |
| 12 | 21 mom12-1 vol scaled and drawdown off | 0.9 | 2.2 | 0.13 | -28 | -8.7 | 478 | 0.62 | 1.00 | 0.20 | 0.12 / 0.16 | 10.0 | -0.12 / 0.02 / 0.09 | 9 / 4 / 2 |  | 44+44 |
| 13 | 01 mom 12-1 (beta neutral) | -0.2 | 2.0 | 0.10 | -54 | -26.4 | 785 | 0.45 | 1.00 | 0.17 | 0.15 / 0.06 | 18.1 | -0.15 / 0.11 / 0.02 | -43 / -2 / 15 | 0.24 | 44+44 |
| 14 | 19 mom12-1 off when SPY is 10% or more below 1y high | -0.2 | 1.8 | 0.09 | -54 | -26.4 | 725 | 0.41 | 1.00 | 0.16 | 0.10 / 0.08 | 18.1 | -0.08 / 0.02 / 0.03 | 14 / -3 / 1 |  | 44+44 |
| 15 | 10 residual mom (market only) | -0.1 | 1.8 | 0.06 | -42 | -16.5 | 1022 | 0.27 | 1.00 | 0.14 | -0.05 / 0.15 | 17.1 | -0.04 / -0.10 / -0.07 | -31 / -20 / 16 |  | 44+44 |
| 16 | 04 mom 12-0 (no skip) | -1.9 | 0.3 | 0.03 | -63 | -29.1 | 756 | 0.13 | 1.00 | 0.11 | 0.06 / 0.01 | 16.1 | -0.16 / 0.10 / 0.04 | -49 / -5 / 10 | 0.32 | 44+44 |
| 17 | 17 interaction: winners that dipped long, losers that bounced short | -0.7 | 2.3 | 0.01 | -34 | -11.6 | 1966 | 0.05 | 1.00 | 0.10 | 0.10 / -0.06 | -0.9 | -0.04 / 0.03 / -0.05 | -18 / -1 / 8 | 0.24 | ~45+45 |
| 18 | 08 mom 6-1 sector neutral | -1.1 | 1.1 | -0.00 | -50 | -13.9 | 1151 | -0.01 | 1.00 | 0.09 | 0.14 / -0.09 | 10.1 | -0.09 / 0.11 / 0.11 | -46 / 8 / -9 |  | 40+40 |
| 19 | 30 sector ETFs 12-1: long top3 short bottom3 | -1.1 | -0.0 | -0.02 | -35 | -11.3 | 537 | -0.08 | 1.00 | 0.08 | -0.04 / -0.00 | 7.4 | -0.24 / 0.19 / -0.01 | -20 / 11 / 26 |  | 3+3 ETFs |
| 20 | 28 long only residual mom top decile (SPY hedged) | -0.4 | 0.1 | -0.02 | -27 | -8.4 | 527 | -0.07 | 1.00 | 0.08 | -0.60 / 0.35 | 6.9 | 0.07 / -0.23 / -0.03 | -11 / -10 / 17 |  | 44 long + SPY |
| 21 | 11 residual mom sector neutral | -1.0 | 0.9 | -0.04 | -43 | -9.5 | 1064 | -0.17 | 1.00 | 0.07 | -0.17 / 0.05 | 8.2 | -0.03 / -0.05 / -0.08 | -29 / -4 / 7 |  | 40+40 |
| 22 | 07 mom 12-1 sector neutral | -1.8 | 0.1 | -0.05 | -54 | -15.9 | 839 | -0.19 | 1.00 | 0.07 | 0.05 / -0.11 | 12.7 | -0.18 / 0.02 / -0.01 | -44 / -9 / -3 | 0.44 | 40+40 |
| 23 | 12 industry mom top3/bottom3 sub-industries | -5.9 | -4.1 | -0.12 | -74 | -26.2 | 983 | -0.52 | 1.00 | 0.04 | 0.29 / -0.42 | -10.7 | -0.19 / 0.20 / 0.02 | -15 / 0 / 8 | 0.64 | 22+21 |
| 24 | 27 long only top decile 12-1 (SPY hedged) | -1.6 | -1.2 | -0.12 | -40 | -13.3 | 440 | -0.51 | 1.00 | 0.04 | -0.47 / 0.10 | 11.3 | -0.01 / 0.03 / -0.05 | -13 / 0 / 18 | 0.08 | 44 long + SPY |
| 25 | 29 long only top decile 6-1 (SPY hedged) | -1.8 | -1.2 | -0.13 | -39 | -12.6 | 626 | -0.53 | 1.00 | 0.04 | -0.18 / -0.11 | 4.9 | 0.02 / 0.01 / 0.14 | -15 / -6 / 5 |  | 44 long + SPY |
| 26 | 15 reversal 1 month (monthly) | -4.0 | -0.9 | -0.15 | -50 | -21.4 | 2119 | -0.75 | 1.00 | 0.03 | -0.14 / -0.17 | -17.4 | 0.28 / -0.14 / -0.03 | 35 / -11 / 2 | 0.40 | 44+44 |
| 27 | 13 within-industry mom (20% per sub-industry) | -2.2 | -0.7 | -0.23 | -45 | -7.0 | 720 | -0.92 | 1.00 | 0.02 | -0.42 / -0.11 | 7.9 | -0.14 / 0.07 / 0.05 | -24 / -3 / -7 | 0.52 | 40+40 |
| 28 | 14 sector mom top3/bottom3 GICS sectors | -4.6 | -3.2 | -0.25 | -58 | -18.9 | 630 | -1.08 | 1.00 | 0.01 | -0.37 / -0.16 | -1.1 | -0.20 / 0.14 / -0.05 | -6 / -6 / 26 | 0.64 | 114+94 |
| 29 | 06 mom 3-0 (no skip) | -6.3 | -3.8 | -0.25 | -62 | -27.4 | 1398 | -1.04 | 1.00 | 0.01 | -0.11 / -0.36 | -6.7 | -0.11 / 0.11 / 0.18 | -53 / 1 / -8 |  | 44+44 |
| 30 | 16 reversal 1 week (weekly rebalance) | -6.2 | 3.7 | -0.29 | -60 | -13.6 | 9097 | -1.13 | 1.00 | 0.01 | -0.64 / -0.08 | -14.7 | 0.25 / -0.05 / -0.02 | 34 / 17 / -14 | 0.20 | 44+44 |
| 31 | 03 mom 3-1 | -6.3 | -3.5 | -0.30 | -59 | -20.0 | 1665 | -1.10 | 1.00 | 0.01 | -0.35 / -0.28 | -3.8 | -0.03 / 0.02 / 0.23 | -48 / -7 / -11 | 0.72 | 44+44 |
| 32 | 32 sector ETFs 6-1: long top3, SPY hedged | -3.3 | -2.9 | -0.46 | -39 | -6.8 | 454 | -1.62 | 1.00 | 0.00 | -0.10 / -0.68 | -10.9 | -0.02 / 0.15 / 0.03 | -8 / 2 / 18 |  | 3 ETFs + SPY |

Names column is average positions. Capital needed: names times your minimum position. At $1,000 a name the 44+44 books need about $88,000 of gross positions (roughly $45,000 long plus short margin); desk 63 only books (12+12) about $24,000; 3 sector ETFs $3,000. Below about $50,000 you cannot hold a 44 name decile book without large rounding and the cost drag grows.

## What each test says
1. Cross sectional momentum: 12-1 net -0.2% a year (gross +2.0%), Sharpe 0.10, max drawdown 54%, worst month -26%. 6-1 +0.5%. 3-1 is -6.3% a year (the short horizon loses). Not skipping the last month does not help (12-0 -1.9%, 6-0 +0.4%). Sector neutral versions are about zero. Last 2 years are strong for 12-1 (+18% a year, Sharpe 0.66) but one good 24 month stretch is within noise (Sharpe standard error over 157 months is about 0.28). Placebo p 0.24 for 12-1, 0.08 for 6-1. Since 2013 this premium is not distinguishable from zero in large caps, which agrees with the decay in the literature.
2. Residual momentum (market and sector removed over 36 months): best of the pure momentum family on risk. Net +1.0%, Sharpe 0.14 (gross 0.30), max drawdown 29%, worst month -11% vs -26% for plain 12-1, 2009 -29% vs -43%. Crashes less, but earns almost nothing after costs. Placebo p 0.16.
3. Industry momentum: top 3 vs bottom 3 sub industries -5.9% a year, drawdown 74%. Within industry momentum -2.2%. GICS sector momentum -4.6%. Industry labels exist only for today's members, so these are survivor tilted and still negative.
4. Short term reversal: 1 month (monthly) -4.0% net with gross +/-0 (turnover 2,100% a year eats it). 1 week (weekly rebalance) gross +3.7% but net -6.3% after costs on 9,100% turnover. The interaction (buy winners that dipped, short losers that bounced) is -0.7% net, Sharpe 0.01. Reversal has been a market beta short (corr to SPY +0.25 to +0.28), not alpha.
5. Crash protection on 12-1: volatility scaling (12% target, cap 2x) cuts max drawdown from 54% to 27% and worst month from -26% to -9%, and lifts net return from -0.2% to +0.95% a year, Sharpe 0.14. Switching off after a 10% SPY drawdown or a negative 24 month market did little in 2013 on. Scaling a strategy with no edge makes it a smaller strategy with no edge. 2009 improves with the off switches (+14% and 0% vs -43%) but that sample is the thin universe. Costs of scale changes are not charged, so the scaled numbers are slightly flattering.
6. Combinations: momentum plus 1 month reversal is the best long short at net +2.4% a year, Sharpe 0.22 (gross 0.42), t 0.92, DSR 0.30, placebo p 0.08. Momentum plus low volatility +0.8%, Sharpe 0.14. Desk 63 names only: momentum +2.3% (Sharpe 0.21), with the earnings gap flag +1.9% (Sharpe 0.19); only 12 names a side, so the Sharpe standard error is about 0.3 and the second half is not better. The earnings gap flag adds nothing to momentum here.
7. Long only: top decile 12-1 unhedged returns 14.9% net, Sharpe 0.86 against SPY 14.3% and Sharpe 1.01, beta 1.06, alpha +0.3% (t 0.1). Hedged with SPY it is -1.6% a year. Residual momentum long only hedged -0.4%, 6-1 hedged -1.8%. Sector ETFs: top 3 long only 12.8% net (beta 0.84, alpha +0.9%, t 0.5), long top 3 short bottom 3 -1.1%, 6-1 hedged -3.3%. None beat holding SPY.

## Crash months (extended sample, thin universe, indicative)
2009 (momentum crash): 12-1 -43%, 6-1 -51%, residual -29%, sector ETF long short -20%, vol scaled -15%. 2020: mostly between -20% and +11%, desk 63 momentum +44%. 2022 was mixed: 12-1 +15%, residual +16%, composite +14%, 3-1 -11%, 6-1 -2%, plain long only -3%.

## Limits
- 32 variants on 13 years of one market, Sharpe standard error about 0.28. A true Sharpe of 0.3 would not show up here, but a Sharpe of 0.3 does not pay for 88 names, borrow and margin on a small account either.
- Missing delisted names (26% of members in 2013) bias the early years in both directions. Industry and sector labels are current only.
- Sector ETFs use the 9 original SPDRs only. Borrow rates are assumed (0.5% and 3%), real hard to borrow names cost more.
- Variant 16 uses weekly rebalancing, the others monthly.
