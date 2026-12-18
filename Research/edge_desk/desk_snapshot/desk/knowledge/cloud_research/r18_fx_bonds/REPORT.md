# R18: FX and Rates, what is actually working (2025 to 2026)

Run date: 8 Oct 2026 (UK). Research only, no orders. All numbers below come from the scripts in this folder (`famA.py`, `famB.py`, `post.py`, `state.py`); data in `data/`. Latest yield data is 6 Oct 2026, ETF and FX closes 7 to 8 Oct 2026.

## Bottom line

- Out of 33 pre declared rule variants (15 FX, 18 rates), only the **Treasury month end effect** (long TLT or IEF over the last 5 trading days of the month) survives a Holm correction and a placebo test. It is a weak, decaying edge: nothing in 2022 to 2023, strong in 2024 to 2025, negative in 2026 so far.
- Every FX rule I tested is DEAD or WATCH: G10 carry, FX trend, dollar trend, month end USD flow and VIX spike safe haven trades. Nothing is a clean edge for a small account after costs.
- Long bond trend rules reduce losses versus buy and hold since 2022 but add no alpha. All three TLT trend rules are out of TLT now.
- The stock/bond diversifier has failed: rolling 60 day SPY/TLT correlation is +0.46 (7 Oct 2026), positive on 98% of days in 2026.
- 30 year yield at 5.64% (6 Oct), within 2bp of a 5.66% high on 5 Oct, the highest since 2002. Event studies on 52 week highs give no usable signal (18 to 44 events).

## Method and honesty notes

- Signals use only information available at the decision time. Continuous signals are computed at close t and traded at close t+1 (a two day shift on the return series, stricter than the one day lag asked for). Calendar rules (month end, auction dates) are known in advance, so no lag is applied. The VIX trigger enters at the close after the spike.
- Costs: 2bp per side on everything (ETFs as specified; approximately right for M6E, M6B, 6J, ZN after one tick plus fees; ZB would be nearer 3bp). FX returns are spot plus a carry accrual from FRED 3 month interbank rates (OECD series, lagged one month). The euro rate series ends Jan 2026 and the US series Aug 2026, so recent accruals are forward filled and slightly stale.
- Drift removal: for single asset rules the primary test series is net return minus (average position x asset return), plus cash on flat days, i.e. alpha versus an exposure matched buy and hold. For market neutral portfolios (carry, FX trend) alpha is just net return. t stats are Newey West (10 lags for short window rules, 21 for persistent positions). Placebo: 500 random draws, same number and length of positions (random start dates), or independent random circular shifts of each currency's position series for portfolios. Percentile is the share of placebo draws below the actual result (100 is best).
- Holm adjustment is done within each family over all variants: Family A has 15 tests, Family B 18 (B5 counts TLT and SPY at three horizons). p values are two sided from the NW t. Deflated Sharpe (DSR) uses the family size as the trial count and the variance of daily alpha Sharpes across the family; DSR above 0.95 would count as proven, none do.
- Futures: continuous Yahoo futures (ZN=F, ZB=F) contain roll gaps, so return tests use ETFs (TLT, IEF) and spot FX plus accrual. The dollar was tested on the DX-Y.NYB index; trading it needs shorting UUP (borrow cost ignored) or long FXE/FXY, or 6E style futures.
- Treasury auction dates are the actual dates from the TreasuryDirect API (211 30 year auctions from Jan 2009 to Sep 2026), not an approximation.
- yfinance FX daily bar timing is ambiguous (bars may close before the US equity close). Rules that react to same day US events (A4) could look different on intraday data, which I did not test.

## Verdict table: Family A (FX)

