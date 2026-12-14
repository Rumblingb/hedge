# US red folder events vs NQ/ES/QQQ/SPY: RESULTS
Research only. No orders, no accounts. Data: yfinance daily 2010 to 2026-09-25 (today's partial bar dropped), 60m futures 2024-05 to 2026-09.

## Verdict
Every rule DEAD under the protocol. Nothing reached P(edge>0 at 50% haircut) of 0.85 after 2bp round trip cost and placebo adjustment (332 rule tests, about 6 false passes expected by luck at that bar, observed 0).
Only descriptive (non tradable) findings survive: event days have wider ranges (QQQ range about +0.1 to +0.3 pct points, t 2 to 3.8 for FOMC, NFP, GDP), abs return premium is small, VIX does not run up meaningfully going in and only crushes by about 0.5 to 1 pct on the day (t about -1.3 to -1.7, not significant).

## Method
- Events (dates in events.json): FOMC scheduled decision days (hardcoded, 134), CPI 200, NFP 200, PCE 200, GDP advance 67. CPI, NFP, PCE, GDP dates are actual first release dates taken from ALFRED vintage dates (CPIAUCSL, PAYEMS, PCEPI, GDPC1), weekends and revision only vintages removed, Q4 2025 GDP fixed to 2026-02-20. ALL830 = CPI+NFP+PCE+GDP days (all 08:30 ET), ALL = plus FOMC (14:00 ET).
- Returns: adjusted close (dividends in). Futures daily series are roll cleaned (days where futures minus ETF return exceeds 0.6 pct replaced by the ETF return).
- Placebo: all days that are not any event day, with weekday fixed effects (so event minus same weekday non event). Rules that use a signal (continuation, fade, gap) use the same signal on placebo days.
- net_abs = mean per trade after 2bp round trip (1bp per side), t clustered by week block (5 days, or 20 days for the 20d horizon). net_exc = mean per trade minus placebo, after cost, in bp, with clustered t. plc = placebo raw mean bp.
- Halves: split at the median event date. h1 and h2 report net_exc bp, t and n.
- P_exc = Phi(0.5*net_exc/se), P_abs = Phi(0.5*net_abs/se): P(mean>0) after a 50% haircut to the mean. Must be at least 0.85 on both to count, and both halves positive.
- 60m: 08:00 ET bar (covers 08:00 to 09:00, so it includes 30 min before the 08:30 print) sign, then hold 09:00 to 16:00. FOMC: 14:00 bar sign, then hold 15:00 to 16:00. Cost 2bp round trip.
- ETF open gap test (full history) is the daily proxy for first hour reaction: sign of prior close to 09:30 open gap times open to close.

## Next 2 weeks (UK time)
Feed for next week was not published yet (404). This week (ForexFactory): PCE core m/m and Final GDP Wed 30 Sep 13:30; NFP, unemployment rate, avg hourly earnings Fri 02 Oct 13:30. Next week: FOMC minutes Wed 07 Oct 19:00 (2pm ET), the only scheduled high impact US item I can confirm; CPI is Wed 14 Oct 13:30, FOMC decision Wed 28 Oct 18:00 (press conference 18:30).

## a to d, e (ETF gap): daily tests, all rows sorted by P_exc (QQQ, SPY, NQ=F, ES=F)
| tk | ev | test | dir | hold | n | net_abs | t_abs | net_exc | t_exc | plc | h1_exc | h1_t | h1_n | h2_exc | h2_t | h2_n | P_exc | P_abs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | GDP | post drift +1..+20 x event day sign | fade | 20d | 67 | 86.63 | 1.67 | 97.88 | 1.89 | -6.9 | 101.13 | 1.43 | 33 | 109.73 | 1.42 | 34 | 0.83 | 0.8 |
| SPY | PCE | open gap sign x open to close | continuation | intraday | 197 | 10.83 | 1.82 | 10.92 | 1.78 | -0.35 | 14.45 | 2.21 | 98 | 7.49 | 0.72 | 99 | 0.81 | 0.82 |
| SPY | FOMC | post drift +1..+20 x event day sign | fade | 20d | 133 | 76.16 | 2.2 | 65.85 | 1.77 | -6.9 | 156.9 | 3.74 | 67 | -32.5 | -0.53 | 66 | 0.81 | 0.86 |
| ES=F | GDP | post drift +1..+20 x event day sign | fade | 20d | 67 | 84.3 | 1.62 | 90.3 | 1.76 | -1.92 | 88.45 | 1.27 | 33 | 109.11 | 1.45 | 34 | 0.81 | 0.79 |
| NQ=F | NFP | post drift +1..+20 x event day sign | continuation | 20d | 193 | 80.52 | 2.06 | 69.55 | 1.71 | 12.36 | 51.69 | 1.02 | 97 | 84.94 | 1.33 | 96 | 0.8 | 0.85 |
| ES=F | PCE | post drift +1..+5 x event day sign | fade | 5d | 197 | 32.71 | 1.97 | 28.59 | 1.64 | 5.17 | 30.76 | 1.32 | 98 | 26.63 | 1.05 | 99 | 0.79 | 0.84 |
| QQQ | NFP | post drift +1..+20 x event day sign | continuation | 20d | 193 | 80.38 | 2.05 | 65.76 | 1.53 | 11.68 | 33.42 | 0.66 | 97 | 95.84 | 1.39 | 96 | 0.78 | 0.85 |
| QQQ | FOMC | post drift +1..+20 x event day sign | fade | 20d | 133 | 68.34 | 1.57 | 66.79 | 1.49 | -11.68 | 136.18 | 2.91 | 67 | -4.41 | -0.06 | 66 | 0.77 | 0.78 |
| QQQ | FOMC | overnight prior close to open | long | overnight | 134 | 18.15 | 2.49 | 11.11 | 1.44 | 4.18 | 9.9 | 1.14 | 67 | 12.39 | 0.96 | 67 | 0.76 | 0.89 |
| NQ=F | CPI | post drift +1..+5 x event day sign | continuation | 5d | 198 | 21.32 | 1.23 | 25.27 | 1.38 | -4.85 | 12.96 | 0.55 | 99 | 37.89 | 1.36 | 99 | 0.75 | 0.73 |
| NQ=F | GDP | event day close to close | long | 1d (prior close to close) | 67 | 25.9 | 1.51 | 23.45 | 1.37 | 7.17 | 7.93 | 0.34 | 33 | 38.55 | 1.51 | 34 | 0.75 | 0.77 |
| ES=F | FOMC | post drift +1..+20 x event day sign | fade | 20d | 133 | 66.92 | 1.93 | 51.62 | 1.35 | -1.92 | 144.87 | 3.33 | 67 | -48.06 | -0.77 | 66 | 0.75 | 0.83 |
| QQQ | GDP | event day close to close | long | 1d (prior close to close) | 67 | 25.24 | 1.51 | 22.23 | 1.32 | 7.74 | 7.28 | 0.33 | 33 | 36.81 | 1.46 | 34 | 0.74 | 0.77 |
| QQQ | CPI | post drift +1..+5 x event day sign | continuation | 5d | 198 | 18.81 | 1.08 | 23.43 | 1.29 | -5.37 | 2.88 | 0.12 | 99 | 44.72 | 1.63 | 99 | 0.74 | 0.71 |
| ES=F | PCE | post drift +1..+20 x event day sign | fade | 20d | 197 | 40.9 | 1.26 | 42.49 | 1.26 | -1.92 | 80.66 | 1.82 | 98 | 6.83 | 0.13 | 99 | 0.74 | 0.74 |
| SPY | GDP | event day close to close | long | 1d (prior close to close) | 67 | 20.4 | 1.62 | 15.87 | 1.25 | 6.09 | -0.61 | -0.03 | 33 | 33.47 | 1.95 | 34 | 0.73 | 0.79 |
| QQQ | ALL | overnight prior close to open | long | overnight | 762 | 7.34 | 2.48 | 4.13 | 1.19 | 4.18 | 3.05 | 0.8 | 381 | 4.89 | 0.83 | 381 | 0.72 | 0.89 |
| SPY | ALL | post drift +1..+20 x event day sign | fade | 20d | 759 | 13.9 | 0.88 | 20.28 | 1.17 | -6.9 | 50.96 | 2.43 | 381 | -9.3 | -0.33 | 378 | 0.72 | 0.67 |
| ES=F | GDP | event day close to close | long | 1d (prior close to close) | 67 | 18.92 | 1.46 | 14.71 | 1.14 | 5.42 | -2.81 | -0.14 | 33 | 33.62 | 1.95 | 34 | 0.71 | 0.77 |
| ES=F | ALL | post drift +1..+20 x event day sign | fade | 20d | 759 | 16.86 | 1.07 | 18.49 | 1.1 | -1.92 | 52.33 | 2.77 | 381 | -14.78 | -0.52 | 378 | 0.71 | 0.7 |
| QQQ | GDP | overnight prior close to open | long | overnight | 67 | 15.68 | 1.38 | 12.46 | 1.08 | 4.18 | 6.74 | 0.56 | 33 | 19.22 | 0.97 | 34 | 0.71 | 0.76 |
| QQQ | NFP | open gap sign x open to close | continuation | intraday | 194 | 8.64 | 1.09 | 8.89 | 0.98 | -0.27 | -1.44 | -0.13 | 97 | 18.91 | 1.3 | 97 | 0.69 | 0.71 |
| ES=F | CPI | post drift +1..+5 x event day sign | continuation | 5d | 198 | 11.75 | 0.77 | 15.46 | 0.97 | -5.17 | 0.08 | 0.0 | 99 | 31.53 | 1.3 | 99 | 0.69 | 0.65 |
| QQQ | GDP | pre run up days -5..-1 | short | 5d | 67 | -6.41 | -0.19 | 32.6 | 0.96 | -39.79 | -12.98 | -0.31 | 33 | 74.63 | 1.42 | 34 | 0.68 | 0.46 |
| SPY | GDP | event day open to close | long | intraday | 67 | 11.14 | 1.16 | 9.24 | 0.95 | 2.92 | -1.06 | -0.07 | 33 | 18.63 | 1.44 | 34 | 0.68 | 0.72 |
| ES=F | NFP | post drift +1..+20 x event day sign | continuation | 20d | 193 | 32.73 | 1.02 | 30.59 | 0.89 | 1.92 | 10.24 | 0.25 | 97 | 49.36 | 0.9 | 96 | 0.67 | 0.69 |
| QQQ | ALL830 | overnight prior close to open | long | overnight | 646 | 5.68 | 1.77 | 3.04 | 0.83 | 4.18 | 1.11 | 0.28 | 323 | 4.67 | 0.76 | 323 | 0.66 | 0.81 |
| QQQ | PCE | pre run up days -5..-1 | short | 5d | 197 | -19.97 | -1.02 | 15.9 | 0.83 | -39.79 | 3.83 | 0.18 | 98 | 27.54 | 0.84 | 99 | 0.66 | 0.3 |
| SPY | PCE | post drift +1..+5 x event day sign | fade | 5d | 197 | 16.7 | 1.0 | 14.24 | 0.81 | 3.41 | 14.17 | 0.61 | 98 | 16.53 | 0.64 | 99 | 0.66 | 0.69 |
| NQ=F | GDP | pre run up days -5..-1 | short | 5d | 67 | -8.26 | -0.24 | 27.28 | 0.81 | -36.32 | -16.58 | -0.4 | 33 | 66.98 | 1.27 | 34 | 0.66 | 0.45 |
| SPY | PCE | post drift +1..+20 x event day sign | fade | 20d | 197 | 19.88 | 0.64 | 25.1 | 0.79 | -6.9 | 52.89 | 1.3 | 98 | 4.67 | 0.1 | 99 | 0.65 | 0.63 |
| QQQ | NFP | pre run up days -5..-1 | long | 5d | 193 | 57.64 | 3.02 | 17.22 | 0.78 | 39.79 | 16.23 | 0.56 | 96 | 18.5 | 0.56 | 97 | 0.65 | 0.93 |
| NQ=F | NFP | pre run up days -5..-1 | long | 5d | 193 | 53.08 | 2.75 | 16.9 | 0.77 | 36.32 | 17.22 | 0.59 | 96 | 16.99 | 0.52 | 97 | 0.65 | 0.92 |
| NQ=F | PCE | post drift +1..+5 x event day sign | fade | 5d | 197 | 20.89 | 1.06 | 15.84 | 0.77 | 4.85 | 13.44 | 0.52 | 98 | 19.67 | 0.6 | 99 | 0.65 | 0.7 |
| SPY | GDP | pre run up days -5..-1 | short | 5d | 67 | -7.39 | -0.28 | 20.37 | 0.76 | -29.43 | -9.91 | -0.31 | 33 | 46.92 | 1.1 | 34 | 0.65 | 0.44 |
| QQQ | GDP | open gap sign x open to close | fade | intraday | 67 | 11.75 | 0.87 | 10.08 | 0.74 | 0.27 | 8.74 | 0.48 | 33 | 13.58 | 0.68 | 34 | 0.64 | 0.67 |
| NQ=F | ALL | post drift +1..+5 x event day sign | continuation | 5d | 762 | 1.76 | 0.19 | 8.03 | 0.71 | -4.85 | 4.95 | 0.36 | 381 | 9.56 | 0.54 | 381 | 0.64 | 0.54 |
| QQQ | PCE | post drift +1..+20 x event day sign | fade | 20d | 197 | 16.62 | 0.43 | 28.61 | 0.71 | -11.68 | 40.3 | 0.81 | 98 | 19.08 | 0.29 | 99 | 0.64 | 0.59 |
| NQ=F | PCE | pre run up days -5..-1 | short | 5d | 197 | -18.58 | -0.95 | 13.52 | 0.7 | -36.32 | 2.16 | 0.1 | 98 | 24.76 | 0.76 | 99 | 0.64 | 0.32 |
| QQQ | PCE | post drift +1..+5 x event day sign | fade | 5d | 197 | 17.45 | 0.88 | 13.77 | 0.67 | 5.37 | 7.77 | 0.31 | 98 | 20.09 | 0.61 | 99 | 0.63 | 0.67 |
| QQQ | FOMC | pre run up days -5..-1 | short | 5d | 134 | -27.0 | -1.09 | 17.19 | 0.65 | -39.79 | 20.8 | 0.62 | 67 | 14.23 | 0.35 | 67 | 0.63 | 0.29 |
| QQQ | GDP | post drift +1..+5 x event day sign | continuation | 5d | 67 | 28.64 | 0.78 | 23.78 | 0.64 | -5.37 | -4.18 | -0.08 | 33 | 41.03 | 0.79 | 34 | 0.63 | 0.65 |
| QQQ | ALL | pre run up days -5..-1 | short | 5d | 761 | -33.88 | -2.98 | 6.85 | 0.62 | -39.79 | -3.72 | -0.26 | 380 | 17.95 | 1.04 | 381 | 0.62 | 0.07 |
| SPY | GDP | open gap sign x open to close | fade | intraday | 67 | 6.09 | 0.63 | 6.06 | 0.62 | 0.35 | 16.84 | 1.21 | 33 | -3.4 | -0.25 | 34 | 0.62 | 0.62 |
| SPY | NFP | post drift +1..+20 x event day sign | continuation | 20d | 193 | 33.24 | 1.03 | 22.66 | 0.62 | 6.9 | 12.81 | 0.29 | 97 | 31.9 | 0.54 | 96 | 0.62 | 0.7 |
| NQ=F | FOMC | event day close to close | long | 1d (prior close to close) | 134 | 17.27 | 1.42 | 8.03 | 0.62 | 7.17 | 4.99 | 0.34 | 67 | 10.39 | 0.48 | 67 | 0.62 | 0.76 |
| SPY | GDP | post drift +1..+5 x event day sign | fade | 5d | 67 | 13.21 | 0.45 | 17.92 | 0.62 | 3.41 | 29.02 | 0.68 | 33 | 12.81 | 0.33 | 34 | 0.62 | 0.59 |
| NQ=F | FOMC | post drift +1..+5 x event day sign | continuation | 5d | 134 | 2.27 | 0.09 | 15.98 | 0.61 | -4.85 | 20.52 | 0.75 | 67 | 9.67 | 0.22 | 67 | 0.62 | 0.52 |
| ES=F | GDP | pre run up days -5..-1 | short | 5d | 67 | -7.26 | -0.27 | 16.51 | 0.61 | -25.44 | -15.38 | -0.48 | 33 | 43.78 | 1.02 | 34 | 0.62 | 0.45 |
| QQQ | FOMC | event day close to close | long | 1d (prior close to close) | 134 | 18.62 | 1.55 | 7.86 | 0.61 | 7.74 | 7.62 | 0.53 | 67 | 7.3 | 0.34 | 67 | 0.62 | 0.78 |
| QQQ | ALL830 | post drift +1..+5 x event day sign | continuation | 5d | 646 | 3.03 | 0.29 | 7.43 | 0.6 | -5.37 | 3.0 | 0.19 | 323 | 10.66 | 0.56 | 323 | 0.62 | 0.56 |
| ES=F | GDP | post drift +1..+5 x event day sign | fade | 5d | 67 | 13.93 | 0.48 | 17.33 | 0.59 | 5.17 | 31.36 | 0.72 | 33 | 11.85 | 0.31 | 34 | 0.62 | 0.59 |
| QQQ | GDP | event day open to close | long | intraday | 67 | 7.66 | 0.57 | 7.89 | 0.58 | 3.56 | -1.46 | -0.08 | 33 | 15.83 | 0.8 | 34 | 0.61 | 0.61 |
| NQ=F | ALL830 | post drift +1..+20 x event day sign | continuation | 20d | 644 | 22.03 | 1.07 | 13.21 | 0.58 | 12.36 | 3.54 | 0.13 | 323 | 19.04 | 0.51 | 321 | 0.61 | 0.7 |
| NQ=F | GDP | post drift +1..+5 x event day sign | continuation | 5d | 67 | 24.29 | 0.66 | 21.17 | 0.58 | -4.85 | -17.49 | -0.34 | 33 | 43.22 | 0.85 | 34 | 0.61 | 0.63 |
| NQ=F | ALL830 | post drift +1..+5 x event day sign | continuation | 5d | 646 | 2.04 | 0.2 | 6.92 | 0.56 | -4.85 | 3.18 | 0.2 | 323 | 8.48 | 0.46 | 323 | 0.61 | 0.54 |
| SPY | NFP | pre run up days -5..-1 | long | 5d | 193 | 39.07 | 2.59 | 9.79 | 0.56 | 29.43 | 10.39 | 0.42 | 96 | 9.49 | 0.38 | 97 | 0.61 | 0.9 |
| SPY | GDP | overnight prior close to open | long | overnight | 67 | 7.26 | 0.88 | 4.67 | 0.56 | 3.19 | -1.57 | -0.14 | 33 | 12.93 | 1.01 | 34 | 0.61 | 0.67 |
| ES=F | NFP | pre run up days -5..-1 | long | 5d | 193 | 34.3 | 2.27 | 9.47 | 0.55 | 25.44 | 13.3 | 0.54 | 96 | 6.13 | 0.25 | 97 | 0.61 | 0.87 |
| QQQ | GDP | post drift +1..+20 x event day sign | fade | 20d | 67 | 28.01 | 0.43 | 35.85 | 0.54 | -11.68 | 25.67 | 0.3 | 33 | 68.3 | 0.68 | 34 | 0.61 | 0.59 |
| QQQ | PCE | open gap sign x open to close | continuation | intraday | 197 | 2.94 | 0.39 | 4.25 | 0.54 | -0.27 | 12.2 | 1.53 | 98 | -1.67 | -0.12 | 99 | 0.61 | 0.58 |
| QQQ | ALL | post drift +1..+5 x event day sign | continuation | 5d | 762 | 0.46 | 0.05 | 6.13 | 0.53 | -5.37 | 2.35 | 0.17 | 381 | 8.94 | 0.49 | 381 | 0.61 | 0.51 |
| QQQ | ALL830 | open gap sign x open to close | continuation | intraday | 646 | 2.27 | 0.55 | 2.5 | 0.53 | -0.27 | 4.4 | 0.8 | 323 | 1.1 | 0.14 | 323 | 0.6 | 0.61 |
| SPY | ALL830 | open gap sign x open to close | continuation | intraday | 646 | 1.87 | 0.59 | 1.87 | 0.52 | -0.35 | 4.29 | 1.0 | 323 | -0.47 | -0.08 | 323 | 0.6 | 0.62 |
| QQQ | CPI | post drift +1..+20 x event day sign | continuation | 20d | 197 | 26.04 | 0.73 | 19.27 | 0.51 | 11.68 | -7.27 | -0.17 | 99 | 43.36 | 0.69 | 98 | 0.6 | 0.64 |
| ES=F | ALL | post drift +1..+5 x event day sign | fade | 5d | 762 | 9.45 | 1.25 | 4.59 | 0.5 | 5.17 | 9.55 | 0.8 | 381 | -0.36 | -0.03 | 381 | 0.6 | 0.73 |
| NQ=F | FOMC | pre run up days -5..-1 | short | 5d | 134 | -27.47 | -1.09 | 13.26 | 0.49 | -36.32 | 16.7 | 0.48 | 67 | 10.43 | 0.25 | 67 | 0.6 | 0.29 |
| ES=F | CPI | post drift +1..+20 x event day sign | continuation | 20d | 197 | 15.39 | 0.55 | 14.18 | 0.49 | 1.92 | -13.71 | -0.41 | 99 | 43.27 | 0.88 | 98 | 0.6 | 0.61 |
| SPY | PCE | pre run up days -5..-1 | short | 5d | 197 | -19.22 | -1.17 | 7.57 | 0.48 | -29.43 | -1.87 | -0.1 | 98 | 16.19 | 0.6 | 99 | 0.59 | 0.28 |
| SPY | CPI | post drift +1..+5 x event day sign | continuation | 5d | 198 | 5.12 | 0.33 | 7.32 | 0.46 | -3.41 | -11.68 | -0.56 | 99 | 27.34 | 1.13 | 99 | 0.59 | 0.57 |
| SPY | ALL830 | post drift +1..+20 x event day sign | fade | 20d | 644 | 0.6 | 0.03 | 8.6 | 0.44 | -6.9 | 33.06 | 1.37 | 323 | -13.47 | -0.44 | 321 | 0.59 | 0.51 |
| QQQ | ALL830 | post drift +1..+20 x event day sign | continuation | 20d | 644 | 23.25 | 1.08 | 10.73 | 0.44 | 11.68 | -4.49 | -0.17 | 323 | 23.89 | 0.57 | 321 | 0.59 | 0.71 |
| NQ=F | ALL | pre run up days -5..-1 | short | 5d | 761 | -32.43 | -2.89 | 4.61 | 0.43 | -36.32 | -5.11 | -0.36 | 380 | 14.79 | 0.91 | 381 | 0.59 | 0.07 |
| SPY | CPI | event day open to close | short | intraday | 198 | -0.02 | -0.0 | 2.52 | 0.42 | -2.92 | -0.91 | -0.14 | 99 | 5.91 | 0.59 | 99 | 0.58 | 0.5 |
| QQQ | CPI | overnight prior close to open | long | overnight | 198 | 7.72 | 1.18 | 2.77 | 0.42 | 4.18 | -3.9 | -0.66 | 99 | 9.0 | 0.75 | 99 | 0.58 | 0.72 |
| ES=F | PCE | pre run up days -5..-1 | short | 5d | 197 | -16.25 | -0.98 | 6.46 | 0.4 | -25.44 | -2.52 | -0.14 | 98 | 14.95 | 0.55 | 99 | 0.58 | 0.31 |
| SPY | FOMC | pre run up days -5..-1 | short | 5d | 134 | -22.83 | -1.06 | 8.66 | 0.38 | -29.43 | 22.02 | 0.75 | 67 | -4.95 | -0.14 | 67 | 0.58 | 0.3 |
| SPY | ALL | event day open to close | short | intraday | 762 | -1.26 | -0.42 | 1.35 | 0.38 | -2.92 | -1.55 | -0.38 | 381 | 3.86 | 0.66 | 381 | 0.58 | 0.42 |
| ES=F | ALL830 | post drift +1..+20 x event day sign | fade | 20d | 644 | 3.79 | 0.23 | 6.76 | 0.38 | -1.92 | 30.47 | 1.42 | 323 | -15.41 | -0.53 | 321 | 0.58 | 0.55 |
| NQ=F | CPI | event day close to close | long | 1d (prior close to close) | 198 | 9.76 | 1.0 | 3.57 | 0.35 | 7.17 | -1.83 | -0.17 | 99 | 8.29 | 0.48 | 99 | 0.57 | 0.69 |
| SPY | FOMC | event day open to close | short | intraday | 134 | -0.05 | -0.01 | 3.2 | 0.35 | -2.92 | -8.18 | -0.69 | 67 | 15.83 | 1.15 | 67 | 0.57 | 0.5 |
| SPY | ALL | post drift +1..+5 x event day sign | fade | 5d | 762 | 6.73 | 0.83 | 3.29 | 0.35 | 3.41 | 5.46 | 0.46 | 381 | 1.67 | 0.11 | 381 | 0.57 | 0.66 |
| QQQ | PCE | overnight prior close to open | long | overnight | 197 | 4.97 | 0.97 | 1.87 | 0.35 | 4.18 | 1.65 | 0.27 | 98 | 1.48 | 0.16 | 99 | 0.57 | 0.69 |
| NQ=F | NFP | post drift +1..+5 x event day sign | continuation | 5d | 194 | 3.62 | 0.19 | 7.79 | 0.35 | -4.85 | 15.03 | 0.56 | 97 | -0.54 | -0.02 | 97 | 0.57 | 0.54 |
| SPY | FOMC | overnight prior close to open | long | overnight | 134 | 7.79 | 1.17 | 2.36 | 0.34 | 3.19 | 3.53 | 0.48 | 67 | 1.48 | 0.12 | 67 | 0.57 | 0.72 |
| NQ=F | GDP | post drift +1..+20 x event day sign | fade | 20d | 67 | 18.19 | 0.28 | 21.38 | 0.33 | -12.36 | 43.96 | 0.51 | 33 | 24.4 | 0.25 | 34 | 0.57 | 0.56 |
| SPY | NFP | event day open to close | short | intraday | 194 | -0.34 | -0.06 | 2.27 | 0.33 | -2.92 | 2.38 | 0.28 | 97 | 2.24 | 0.21 | 97 | 0.56 | 0.49 |
| NQ=F | PCE | post drift +1..+20 x event day sign | fade | 20d | 197 | 6.13 | 0.16 | 13.09 | 0.32 | -12.36 | 32.73 | 0.66 | 98 | -1.48 | -0.02 | 99 | 0.56 | 0.53 |
| QQQ | NFP | event day close to close | short | 1d (prior close to close) | 194 | 0.76 | 0.07 | 3.43 | 0.3 | -7.74 | -0.25 | -0.02 | 97 | 7.11 | 0.39 | 97 | 0.56 | 0.51 |
| ES=F | ALL830 | post drift +1..+5 x event day sign | fade | 5d | 646 | 6.24 | 0.74 | 3.03 | 0.3 | 5.17 | 8.56 | 0.65 | 323 | -1.93 | -0.13 | 323 | 0.56 | 0.64 |
| QQQ | CPI | event day close to close | long | 1d (prior close to close) | 198 | 9.92 | 1.02 | 3.01 | 0.29 | 7.74 | -3.15 | -0.29 | 99 | 8.72 | 0.5 | 99 | 0.56 | 0.69 |
| QQQ | NFP | post drift +1..+5 x event day sign | continuation | 5d | 194 | 3.14 | 0.16 | 6.56 | 0.29 | -5.37 | 17.91 | 0.68 | 97 | -5.3 | -0.15 | 97 | 0.56 | 0.53 |
| NQ=F | NFP | event day close to close | short | 1d (prior close to close) | 194 | 1.57 | 0.15 | 3.26 | 0.29 | -7.17 | 1.84 | 0.14 | 97 | 4.75 | 0.26 | 97 | 0.56 | 0.53 |
| QQQ | NFP | event day open to close | short | intraday | 194 | 2.92 | 0.37 | 2.58 | 0.28 | -3.56 | 3.45 | 0.32 | 97 | 1.78 | 0.12 | 97 | 0.56 | 0.57 |
| ES=F | CPI | pre run up days -5..-1 | long | 5d | 198 | 30.09 | 1.97 | 4.07 | 0.28 | 25.44 | 5.89 | 0.3 | 99 | 3.07 | 0.14 | 99 | 0.56 | 0.84 |
| QQQ | ALL830 | pre run up days -5..-1 | short | 5d | 645 | -36.96 | -3.22 | 3.15 | 0.27 | -39.79 | -7.72 | -0.56 | 322 | 14.41 | 0.78 | 323 | 0.55 | 0.05 |
| ES=F | FOMC | pre run up days -5..-1 | short | 5d | 134 | -21.12 | -0.99 | 6.19 | 0.27 | -25.44 | 18.8 | 0.64 | 67 | -6.8 | -0.2 | 67 | 0.55 | 0.31 |
| NQ=F | ALL | event day close to close | long | 1d (prior close to close) | 762 | 5.11 | 1.08 | 1.41 | 0.26 | 7.17 | 0.27 | 0.04 | 381 | 2.75 | 0.29 | 381 | 0.55 | 0.71 |
| QQQ | FOMC | post drift +1..+5 x event day sign | continuation | 5d | 134 | -7.68 | -0.31 | 6.53 | 0.25 | -5.37 | 7.93 | 0.29 | 67 | 3.83 | 0.09 | 67 | 0.55 | 0.44 |
| NQ=F | CPI | post drift +1..+20 x event day sign | continuation | 20d | 197 | 16.51 | 0.46 | 9.16 | 0.25 | 12.36 | -4.34 | -0.1 | 99 | 20.44 | 0.34 | 98 | 0.55 | 0.59 |
| SPY | CPI | event day close to close | short | 1d (prior close to close) | 198 | -4.35 | -0.54 | 2.12 | 0.25 | -6.09 | 2.83 | 0.3 | 99 | 1.5 | 0.11 | 99 | 0.55 | 0.39 |
| QQQ | CPI | open gap sign x open to close | continuation | intraday | 198 | 1.37 | 0.2 | 1.78 | 0.25 | -0.27 | 7.44 | 0.95 | 99 | -5.55 | -0.45 | 99 | 0.55 | 0.54 |
| QQQ | ALL | event day close to close | long | 1d (prior close to close) | 762 | 5.99 | 1.24 | 1.37 | 0.24 | 7.74 | 0.89 | 0.14 | 381 | 2.05 | 0.22 | 381 | 0.55 | 0.73 |
| NQ=F | FOMC | post drift +1..+20 x event day sign | fade | 20d | 133 | 15.5 | 0.35 | 9.73 | 0.21 | -12.36 | 79.15 | 1.61 | 67 | -59.52 | -0.77 | 66 | 0.54 | 0.57 |
| NQ=F | ALL830 | event day close to close | long | 1d (prior close to close) | 646 | 4.03 | 0.77 | 1.26 | 0.21 | 7.17 | -0.96 | -0.14 | 323 | 3.88 | 0.38 | 323 | 0.54 | 0.65 |
| ES=F | FOMC | post drift +1..+5 x event day sign | fade | 5d | 134 | 21.98 | 1.19 | 4.12 | 0.21 | 5.17 | 10.04 | 0.43 | 67 | -2.86 | -0.09 | 67 | 0.54 | 0.72 |
| SPY | ALL | pre run up days -5..-1 | short | 5d | 761 | -27.78 | -3.01 | 1.77 | 0.2 | -29.43 | -2.69 | -0.23 | 380 | 6.39 | 0.49 | 381 | 0.54 | 0.07 |
| SPY | ALL830 | event day open to close | short | intraday | 646 | -1.8 | -0.57 | 0.73 | 0.2 | -2.92 | -0.3 | -0.07 | 323 | 1.22 | 0.2 | 323 | 0.54 | 0.39 |
| QQQ | ALL830 | event day close to close | long | 1d (prior close to close) | 646 | 4.75 | 0.9 | 1.15 | 0.19 | 7.74 | -0.98 | -0.14 | 323 | 3.65 | 0.37 | 323 | 0.54 | 0.67 |
| NQ=F | ALL | post drift +1..+20 x event day sign | continuation | 20d | 759 | 10.77 | 0.54 | 3.95 | 0.19 | 12.36 | -13.77 | -0.59 | 381 | 18.16 | 0.52 | 378 | 0.54 | 0.61 |
| SPY | ALL830 | post drift +1..+5 x event day sign | fade | 5d | 646 | 3.82 | 0.43 | 1.95 | 0.19 | 3.41 | 7.43 | 0.55 | 323 | -2.49 | -0.16 | 323 | 0.54 | 0.58 |
| QQQ | ALL | post drift +1..+20 x event day sign | fade | 20d | 759 | -7.04 | -0.35 | 4.05 | 0.18 | -11.68 | 24.05 | 1.05 | 381 | -14.16 | -0.36 | 378 | 0.54 | 0.43 |
| QQQ | CPI | pre run up days -5..-1 | short | 5d | 198 | -38.11 | -1.97 | 3.24 | 0.17 | -39.79 | -10.19 | -0.46 | 99 | 16.85 | 0.56 | 99 | 0.53 | 0.16 |
| QQQ | ALL | event day open to close | short | intraday | 762 | -0.66 | -0.17 | 0.73 | 0.17 | -3.56 | 0.21 | 0.04 | 381 | 0.76 | 0.1 | 381 | 0.53 | 0.47 |
| ES=F | NFP | event day close to close | short | 1d (prior close to close) | 194 | -4.26 | -0.53 | 1.34 | 0.15 | -5.42 | 1.68 | 0.15 | 97 | 0.92 | 0.07 | 97 | 0.53 | 0.4 |
| SPY | ALL | overnight prior close to open | long | overnight | 762 | 3.42 | 1.34 | 0.41 | 0.14 | 3.19 | 0.24 | 0.07 | 381 | 0.49 | 0.1 | 381 | 0.53 | 0.75 |
| SPY | ALL830 | overnight prior close to open | long | overnight | 646 | 2.99 | 1.1 | 0.38 | 0.12 | 3.19 | -0.75 | -0.2 | 323 | 1.44 | 0.3 | 323 | 0.52 | 0.71 |
| SPY | FOMC | post drift +1..+5 x event day sign | fade | 5d | 134 | 17.71 | 0.96 | 2.35 | 0.12 | 3.41 | -3.15 | -0.14 | 67 | 7.36 | 0.23 | 67 | 0.52 | 0.68 |
| ES=F | CPI | event day close to close | short | 1d (prior close to close) | 198 | -4.96 | -0.61 | 0.93 | 0.11 | -5.42 | -0.15 | -0.02 | 99 | 2.33 | 0.17 | 99 | 0.52 | 0.38 |
| QQQ | FOMC | event day open to close | short | intraday | 134 | -2.55 | -0.25 | 1.14 | 0.11 | -3.56 | 0.22 | 0.02 | 67 | 2.96 | 0.16 | 67 | 0.52 | 0.45 |
| NQ=F | ALL830 | pre run up days -5..-1 | short | 5d | 645 | -35.19 | -3.06 | 1.16 | 0.1 | -36.32 | -8.29 | -0.61 | 322 | 11.01 | 0.62 | 323 | 0.52 | 0.06 |
| SPY | CPI | pre run up days -5..-1 | long | 5d | 198 | 31.44 | 2.08 | 1.41 | 0.1 | 29.43 | 5.58 | 0.29 | 99 | -2.29 | -0.1 | 99 | 0.52 | 0.85 |
| SPY | NFP | post drift +1..+5 x event day sign | fade | 5d | 194 | 0.41 | 0.02 | 1.64 | 0.09 | 3.41 | -8.01 | -0.36 | 97 | 11.25 | 0.37 | 97 | 0.52 | 0.5 |
| ES=F | PCE | event day close to close | short | 1d (prior close to close) | 197 | -4.31 | -0.57 | 0.57 | 0.07 | -5.42 | -1.91 | -0.19 | 98 | 1.82 | 0.15 | 99 | 0.51 | 0.39 |
| QQQ | PCE | event day open to close | short | intraday | 197 | -1.3 | -0.17 | 0.53 | 0.07 | -3.56 | 0.55 | 0.07 | 98 | -1.37 | -0.1 | 99 | 0.51 | 0.47 |
| ES=F | ALL | pre run up days -5..-1 | short | 5d | 761 | -25.14 | -2.75 | 0.3 | 0.04 | -25.44 | -4.2 | -0.35 | 380 | 4.92 | 0.39 | 381 | 0.51 | 0.08 |
| SPY | NFP | overnight prior close to open | long | overnight | 194 | 3.46 | 0.67 | 0.16 | 0.03 | 3.19 | 2.05 | 0.28 | 97 | -1.53 | -0.17 | 97 | 0.51 | 0.63 |
| NQ=F | CPI | pre run up days -5..-1 | short | 5d | 198 | -37.47 | -1.94 | 0.5 | 0.03 | -36.32 | -9.97 | -0.44 | 99 | 10.83 | 0.37 | 99 | 0.51 | 0.17 |
| SPY | NFP | event day close to close | short | 1d (prior close to close) | 194 | -5.83 | -0.72 | 0.12 | 0.01 | -6.09 | -1.66 | -0.15 | 97 | 1.76 | 0.12 | 97 | 0.5 | 0.36 |
| ES=F | FOMC | event day close to close | short | 1d (prior close to close) | 134 | -7.25 | -0.69 | 0.12 | 0.01 | -5.42 | -11.4 | -0.8 | 67 | 12.6 | 0.72 | 67 | 0.5 | 0.36 |
| SPY | CPI | post drift +1..+20 x event day sign | continuation | 20d | 197 | 6.56 | 0.23 | 0.04 | 0.0 | 6.9 | -44.09 | -1.29 | 99 | 49.12 | 0.98 | 98 | 0.5 | 0.55 |
| ES=F | NFP | post drift +1..+5 x event day sign | continuation | 5d | 194 | -3.18 | -0.19 | -0.3 | -0.02 | -5.17 | 5.74 | 0.25 | 97 | -6.68 | -0.22 | 97 | 0.5 | 0.46 |
| QQQ | ALL830 | event day open to close | short | intraday | 646 | -1.06 | -0.26 | -0.11 | -0.02 | -3.56 | 0.15 | 0.03 | 323 | -1.03 | -0.13 | 323 | 0.5 | 0.45 |
| SPY | PCE | event day close to close | short | 1d (prior close to close) | 197 | -5.95 | -0.79 | -0.43 | -0.06 | -6.09 | -2.17 | -0.21 | 98 | 0.53 | 0.04 | 99 | 0.49 | 0.35 |
| SPY | PCE | event day open to close | short | intraday | 197 | -3.13 | -0.52 | -0.35 | -0.06 | -2.92 | 0.24 | 0.04 | 98 | -2.47 | -0.24 | 99 | 0.49 | 0.4 |
| QQQ | PCE | event day close to close | long | 1d (prior close to close) | 197 | 4.24 | 0.47 | -0.68 | -0.07 | 7.74 | -0.78 | -0.07 | 98 | 0.7 | 0.05 | 99 | 0.49 | 0.59 |
| SPY | FOMC | event day close to close | short | 1d (prior close to close) | 134 | -9.8 | -0.94 | -1.1 | -0.1 | -6.09 | -13.7 | -0.98 | 67 | 12.47 | 0.71 | 67 | 0.48 | 0.32 |
| ES=F | ALL830 | pre run up days -5..-1 | long | 5d | 645 | 23.87 | 2.57 | -0.89 | -0.1 | 25.44 | 4.97 | 0.43 | 322 | -6.84 | -0.48 | 323 | 0.48 | 0.9 |
| SPY | CPI | post drift +1..+20 x event day sign | fade | 20d | 197 | -10.56 | -0.37 | -4.04 | -0.14 | -6.9 | 40.09 | 1.18 | 99 | -53.12 | -1.06 | 98 | 0.47 | 0.43 |
| ES=F | ALL | event day close to close | short | 1d (prior close to close) | 762 | -5.56 | -1.42 | -0.64 | -0.14 | -5.42 | -3.38 | -0.6 | 381 | 1.68 | 0.23 | 381 | 0.47 | 0.24 |
| QQQ | NFP | overnight prior close to open | short | overnight | 194 | -4.09 | -0.69 | -1.08 | -0.16 | -4.18 | -5.71 | -0.74 | 97 | 3.46 | 0.33 | 97 | 0.47 | 0.37 |
| NQ=F | PCE | event day close to close | long | 1d (prior close to close) | 197 | 2.68 | 0.3 | -1.53 | -0.17 | 7.17 | -1.28 | -0.12 | 98 | -0.28 | -0.02 | 99 | 0.47 | 0.56 |
| SPY | ALL830 | pre run up days -5..-1 | short | 5d | 645 | -30.6 | -3.3 | -1.71 | -0.18 | -29.43 | -7.99 | -0.7 | 322 | 4.65 | 0.32 | 323 | 0.46 | 0.05 |
| ES=F | NFP | post drift +1..+5 x event day sign | fade | 5d | 194 | -0.82 | -0.05 | -3.7 | -0.19 | 5.17 | -9.74 | -0.42 | 97 | 2.68 | 0.09 | 97 | 0.46 | 0.49 |
| SPY | CPI | open gap sign x open to close | continuation | intraday | 198 | -1.4 | -0.25 | -1.18 | -0.2 | -0.35 | 6.56 | 1.02 | 99 | -9.61 | -1.0 | 99 | 0.46 | 0.45 |
| SPY | NFP | open gap sign x open to close | fade | intraday | 194 | -2.9 | -0.48 | -1.42 | -0.21 | 0.35 | 4.55 | 0.53 | 97 | -7.2 | -0.67 | 97 | 0.46 | 0.41 |
| SPY | ALL | event day close to close | short | 1d (prior close to close) | 762 | -6.69 | -1.69 | -1.06 | -0.22 | -6.09 | -3.86 | -0.67 | 381 | 1.42 | 0.19 | 381 | 0.46 | 0.2 |
| QQQ | CPI | event day open to close | long | intraday | 198 | 0.17 | 0.02 | -1.79 | -0.24 | 3.56 | -1.33 | -0.17 | 99 | -2.23 | -0.18 | 99 | 0.45 | 0.5 |
| NQ=F | CPI | pre run up days -5..-1 | long | 5d | 198 | 33.47 | 1.73 | -4.5 | -0.25 | 36.32 | 5.97 | 0.27 | 99 | -14.83 | -0.5 | 99 | 0.45 | 0.81 |
| SPY | ALL830 | pre run up days -5..-1 | long | 5d | 645 | 26.6 | 2.87 | -2.29 | -0.25 | 29.43 | 3.99 | 0.35 | 322 | -8.65 | -0.59 | 323 | 0.45 | 0.92 |
| SPY | FOMC | event day close to close | long | 1d (prior close to close) | 134 | 5.8 | 0.56 | -2.9 | -0.26 | 6.09 | 9.7 | 0.69 | 67 | -16.47 | -0.93 | 67 | 0.45 | 0.61 |
| NQ=F | PCE | event day close to close | short | 1d (prior close to close) | 197 | -6.68 | -0.74 | -2.47 | -0.27 | -7.17 | -2.72 | -0.25 | 98 | -3.72 | -0.24 | 99 | 0.45 | 0.36 |
| ES=F | ALL830 | event day close to close | short | 1d (prior close to close) | 646 | -5.93 | -1.41 | -1.39 | -0.29 | -5.42 | -1.65 | -0.28 | 323 | -1.79 | -0.23 | 323 | 0.44 | 0.24 |
| QQQ | CPI | event day open to close | short | intraday | 198 | -4.17 | -0.6 | -2.21 | -0.3 | -3.56 | -2.67 | -0.33 | 99 | -1.77 | -0.14 | 99 | 0.44 | 0.38 |
| SPY | NFP | post drift +1..+5 x event day sign | continuation | 5d | 194 | -4.41 | -0.27 | -5.64 | -0.3 | -3.41 | 4.01 | 0.18 | 97 | -15.25 | -0.5 | 97 | 0.44 | 0.45 |
| SPY | CPI | overnight prior close to open | long | overnight | 198 | 2.27 | 0.43 | -1.64 | -0.3 | 3.19 | -5.81 | -1.08 | 99 | 2.4 | 0.25 | 99 | 0.44 | 0.58 |
| NQ=F | FOMC | post drift +1..+20 x event day sign | continuation | 20d | 133 | -19.5 | -0.44 | -13.73 | -0.3 | 12.36 | -83.15 | -1.69 | 67 | 55.52 | 0.72 | 66 | 0.44 | 0.41 |
| SPY | FOMC | post drift +1..+5 x event day sign | continuation | 5d | 134 | -21.71 | -1.18 | -6.35 | -0.32 | -3.41 | -0.85 | -0.04 | 67 | -11.36 | -0.35 | 67 | 0.44 | 0.28 |
| SPY | ALL830 | event day close to close | short | 1d (prior close to close) | 646 | -6.82 | -1.6 | -1.66 | -0.34 | -6.09 | -1.63 | -0.27 | 323 | -2.18 | -0.28 | 323 | 0.43 | 0.21 |
| ES=F | ALL830 | pre run up days -5..-1 | short | 5d | 645 | -27.87 | -3.0 | -3.11 | -0.34 | -25.44 | -8.97 | -0.77 | 322 | 2.84 | 0.2 | 323 | 0.43 | 0.07 |
| QQQ | PCE | event day close to close | short | 1d (prior close to close) | 197 | -8.24 | -0.92 | -3.32 | -0.35 | -7.74 | -3.22 | -0.29 | 98 | -4.7 | -0.31 | 99 | 0.43 | 0.32 |
| NQ=F | CPI | post drift +1..+20 x event day sign | fade | 20d | 197 | -20.51 | -0.57 | -13.16 | -0.36 | -12.36 | 0.34 | 0.01 | 99 | -24.44 | -0.41 | 98 | 0.43 | 0.39 |
| QQQ | ALL | post drift +1..+20 x event day sign | continuation | 20d | 759 | 3.04 | 0.15 | -8.05 | -0.36 | 11.68 | -28.05 | -1.23 | 381 | 10.16 | 0.26 | 378 | 0.43 | 0.53 |
| ES=F | FOMC | event day close to close | long | 1d (prior close to close) | 134 | 3.25 | 0.31 | -4.12 | -0.36 | 5.42 | 7.4 | 0.52 | 67 | -16.6 | -0.94 | 67 | 0.43 | 0.56 |
| SPY | CPI | pre run up days -5..-1 | short | 5d | 198 | -35.44 | -2.34 | -5.41 | -0.37 | -29.43 | -9.58 | -0.5 | 99 | -1.71 | -0.08 | 99 | 0.43 | 0.12 |
| SPY | NFP | open gap sign x open to close | continuation | intraday | 194 | -1.1 | -0.18 | -2.58 | -0.37 | -0.35 | -8.55 | -1.0 | 97 | 3.2 | 0.3 | 97 | 0.43 | 0.46 |
| NQ=F | ALL | post drift +1..+20 x event day sign | fade | 20d | 759 | -14.77 | -0.75 | -7.95 | -0.38 | -12.36 | 9.77 | 0.42 | 381 | -22.16 | -0.64 | 378 | 0.42 | 0.35 |
| QQQ | CPI | pre run up days -5..-1 | long | 5d | 198 | 34.11 | 1.77 | -7.24 | -0.39 | 39.79 | 6.19 | 0.28 | 99 | -20.85 | -0.69 | 99 | 0.42 | 0.81 |
| NQ=F | GDP | post drift +1..+20 x event day sign | continuation | 20d | 67 | -22.19 | -0.34 | -25.38 | -0.39 | 12.36 | -47.96 | -0.56 | 33 | -28.4 | -0.29 | 34 | 0.42 | 0.43 |
| QQQ | FOMC | post drift +1..+5 x event day sign | fade | 5d | 134 | 3.68 | 0.15 | -10.53 | -0.41 | 5.37 | -11.93 | -0.44 | 67 | -7.83 | -0.17 | 67 | 0.42 | 0.53 |
| ES=F | FOMC | post drift +1..+5 x event day sign | continuation | 5d | 134 | -25.98 | -1.4 | -8.12 | -0.41 | -5.17 | -14.04 | -0.6 | 67 | -1.14 | -0.04 | 67 | 0.42 | 0.24 |
| NQ=F | PCE | post drift +1..+20 x event day sign | continuation | 20d | 197 | -10.13 | -0.27 | -17.09 | -0.42 | 12.36 | -36.73 | -0.74 | 98 | -2.52 | -0.04 | 99 | 0.42 | 0.45 |
| SPY | PCE | overnight prior close to open | long | overnight | 197 | 0.79 | 0.18 | -1.94 | -0.43 | 3.19 | 0.22 | 0.04 | 98 | -4.89 | -0.71 | 99 | 0.41 | 0.54 |
| SPY | CPI | overnight prior close to open | short | overnight | 198 | -6.27 | -1.18 | -2.36 | -0.44 | -3.19 | 1.81 | 0.34 | 99 | -6.4 | -0.68 | 99 | 0.41 | 0.28 |
| QQQ | NFP | overnight prior close to open | long | overnight | 194 | 0.09 | 0.02 | -2.92 | -0.44 | 4.18 | 1.71 | 0.22 | 97 | -7.46 | -0.7 | 97 | 0.41 | 0.5 |
| ES=F | FOMC | pre run up days -5..-1 | long | 5d | 134 | 17.12 | 0.8 | -10.19 | -0.45 | 25.44 | -22.8 | -0.77 | 67 | 2.8 | 0.08 | 67 | 0.41 | 0.66 |
| SPY | NFP | event day close to close | long | 1d (prior close to close) | 194 | 1.83 | 0.22 | -4.12 | -0.45 | 6.09 | -2.34 | -0.21 | 97 | -5.76 | -0.41 | 97 | 0.41 | 0.54 |
| SPY | PCE | event day close to close | long | 1d (prior close to close) | 197 | 1.95 | 0.26 | -3.57 | -0.46 | 6.09 | -1.83 | -0.18 | 98 | -4.53 | -0.38 | 99 | 0.41 | 0.55 |
| SPY | PCE | overnight prior close to open | short | overnight | 197 | -4.79 | -1.11 | -2.06 | -0.46 | -3.19 | -4.22 | -0.72 | 98 | 0.89 | 0.13 | 99 | 0.41 | 0.29 |
| NQ=F | ALL830 | pre run up days -5..-1 | long | 5d | 645 | 31.19 | 2.71 | -5.16 | -0.46 | 36.32 | 4.29 | 0.31 | 322 | -15.01 | -0.85 | 323 | 0.41 | 0.91 |
| QQQ | NFP | post drift +1..+5 x event day sign | fade | 5d | 194 | -7.14 | -0.37 | -10.56 | -0.47 | 5.37 | -21.91 | -0.83 | 97 | 1.3 | 0.04 | 97 | 0.41 | 0.43 |
| QQQ | FOMC | event day open to close | long | intraday | 134 | -1.45 | -0.14 | -5.14 | -0.48 | 3.56 | -4.22 | -0.35 | 67 | -6.96 | -0.38 | 67 | 0.41 | 0.47 |
| SPY | ALL830 | event day close to close | long | 1d (prior close to close) | 646 | 2.82 | 0.66 | -2.34 | -0.48 | 6.09 | -2.37 | -0.39 | 323 | -1.82 | -0.24 | 323 | 0.41 | 0.63 |
| SPY | CPI | open gap sign x open to close | fade | intraday | 198 | -2.6 | -0.46 | -2.82 | -0.49 | 0.35 | -10.56 | -1.65 | 99 | 5.61 | 0.58 | 99 | 0.4 | 0.41 |
| ES=F | ALL | pre run up days -5..-1 | long | 5d | 761 | 21.14 | 2.32 | -4.3 | -0.5 | 25.44 | 0.2 | 0.02 | 380 | -8.92 | -0.7 | 381 | 0.4 | 0.88 |
| NQ=F | NFP | post drift +1..+5 x event day sign | fade | 5d | 194 | -7.62 | -0.4 | -11.79 | -0.53 | 4.85 | -19.03 | -0.71 | 97 | -3.46 | -0.1 | 97 | 0.4 | 0.42 |
| ES=F | ALL830 | event day close to close | long | 1d (prior close to close) | 646 | 1.93 | 0.46 | -2.61 | -0.54 | 5.42 | -2.35 | -0.39 | 323 | -2.21 | -0.28 | 323 | 0.39 | 0.59 |
| ES=F | CPI | pre run up days -5..-1 | short | 5d | 198 | -34.09 | -2.23 | -8.07 | -0.55 | -25.44 | -9.89 | -0.51 | 99 | -7.07 | -0.31 | 99 | 0.39 | 0.13 |
| SPY | FOMC | pre run up days -5..-1 | long | 5d | 134 | 18.83 | 0.88 | -12.66 | -0.56 | 29.43 | -26.02 | -0.89 | 67 | 0.95 | 0.03 | 67 | 0.39 | 0.67 |
| SPY | ALL830 | post drift +1..+5 x event day sign | continuation | 5d | 646 | -7.82 | -0.87 | -5.95 | -0.57 | -3.41 | -11.43 | -0.85 | 323 | -1.51 | -0.09 | 323 | 0.39 | 0.33 |
| ES=F | PCE | event day close to close | long | 1d (prior close to close) | 197 | 0.31 | 0.04 | -4.57 | -0.59 | 5.42 | -2.09 | -0.2 | 98 | -5.82 | -0.49 | 99 | 0.38 | 0.51 |
| QQQ | PCE | event day open to close | long | intraday | 197 | -2.7 | -0.36 | -4.53 | -0.59 | 3.56 | -4.55 | -0.57 | 98 | -2.63 | -0.19 | 99 | 0.38 | 0.43 |
| ES=F | CPI | event day close to close | long | 1d (prior close to close) | 198 | 0.96 | 0.12 | -4.93 | -0.59 | 5.42 | -3.85 | -0.41 | 99 | -6.33 | -0.46 | 99 | 0.38 | 0.52 |
| ES=F | NFP | event day close to close | long | 1d (prior close to close) | 194 | 0.26 | 0.03 | -5.34 | -0.59 | 5.42 | -5.68 | -0.52 | 97 | -4.92 | -0.35 | 97 | 0.38 | 0.51 |
| QQQ | ALL830 | post drift +1..+20 x event day sign | fade | 20d | 644 | -27.25 | -1.27 | -14.73 | -0.6 | -11.68 | 0.49 | 0.02 | 323 | -27.89 | -0.66 | 321 | 0.38 | 0.26 |
| SPY | PCE | event day open to close | long | intraday | 197 | -0.87 | -0.14 | -3.65 | -0.6 | 2.92 | -4.24 | -0.63 | 98 | -1.53 | -0.15 | 99 | 0.38 | 0.47 |
| QQQ | GDP | post drift +1..+20 x event day sign | continuation | 20d | 67 | -32.01 | -0.49 | -39.85 | -0.6 | 11.68 | -29.67 | -0.35 | 33 | -72.3 | -0.72 | 34 | 0.38 | 0.4 |
| ES=F | ALL830 | post drift +1..+20 x event day sign | continuation | 20d | 644 | -7.79 | -0.47 | -10.76 | -0.61 | 1.92 | -34.47 | -1.6 | 323 | 11.41 | 0.4 | 321 | 0.38 | 0.41 |
| QQQ | CPI | post drift +1..+20 x event day sign | fade | 20d | 197 | -30.04 | -0.84 | -23.27 | -0.62 | -11.68 | 3.27 | 0.08 | 99 | -47.36 | -0.76 | 98 | 0.38 | 0.34 |
| SPY | ALL | event day close to close | long | 1d (prior close to close) | 762 | 2.69 | 0.68 | -2.94 | -0.62 | 6.09 | -0.14 | -0.02 | 381 | -5.42 | -0.71 | 381 | 0.38 | 0.63 |
| QQQ | ALL830 | pre run up days -5..-1 | long | 5d | 645 | 32.96 | 2.87 | -7.15 | -0.62 | 39.79 | 3.72 | 0.27 | 322 | -18.41 | -0.99 | 323 | 0.38 | 0.92 |
| ES=F | CPI | post drift +1..+20 x event day sign | fade | 20d | 197 | -19.39 | -0.7 | -18.18 | -0.63 | -1.92 | 9.71 | 0.29 | 99 | -47.27 | -0.96 | 98 | 0.38 | 0.36 |
| NQ=F | FOMC | pre run up days -5..-1 | long | 5d | 134 | 23.47 | 0.93 | -17.26 | -0.64 | 36.32 | -20.7 | -0.6 | 67 | -14.43 | -0.35 | 67 | 0.37 | 0.68 |
| NQ=F | NFP | event day close to close | long | 1d (prior close to close) | 194 | -5.57 | -0.55 | -7.26 | -0.65 | 7.17 | -5.84 | -0.45 | 97 | -8.75 | -0.48 | 97 | 0.37 | 0.39 |
| SPY | ALL830 | post drift +1..+20 x event day sign | continuation | 20d | 644 | -4.6 | -0.26 | -12.6 | -0.65 | 6.9 | -37.06 | -1.53 | 323 | 9.47 | 0.31 | 321 | 0.37 | 0.45 |
| ES=F | PCE | pre run up days -5..-1 | long | 5d | 197 | 12.25 | 0.74 | -10.46 | -0.65 | 25.44 | -1.48 | -0.08 | 98 | -18.95 | -0.7 | 99 | 0.37 | 0.64 |
| QQQ | NFP | event day close to close | long | 1d (prior close to close) | 194 | -4.76 | -0.46 | -7.43 | -0.65 | 7.74 | -3.75 | -0.28 | 97 | -11.11 | -0.6 | 97 | 0.37 | 0.41 |
| SPY | ALL | pre run up days -5..-1 | long | 5d | 761 | 23.78 | 2.58 | -5.77 | -0.66 | 29.43 | -1.31 | -0.11 | 380 | -10.39 | -0.79 | 381 | 0.37 | 0.9 |
| NQ=F | GDP | post drift +1..+5 x event day sign | fade | 5d | 67 | -28.29 | -0.77 | -25.17 | -0.69 | 4.85 | 13.49 | 0.26 | 33 | -47.22 | -0.93 | 34 | 0.37 | 0.35 |
| QQQ | CPI | event day close to close | short | 1d (prior close to close) | 198 | -13.92 | -1.43 | -7.01 | -0.69 | -7.74 | -0.85 | -0.08 | 99 | -12.72 | -0.72 | 99 | 0.37 | 0.24 |
| ES=F | ALL830 | post drift +1..+5 x event day sign | continuation | 5d | 646 | -10.24 | -1.22 | -7.03 | -0.7 | -5.17 | -12.56 | -0.95 | 323 | -2.07 | -0.14 | 323 | 0.36 | 0.27 |
| SPY | CPI | post drift +1..+5 x event day sign | fade | 5d | 198 | -9.12 | -0.59 | -11.32 | -0.71 | 3.41 | 7.68 | 0.37 | 99 | -31.34 | -1.3 | 99 | 0.36 | 0.38 |
| SPY | CPI | event day close to close | long | 1d (prior close to close) | 198 | 0.35 | 0.04 | -6.12 | -0.72 | 6.09 | -6.83 | -0.72 | 99 | -5.5 | -0.39 | 99 | 0.36 | 0.51 |
| SPY | NFP | overnight prior close to open | short | overnight | 194 | -7.46 | -1.44 | -4.16 | -0.72 | -3.19 | -6.05 | -0.82 | 97 | -2.47 | -0.28 | 97 | 0.36 | 0.24 |
| QQQ | NFP | event day open to close | long | intraday | 194 | -6.92 | -0.87 | -6.58 | -0.72 | 3.56 | -7.45 | -0.7 | 97 | -5.78 | -0.39 | 97 | 0.36 | 0.33 |
| SPY | NFP | post drift +1..+20 x event day sign | fade | 20d | 193 | -37.24 | -1.15 | -26.66 | -0.73 | -6.9 | -16.81 | -0.38 | 97 | -35.9 | -0.61 | 96 | 0.36 | 0.28 |
| SPY | PCE | pre run up days -5..-1 | long | 5d | 197 | 15.22 | 0.93 | -11.57 | -0.73 | 29.43 | -2.13 | -0.12 | 98 | -20.19 | -0.74 | 99 | 0.36 | 0.68 |
| ES=F | GDP | post drift +1..+5 x event day sign | continuation | 5d | 67 | -17.93 | -0.62 | -21.33 | -0.73 | -5.17 | -35.36 | -0.82 | 33 | -15.85 | -0.41 | 34 | 0.36 | 0.38 |
| ES=F | ALL | event day close to close | long | 1d (prior close to close) | 762 | 1.56 | 0.4 | -3.36 | -0.75 | 5.42 | -0.62 | -0.11 | 381 | -5.68 | -0.79 | 381 | 0.35 | 0.58 |
| NQ=F | CPI | event day close to close | short | 1d (prior close to close) | 198 | -13.76 | -1.41 | -7.57 | -0.75 | -7.17 | -2.17 | -0.2 | 99 | -12.29 | -0.72 | 99 | 0.35 | 0.24 |
| QQQ | GDP | post drift +1..+5 x event day sign | fade | 5d | 67 | -32.64 | -0.89 | -27.78 | -0.75 | 5.37 | 0.18 | 0.0 | 33 | -45.03 | -0.86 | 34 | 0.35 | 0.33 |
| SPY | GDP | post drift +1..+5 x event day sign | continuation | 5d | 67 | -17.21 | -0.59 | -21.92 | -0.75 | -3.41 | -33.02 | -0.77 | 33 | -16.81 | -0.43 | 34 | 0.35 | 0.38 |
| NQ=F | ALL830 | post drift +1..+20 x event day sign | fade | 20d | 644 | -26.03 | -1.26 | -17.21 | -0.75 | -12.36 | -7.54 | -0.28 | 323 | -23.04 | -0.61 | 321 | 0.35 | 0.26 |
| ES=F | GDP | pre run up days -5..-1 | long | 5d | 67 | 3.26 | 0.12 | -20.51 | -0.76 | 25.44 | 11.38 | 0.36 | 33 | -47.78 | -1.11 | 34 | 0.35 | 0.52 |
| NQ=F | FOMC | post drift +1..+5 x event day sign | fade | 5d | 134 | -6.27 | -0.25 | -19.98 | -0.77 | 4.85 | -24.52 | -0.9 | 67 | -13.67 | -0.31 | 67 | 0.35 | 0.45 |
| ES=F | NFP | pre run up days -5..-1 | short | 5d | 193 | -38.3 | -2.54 | -13.47 | -0.78 | -25.44 | -17.3 | -0.7 | 96 | -10.13 | -0.41 | 97 | 0.35 | 0.1 |
| SPY | ALL | post drift +1..+5 x event day sign | continuation | 5d | 762 | -10.73 | -1.33 | -7.29 | -0.78 | -3.41 | -9.46 | -0.8 | 381 | -5.67 | -0.39 | 381 | 0.35 | 0.25 |
| SPY | NFP | pre run up days -5..-1 | short | 5d | 193 | -43.07 | -2.85 | -13.79 | -0.79 | -29.43 | -14.39 | -0.59 | 96 | -13.49 | -0.54 | 97 | 0.35 | 0.08 |
| SPY | FOMC | event day open to close | long | intraday | 134 | -3.95 | -0.47 | -7.2 | -0.79 | 2.92 | 4.18 | 0.35 | 67 | -19.83 | -1.45 | 67 | 0.35 | 0.41 |
| QQQ | CPI | open gap sign x open to close | fade | intraday | 198 | -5.37 | -0.77 | -5.78 | -0.8 | 0.27 | -11.44 | -1.46 | 99 | 1.55 | 0.13 | 99 | 0.34 | 0.35 |
| QQQ | PCE | post drift +1..+20 x event day sign | continuation | 20d | 197 | -20.62 | -0.54 | -32.61 | -0.8 | 11.68 | -44.3 | -0.89 | 98 | -23.08 | -0.35 | 99 | 0.34 | 0.39 |
| QQQ | FOMC | pre run up days -5..-1 | long | 5d | 134 | 23.0 | 0.92 | -21.19 | -0.8 | 39.79 | -24.8 | -0.74 | 67 | -18.23 | -0.44 | 67 | 0.34 | 0.68 |
| NQ=F | ALL | pre run up days -5..-1 | long | 5d | 761 | 28.43 | 2.53 | -8.61 | -0.81 | 36.32 | 1.11 | 0.08 | 380 | -18.79 | -1.15 | 381 | 0.34 | 0.9 |
| QQQ | ALL830 | event day open to close | long | intraday | 646 | -2.94 | -0.73 | -3.89 | -0.83 | 3.56 | -4.15 | -0.82 | 323 | -2.97 | -0.37 | 323 | 0.34 | 0.36 |
| QQQ | PCE | post drift +1..+5 x event day sign | continuation | 5d | 197 | -21.45 | -1.09 | -17.77 | -0.86 | -5.37 | -11.77 | -0.47 | 98 | -24.09 | -0.74 | 99 | 0.33 | 0.29 |
| QQQ | ALL830 | event day close to close | short | 1d (prior close to close) | 646 | -8.75 | -1.66 | -5.15 | -0.86 | -7.74 | -3.02 | -0.44 | 323 | -7.65 | -0.77 | 323 | 0.33 | 0.2 |
| QQQ | GDP | event day open to close | short | intraday | 67 | -11.66 | -0.86 | -11.89 | -0.88 | -3.56 | -2.54 | -0.14 | 33 | -19.83 | -1.0 | 34 | 0.33 | 0.33 |
| NQ=F | ALL830 | event day close to close | short | 1d (prior close to close) | 646 | -8.03 | -1.54 | -5.26 | -0.88 | -7.17 | -3.04 | -0.45 | 323 | -7.88 | -0.78 | 323 | 0.33 | 0.22 |
| QQQ | ALL | post drift +1..+5 x event day sign | fade | 5d | 762 | -4.46 | -0.46 | -10.13 | -0.88 | 5.37 | -6.35 | -0.45 | 381 | -12.94 | -0.71 | 381 | 0.33 | 0.41 |
| NQ=F | ALL830 | post drift +1..+5 x event day sign | fade | 5d | 646 | -6.04 | -0.6 | -10.92 | -0.89 | 4.85 | -7.18 | -0.45 | 323 | -12.48 | -0.67 | 323 | 0.33 | 0.38 |
| SPY | NFP | event day open to close | long | intraday | 194 | -3.66 | -0.6 | -6.27 | -0.9 | 2.92 | -6.38 | -0.74 | 97 | -6.24 | -0.57 | 97 | 0.33 | 0.38 |
| SPY | FOMC | overnight prior close to open | short | overnight | 134 | -11.79 | -1.78 | -6.36 | -0.91 | -3.19 | -7.53 | -1.03 | 67 | -5.48 | -0.45 | 67 | 0.33 | 0.19 |
| NQ=F | PCE | pre run up days -5..-1 | long | 5d | 197 | 14.58 | 0.74 | -17.52 | -0.91 | 36.32 | -6.16 | -0.28 | 98 | -28.76 | -0.88 | 99 | 0.32 | 0.64 |
| SPY | GDP | pre run up days -5..-1 | long | 5d | 67 | 3.39 | 0.13 | -24.37 | -0.91 | 29.43 | 5.91 | 0.18 | 33 | -50.92 | -1.19 | 34 | 0.32 | 0.53 |
| SPY | PCE | post drift +1..+20 x event day sign | continuation | 20d | 197 | -23.88 | -0.77 | -29.1 | -0.91 | 6.9 | -56.89 | -1.4 | 98 | -8.67 | -0.18 | 99 | 0.32 | 0.35 |
| QQQ | FOMC | event day close to close | short | 1d (prior close to close) | 134 | -22.62 | -1.89 | -11.86 | -0.92 | -7.74 | -11.62 | -0.81 | 67 | -11.3 | -0.52 | 67 | 0.32 | 0.17 |
| QQQ | ALL830 | post drift +1..+5 x event day sign | fade | 5d | 646 | -7.03 | -0.68 | -11.43 | -0.92 | 5.37 | -7.0 | -0.44 | 323 | -14.66 | -0.77 | 323 | 0.32 | 0.37 |
| NQ=F | FOMC | event day close to close | short | 1d (prior close to close) | 134 | -21.27 | -1.75 | -12.03 | -0.92 | -7.17 | -8.99 | -0.62 | 67 | -14.39 | -0.66 | 67 | 0.32 | 0.19 |
| NQ=F | GDP | pre run up days -5..-1 | long | 5d | 67 | 4.26 | 0.13 | -31.28 | -0.92 | 36.32 | 12.58 | 0.3 | 33 | -70.98 | -1.34 | 34 | 0.32 | 0.53 |
| ES=F | ALL | post drift +1..+5 x event day sign | continuation | 5d | 762 | -13.45 | -1.78 | -8.59 | -0.94 | -5.17 | -13.55 | -1.14 | 381 | -3.64 | -0.27 | 381 | 0.32 | 0.19 |
| NQ=F | NFP | pre run up days -5..-1 | short | 5d | 193 | -57.08 | -2.96 | -20.9 | -0.95 | -36.32 | -21.22 | -0.73 | 96 | -20.99 | -0.64 | 97 | 0.32 | 0.07 |
| QQQ | ALL | event day close to close | short | 1d (prior close to close) | 762 | -9.99 | -2.07 | -5.37 | -0.96 | -7.74 | -4.89 | -0.77 | 381 | -6.05 | -0.64 | 381 | 0.32 | 0.15 |
| NQ=F | PCE | post drift +1..+5 x event day sign | continuation | 5d | 197 | -24.89 | -1.26 | -19.84 | -0.96 | -4.85 | -17.44 | -0.68 | 98 | -23.67 | -0.73 | 99 | 0.32 | 0.26 |
| QQQ | NFP | pre run up days -5..-1 | short | 5d | 193 | -61.64 | -3.23 | -21.22 | -0.97 | -39.79 | -20.23 | -0.7 | 96 | -22.5 | -0.68 | 97 | 0.31 | 0.05 |
| QQQ | ALL | pre run up days -5..-1 | long | 5d | 761 | 29.88 | 2.63 | -10.85 | -0.98 | 39.79 | -0.28 | -0.02 | 380 | -21.95 | -1.27 | 381 | 0.31 | 0.91 |
| NQ=F | ALL | event day close to close | short | 1d (prior close to close) | 762 | -9.11 | -1.92 | -5.41 | -0.99 | -7.17 | -4.27 | -0.71 | 381 | -6.75 | -0.72 | 381 | 0.31 | 0.17 |
| ES=F | NFP | post drift +1..+20 x event day sign | fade | 20d | 193 | -36.73 | -1.14 | -34.59 | -1.0 | -1.92 | -14.24 | -0.34 | 97 | -53.36 | -0.97 | 96 | 0.31 | 0.28 |
| QQQ | CPI | overnight prior close to open | short | overnight | 198 | -11.72 | -1.79 | -6.77 | -1.02 | -4.18 | -0.1 | -0.02 | 99 | -13.0 | -1.09 | 99 | 0.31 | 0.18 |
| SPY | GDP | open gap sign x open to close | continuation | intraday | 67 | -10.09 | -1.04 | -10.06 | -1.03 | -0.35 | -20.84 | -1.49 | 33 | -0.6 | -0.04 | 34 | 0.3 | 0.3 |
| SPY | GDP | overnight prior close to open | short | overnight | 67 | -11.26 | -1.37 | -8.67 | -1.03 | -3.19 | -2.43 | -0.22 | 33 | -16.93 | -1.32 | 34 | 0.3 | 0.25 |
| QQQ | GDP | open gap sign x open to close | continuation | intraday | 67 | -15.75 | -1.17 | -14.08 | -1.03 | -0.27 | -12.74 | -0.7 | 33 | -17.58 | -0.88 | 34 | 0.3 | 0.28 |
| QQQ | PCE | pre run up days -5..-1 | long | 5d | 197 | 15.97 | 0.82 | -19.9 | -1.03 | 39.79 | -7.83 | -0.36 | 98 | -31.54 | -0.96 | 99 | 0.3 | 0.66 |
| SPY | PCE | post drift +1..+5 x event day sign | continuation | 5d | 197 | -20.7 | -1.24 | -18.24 | -1.04 | -3.41 | -18.17 | -0.79 | 98 | -20.53 | -0.79 | 99 | 0.3 | 0.27 |
| QQQ | PCE | open gap sign x open to close | fade | intraday | 197 | -6.94 | -0.92 | -8.25 | -1.05 | 0.27 | -16.2 | -2.03 | 98 | -2.33 | -0.17 | 99 | 0.3 | 0.32 |
| NQ=F | ALL | post drift +1..+5 x event day sign | fade | 5d | 762 | -5.76 | -0.61 | -12.03 | -1.07 | 4.85 | -8.95 | -0.65 | 381 | -13.56 | -0.76 | 381 | 0.3 | 0.38 |
| QQQ | ALL | event day open to close | long | intraday | 762 | -3.34 | -0.88 | -4.73 | -1.07 | 3.56 | -4.21 | -0.9 | 381 | -4.76 | -0.62 | 381 | 0.3 | 0.33 |
| QQQ | GDP | pre run up days -5..-1 | long | 5d | 67 | 2.41 | 0.07 | -36.6 | -1.08 | 39.79 | 8.98 | 0.21 | 33 | -78.63 | -1.49 | 34 | 0.3 | 0.51 |
| SPY | CPI | event day open to close | long | intraday | 198 | -3.98 | -0.71 | -6.52 | -1.09 | 2.92 | -3.09 | -0.46 | 99 | -9.91 | -1.0 | 99 | 0.29 | 0.36 |
| QQQ | PCE | overnight prior close to open | short | overnight | 197 | -8.97 | -1.76 | -5.87 | -1.09 | -4.18 | -5.65 | -0.93 | 98 | -5.48 | -0.6 | 99 | 0.29 | 0.19 |
| ES=F | CPI | post drift +1..+5 x event day sign | fade | 5d | 198 | -15.75 | -1.03 | -19.46 | -1.22 | 5.17 | -4.08 | -0.2 | 99 | -35.53 | -1.47 | 99 | 0.27 | 0.3 |
| SPY | ALL830 | event day open to close | long | intraday | 646 | -2.2 | -0.7 | -4.73 | -1.29 | 2.92 | -3.7 | -0.89 | 323 | -5.22 | -0.86 | 323 | 0.26 | 0.36 |
| ES=F | ALL | post drift +1..+20 x event day sign | continuation | 20d | 759 | -20.86 | -1.33 | -22.49 | -1.33 | 1.92 | -56.33 | -2.98 | 381 | 10.78 | 0.38 | 378 | 0.25 | 0.25 |
| SPY | GDP | event day open to close | short | intraday | 67 | -15.14 | -1.57 | -13.24 | -1.36 | -2.92 | -2.94 | -0.21 | 33 | -22.63 | -1.75 | 34 | 0.25 | 0.22 |
| QQQ | ALL830 | open gap sign x open to close | fade | intraday | 646 | -6.27 | -1.51 | -6.5 | -1.38 | 0.27 | -8.4 | -1.52 | 323 | -5.1 | -0.67 | 323 | 0.25 | 0.23 |
| ES=F | PCE | post drift +1..+20 x event day sign | continuation | 20d | 197 | -44.9 | -1.38 | -46.49 | -1.38 | 1.92 | -84.66 | -1.91 | 98 | -10.83 | -0.21 | 99 | 0.25 | 0.24 |
| SPY | ALL | post drift +1..+20 x event day sign | continuation | 20d | 759 | -17.9 | -1.14 | -24.28 | -1.4 | 6.9 | -54.96 | -2.62 | 381 | 5.3 | 0.19 | 378 | 0.24 | 0.28 |
| QQQ | NFP | open gap sign x open to close | fade | intraday | 194 | -12.64 | -1.59 | -12.89 | -1.42 | 0.27 | -2.56 | -0.24 | 97 | -22.91 | -1.57 | 97 | 0.24 | 0.21 |
| QQQ | GDP | overnight prior close to open | short | overnight | 67 | -19.68 | -1.73 | -16.46 | -1.43 | -4.18 | -10.74 | -0.89 | 33 | -23.22 | -1.18 | 34 | 0.24 | 0.19 |
| SPY | ALL830 | overnight prior close to open | short | overnight | 646 | -6.99 | -2.57 | -4.38 | -1.44 | -3.19 | -3.25 | -0.86 | 323 | -5.44 | -1.13 | 323 | 0.24 | 0.1 |
| ES=F | GDP | event day close to close | short | 1d (prior close to close) | 67 | -22.92 | -1.77 | -18.71 | -1.44 | -5.42 | -1.19 | -0.06 | 33 | -37.62 | -2.19 | 34 | 0.24 | 0.19 |
| ES=F | FOMC | post drift +1..+20 x event day sign | continuation | 20d | 133 | -70.92 | -2.05 | -55.62 | -1.46 | 1.92 | -148.87 | -3.42 | 67 | 44.06 | 0.71 | 66 | 0.23 | 0.15 |
| SPY | ALL | overnight prior close to open | short | overnight | 762 | -7.42 | -2.92 | -4.41 | -1.48 | -3.19 | -4.24 | -1.22 | 381 | -4.49 | -0.91 | 381 | 0.23 | 0.07 |
| QQQ | CPI | post drift +1..+5 x event day sign | fade | 5d | 198 | -22.81 | -1.31 | -27.43 | -1.51 | 5.37 | -6.88 | -0.29 | 99 | -48.72 | -1.77 | 99 | 0.23 | 0.26 |
| SPY | ALL | event day open to close | long | intraday | 762 | -2.74 | -0.92 | -5.35 | -1.51 | 2.92 | -2.45 | -0.6 | 381 | -7.86 | -1.35 | 381 | 0.22 | 0.32 |
| QQQ | GDP | event day close to close | short | 1d (prior close to close) | 67 | -29.24 | -1.75 | -26.23 | -1.55 | -7.74 | -11.28 | -0.51 | 33 | -40.81 | -1.62 | 34 | 0.22 | 0.19 |
| SPY | GDP | event day close to close | short | 1d (prior close to close) | 67 | -24.4 | -1.94 | -19.87 | -1.56 | -6.09 | -3.39 | -0.18 | 33 | -37.47 | -2.18 | 34 | 0.22 | 0.17 |
| QQQ | FOMC | post drift +1..+20 x event day sign | continuation | 20d | 133 | -72.34 | -1.66 | -70.79 | -1.58 | 11.68 | -140.18 | -3.0 | 67 | 0.41 | 0.01 | 66 | 0.21 | 0.2 |
| NQ=F | CPI | post drift +1..+5 x event day sign | fade | 5d | 198 | -25.32 | -1.46 | -29.27 | -1.6 | 4.85 | -16.96 | -0.72 | 99 | -41.89 | -1.5 | 99 | 0.21 | 0.23 |
| NQ=F | GDP | event day close to close | short | 1d (prior close to close) | 67 | -29.9 | -1.74 | -27.45 | -1.6 | -7.17 | -11.93 | -0.51 | 33 | -42.55 | -1.67 | 34 | 0.21 | 0.19 |
| QQQ | NFP | post drift +1..+20 x event day sign | fade | 20d | 193 | -84.38 | -2.15 | -69.76 | -1.62 | -11.68 | -37.42 | -0.73 | 97 | -99.84 | -1.44 | 96 | 0.21 | 0.14 |
| SPY | ALL830 | open gap sign x open to close | fade | intraday | 646 | -5.87 | -1.84 | -5.87 | -1.64 | 0.35 | -8.29 | -1.92 | 323 | -3.53 | -0.62 | 323 | 0.21 | 0.18 |
| NQ=F | NFP | post drift +1..+20 x event day sign | fade | 20d | 193 | -84.52 | -2.16 | -73.55 | -1.81 | -12.36 | -55.69 | -1.1 | 97 | -88.94 | -1.4 | 96 | 0.18 | 0.14 |
| ES=F | GDP | post drift +1..+20 x event day sign | continuation | 20d | 67 | -88.3 | -1.7 | -94.3 | -1.83 | 1.92 | -92.45 | -1.32 | 33 | -113.11 | -1.51 | 34 | 0.18 | 0.2 |
| ES=F | PCE | post drift +1..+5 x event day sign | continuation | 5d | 197 | -36.71 | -2.21 | -32.59 | -1.87 | -5.17 | -34.76 | -1.49 | 98 | -30.63 | -1.2 | 99 | 0.17 | 0.13 |
| SPY | FOMC | post drift +1..+20 x event day sign | continuation | 20d | 133 | -80.16 | -2.32 | -69.85 | -1.88 | 6.9 | -160.9 | -3.83 | 67 | 28.5 | 0.46 | 66 | 0.17 | 0.12 |
| QQQ | ALL830 | overnight prior close to open | short | overnight | 646 | -9.68 | -3.01 | -7.04 | -1.92 | -4.18 | -5.11 | -1.27 | 323 | -8.67 | -1.41 | 323 | 0.17 | 0.07 |
| QQQ | FOMC | overnight prior close to open | short | overnight | 134 | -22.15 | -3.04 | -15.11 | -1.96 | -4.18 | -13.9 | -1.61 | 67 | -16.39 | -1.28 | 67 | 0.16 | 0.06 |
| SPY | GDP | post drift +1..+20 x event day sign | continuation | 20d | 67 | -90.63 | -1.74 | -101.88 | -1.96 | 6.9 | -105.13 | -1.49 | 33 | -113.73 | -1.47 | 34 | 0.16 | 0.19 |
| QQQ | ALL | overnight prior close to open | short | overnight | 762 | -11.34 | -3.83 | -8.13 | -2.34 | -4.18 | -7.05 | -1.86 | 381 | -8.89 | -1.5 | 381 | 0.12 | 0.03 |
| SPY | PCE | open gap sign x open to close | fade | intraday | 197 | -14.83 | -2.5 | -14.92 | -2.43 | 0.35 | -18.45 | -2.82 | 98 | -11.49 | -1.1 | 99 | 0.11 | 0.11 |

## e: 60m futures intraday tests
| tk | ev | test | dir | hold | n | net_abs | t_abs | net_exc | t_exc | plc | h1_exc | h1_t | h1_n | h2_exc | h2_t | h2_n | P_exc | P_abs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ES=F | GDP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 9 | 35.8 | 1.64 | 39.64 | 1.85 | -3.57 | 49.87 | 1.36 | 4 | 35.91 | 1.22 | 5 | 0.82 | 0.79 |
| ES=F | ALL830 | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 85 | 13.5 | 1.51 | 16.71 | 1.77 | -3.57 | 13.65 | 0.9 | 42 | 19.56 | 1.74 | 43 | 0.81 | 0.77 |
| ES=F | PCE | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 28 | 21.16 | 1.46 | 25.05 | 1.64 | -3.57 | 20.46 | 0.75 | 14 | 26.42 | 1.52 | 14 | 0.79 | 0.77 |
| ES=F | NFP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 25 | 27.28 | 1.18 | 34.04 | 1.4 | -3.57 | 38.73 | 1.06 | 12 | 21.18 | 0.69 | 13 | 0.76 | 0.72 |
| NQ=F | PCE | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 28 | 27.47 | 1.42 | 25.59 | 1.26 | 0.32 | 19.92 | 0.55 | 14 | 27.56 | 1.12 | 14 | 0.74 | 0.76 |
| NQ=F | ALL830 | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 85 | 16.94 | 1.35 | 16.17 | 1.18 | 0.32 | 15.92 | 0.72 | 42 | 18.32 | 1.1 | 43 | 0.72 | 0.75 |
| ES=F | ALL | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 102 | 5.92 | 0.71 | 9.62 | 1.04 | -3.57 | 8.86 | 0.58 | 51 | 9.07 | 0.81 | 51 | 0.7 | 0.64 |
| NQ=F | NFP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 25 | 33.79 | 1.06 | 33.76 | 0.99 | 0.32 | 38.56 | 0.94 | 12 | 15.7 | 0.32 | 13 | 0.69 | 0.7 |
| NQ=F | GDP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 9 | 28.97 | 0.81 | 31.77 | 0.92 | 0.32 | 82.14 | 1.52 | 4 | -0.08 | -0.0 | 5 | 0.68 | 0.66 |
| NQ=F | ALL | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 102 | 7.61 | 0.64 | 8.25 | 0.61 | 0.32 | 7.57 | 0.35 | 51 | 8.02 | 0.46 | 51 | 0.62 | 0.63 |
| NQ=F | CPI | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 28 | 4.37 | 0.26 | 2.02 | 0.12 | -0.32 | -10.03 | -0.3 | 14 | -8.59 | -0.83 | 14 | 0.52 | 0.55 |
| NQ=F | ALL | 14:00 bar sign x 15:00 to 16:00 | continuation | 1h | 102 | -1.56 | -0.34 | 0.1 | 0.02 | -3.14 | 7.64 | 1.09 | 51 | -7.86 | -1.2 | 51 | 0.5 | 0.43 |
| ES=F | FOMC | 14:00 bar sign x 15:00 to 16:00 | fade | 1h | 19 | 3.67 | 0.26 | -0.82 | -0.06 | 2.13 | -13.42 | -0.62 | 9 | 10.76 | 0.59 | 10 | 0.49 | 0.55 |
| ES=F | CPI | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 28 | -4.27 | -0.38 | -0.88 | -0.09 | -3.57 | 1.9 | 0.1 | 14 | 8.42 | 0.77 | 14 | 0.48 | 0.42 |
| NQ=F | FOMC | 14:00 bar sign x 15:00 to 16:00 | fade | 1h | 19 | 5.84 | 0.31 | -1.71 | -0.09 | 3.14 | -16.43 | -0.67 | 9 | 11.21 | 0.4 | 10 | 0.48 | 0.56 |
| NQ=F | FOMC | 14:00 bar sign x 15:00 to 16:00 | continuation | 1h | 19 | -9.84 | -0.52 | -2.29 | -0.12 | -3.14 | 12.43 | 0.51 | 9 | -15.21 | -0.54 | 10 | 0.48 | 0.4 |
| ES=F | FOMC | 14:00 bar sign x 15:00 to 16:00 | continuation | 1h | 19 | -7.67 | -0.54 | -3.18 | -0.22 | -2.13 | 9.42 | 0.44 | 9 | -14.76 | -0.8 | 10 | 0.46 | 0.39 |
| ES=F | ALL | 14:00 bar sign x 15:00 to 16:00 | fade | 1h | 102 | -0.47 | -0.13 | -1.14 | -0.3 | 2.13 | -7.53 | -1.27 | 51 | 5.38 | 1.14 | 51 | 0.44 | 0.47 |
| ES=F | CPI | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 28 | 0.27 | 0.02 | -3.12 | -0.31 | 3.57 | -5.9 | -0.31 | 14 | -12.42 | -1.13 | 14 | 0.44 | 0.5 |
| NQ=F | CPI | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | fade | about 7h intraday | 28 | -8.37 | -0.5 | -6.02 | -0.37 | 0.32 | 6.03 | 0.18 | 14 | 4.59 | 0.45 | 14 | 0.43 | 0.4 |
| ES=F | ALL | 14:00 bar sign x 15:00 to 16:00 | continuation | 1h | 102 | -3.53 | -0.95 | -2.86 | -0.76 | -2.13 | 3.53 | 0.59 | 51 | -9.38 | -1.98 | 51 | 0.35 | 0.32 |
| NQ=F | ALL | 14:00 bar sign x 15:00 to 16:00 | fade | 1h | 102 | -2.44 | -0.53 | -4.1 | -0.86 | 3.14 | -11.64 | -1.66 | 51 | 3.86 | 0.59 | 51 | 0.33 | 0.4 |
| NQ=F | ALL | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 102 | -11.61 | -0.98 | -12.25 | -0.91 | -0.32 | -11.57 | -0.54 | 51 | -12.02 | -0.69 | 51 | 0.32 | 0.31 |
| NQ=F | GDP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 9 | -32.97 | -0.92 | -35.77 | -1.04 | -0.32 | -86.14 | -1.59 | 4 | -3.92 | -0.09 | 5 | 0.3 | 0.32 |
| NQ=F | NFP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 25 | -37.79 | -1.19 | -37.76 | -1.11 | -0.32 | -42.56 | -1.04 | 12 | -19.7 | -0.4 | 13 | 0.29 | 0.28 |
| NQ=F | PCE | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 28 | -31.47 | -1.63 | -29.59 | -1.46 | -0.32 | -23.92 | -0.66 | 14 | -31.56 | -1.28 | 14 | 0.23 | 0.21 |
| ES=F | ALL | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 102 | -9.92 | -1.19 | -13.62 | -1.47 | 3.57 | -12.86 | -0.84 | 51 | -13.07 | -1.17 | 51 | 0.23 | 0.28 |
| NQ=F | ALL830 | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 85 | -20.94 | -1.67 | -20.17 | -1.48 | -0.32 | -19.92 | -0.9 | 42 | -22.32 | -1.34 | 43 | 0.23 | 0.2 |
| ES=F | NFP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 25 | -31.28 | -1.35 | -38.04 | -1.56 | 3.57 | -42.73 | -1.17 | 12 | -25.18 | -0.82 | 13 | 0.22 | 0.25 |
| ES=F | PCE | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 28 | -25.16 | -1.74 | -29.05 | -1.9 | 3.57 | -24.46 | -0.9 | 14 | -30.42 | -1.75 | 14 | 0.17 | 0.19 |
| ES=F | GDP | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 9 | -39.8 | -1.82 | -43.64 | -2.04 | 3.57 | -53.87 | -1.47 | 4 | -39.91 | -1.35 | 5 | 0.15 | 0.18 |
| ES=F | ALL830 | first hour (08:00 bar, incl 30m pre) sign x 09:00 to 16:00 | continuation | about 7h intraday | 85 | -17.5 | -1.96 | -20.71 | -2.19 | 3.57 | -17.65 | -1.16 | 42 | -23.56 | -2.09 | 43 | 0.14 | 0.16 |

## b: vol premium and VIX diagnostics (diff = event minus placebo, weekday adjusted; abs ret and range are fractions, VIX % change are fractions)
| tk | ev | metric | n | ev_mean | pl_mean | diff | t | h1 | h1t | h2 | h2t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ | FOMC | abs ret | 134 | 0.01 | 0.0089 | 0.0013 | 1.4044 | 0.0001 | 0.1527 | 0.0022 | 1.5161 |
| QQQ | FOMC | range (H-L)/prevC | 134 | 0.0169 | 0.0139 | 0.0029 | 2.9301 | 0.0015 | 1.4057 | 0.0043 | 2.5878 |
| QQQ | FOMC | VIX level going in vs 20d avg (log) | 133 | 0.0046 | -0.0095 | 0.0096 | 0.6519 | 0.0153 | 0.706 | 0.0039 | 0.194 |
| QQQ | FOMC | VIX % change event day | 134 | -0.0069 | 0.005 | -0.0054 | -0.5412 | -0.0239 | -2.3489 | 0.0145 | 0.8594 |
| QQQ | FOMC | VIX % change days -5..-1 | 134 | 0.0272 | 0.0104 | 0.0179 | 1.0868 | 0.0447 | 1.7597 | -0.0099 | -0.4826 |
| QQQ | FOMC | VIX % change day +1 | 134 | 0.0107 | 0.0009 | 0.0082 | 0.9549 | 0.0206 | 1.7831 | -0.0058 | -0.4564 |
| QQQ | CPI | abs ret | 198 | 0.0094 | 0.0089 | 0.0006 | 0.8412 | -0.0 | -0.0502 | 0.0011 | 0.8989 |
| QQQ | CPI | range (H-L)/prevC | 198 | 0.0142 | 0.0139 | 0.0003 | 0.4411 | -0.0004 | -0.6587 | 0.001 | 0.9621 |
| QQQ | CPI | VIX level going in vs 20d avg (log) | 197 | 0.0009 | -0.0095 | 0.0081 | 0.7805 | 0.0019 | 0.1302 | 0.0126 | 0.8458 |
| QQQ | CPI | VIX % change event day | 198 | -0.0096 | 0.005 | -0.01 | -1.7246 | -0.0038 | -0.4817 | -0.0157 | -1.8462 |
| QQQ | CPI | VIX % change days -5..-1 | 198 | 0.0166 | 0.0104 | 0.0071 | 0.5895 | 0.0087 | 0.5215 | 0.004 | 0.2324 |
| QQQ | CPI | VIX % change day +1 | 198 | -0.0021 | 0.0009 | -0.0044 | -0.6898 | -0.0108 | -1.4139 | 0.0026 | 0.2605 |
| QQQ | NFP | abs ret | 194 | 0.0107 | 0.0089 | 0.0022 | 2.8112 | 0.0008 | 0.9168 | 0.0034 | 2.9041 |
| QQQ | NFP | range (H-L)/prevC | 194 | 0.0157 | 0.0139 | 0.0024 | 2.9869 | 0.0018 | 1.7672 | 0.0031 | 2.5387 |
| QQQ | NFP | VIX level going in vs 20d avg (log) | 193 | 0.0007 | -0.0095 | 0.0125 | 1.0179 | -0.0077 | -0.447 | 0.0317 | 1.809 |
| QQQ | NFP | VIX % change event day | 194 | -0.0131 | 0.005 | -0.006 | -0.8406 | -0.0116 | -1.263 | -0.0006 | -0.0568 |
| QQQ | NFP | VIX % change days -5..-1 | 193 | 0.0147 | 0.0104 | 0.0073 | 0.5429 | -0.0023 | -0.1168 | 0.0162 | 0.8794 |
| QQQ | NFP | VIX % change day +1 | 194 | 0.0329 | 0.0009 | 0.0181 | 1.8541 | 0.02 | 1.2778 | 0.0164 | 1.4058 |
| QQQ | PCE | abs ret | 197 | 0.0091 | 0.0089 | 0.0002 | 0.338 | 0.0 | 0.0421 | 0.0006 | 0.5423 |
| QQQ | PCE | range (H-L)/prevC | 197 | 0.0141 | 0.0139 | 0.0003 | 0.4298 | -0.0009 | -1.4904 | 0.0015 | 1.2894 |
| QQQ | PCE | VIX level going in vs 20d avg (log) | 196 | -0.0042 | -0.0095 | 0.0047 | 0.4344 | -0.0071 | -0.5507 | 0.0188 | 1.0541 |
| QQQ | PCE | VIX % change event day | 197 | 0.0031 | 0.005 | 0.0023 | 0.4333 | 0.0078 | 1.0497 | -0.0026 | -0.3327 |
| QQQ | PCE | VIX % change days -5..-1 | 197 | 0.0265 | 0.0104 | 0.0147 | 1.1575 | -0.0034 | -0.2341 | 0.033 | 1.5384 |
| QQQ | PCE | VIX % change day +1 | 197 | 0.0085 | 0.0009 | 0.0016 | 0.2455 | 0.0031 | 0.4244 | -0.001 | -0.0921 |
| QQQ | GDP | abs ret | 67 | 0.01 | 0.0089 | 0.0011 | 0.9062 | 0.0014 | 0.8895 | 0.0003 | 0.1598 |
| QQQ | GDP | range (H-L)/prevC | 67 | 0.0161 | 0.0139 | 0.0021 | 2.1085 | 0.0017 | 1.2796 | 0.0024 | 1.6109 |
| QQQ | GDP | VIX level going in vs 20d avg (log) | 66 | -0.0017 | -0.0095 | 0.0061 | 0.3001 | -0.028 | -1.3067 | 0.0341 | 1.0161 |
| QQQ | GDP | VIX % change event day | 67 | -0.0079 | 0.005 | -0.0074 | -0.7918 | 0.0164 | 1.1453 | -0.0323 | -3.0183 |
| QQQ | GDP | VIX % change days -5..-1 | 67 | 0.0399 | 0.0104 | 0.0305 | 1.3641 | -0.0023 | -0.0888 | 0.0588 | 1.6491 |
| QQQ | GDP | VIX % change day +1 | 67 | 0.0183 | 0.0009 | 0.0145 | 1.515 | 0.0134 | 0.9101 | 0.0187 | 1.5373 |
| QQQ | ALL830 | abs ret | 646 | 0.0097 | 0.0089 | 0.0008 | 2.0448 | 0.0003 | 0.5679 | 0.0014 | 2.1599 |
| QQQ | ALL830 | range (H-L)/prevC | 646 | 0.0148 | 0.0139 | 0.0009 | 2.4661 | 0.0001 | 0.3745 | 0.0018 | 2.7212 |
| QQQ | ALL830 | VIX level going in vs 20d avg (log) | 642 | -0.0014 | -0.0095 | 0.007 | 1.0943 | -0.0074 | -0.9631 | 0.0215 | 2.1163 |
| QQQ | ALL830 | VIX % change event day | 646 | -0.0061 | 0.005 | -0.0048 | -1.358 | -0.0004 | -0.0823 | -0.009 | -1.7412 |
| QQQ | ALL830 | VIX % change days -5..-1 | 645 | 0.0206 | 0.0104 | 0.0111 | 1.5203 | 0.0002 | 0.019 | 0.0216 | 1.9697 |
| QQQ | ALL830 | VIX % change day +1 | 646 | 0.014 | 0.0009 | 0.0052 | 1.2111 | 0.004 | 0.6982 | 0.0064 | 0.9859 |
| QQQ | ALL | abs ret | 762 | 0.0098 | 0.0089 | 0.001 | 2.6204 | 0.0004 | 0.9083 | 0.0016 | 2.5631 |
| QQQ | ALL | range (H-L)/prevC | 762 | 0.0153 | 0.0139 | 0.0014 | 3.7734 | 0.0005 | 1.1625 | 0.0023 | 3.8053 |
| QQQ | ALL | VIX level going in vs 20d avg (log) | 757 | 0.0 | -0.0095 | 0.0082 | 1.3399 | -0.0033 | -0.4048 | 0.0201 | 2.1732 |
| QQQ | ALL | VIX % change event day | 762 | -0.0058 | 0.005 | -0.0045 | -1.3101 | -0.0046 | -1.0136 | -0.0042 | -0.8107 |
| QQQ | ALL | VIX % change days -5..-1 | 761 | 0.0221 | 0.0104 | 0.0131 | 1.9224 | 0.0079 | 0.8142 | 0.0184 | 1.8852 |
| QQQ | ALL | VIX % change day +1 | 762 | 0.0128 | 0.0009 | 0.0048 | 1.2032 | 0.0061 | 1.1276 | 0.0032 | 0.5431 |
| SPY | FOMC | abs ret | 134 | 0.0083 | 0.007 | 0.0014 | 1.7857 | 0.001 | 1.0941 | 0.0017 | 1.3117 |
| SPY | FOMC | range (H-L)/prevC | 134 | 0.0143 | 0.0109 | 0.0034 | 3.5785 | 0.0027 | 2.3812 | 0.0041 | 2.6416 |
| SPY | FOMC | VIX level going in vs 20d avg (log) | 133 | 0.0046 | -0.0095 | 0.0096 | 0.6519 | 0.0153 | 0.706 | 0.0039 | 0.194 |
| SPY | FOMC | VIX % change event day | 134 | -0.0069 | 0.005 | -0.0054 | -0.5412 | -0.0239 | -2.3489 | 0.0145 | 0.8594 |
| SPY | FOMC | VIX % change days -5..-1 | 134 | 0.0272 | 0.0104 | 0.0179 | 1.0868 | 0.0447 | 1.7597 | -0.0099 | -0.4826 |
| SPY | FOMC | VIX % change day +1 | 134 | 0.0107 | 0.0009 | 0.0082 | 0.9549 | 0.0206 | 1.7831 | -0.0058 | -0.4564 |
| SPY | CPI | abs ret | 198 | 0.0075 | 0.007 | 0.0006 | 0.9678 | 0.0001 | 0.1894 | 0.001 | 1.0067 |
| SPY | CPI | range (H-L)/prevC | 198 | 0.0114 | 0.0109 | 0.0004 | 0.6546 | -0.0 | -0.067 | 0.0008 | 0.9239 |
| SPY | CPI | VIX level going in vs 20d avg (log) | 197 | 0.0009 | -0.0095 | 0.0081 | 0.7805 | 0.0019 | 0.1302 | 0.0126 | 0.8458 |
| SPY | CPI | VIX % change event day | 198 | -0.0096 | 0.005 | -0.01 | -1.7246 | -0.0038 | -0.4817 | -0.0157 | -1.8462 |
| SPY | CPI | VIX % change days -5..-1 | 198 | 0.0166 | 0.0104 | 0.0071 | 0.5895 | 0.0087 | 0.5215 | 0.004 | 0.2324 |
| SPY | CPI | VIX % change day +1 | 198 | -0.0021 | 0.0009 | -0.0044 | -0.6898 | -0.0108 | -1.4139 | 0.0026 | 0.2605 |
| SPY | NFP | abs ret | 194 | 0.0083 | 0.007 | 0.0016 | 2.4758 | 0.0013 | 1.6902 | 0.0018 | 1.8485 |
| SPY | NFP | range (H-L)/prevC | 194 | 0.0124 | 0.0109 | 0.0019 | 2.881 | 0.0018 | 2.0539 | 0.0021 | 2.0866 |
| SPY | NFP | VIX level going in vs 20d avg (log) | 193 | 0.0007 | -0.0095 | 0.0125 | 1.0179 | -0.0077 | -0.447 | 0.0317 | 1.809 |
| SPY | NFP | VIX % change event day | 194 | -0.0131 | 0.005 | -0.006 | -0.8406 | -0.0116 | -1.263 | -0.0006 | -0.0568 |
| SPY | NFP | VIX % change days -5..-1 | 193 | 0.0147 | 0.0104 | 0.0073 | 0.5429 | -0.0023 | -0.1168 | 0.0162 | 0.8794 |
| SPY | NFP | VIX % change day +1 | 194 | 0.0329 | 0.0009 | 0.0181 | 1.8541 | 0.02 | 1.2778 | 0.0164 | 1.4058 |
| SPY | PCE | abs ret | 197 | 0.0077 | 0.007 | 0.0007 | 1.3751 | 0.0008 | 1.2049 | 0.0006 | 0.7553 |
| SPY | PCE | range (H-L)/prevC | 197 | 0.0114 | 0.0109 | 0.0005 | 0.9713 | -0.0005 | -0.8729 | 0.0016 | 1.6681 |
| SPY | PCE | VIX level going in vs 20d avg (log) | 196 | -0.0042 | -0.0095 | 0.0047 | 0.4344 | -0.0071 | -0.5507 | 0.0188 | 1.0541 |
| SPY | PCE | VIX % change event day | 197 | 0.0031 | 0.005 | 0.0023 | 0.4333 | 0.0078 | 1.0497 | -0.0026 | -0.3327 |
| SPY | PCE | VIX % change days -5..-1 | 197 | 0.0265 | 0.0104 | 0.0147 | 1.1575 | -0.0034 | -0.2341 | 0.033 | 1.5384 |
| SPY | PCE | VIX % change day +1 | 197 | 0.0085 | 0.0009 | 0.0016 | 0.2455 | 0.0031 | 0.4244 | -0.001 | -0.0921 |
| SPY | GDP | abs ret | 67 | 0.0075 | 0.007 | 0.0005 | 0.5854 | 0.0008 | 0.5653 | 0.0002 | 0.1543 |
| SPY | GDP | range (H-L)/prevC | 67 | 0.0125 | 0.0109 | 0.0014 | 1.6551 | 0.0012 | 1.0931 | 0.0016 | 1.2447 |
| SPY | GDP | VIX level going in vs 20d avg (log) | 66 | -0.0017 | -0.0095 | 0.0061 | 0.3001 | -0.028 | -1.3067 | 0.0341 | 1.0161 |
| SPY | GDP | VIX % change event day | 67 | -0.0079 | 0.005 | -0.0074 | -0.7918 | 0.0164 | 1.1453 | -0.0323 | -3.0183 |
| SPY | GDP | VIX % change days -5..-1 | 67 | 0.0399 | 0.0104 | 0.0305 | 1.3641 | -0.0023 | -0.0888 | 0.0588 | 1.6491 |
| SPY | GDP | VIX % change day +1 | 67 | 0.0183 | 0.0009 | 0.0145 | 1.515 | 0.0134 | 0.9101 | 0.0187 | 1.5373 |
| SPY | ALL830 | abs ret | 646 | 0.0078 | 0.007 | 0.0008 | 2.4377 | 0.0007 | 1.6662 | 0.001 | 1.8521 |
| SPY | ALL830 | range (H-L)/prevC | 646 | 0.0118 | 0.0109 | 0.0008 | 2.5922 | 0.0003 | 0.8872 | 0.0014 | 2.5971 |
| SPY | ALL830 | VIX level going in vs 20d avg (log) | 642 | -0.0014 | -0.0095 | 0.007 | 1.0943 | -0.0074 | -0.9631 | 0.0215 | 2.1163 |
| SPY | ALL830 | VIX % change event day | 646 | -0.0061 | 0.005 | -0.0048 | -1.358 | -0.0004 | -0.0823 | -0.009 | -1.7412 |
| SPY | ALL830 | VIX % change days -5..-1 | 645 | 0.0206 | 0.0104 | 0.0111 | 1.5203 | 0.0002 | 0.019 | 0.0216 | 1.9697 |
| SPY | ALL830 | VIX % change day +1 | 646 | 0.014 | 0.0009 | 0.0052 | 1.2111 | 0.004 | 0.6982 | 0.0064 | 0.9859 |
| SPY | ALL | abs ret | 762 | 0.0079 | 0.007 | 0.001 | 3.3527 | 0.0008 | 2.3827 | 0.0011 | 2.3848 |
| SPY | ALL | range (H-L)/prevC | 762 | 0.0123 | 0.0109 | 0.0014 | 4.4157 | 0.0009 | 2.2161 | 0.002 | 3.8952 |
| SPY | ALL | VIX level going in vs 20d avg (log) | 757 | 0.0 | -0.0095 | 0.0082 | 1.3399 | -0.0033 | -0.4048 | 0.0201 | 2.1732 |
| SPY | ALL | VIX % change event day | 762 | -0.0058 | 0.005 | -0.0045 | -1.3101 | -0.0046 | -1.0136 | -0.0042 | -0.8107 |
| SPY | ALL | VIX % change days -5..-1 | 761 | 0.0221 | 0.0104 | 0.0131 | 1.9224 | 0.0079 | 0.8142 | 0.0184 | 1.8852 |
| SPY | ALL | VIX % change day +1 | 762 | 0.0128 | 0.0009 | 0.0048 | 1.2032 | 0.0061 | 1.1276 | 0.0032 | 0.5431 |
| NQ=F | FOMC | abs ret | 134 | 0.0102 | 0.0089 | 0.0014 | 1.5965 | 0.0004 | 0.3806 | 0.0024 | 1.6114 |
| NQ=F | FOMC | range (H-L)/prevC | 134 | 0.0199 | 0.0172 | 0.0027 | 2.1825 | 0.0009 | 0.5876 | 0.0043 | 2.3426 |
| NQ=F | FOMC | VIX level going in vs 20d avg (log) | 133 | 0.0046 | -0.0095 | 0.0097 | 0.6547 | 0.0156 | 0.7218 | 0.0037 | 0.1827 |
| NQ=F | FOMC | VIX % change event day | 134 | -0.0069 | 0.0051 | -0.0054 | -0.5431 | -0.0239 | -2.3628 | 0.0145 | 0.8589 |
| NQ=F | FOMC | VIX % change days -5..-1 | 134 | 0.0272 | 0.0106 | 0.0179 | 1.0854 | 0.0447 | 1.7758 | -0.0099 | -0.4761 |
| NQ=F | FOMC | VIX % change day +1 | 134 | 0.0107 | 0.0009 | 0.0083 | 0.966 | 0.0206 | 1.7854 | -0.0055 | -0.4423 |
| NQ=F | CPI | abs ret | 198 | 0.0095 | 0.0089 | 0.0006 | 0.9218 | 0.0001 | 0.1865 | 0.001 | 0.8453 |
| NQ=F | CPI | range (H-L)/prevC | 198 | 0.0182 | 0.0172 | 0.0011 | 1.2576 | -0.0007 | -0.816 | 0.0026 | 1.9055 |
| NQ=F | CPI | VIX level going in vs 20d avg (log) | 197 | 0.0009 | -0.0095 | 0.0081 | 0.7805 | 0.0018 | 0.1216 | 0.0126 | 0.8481 |
| NQ=F | CPI | VIX % change event day | 198 | -0.0096 | 0.0051 | -0.01 | -1.7476 | -0.0039 | -0.4907 | -0.0157 | -1.8895 |
| NQ=F | CPI | VIX % change days -5..-1 | 198 | 0.0148 | 0.0106 | 0.0052 | 0.4343 | 0.006 | 0.3553 | 0.0029 | 0.1652 |
| NQ=F | CPI | VIX % change day +1 | 198 | -0.0021 | 0.0009 | -0.0044 | -0.704 | -0.0108 | -1.4178 | 0.0026 | 0.2643 |
| NQ=F | NFP | abs ret | 194 | 0.0105 | 0.0089 | 0.002 | 2.6198 | 0.0006 | 0.6757 | 0.0034 | 2.8405 |
| NQ=F | NFP | range (H-L)/prevC | 194 | 0.0195 | 0.0172 | 0.0039 | 4.1421 | 0.0027 | 2.4909 | 0.005 | 3.5146 |
| NQ=F | NFP | VIX level going in vs 20d avg (log) | 193 | 0.0006 | -0.0095 | 0.0124 | 1.0037 | -0.0081 | -0.4688 | 0.0318 | 1.8147 |
| NQ=F | NFP | VIX % change event day | 194 | -0.0131 | 0.0051 | -0.0061 | -0.8495 | -0.0117 | -1.2772 | -0.0007 | -0.059 |
| NQ=F | NFP | VIX % change days -5..-1 | 193 | 0.0145 | 0.0106 | 0.0065 | 0.4827 | -0.0037 | -0.1873 | 0.016 | 0.8599 |
| NQ=F | NFP | VIX % change day +1 | 194 | 0.0333 | 0.0009 | 0.0181 | 1.8552 | 0.0215 | 1.3768 | 0.015 | 1.2805 |
| NQ=F | PCE | abs ret | 197 | 0.0091 | 0.0089 | 0.0003 | 0.4475 | 0.0001 | 0.1711 | 0.0006 | 0.6014 |
| NQ=F | PCE | range (H-L)/prevC | 197 | 0.0172 | 0.0172 | 0.0005 | 0.6522 | -0.0001 | -0.1921 | 0.0015 | 1.1574 |
| NQ=F | PCE | VIX level going in vs 20d avg (log) | 196 | -0.0042 | -0.0095 | 0.0047 | 0.4386 | -0.0073 | -0.5686 | 0.0191 | 1.0783 |
| NQ=F | PCE | VIX % change event day | 197 | 0.0031 | 0.0051 | 0.0023 | 0.4312 | 0.0077 | 1.0654 | -0.0026 | -0.3312 |
| NQ=F | PCE | VIX % change days -5..-1 | 197 | 0.0266 | 0.0106 | 0.0145 | 1.1294 | -0.0039 | -0.264 | 0.0335 | 1.5445 |
| NQ=F | PCE | VIX % change day +1 | 197 | 0.0085 | 0.0009 | 0.0015 | 0.2358 | 0.0032 | 0.4418 | -0.0012 | -0.1103 |
| NQ=F | GDP | abs ret | 67 | 0.0105 | 0.0089 | 0.0016 | 1.3083 | 0.0019 | 1.1879 | 0.0008 | 0.4336 |
| NQ=F | GDP | range (H-L)/prevC | 67 | 0.0208 | 0.0172 | 0.0038 | 2.7212 | 0.0019 | 1.2189 | 0.0052 | 2.4619 |
| NQ=F | GDP | VIX level going in vs 20d avg (log) | 66 | -0.0017 | -0.0095 | 0.0062 | 0.3041 | -0.028 | -1.2934 | 0.0342 | 1.0279 |
| NQ=F | GDP | VIX % change event day | 67 | -0.0079 | 0.0051 | -0.0074 | -0.8039 | 0.0163 | 1.138 | -0.0322 | -3.0451 |
| NQ=F | GDP | VIX % change days -5..-1 | 67 | 0.0399 | 0.0106 | 0.0303 | 1.3537 | -0.0031 | -0.1203 | 0.059 | 1.6558 |
| NQ=F | GDP | VIX % change day +1 | 67 | 0.0183 | 0.0009 | 0.0144 | 1.4913 | 0.0134 | 0.9003 | 0.0185 | 1.5249 |
| NQ=F | ALL830 | abs ret | 646 | 0.0098 | 0.0089 | 0.0009 | 2.2193 | 0.0003 | 0.7548 | 0.0015 | 2.2769 |
| NQ=F | ALL830 | range (H-L)/prevC | 646 | 0.0185 | 0.0172 | 0.0018 | 3.7255 | 0.0005 | 1.0006 | 0.0031 | 4.0499 |
| NQ=F | ALL830 | VIX level going in vs 20d avg (log) | 642 | -0.0015 | -0.0095 | 0.007 | 1.1236 | -0.0076 | -0.9302 | 0.0217 | 2.3087 |
| NQ=F | ALL830 | VIX % change event day | 646 | -0.0061 | 0.0051 | -0.0048 | -1.3564 | -0.0005 | -0.0937 | -0.009 | -1.7223 |
| NQ=F | ALL830 | VIX % change days -5..-1 | 645 | 0.0201 | 0.0106 | 0.0102 | 1.4134 | -0.0013 | -0.1334 | 0.0213 | 2.0017 |
| NQ=F | ALL830 | VIX % change day +1 | 646 | 0.0141 | 0.0009 | 0.0052 | 1.2361 | 0.0044 | 0.7799 | 0.0059 | 0.9511 |
| NQ=F | ALL | abs ret | 762 | 0.0099 | 0.0089 | 0.001 | 2.8251 | 0.0005 | 1.1482 | 0.0016 | 2.656 |
| NQ=F | ALL | range (H-L)/prevC | 762 | 0.0188 | 0.0172 | 0.0021 | 4.5071 | 0.0007 | 1.3819 | 0.0034 | 4.7659 |
| NQ=F | ALL | VIX level going in vs 20d avg (log) | 757 | 0.0 | -0.0095 | 0.0082 | 1.378 | -0.0034 | -0.3992 | 0.0201 | 2.396 |
| NQ=F | ALL | VIX % change event day | 762 | -0.0058 | 0.0051 | -0.0045 | -1.2977 | -0.0047 | -1.025 | -0.0042 | -0.7842 |
| NQ=F | ALL | VIX % change days -5..-1 | 761 | 0.0216 | 0.0106 | 0.0124 | 1.8153 | 0.0067 | 0.6809 | 0.0182 | 1.8881 |
| NQ=F | ALL | VIX % change day +1 | 762 | 0.0129 | 0.0009 | 0.0048 | 1.2311 | 0.0065 | 1.1982 | 0.0029 | 0.5076 |
| ES=F | FOMC | abs ret | 134 | 0.0084 | 0.007 | 0.0014 | 1.8142 | 0.0011 | 1.1349 | 0.0017 | 1.3153 |
| ES=F | FOMC | range (H-L)/prevC | 134 | 0.0167 | 0.0137 | 0.003 | 2.7365 | 0.0021 | 1.468 | 0.0039 | 2.3005 |
| ES=F | FOMC | VIX level going in vs 20d avg (log) | 133 | 0.0046 | -0.0095 | 0.0097 | 0.6547 | 0.0156 | 0.7218 | 0.0037 | 0.1827 |
| ES=F | FOMC | VIX % change event day | 134 | -0.0069 | 0.0051 | -0.0054 | -0.5431 | -0.0239 | -2.3628 | 0.0145 | 0.8589 |
| ES=F | FOMC | VIX % change days -5..-1 | 134 | 0.0272 | 0.0106 | 0.0179 | 1.0854 | 0.0447 | 1.7758 | -0.0099 | -0.4761 |
| ES=F | FOMC | VIX % change day +1 | 134 | 0.0107 | 0.0009 | 0.0083 | 0.966 | 0.0206 | 1.7854 | -0.0055 | -0.4423 |
| ES=F | CPI | abs ret | 198 | 0.0076 | 0.007 | 0.0006 | 1.0721 | 0.0003 | 0.462 | 0.0009 | 0.9297 |
| ES=F | CPI | range (H-L)/prevC | 198 | 0.0147 | 0.0137 | 0.001 | 1.3876 | -0.0002 | -0.263 | 0.0022 | 1.7757 |
| ES=F | CPI | VIX level going in vs 20d avg (log) | 197 | 0.0009 | -0.0095 | 0.0081 | 0.7805 | 0.0018 | 0.1216 | 0.0126 | 0.8481 |
| ES=F | CPI | VIX % change event day | 198 | -0.0096 | 0.0051 | -0.01 | -1.7476 | -0.0039 | -0.4907 | -0.0157 | -1.8895 |
| ES=F | CPI | VIX % change days -5..-1 | 198 | 0.0148 | 0.0106 | 0.0052 | 0.4343 | 0.006 | 0.3553 | 0.0029 | 0.1652 |
| ES=F | CPI | VIX % change day +1 | 198 | -0.0021 | 0.0009 | -0.0044 | -0.704 | -0.0108 | -1.4178 | 0.0026 | 0.2643 |
| ES=F | NFP | abs ret | 194 | 0.0082 | 0.007 | 0.0015 | 2.3638 | 0.001 | 1.3544 | 0.0019 | 1.9786 |
| ES=F | NFP | range (H-L)/prevC | 194 | 0.0158 | 0.0137 | 0.003 | 3.8491 | 0.0024 | 2.508 | 0.0036 | 2.993 |
| ES=F | NFP | VIX level going in vs 20d avg (log) | 193 | 0.0006 | -0.0095 | 0.0124 | 1.0037 | -0.0081 | -0.4688 | 0.0318 | 1.8147 |
| ES=F | NFP | VIX % change event day | 194 | -0.0131 | 0.0051 | -0.0061 | -0.8495 | -0.0117 | -1.2772 | -0.0007 | -0.059 |
| ES=F | NFP | VIX % change days -5..-1 | 193 | 0.0145 | 0.0106 | 0.0065 | 0.4827 | -0.0037 | -0.1873 | 0.016 | 0.8599 |
| ES=F | NFP | VIX % change day +1 | 194 | 0.0333 | 0.0009 | 0.0181 | 1.8552 | 0.0215 | 1.3768 | 0.015 | 1.2805 |
| ES=F | PCE | abs ret | 197 | 0.0077 | 0.007 | 0.0008 | 1.4107 | 0.0009 | 1.2797 | 0.0006 | 0.7429 |
| ES=F | PCE | range (H-L)/prevC | 197 | 0.0143 | 0.0137 | 0.0008 | 1.2309 | 0.0004 | 0.477 | 0.0014 | 1.3472 |
| ES=F | PCE | VIX level going in vs 20d avg (log) | 196 | -0.0042 | -0.0095 | 0.0047 | 0.4386 | -0.0073 | -0.5686 | 0.0191 | 1.0783 |
| ES=F | PCE | VIX % change event day | 197 | 0.0031 | 0.0051 | 0.0023 | 0.4312 | 0.0077 | 1.0654 | -0.0026 | -0.3312 |
| ES=F | PCE | VIX % change days -5..-1 | 197 | 0.0266 | 0.0106 | 0.0145 | 1.1294 | -0.0039 | -0.264 | 0.0335 | 1.5445 |
| ES=F | PCE | VIX % change day +1 | 197 | 0.0085 | 0.0009 | 0.0015 | 0.2358 | 0.0032 | 0.4418 | -0.0012 | -0.1103 |
| ES=F | GDP | abs ret | 67 | 0.0078 | 0.007 | 0.0008 | 0.8601 | 0.0011 | 0.7316 | 0.0004 | 0.33 |
| ES=F | GDP | range (H-L)/prevC | 67 | 0.0155 | 0.0137 | 0.0018 | 1.6961 | 0.0011 | 0.7658 | 0.0024 | 1.4883 |
| ES=F | GDP | VIX level going in vs 20d avg (log) | 66 | -0.0017 | -0.0095 | 0.0062 | 0.3041 | -0.028 | -1.2934 | 0.0342 | 1.0279 |
| ES=F | GDP | VIX % change event day | 67 | -0.0079 | 0.0051 | -0.0074 | -0.8039 | 0.0163 | 1.138 | -0.0322 | -3.0451 |
| ES=F | GDP | VIX % change days -5..-1 | 67 | 0.0399 | 0.0106 | 0.0303 | 1.3537 | -0.0031 | -0.1203 | 0.059 | 1.6558 |
| ES=F | GDP | VIX % change day +1 | 67 | 0.0183 | 0.0009 | 0.0144 | 1.4913 | 0.0134 | 0.9003 | 0.0185 | 1.5249 |
| ES=F | ALL830 | abs ret | 646 | 0.0078 | 0.007 | 0.0008 | 2.6004 | 0.0007 | 1.693 | 0.001 | 2.0136 |
| ES=F | ALL830 | range (H-L)/prevC | 646 | 0.015 | 0.0137 | 0.0015 | 3.6557 | 0.0007 | 1.4762 | 0.0023 | 3.6137 |
| ES=F | ALL830 | VIX level going in vs 20d avg (log) | 642 | -0.0015 | -0.0095 | 0.007 | 1.1236 | -0.0076 | -0.9302 | 0.0217 | 2.3087 |
| ES=F | ALL830 | VIX % change event day | 646 | -0.0061 | 0.0051 | -0.0048 | -1.3564 | -0.0005 | -0.0937 | -0.009 | -1.7223 |
| ES=F | ALL830 | VIX % change days -5..-1 | 645 | 0.0201 | 0.0106 | 0.0102 | 1.4134 | -0.0013 | -0.1334 | 0.0213 | 2.0017 |
| ES=F | ALL830 | VIX % change day +1 | 646 | 0.0141 | 0.0009 | 0.0052 | 1.2361 | 0.0044 | 0.7799 | 0.0059 | 0.9511 |
| ES=F | ALL | abs ret | 762 | 0.008 | 0.007 | 0.001 | 3.4123 | 0.0009 | 2.3221 | 0.0012 | 2.4876 |
| ES=F | ALL | range (H-L)/prevC | 762 | 0.0154 | 0.0137 | 0.0019 | 4.8191 | 0.0011 | 2.2714 | 0.0027 | 4.4874 |
| ES=F | ALL | VIX level going in vs 20d avg (log) | 757 | 0.0 | -0.0095 | 0.0082 | 1.378 | -0.0034 | -0.3992 | 0.0201 | 2.396 |
| ES=F | ALL | VIX % change event day | 762 | -0.0058 | 0.0051 | -0.0045 | -1.2977 | -0.0047 | -1.025 | -0.0042 | -0.7842 |
| ES=F | ALL | VIX % change days -5..-1 | 761 | 0.0216 | 0.0106 | 0.0124 | 1.8153 | 0.0067 | 0.6809 | 0.0182 | 1.8881 |
| ES=F | ALL | VIX % change day +1 | 762 | 0.0129 | 0.0009 | 0.0048 | 1.2311 | 0.0065 | 1.1982 | 0.0029 | 0.5076 |