| Rule | Spec hash | Trades | Net mean per trade (bp) | Net ann % / Sharpe | t (NW) | Holm p | Placebo pct | Last 2y alpha % (t) | Verdict | Why |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 carry top3/bottom3 | 60ca3b7f35e5 | 245 | 9.0 | 1.05 / 0.11 | 0.64 | 1.00 | 34 | 3.8 (1.2) | **DEAD** | Accrual earned +2.8% a year but spot lost 1.7%; net 1% a year with t 0.6, placebo only 34th percentile. |
| A1 carry top2/bottom2 | 7b0a66cffa1d | 245 | 31.2 | 3.64 / 0.28 | 1.70 | 1.00 | 96 | 7.5 (2.1) | **WATCH** | Best of three carry sizes (3.6% a year, t 1.7, placebo 96th, both halves and last 2 years positive) but fails Holm and the DSR, and only 2 currencies a side is a concentrated bet. |
| A1 carry top4/bottom4 | 4647f1c2aa9f | 245 | 11.0 | 1.28 / 0.15 | 0.86 | 1.00 | 49 | 4.0 (1.5) | **DEAD** | Same story as top 3: spot losses eat the accrual, t 0.9. |
| A2 TSMOM 12m | ef48eba67e7f | 222 | 17.9 | 2.00 / 0.12 | 0.58 | 1.00 | 75 | 3.7 (0.3) | **DEAD** | t 0.6; first half positive, second half roughly zero; vol targeted FX trend has not paid after costs in this sample. |
| A2 TSMOM 3m | f3d56f29bb1f | 463 | 4.8 | 1.06 / 0.06 | 0.31 | 1.00 | 73 | 6.7 (0.5) | **DEAD** | t 0.3; fast trend turns over 460 times, second half negative. |
| A2 TSMOM combo | 91a12febb719 | 317 | 10.2 | 1.63 / 0.11 | 0.55 | 1.00 | 77 | 5.3 (0.5) | **DEAD** | t 0.6; blend of the two does no better than either. |
| A3 short USD last 3 days | 1965da68bfc4 | 273 | -0.4 | -0.05 / -0.02 | 0.17 | 1.00 | 85 | -0.1 (-0.0) | **DEAD** | Zero effect (0.17 t) once costs are paid; no month end USD selling on average. |
| A3 short USD first 2 days | 97ea16c3dabe | 273 | -7.6 | -0.91 / -0.37 | -1.70 | 1.00 | 21 | -1.2 (-0.8) | **DEAD** | Wrong way round: USD actually rises slightly on the first 2 days (long USD would be +0.8% a year, t 1.7), but that was not the declared direction and fails Holm. |
| A3 last 3 days, SPY MTD>0 short else long | 0d0bf068b114 | 273 | 7.6 | 0.92 / 0.34 | 1.75 | 1.00 | 100 | -1.9 (-1.1) | **WATCH** | Placebo 100th and first half t 2.0, but second half and last 2 years fade (last 2y negative); fails Holm. Looks like a decayed effect. |
| A4 long JPY+CHF hold 1d | 26a1c4839ad6 | 106 | -9.2 | -0.47 / -0.32 | -1.60 | 1.00 | 19 | -0.6 (-0.9) | **DEAD** | After a VIX spike the safe haven bounce is over by the time you can trade it (enter next close): net negative, t -1.6. |
| A4 long JPY+CHF hold 3d | f553dd4cc0a5 | 99 | -7.9 | -0.37 / -0.17 | -0.76 | 1.00 | 37 | 0.6 (0.6) | **DEAD** | No edge, t -0.8; CHF actually keeps weakening after spikes. |
| A4 long JPY+CHF hold 5d | 0dc66809383a | 89 | -8.2 | -0.35 / -0.09 | -0.46 | 1.00 | 42 | 2.6 (1.2) | **DEAD** | No edge, t -0.5. |
| A5 dollar trend 200dMA | 7c0b2a5b6bdf | 158 | 30.6 | 2.20 / 0.29 | 1.42 | 1.00 | 97 | 0.5 (0.1) | **DEAD** | Only 2022 worked (+10.6%); lost every year 2023 to 2026 YTD. Placebo 97th is one year of luck. |
| A5 dollar trend 12m | 020000427091 | 164 | -24.4 | -1.84 / -0.25 | -1.21 | 1.00 | 6 | 0.3 (0.1) | **DEAD** | Negative over the full sample (placebo 6th percentile), flat since 2022. |
| A5 dollar trend 3m | 03123a975dc7 | 363 | -0.1 | -0.02 / -0.00 | -0.06 | 1.00 | 59 | -7.1 (-1.5) | **DEAD** | Whipsawed: zero full sample, -9.9% in 2026 YTD and -6.6% in 2025. |

## Verdict table: Family B (rates)

| Rule | Spec hash | Trades | Net mean per trade (bp) | Net ann % / Sharpe | t (NW) | Holm p | Placebo pct | Last 2y alpha % (t) | Verdict | Why |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 TLT trend SMA50/200 | 915eb3945525 | 22 | 275.3 | 3.49 / 0.31 | 0.29 | 1.00 | 60 | -0.4 (-0.1) | **DEAD** | Cuts the 2022 to 2026 loss (-1% a year vs TLT -8.8%) but drift neutral alpha is zero (t 0.3) and it lags buy and hold over the full sample. |
| B1 TLT trend Mom126 | 15b7b6226747 | 104 | 56.2 | 3.40 / 0.30 | 0.22 | 1.00 | 55 | -1.7 (-0.6) | **DEAD** | Same: loss reduction, no alpha (t 0.2); lost 1.7% a year alpha in the last 2 years. |
| B1 TLT trend Mom252 | 9d3961f3a60b | 64 | 77.5 | 2.99 / 0.26 | -0.16 | 1.00 | 39 | -4.1 (-1.2) | **DEAD** | Slowest rule, negative alpha in the second half and last 2 years. |
| B2 TLT last 5 days | f44d5b65f3bb | 280 | 36.0 | 4.32 / 0.67 | 3.11 | 0.03 | 100 | 7.4 (2.2) | **EDGE CANDIDATE** | Holds up: t 3.1, Holm 0.03, placebo 100th, both halves positive, last 2 years +7.4% (t 2.2). But zero in 2022 to 2023, and 2026 YTD is negative (-24bp per window, 9 windows, not significant). DSR 0.73 means not proven. Weak and decaying. |
| B2 TLT last 3 days | af2859ca8440 | 280 | 29.4 | 3.53 / 0.70 | 3.23 | 0.02 | 100 | 0.3 (0.1) | **WATCH** | Same effect, t 3.2 and Holm 0.02, but last 2 years is flat (0.3%) and the final day effect has gone since 2022. |
| B2 IEF last 5 days | b4166340d0b9 | 280 | 20.5 | 2.47 / 0.80 | 3.31 | 0.02 | 100 | 4.7 (3.0) | **EDGE CANDIDATE** | Same month end effect in 7 to 10 year notes: t 3.3, Holm 0.02, last 2 years +4.7% (t 3.0). Not an independent confirmation of TLT, same trade family. |
| B3 short TLT into 30y auction (A-3..A-1) | 0042f486c6a1 | 211 | 15.7 | 1.87 / 0.34 | 1.66 | 1.00 | 99 | 5.0 (1.7) | **WATCH** | Placebo 99th, second half +4.0% (t 2.2), last 2 years +5.0% (t 1.7), but raw p 0.10 and Holm 1.0. Real dates used. |
| B3 long TLT after auction (A+1..A+3) | 4a7b4a256d4f | 211 | -0.1 | -0.01 / -0.00 | -0.23 | 1.00 | 58 | -1.1 (-0.4) | **DEAD** | No recovery bounce: zero before and after costs. |
| B3 long TLT after auction (A+1..A+5) | 9a69cf20ba2e | 211 | 6.7 | 0.79 / 0.11 | 0.28 | 1.00 | 70 | -0.8 (-0.3) | **DEAD** | No recovery bounce, second half negative. |
| B4 TLT if corr60<0 | d879ca3da89c | 42 | 139.5 | 3.35 / 0.27 | 0.00 | 1.00 | 40 | -5.2 (-1.4) | **DEAD** | Zero alpha; correlation turns positive only after the damage, so it was in TLT 54% of days in 2022 (alpha -7.4% a year since 2022). Flat now (in TLT 3% of days in 2026). |
| B4 TLT if corr120<0 | 765717dbc57d | 32 | 139.6 | 2.80 / 0.22 | -0.38 | 1.00 | 22 | -7.3 (-1.8) | **DEAD** | Same, negative alpha since 2022. |
| B4 TLT if corr250<0 | dff074f17761 | 17 | 431.2 | 4.25 / 0.33 | 0.72 | 1.00 | 37 | -2.0 (-1.0) | **DEAD** | Same, negative alpha since 2022, t 0.7 overall. |
| B5 TLT +5d after 30y 52w high | 367ee20c2e33 | 44 | 22.7 | 0.52 / 0.15 | 0.57 | 1.00 | 72 | 3.4 (1.7) | **DEAD** | 44 events; +19bp excess, t 0.7, nothing different from random dates. |
| B5 TLT +20d after 30y 52w high | 04d6ae252e2a | 25 | 17.0 | 0.22 / 0.04 | -0.18 | 1.00 | 41 | 7.0 (3.0) | **DEAD** | 25 events; excess -9bp, t -0.1. |
| B5 TLT +60d after 30y 52w high | aca4f93ee186 | 18 | 174.5 | 1.63 / 0.24 | 0.59 | 1.00 | 71 | 8.4 (2.3) | **DEAD** | 18 independent events; +90bp excess, t 0.6; too few events to say anything. |
| B5 SPY +5d after 30y 52w high | f5cec2955bbf | 44 | 28.0 | 0.64 / 0.16 | 0.10 | 1.00 | 55 | 3.0 (1.1) | **DEAD** | Equities show nothing in the 5 days after a 30y high. |
| B5 SPY +20d after 30y 52w high | 96d0a727deb1 | 25 | 72.1 | 0.93 / 0.17 | -0.29 | 1.00 | 38 | 3.0 (1.0) | **DEAD** | Nothing (t -0.3). |
| B5 SPY +60d after 30y 52w high | 057daa90fe82 | 18 | 143.2 | 1.33 / 0.16 | -0.90 | 1.00 | 16 | -6.1 (-0.9) | **DEAD** | Mildly worse than normal (-143bp, t -0.8, 18 events) but not significant, last 2 years -6%. |

Trades: entries for position rules, months for monthly rebalanced portfolios (carry), events for event studies. Net per trade is after costs and before cash interest. Ann % and Sharpe are on all days (flat days count as zero). Last 2y is Oct 2024 to 8 Oct 2026, drift neutral alpha, annualised.

## Sub period detail (drift neutral alpha, annualised %, NW t in brackets)

| Rule | Sample | Full | First half | Second half | Last 2y | 2022 on | DSR |
|---|---|---|---|---|---|---|---|
| A1 carry top3/bottom3 | 2006-06-02 to 2026-10-08 (split 2016-08-15) | 1.1 (0.6) | 0.2 (0.1) | 1.9 (1.2) | 3.8 (1.2) | 1.9 (0.8) | 0.10 |
| A1 carry top2/bottom2 | 2006-06-02 to 2026-10-08 (split 2016-08-15) | 3.6 (1.7) | 2.8 (0.7) | 4.5 (2.2) | 7.5 (2.1) | 4.7 (1.6) | 0.31 |
| A1 carry top4/bottom4 | 2006-06-02 to 2026-10-08 (split 2016-08-15) | 1.3 (0.9) | -0.3 (-0.1) | 2.9 (1.9) | 4.0 (1.5) | 3.4 (1.7) | 0.15 |
| A2 TSMOM 12m | 2007-06-04 to 2026-10-08 (split 2017-02-14) | 2.0 (0.6) | 3.7 (0.8) | 0.3 (0.1) | 3.7 (0.3) | 4.3 (0.6) | 0.12 |
| A2 TSMOM 3m | 2006-09-04 to 2026-10-08 (split 2016-09-29) | 1.1 (0.3) | 5.5 (1.2) | -3.3 (-0.6) | 6.7 (0.5) | 2.2 (0.3) | 0.07 |
| A2 TSMOM combo | 2007-06-04 to 2026-10-08 (split 2017-02-14) | 1.6 (0.6) | 4.8 (1.2) | -1.5 (-0.4) | 5.3 (0.5) | 3.3 (0.5) | 0.11 |
| A3 short USD last 3 days | 2004-02-02 to 2026-10-08 (split 2015-05-28) | 0.1 (0.2) | 0.4 (0.5) | -0.3 (-0.4) | -0.1 (-0.0) | -0.6 (-0.6) | 0.05 |
| A3 short USD first 2 days | 2004-02-02 to 2026-10-08 (split 2015-05-28) | -0.8 (-1.7) | -0.9 (-1.2) | -0.7 (-1.2) | -1.2 (-0.8) | -1.4 (-1.3) | 0.00 |
| A3 last 3 days, SPY MTD>0 short else long | 2004-02-02 to 2026-10-08 (split 2015-05-28) | 1.0 (1.8) | 1.7 (2.0) | 0.2 (0.3) | -1.9 (-1.1) | -1.8 (-1.7) | 0.44 |
| A4 long JPY+CHF hold 1d | 2006-05-16 to 2026-10-08 (split 2016-08-05) | -0.4 (-1.6) | -0.2 (-0.4) | -0.7 (-1.9) | -0.6 (-0.9) | -0.3 (-0.8) | 0.00 |
| A4 long JPY+CHF hold 3d | 2006-05-16 to 2026-10-08 (split 2016-08-05) | -0.3 (-0.8) | -0.4 (-0.6) | -0.2 (-0.4) | 0.6 (0.6) | 0.7 (0.9) | 0.01 |
| A4 long JPY+CHF hold 5d | 2006-05-16 to 2026-10-08 (split 2016-08-05) | -0.3 (-0.5) | -0.8 (-1.0) | 0.3 (0.4) | 2.6 (1.2) | 1.5 (1.3) | 0.02 |
| A5 dollar trend 200dMA | 2004-10-13 to 2026-10-08 (split 2015-10-05) | 2.2 (1.4) | 3.8 (1.5) | 0.5 (0.3) | 0.5 (0.1) | -0.6 (-0.2) | 0.34 |
| A5 dollar trend 12m | 2004-12-27 to 2026-10-08 (split 2015-11-10) | -1.9 (-1.2) | -3.0 (-1.2) | -0.9 (-0.5) | 0.3 (0.1) | 0.5 (0.2) | 0.00 |
| A5 dollar trend 3m | 2004-04-02 to 2026-10-08 (split 2015-06-29) | -0.1 (-0.1) | 2.8 (1.2) | -3.1 (-1.6) | -7.1 (-1.5) | -3.1 (-1.0) | 0.03 |
| B1 TLT trend SMA50/200 | 2004-01-05 to 2026-10-07 (split 2015-05-20) | 0.4 (0.3) | -0.8 (-0.5) | 1.0 (0.5) | -0.4 (-0.1) | -0.3 (-0.1) | 0.02 |
| B1 TLT trend Mom126 | 2004-01-05 to 2026-10-07 (split 2015-05-20) | 0.3 (0.2) | -0.6 (-0.4) | 0.6 (0.3) | -1.7 (-0.6) | -2.3 (-0.8) | 0.02 |
| B1 TLT trend Mom252 | 2004-01-05 to 2026-10-07 (split 2015-05-20) | -0.2 (-0.2) | -0.0 (-0.0) | -1.8 (-0.9) | -4.1 (-1.2) | -3.1 (-1.1) | 0.01 |
| B2 TLT last 5 days | 2003-06-02 to 2026-09-30 (split 2015-01-28) | 3.5 (3.1) | 2.6 (1.6) | 4.4 (2.7) | 7.4 (2.2) | 5.5 (2.0) | 0.73 |
| B2 TLT last 3 days | 2003-06-02 to 2026-09-30 (split 2015-01-28) | 3.0 (3.2) | 2.9 (2.1) | 3.2 (2.5) | 0.3 (0.1) | 2.6 (1.2) | 0.79 |
| B2 IEF last 5 days | 2003-06-02 to 2026-09-30 (split 2015-01-28) | 1.7 (3.3) | 0.9 (1.2) | 2.6 (3.6) | 4.7 (3.0) | 3.4 (2.7) | 0.77 |
| B3 short TLT into 30y auction (A-3..A-1) | 2009-01-02 to 2026-09-30 (split 2017-11-10) | 2.1 (1.7) | 0.2 (0.1) | 4.0 (2.2) | 5.0 (1.7) | 1.8 (0.7) | 0.39 |
| B3 long TLT after auction (A+1..A+3) | 2009-01-02 to 2026-09-30 (split 2017-11-10) | -0.3 (-0.2) | 1.9 (1.2) | -2.4 (-1.5) | -1.1 (-0.4) | -3.1 (-1.3) | 0.01 |
| B3 long TLT after auction (A+1..A+5) | 2009-01-02 to 2026-09-30 (split 2017-11-10) | 0.4 (0.3) | 3.3 (1.7) | -2.5 (-1.3) | -0.8 (-0.3) | -3.7 (-1.5) | 0.04 |
| B4 TLT if corr60<0 | 2003-04-02 to 2026-10-07 (split 2014-12-31) | 0.0 (0.0) | -1.2 (-1.1) | 0.6 (0.3) | -5.2 (-1.4) | -7.4 (-2.2) | 0.01 |
| B4 TLT if corr120<0 | 2003-06-27 to 2026-10-07 (split 2015-02-13) | -0.4 (-0.4) | -0.4 (-0.4) | -1.1 (-0.6) | -7.3 (-1.8) | -7.2 (-2.3) | 0.00 |
| B4 TLT if corr250<0 | 2004-01-02 to 2026-10-07 (split 2015-05-19) | 0.8 (0.7) | -0.2 (-0.3) | 0.8 (0.4) | -2.0 (-1.0) | -6.7 (-2.1) | 0.06 |
| B5 TLT +5d after 30y 52w high | 2007-06-01 to 2026-10-07 (split 2017-01-31) | 0.3 (0.6) | 0.1 (0.2) | 0.7 (0.6) | 3.4 (1.7) | 0.7 (0.3) | 0.05 |
| B5 TLT +20d after 30y 52w high | 2007-06-01 to 2026-10-07 (split 2017-01-31) | -0.2 (-0.2) | -0.8 (-1.1) | 0.8 (0.5) | 7.0 (3.0) | 1.0 (0.4) | 0.01 |
| B5 TLT +60d after 30y 52w high | 2007-06-01 to 2026-10-07 (split 2017-01-31) | 0.8 (0.6) | 0.7 (0.5) | 1.6 (0.7) | 8.4 (2.3) | 2.7 (0.7) | 0.07 |
| B5 SPY +5d after 30y 52w high | 2007-06-01 to 2026-10-07 (split 2017-01-31) | 0.1 (0.1) | 0.3 (0.4) | -0.2 (-0.1) | 3.0 (1.1) | 2.0 (0.7) | 0.02 |
| B5 SPY +20d after 30y 52w high | 2007-06-01 to 2026-10-07 (split 2017-01-31) | -0.3 (-0.3) | 0.5 (0.6) | -1.5 (-0.8) | 3.0 (1.0) | 0.1 (0.0) | 0.01 |
| B5 SPY +60d after 30y 52w high | 2007-06-01 to 2026-10-07 (split 2017-01-31) | -1.4 (-0.9) | -0.1 (-0.1) | -3.3 (-1.3) | -6.1 (-0.9) | -3.0 (-0.7) | 0.00 |

## Family A notes

**A1 carry.** Ranked 10 G10 currencies (including USD) by lagged 3 month rate, long top k, short bottom k, monthly. Annual P&L split for top 3: accrual +2.8%, spot -1.7%, so the carry paid but the currencies fell against it. Top 2 / bottom 2 is better (net 3.6%, t 1.7) but it is the best of three, so it is selection flattered.

**A2 TSMOM.** Seven USD pairs, 10% vol target scaled across pairs, monthly rebalance. Nothing significant (t 0.3 to 0.6). First half positive, second half flat or negative.

**A3 month end USD.** On the DXY index, last 3 days short USD is zero. First 2 days of the month USD tends to rise (long USD +0.8% a year, t 1.7, not significant). The SPY conditional variant (short USD at month end if US equities are up month to date) showed first half promise (t 2.0) and then faded.

**A4 VIX spike safe haven.** 111 VIX days up more than 20% (2004 to Oct 2026). Descriptive mean spot move, entering at the close of the spike day (not tradable on daily data, since the VIX closes after most FX liquidity), versus entering the next close (the tradable test):

| Currency | Hold days | Events | Entry at spike close (bp) | Entry next close (bp) |
|---|---|---|---|---|
| JPY | 1 | 111 | 27.5 | 0.4 |
| JPY | 3 | 111 | 29.2 | -4.7 |
| JPY | 5 | 111 | 10.6 | 2.7 |
| CHF | 1 | 111 | 14.4 | -7.3 |
| CHF | 3 | 111 | 9.6 | -17.5 |
| CHF | 5 | 111 | -10.8 | -33.5 |

JPY bounces about 27bp on the day after a spike but the move is gone by the time it can be traded; CHF does not act as a haven in this data (it keeps weakening, -33bp over 5 days). The tradable version loses money after costs. If anything exists, it needs intraday data.

**A5 the dollar in 2025 to 2026.**
- DXY fell 9.4% in 2025 (10.7% fall in H1, the worst half year of the 2004 to 2026 sample, checked against all other half years), from a 109.96 high on 13 Jan 2025 to a 96.63 low on 16 Sep 2025. H2 2025 +1.4%.
- 2026 so far: DXY +4.1% to 102.35 (8 Oct 2026), above its 200 day average of 99.35. That recovers about 4 points of the 9.4 point fall in 2025.
- Against USD in 2025: EUR +12.9%, GBP +7.3%, JPY +0.4%, AUD +7.7%, CAD +4.8%, CHF +14.1%, NZD +2.7%, NOK +12.7%, SEK +19.9%.
- Against USD in 2026 YTD: EUR -4.8%, GBP -2.0%, JPY -1.1%, AUD +3.9%, CAD -4.0%, CHF -5.1%, NZD -3.4%, NOK +5.1%, SEK -8.1%.
- Dollar trend rule by year (net %, long/short USD incl. carry vs DXY basket):

| Year | USD long only | 200dMA | 12m | 3m |
|---|---|---|---|---|
| 2021 | 6.8 | 0.1 | -4.9 | -9.2 |
| 2022 | 9.8 | 10.6 | 9.8 | 11.6 |
| 2023 | 0.1 | -5.0 | -3.3 | -7.0 |
| 2024 | 8.8 | -3.1 | -4.1 | -0.9 |
| 2025 | -7.6 | -1.6 | -0.4 | -6.6 |
| 2026 YTD | 5.5 | -2.8 | 1.7 | -9.9 |

Answer to "is the dollar trend rule still working": no. 2022 was the only strong year; since then each rule lost money in most years because the dollar kept reversing (the 2025 fall then the 2026 rebound). All three rules are long USD now.

## Family B notes

**B1 trend.** Net annual returns versus TLT buy and hold:

| Year | TLT buy and hold | SMA50/200 | Mom126 | Mom252 |
|---|---|---|---|---|
| 2021 | -3.8 | 0.6 | -3.8 | -10.1 |
| 2022 | -35.4 | -6.8 | -1.1 | -4.4 |
| 2023 | 4.4 | 0.7 | -1.2 | 4.0 |
| 2024 | -7.4 | -2.0 | -11.5 | -6.1 |
| 2025 | 4.9 | 1.0 | -0.9 | -3.9 |
| 2026 YTD | -8.4 | 1.9 | 1.3 | -2.9 |

Annualised since 2022: TLT -8.8%, SMA50/200 -1.1%, Mom126 -2.8%, Mom252 -2.8%. The rules avoid some of the loss (they hold cash, earning the Fed funds rate) but the drift neutral alpha is zero. Mom126 saved 2022 (-1.1% vs -35.4%) but then lost 11.5% whipsawing in 2024. They are a risk reduction tool, not a return edge. Current position: out of TLT on all three.

**B2 month end extension (confirming the desk's claim with dates).** Last 5 trading days of the month, TLT, average excess return per window versus normal days (basis points; hit rate):

| Year | Windows | Gross bp | Excess bp | Hit rate |
|---|---|---|---|---|
| 2012 | 12 | 94 | 86 | 0.67 |
| 2013 | 12 | 21 | 14 | 0.67 |
| 2014 | 12 | 105 | 98 | 0.83 |
| 2015 | 12 | 29 | 22 | 0.58 |
| 2016 | 12 | 83 | 76 | 0.67 |
| 2017 | 12 | -5 | -12 | 0.42 |
| 2018 | 12 | 50 | 43 | 0.67 |
| 2019 | 12 | 86 | 79 | 0.83 |
| 2020 | 12 | 41 | 34 | 0.50 |
| 2021 | 12 | 14 | 7 | 0.50 |
| 2022 | 12 | 5 | -2 | 0.50 |
| 2023 | 12 | 6 | -1 | 0.42 |
| 2024 | 12 | 62 | 55 | 0.42 |
| 2025 | 12 | 98 | 90 | 0.67 |
| 2026 YTD (to Sep) | 9 | -24 | -31 | 0.44 |

Last 14 windows (start, end, gross bp, excess bp): 2025-08-25 to 2025-08-29: -51/-58; 2025-09-24 to 2025-09-30: +6/-1; 2025-10-27 to 2025-10-31: -129/-136; 2025-11-21 to 2025-11-28: +110/+103; 2025-12-24 to 2025-12-31: -38/-45; 2026-01-26 to 2026-01-30: -91/-98; 2026-02-23 to 2026-02-27: +157/+150; 2026-03-25 to 2026-03-31: +81/+73; 2026-04-24 to 2026-04-30: -108/-115; 2026-05-22 to 2026-05-29: +182/+175; 2026-06-24 to 2026-06-30: +27/+20; 2026-07-27 to 2026-07-31: -119/-126; 2026-08-25 to 2026-08-31: -4/-11; 2026-09-24 to 2026-09-30: -337/-344.

Finding: the effect has not cleanly disintegrated, it has become unreliable. It was flat in 2022 to 2023, strong in 2024 to 2025 (+55bp and +90bp excess), and is negative in 2026 (-31bp average excess over 9 windows, 8 of the last 14 windows had negative gross returns; the 24 to 30 Sep 2026 window lost 337bp as the 30 year sold off to new highs). Nine windows cannot distinguish zero from the long run mean (standard error about 70bp), so I cannot confirm it is dead, but the desk's observation matches 2026. The last day effect (+19.6bp excess pre 2022) is gone since 2022 (-2.8bp), with the gain moving to the day before. Robustness over 2003 to Sep 2026: mean excess per window +33bp, median +53bp, hit 59%, 10% trimmed mean +37bp, so it is not outlier driven. By sub period: 2003 to 2009 +12bp (t 0.7), 2010 to 2016 +59bp (t 3.4), 2017 to 2021 +30bp (t 1.6), 2022 to 2023 -2bp, 2024 to 2025 +73bp (t 2.0), 2026 -31bp (t -0.6).

Practical size: about 12 trades a year, 4bp round trip cost, alpha around 3.5% a year on 24% time in market. On a small account that is real but small money, and it needs TLT, IEF or ZB/ZN futures held through the last week of each month.

**B3 auctions.** Mean TLT return (bp per day) by trading day relative to the 30 year auction day (day 0), 2009 to Sep 2026, normal day mean 0.7 bp:

| Day | -5 | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Mean bp | -0.6 | -9.9 | -11.8 | -5.1 | -2.7 | -4.0 | 5.8 | 2.0 | -3.8 | 1.2 | 5.5 |

Weakness into the auction is visible on days -4 and -3 (about -10 to -12bp a day against a +0.7bp norm); there is no recovery after the auction. Treated as a pre declared one sided hypothesis the into-auction short is borderline (t 1.7, placebo 99th) and does not survive correction. 2022 on is too noisy to read (the profile is dominated by the bond bear market).

**B4 stock/bond correlation.** Average rolling 60 day SPY/TLT correlation and share of days above zero:

| Year | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Avg 60d corr | -0.39 | -0.35 | -0.33 | -0.23 | -0.48 | -0.42 | -0.10 | -0.01 | 0.14 | 0.09 | 0.06 | 0.32 |
| Days > 0 | 6% | 15% | 0% | 0% | 0% | 0% | 35% | 47% | 67% | 64% | 69% | 98% |

Latest: 0.46 on 2026-10-07. Portfolio results (annual return %, vol %, Sharpe, max drawdown %); 60/40 and risk parity (inverse 60 day vol) rebalanced monthly:

| Period | SPY | TLT | 60/40 | Risk parity |
|---|---|---|---|---|
| 2004-2021 | 11.8 / 18.9 / 0.62 / -55.2 | 7.3 / 14.0 / 0.52 / -26.6 | 10.0 / 10.5 / 0.96 / -29.9 | 9.9 / 8.5 / 1.16 / -18.3 |
| 2022 | -17.2 / 24.2 / -0.71 / -24.5 | -35.5 / 20.3 / -1.74 / -34.9 | -24.5 / 17.3 / -1.42 / -26.4 | -26.9 / 16.3 / -1.65 / -28.1 |
| 2023-2024 | 23.7 / 12.8 / 1.85 / -10.0 | -1.5 / 16.4 / -0.09 / -22.4 | 13.6 / 10.6 / 1.28 / -12.6 | 12.4 / 10.7 / 1.17 / -12.7 |
| 2025-now | 18.6 / 17.0 / 1.1 / -18.8 | -2.0 / 11.0 / -0.18 / -12.5 | 10.4 / 11.8 / 0.88 / -11.3 | 5.5 / 10.6 / 0.52 / -9.4 |
| last 2y | 18.3 / 16.5 / 1.11 / -18.8 | -5.3 / 11.5 / -0.46 / -12.5 | 8.9 / 11.6 / 0.77 / -12.7 | 4.0 / 10.5 / 0.38 / -10.7 |

60/40 still lowered drawdown versus SPY alone in 2025 to now (-11.3% vs -18.8%) but with a Sharpe of 0.88 versus 1.10, and risk parity (which loads on bonds) has done worst (Sharpe 0.52). The "hold TLT only when correlation is negative" rule does not help: correlation moves positive after the damage, not before.

**B5 30 year yield at 52 week highs.** 102 days of new 52 week closing highs in DGS30 since mid 2007; reduced to 44, 25 and 18 non overlapping events for 5, 20 and 60 day horizons. Entry at the close after the event. Result: no significant TLT or SPY effect at any horizon. Honest read: the sample is too small and event clustered (2007, 2009 to 2010, 2018, 2022 to 2023, 2025 to 2026) to support a rule. Latest events: 10 Sep 2026, 23 Sep to 30 Sep 2026 and 5 Oct 2026 (the high of 5.66%); the 23 Sep event was followed by a 5 day TLT move of -177bp.

## State of the bond market now

| Series | Latest | Date | 1m change | 3m change | 12m change | 52w high / low | Note |
|---|---|---|---|---|---|---|---|
| 30y yield (%) | 5.640 | 2026-10-06 | +0.40 | +0.59 | +0.88 | 5.66 / 4.54 | Highest since 2002 (2007 peak 5.35%, Oct 2023 peak 5.11%) |
| 10y yield (%) | 5.270 | 2026-10-06 | +0.49 | +0.72 | +1.09 | 5.31 / 3.97 | Above the 2007 peak of 5.26% (Oct 2023 peak 4.98%); highest since 2002 |
| 2y yield (%) | 4.790 | 2026-10-06 | +0.42 | +0.60 | +1.19 | 4.92 / 3.38 | Below 2023 peak of 5.19% |
| 2s10s (%) | 0.510 | 2026-10-07 | +0.10 | +0.16 | -0.06 | 0.74 / 0.20 | 2023 low was -1.08% (3 Jul 2023); 52w range 0.20 to 0.74 |
| ACM 10y term premium (%) | 1.085 | 2026-10-02 | +0.19 | +0.35 | +0.61 | 1.08 / 0.42 | ACM 10y term premium; -0.66% in Aug 2020, +0.57% at end 2025; highest since Apr 2010; 66th percentile of history since 1990 |
| HY OAS (%) | 3.030 | 2026-10-06 | +0.35 | +0.36 | +0.27 | 3.46 / 2.60 | FRED only returns 3 years: range 2.59 (22 Jan 2025) to 4.61 (7 Apr 2025). Credit calm |
| Fed funds effective (%) | 3.880 | 2026-10-06 | +0.25 | +0.25 | -0.21 | 3.88 / 3.62 | Fed funds effective; 2023 peak 5.33% |

- Cross check from Yahoo: ^TNX 5.277 and ^TYX 5.661 (7 Oct 2026), ZB=F 101.5 and ZN=F 104.17 (8 Oct 2026).
- TLT total return: 2026 YTD -8.4% (SPY +14.9%), last 12 months -9.5% (SPY +17.4%), and 45.3% below its 4 Aug 2020 peak. TLT closed at 77.15 on 7 Oct 2026.
- The story in the data: the curve is steepening from the long end (30y +0.59 in 3 months, 2y +0.60) while the policy rate is 3.88%, so the 10 year term premium has risen from -0.06% (end 2021) to +1.08% (2 Oct 2026), a 52 week high. Credit spreads (HY OAS 3.03%) are not showing stress, so this is a rates and supply story, not a growth scare. The Fed funds rate is 3.88%, up 0.25 over 3 months.
- The 24 to 30 Sep 2026 month end window lost 337bp in TLT as the 30 year yield and term premium made their highs. All three TLT trend rules are out of the market.

## What I would and would not do with this

- Not tradable as a retail edge: all FX rules, all auction/recovery rules, correlation filter, 52 week high event rule.
- Only live idea: month end Treasury extension, 5 trading days, TLT/IEF/ZN-like, treated as a small, noisy, decaying edge. If used at all, size small and track 2026 windows out of sample; expect the verdict to move to DEAD if the next 6 windows are also negative.
- Worth watching but unproven: into 30y auction weakness (short TLT three days before), top 2 / bottom 2 carry, SPY conditional month end USD selling.

## Caveats

- Overlap: B2's three variants are the same effect, so Holm over counts the penalty somewhat, but DSR (0.73 to 0.79) is below the 0.95 bar, so after allowing for the number of variants tried it is not proven.
- Yahoo spot FX and ETF data, FRED OECD 3 month rates (EUR ends Jan 2026, USD Aug 2026). HY OAS history truncated to 3 years by FRED. DX-Y.NYB used as the dollar proxy.
- Short USD and short TLT legs ignore borrow costs. Spot FX results ignore financing beyond the accrual approximation and bid/offer widening in stress.
- 2026 values are from the data feeds as downloaded on 8 Oct 2026 and have not been independently verified.