# R31 Momentum, moving averages and retracement after big moves
Research only, no orders. Spec frozen before any run, sha256 `f03d49221154dd9a4ee239482aae8bd9a12681ffa760fbca370adea4e8ff0ed8` (spec.json in this folder). Run date 2026-11-06. Times are UK where stated; bars are US regular hours.

## Bottom line
* Retracement after an impulse is real but is mostly a pause, not a reversal. Intraday, 93% of 2 ATR impulses make a new extreme on the very next bar or soon after, and only 16% (NQ) to 18% (ES) retrace half the leg before that happens. Daily, a 2 sigma day retraces half the leg first in about a quarter of cases.
* Every intraday rule (I1 to I4, on NQ and ES) loses after costs. Gross edge is about zero to slightly positive (best gross: NQ I1b +0.87 points, I2 +0.85 points); costs take 0.8 to 1.3 points a trade. 12 of 12 DEAD.
* Daily, buying strength beats buying weakness. Buying the day after a +2.5 sigma day and holding 20 days (D3a20) is an EDGE CANDIDATE: +2.38% a trade, monthly clustered t 4.28, holds in design and holdout, Holm adjusted p 0.0002 across 19 variants. Holding 5 days (D3a5) also passes the frozen rule but is fragile (ex crypto t 1.69, and zero once the best 5% of trades are removed).
* Buying a sell off, either on the first up close (D2) or on the sell off close itself (D2b), is DEAD, and fading strength (D3b) loses money in every market. This agrees with the desk finding that the IBS rule (a mild weak close) works while deep sell off bounces do not.

## Data and definitions (as frozen)
* Intraday: NQ.F and ES.F 1 minute bars (cache/lse full plus ext), 09:30 to 16:00 ET, resampled to 5 and 15 minutes, 2016-05-31 to 2026-10-09 (2,668 NQ days). ATR is a 14 bar mean of true range. EMA20 carries across days with the gap removed.
* Impulse (intraday): at a completed bar, close minus the lowest of the previous 6 closes is at least k x ATR14 and the bar closes at the 7 bar high (mirror for down). k is 2 and 3 for Part A. Cooldown 6 bars per direction. 13,966 NQ and 13,628 ES events at 2 ATR, 4,014 and 3,846 at 3 ATR.
* Daily: yfinance adjusted bars for NQ=F, ES=F, QQQ, SPY, IWM, DIA, GLD, TLT, BTC-USD, ETH-USD from 2005 (or inception) to 2026-11-05. Sigma is the standard deviation of the previous 20 daily returns. Events: 2 sigma (3,097), 3 sigma (843), 5 day move beyond 2 ATR20 (3,541).
* Signals use completed bars and enter at the next open. Costs per side: NQ 0.555 points, ES 0.372 points, plus 0.25 points on stop exits; ETFs 2bp, crypto 0.1%, daily futures 1 tick plus 2.50 dollars commission in percent terms.

## Part A: describe the retracement (no trading)
Two measures, because the strict one gives a trivial answer. **Strict (as specified)**: how far price retraces before it makes a new extreme beyond the impulse high or low. **Swing**: the leg follows the running extreme; once a 38.2% pullback of the running leg has happened, do 50, 62 and 100% follow before a new extreme beyond that swing peak. Bars are 5 minute bars (intraday) or days (daily).

### A1. Strict retracement before a new extreme
| Event | n | reaches 38% | 50% | 62% | 100% | new extreme first (within horizon) | median bars to new extreme |
|---|---|---|---|---|---|---|---|
| NQ 5m 2 ATR | 13597 | 20.3% | 15.8% | 13.0% | 7.2% | 92.9% | 1.0 |
| NQ 5m 3 ATR | 3861 | 14.7% | 11.5% | 9.2% | 4.6% | 92.7% | 1.0 |
| ES 5m 2 ATR | 13234 | 23.7% | 18.4% | 14.9% | 8.6% | 92.3% | 1.0 |
| ES 5m 3 ATR | 3676 | 17.2% | 13.0% | 10.4% | 5.3% | 92.5% | 1.0 |
| NQ 5m 2 ATR, before 13:00 ET | 6640 | 19.1% | 14.8% | 12.2% | 7.1% | 94.5% | 1.0 |
| Daily 2 sigma up | 1523 | 22.9% | 20.1% | 17.6% | 12.0% | 97.6% | 1.0 |
| Daily 2 sigma down | 1574 | 31.6% | 28.3% | 24.8% | 17.9% | 93.8% | 1.0 |
| Daily 3 sigma up | 339 | 20.1% | 18.6% | 15.6% | 8.3% | 96.5% | 1.0 |
| Daily 3 sigma down | 504 | 31.2% | 27.4% | 23.2% | 14.9% | 93.8% | 1.0 |
| Daily 5 day 2 ATR up | 1996 | 19.7% | 16.1% | 13.3% | 8.2% | 97.3% | 1.0 |
| Daily 5 day 2 ATR down | 1545 | 31.6% | 25.2% | 21.4% | 15.0% | 90.3% | 1.0 |

Reading: the median impulse retraces nothing at all before the next bar (or day) pokes through its extreme. Of impulses that did reach 50% before a new extreme, 57% (NQ) and 60% (ES) still went on to a new extreme intraday, and about 80% on the daily chart.

### A2. Swing retracement (leg follows the running extreme)
| Event | n | 38% pullback happens | median bars to it | then reaches 50% | 62% | 100% (full leg) | new extreme first | median bars to full leg |
|---|---|---|---|---|---|---|---|---|
| NQ 5m 2 ATR | 13597 | 88.6% | 3.0 | 76.1% | 59.9% | 30.6% | 57.9% | 7.0 |
| NQ 5m 3 ATR | 3861 | 82.3% | 5.0 | 74.2% | 56.4% | 24.7% | 46.3% | 11.0 |
| ES 5m 2 ATR | 13234 | 89.9% | 3.0 | 76.4% | 59.8% | 31.9% | 60.4% | 7.0 |
| ES 5m 3 ATR | 3676 | 83.3% | 4.0 | 73.7% | 56.2% | 25.4% | 49.1% | 10.0 |
| Daily 2 sigma up | 1523 | 97.3% | 2.0 | 83.6% | 70.8% | 45.7% | 83.9% | 1.0 |
| Daily 2 sigma down | 1574 | 99.6% | 2.0 | 87.1% | 74.4% | 51.7% | 75.1% | 2.0 |
| Daily 3 sigma up | 339 | 96.2% | 3.0 | 80.4% | 64.1% | 37.7% | 79.4% | 3.0 |
| Daily 3 sigma down | 504 | 99.0% | 2.0 | 86.6% | 74.3% | 47.5% | 70.7% | 3.0 |
| Daily 5 day up | 1996 | 94.4% | 5.0 | 77.2% | 61.0% | 35.1% | 77.0% | 6.0 |
| Daily 5 day down | 1545 | 99.2% | 3.0 | 79.3% | 66.5% | 45.3% | 62.6% | 7.0 |

Reading: a 38% pullback of the running leg is nearly certain within the session (about 88% intraday, 98% daily within 60 days), usually within 3 to 5 bars. After that, roughly three quarters reach 50%, 60% reach 62%, and about 30% intraday (45 to 52% daily) give back the whole leg before a new extreme. Deeper and slower retracements are more common after down impulses than after up impulses: daily down moves give back the full leg 52% of the time against 46% for up moves. These are descriptive hit rates measured with hindsight on the order of events; they are not tradable probabilities. The rules in Part B test the tradable versions.

![retracement distribution](chart_retracement.png)

### A3. Forward returns after impulses versus a volatility matched placebo
Returns are measured from the close of the impulse bar and signed by the impulse direction (positive means the move continued). Placebo: 1,000 draws of one random bar or day per event from the same volatility decile (and the same hour for intraday), with the same direction sign applied, so drift is included. Intraday unit is ATR; daily unit is percent.

| Event | horizon | n | event mean | placebo mean | difference | p (two sided) |
|---|---|---|---|---|---|---|
| NQ 5m 2 ATR | 1 bars | 13597 | -0.015 | +0.001 | -0.016 | 0.001 |
| NQ 5m 2 ATR | 3 bars | 13017 | +0.006 | +0.001 | +0.005 | 0.628 |
| NQ 5m 2 ATR | 6 bars | 12366 | +0.030 | +0.003 | +0.028 | 0.038 |
| NQ 5m 2 ATR | 12 bars | 11149 | +0.043 | +0.004 | +0.039 | 0.052 |
| NQ 5m 3 ATR | 1 bars | 3861 | +0.005 | +0.001 | +0.004 | 0.704 |
| NQ 5m 3 ATR | 3 bars | 3651 | +0.052 | +0.001 | +0.050 | 0.006 |
| NQ 5m 3 ATR | 6 bars | 3456 | +0.071 | +0.002 | +0.070 | 0.010 |
| NQ 5m 3 ATR | 12 bars | 3100 | +0.139 | -0.002 | +0.141 | 0.002 |
| ES 5m 2 ATR | 1 bars | 13234 | -0.025 | +0.000 | -0.025 | 0.001 |
| ES 5m 2 ATR | 3 bars | 12678 | +0.003 | +0.002 | +0.001 | 0.940 |
| ES 5m 2 ATR | 6 bars | 11987 | +0.023 | +0.002 | +0.021 | 0.122 |
| ES 5m 2 ATR | 12 bars | 10786 | +0.052 | +0.004 | +0.049 | 0.010 |
| ES 5m 3 ATR | 1 bars | 3676 | -0.000 | +0.001 | -0.001 | 0.974 |
| ES 5m 3 ATR | 3 bars | 3472 | +0.027 | -0.001 | +0.028 | 0.118 |
| ES 5m 3 ATR | 6 bars | 3264 | +0.077 | +0.000 | +0.077 | 0.004 |
| ES 5m 3 ATR | 12 bars | 2941 | +0.174 | -0.002 | +0.176 | 0.001 |
| Daily 2 sigma, all | 1 days | 3097 | -0.071% | +0.005% | -0.076% | 0.010 |
| Daily 2 sigma, all | 5 days | 3086 | +0.161% | +0.026% | +0.135% | 0.060 |
| Daily 2 sigma, all | 20 days | 3072 | +0.429% | +0.077% | +0.352% | 0.028 |
| Daily 2 sigma up | 1 days | 1523 | -0.074% | +0.064% | -0.138% | 0.004 |
| Daily 2 sigma up | 5 days | 1517 | +0.448% | +0.343% | +0.105% | 0.314 |
| Daily 2 sigma up | 20 days | 1516 | +1.689% | +1.381% | +0.308% | 0.168 |
| Daily 2 sigma down | 1 days | 1574 | -0.068% | -0.054% | -0.015% | 0.710 |
| Daily 2 sigma down | 5 days | 1569 | -0.118% | -0.287% | +0.170% | 0.082 |
| Daily 2 sigma down | 20 days | 1556 | -0.799% | -1.207% | +0.408% | 0.042 |
| Daily 3 sigma, all | 1 days | 843 | -0.019% | +0.001% | -0.020% | 0.780 |
| Daily 3 sigma, all | 5 days | 836 | +0.481% | +0.017% | +0.464% | 0.002 |
| Daily 3 sigma, all | 20 days | 835 | +0.869% | -0.044% | +0.914% | 0.008 |
| Daily 3 sigma up | 1 days | 339 | +0.085% | +0.091% | -0.006% | 0.992 |
| Daily 3 sigma up | 5 days | 337 | +1.300% | +0.455% | +0.845% | 0.001 |
| Daily 3 sigma up | 20 days | 337 | +2.675% | +1.756% | +0.919% | 0.096 |
| Daily 3 sigma down | 1 days | 504 | -0.089% | -0.052% | -0.037% | 0.640 |
| Daily 3 sigma down | 5 days | 499 | -0.073% | -0.283% | +0.210% | 0.238 |
| Daily 3 sigma down | 20 days | 498 | -0.353% | -1.229% | +0.876% | 0.014 |
| Daily 5 day 2 ATR, all | 1 days | 3541 | -0.003% | +0.010% | -0.013% | 0.632 |
| Daily 5 day 2 ATR, all | 5 days | 3536 | -0.011% | +0.052% | -0.063% | 0.370 |
| Daily 5 day 2 ATR, all | 20 days | 3528 | +0.291% | +0.197% | +0.094% | 0.508 |

Reading. Intraday: a 2 ATR impulse is followed by a tiny reversal on the next bar (about 0.015 to 0.025 ATR, p 0.001) and then mild continuation by 6 to 12 bars (+0.03 to +0.05 ATR over placebo, p 0.01 to 0.12). After a 3 ATR impulse continuation is clearer: +0.14 ATR (NQ) and +0.18 ATR (ES) over placebo at 12 bars, p 0.002 and 0.001. In points that is a gross move of roughly 1 to 2 points on NQ, about the size of the round trip cost, which is why the fade rule loses; a continuation entry is a separate question (see X1). Daily: after 3 sigma days the market keeps going, +0.46% over placebo at 5 days (p 0.002) and +0.91% at 20 days (p 0.008). After 2 sigma days the next day is weaker than placebo (p 0.01) while 5 and 20 days are better (p 0.06, 0.03). After a 3 sigma down day the next 20 days return about +0.35% on average against +1.23% for volatility matched random days (p 0.014), so there is no extra bounce, in fact a weaker one. The 5 day 2 ATR move (slower impulse) shows no difference from placebo.

## Part B: rules
Costs are included in all net figures. Intraday net is points per contract per trade; the Sharpe column for intraday is net points per day. Daily Sharpe is the 5 position equal risk portfolio. Chance score is the share of 1,000 random entry draws (same count, same side mix, same hold or bracket, same hour mix) with a mean net at least as good as the rule; low is good. t is clustered by week (intraday) or month (daily). Holm count: **19** variants (12 intraday rule by market plus 7 daily). Holm p uses the one sided normal tail for a positive net.

### B1. Verdict table
| Rule | trades | per day or year | win | net per trade | Sharpe or net per day | t | chance | design | holdout | last 2y | +1 bar | double cost | Holm p | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ_I1a | 4810 | 1.80/day | 38.0% | -1.37 pts | -2.48 | -3.76 | 0.122 | -0.96 | -1.76 | -1.87 | -2.04 | -2.63 | 1.0000 | **DEAD** |
| NQ_I1b | 4711 | 1.77/day | 34.8% | -0.40 pts | -0.71 | -0.79 | 0.005 | -0.16 | -0.63 | +0.24 | -1.16 | -1.67 | 1.0000 | **DEAD** |
| NQ_I2 | 5352 | 2.01/day | 62.2% | -0.33 pts | -0.67 | -0.64 | 0.083 | -0.57 | -0.11 | -0.16 | -0.03 | -1.52 | 1.0000 | **DEAD** |
| NQ_I3 | 3466 | 1.30/day | 43.4% | -2.70 pts | -3.51 | -4.11 | 0.988 | -1.44 | -3.82 | -3.85 | -1.90 | -3.95 | 1.0000 | **DEAD** |
| NQ_I4a | 1386 | 0.52/day | 47.3% | -1.26 pts | -0.65 | -1.29 | 0.466 | -1.74 | -0.81 | -1.38 | -0.20 | -2.48 | 1.0000 | **DEAD** |
| NQ_I4b | 1374 | 0.51/day | 38.0% | -2.24 pts | -1.15 | -1.81 | 0.729 | -2.15 | -2.32 | -2.82 | -0.44 | -3.48 | 1.0000 | **DEAD** |
| ES_I1a | 4734 | 1.77/day | 37.6% | -0.77 pts | -1.37 | -8.54 | 0.015 | -0.84 | -0.71 | -0.76 | -0.80 | -1.66 | 1.0000 | **DEAD** |
| ES_I1b | 4675 | 1.75/day | 33.3% | -0.89 pts | -1.56 | -7.45 | 0.168 | -0.94 | -0.84 | -0.63 | -0.73 | -1.80 | 1.0000 | **DEAD** |
| ES_I2 | 5273 | 1.97/day | 60.7% | -0.52 pts | -1.02 | -4.62 | 0.047 | -0.61 | -0.44 | -0.53 | -0.41 | -1.33 | 1.0000 | **DEAD** |
| ES_I3 | 3270 | 1.22/day | 41.9% | -1.29 pts | -1.58 | -8.19 | 0.954 | -1.01 | -1.51 | -1.54 | -1.27 | -2.18 | 1.0000 | **DEAD** |
| ES_I4a | 1461 | 0.55/day | 47.0% | -0.73 pts | -0.40 | -2.91 | 0.224 | -0.90 | -0.58 | -0.25 | -0.64 | -1.58 | 1.0000 | **DEAD** |
| ES_I4b | 1468 | 0.55/day | 39.2% | -0.96 pts | -0.53 | -3.41 | 0.637 | -1.07 | -0.87 | -1.46 | -0.89 | -1.83 | 1.0000 | **DEAD** |
| D1 | 709 | 32.5/yr | 51.1% | +0.47 % | +0.35 | +2.12 | 0.221 | +0.14 | +0.73 | +1.15 | +0.41 | +0.42 | 0.2693 | **WATCH** |
| D2 | 809 | 37.0/yr | 54.8% | -0.25 % | +0.15 | -0.84 | 1.000 | -0.03 | -0.42 | +0.32 | +0.17 | -0.31 | 1.0000 | **DEAD** |
| D2b | 844 | 38.6/yr | 52.8% | -0.03 % | +0.28 | -0.10 | 0.983 | +0.29 | -0.29 | +0.36 | -0.09 | -0.09 | 1.0000 | **DEAD** |
| D3a5 | 692 | 31.7/yr | 60.1% | +0.87 % | +0.85 | +3.48 | 0.000 | +0.53 | +1.08 | +0.86 | +0.87 | +0.79 | 0.0045 | **EDGE CANDIDATE** |
| D3a20 | 599 | 27.4/yr | 63.3% | +2.38 % | +0.96 | +4.28 | 0.005 | +1.23 | +3.13 | +1.92 | +2.44 | +2.31 | 0.0002 | **EDGE CANDIDATE** |
| D3b | 692 | 31.7/yr | 39.0% | -1.01 % | -1.00 | -4.05 | 1.000 | -0.62 | -1.27 | -1.04 | -1.01 | -1.09 | 1.0000 | **DEAD** |
| D4 | 338 | 15.5/yr | 49.4% | +0.80 % | +0.35 | +2.38 | 0.222 | +0.40 | +1.05 | +0.96 | +0.94 | +0.73 | 0.1457 | **WATCH** |

### B2. Trade shape, intraday (points)
| Rule | gross | cost | net | avg win | avg loss | payoff | max drawdown (points) | long net | short net | placebo mean | trades per day |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ_I1a | -0.12 | 1.26 | -1.37 | 21.5 | -15.4 | 1.40 | 7075 | -1.71 | -1.01 | -1.77 | 1.80 |
| NQ_I1b | +0.87 | 1.27 | -0.40 | 31.4 | -17.4 | 1.81 | 3002 | -0.88 | +0.13 | -1.36 | 1.77 |
| NQ_I2 | +0.85 | 1.19 | -0.33 | 20.7 | -34.9 | 0.59 | 3677 | -0.15 | -0.52 | -1.01 | 2.01 |
| NQ_I3 | -1.45 | 1.25 | -2.70 | 29.4 | -27.3 | 1.08 | 9579 | -2.10 | -3.44 | -0.93 | 1.30 |
| NQ_I4a | -0.03 | 1.22 | -1.26 | 23.2 | -23.3 | 1.00 | 2149 | -1.61 | -0.88 | -1.35 | 0.52 |
| NQ_I4b | -1.00 | 1.24 | -2.24 | 38.5 | -27.2 | 1.42 | 3880 | -2.84 | -1.58 | -1.59 | 0.51 |
| ES_I1a | +0.12 | 0.89 | -0.77 | 4.9 | -4.2 | 1.17 | 3663 | -0.72 | -0.83 | -0.94 | 1.77 |
| ES_I1b | +0.02 | 0.91 | -0.89 | 7.1 | -4.9 | 1.45 | 4173 | -0.79 | -0.99 | -0.97 | 1.75 |
| ES_I2 | +0.30 | 0.82 | -0.52 | 4.4 | -8.2 | 0.54 | 2795 | -0.28 | -0.76 | -0.69 | 1.97 |
| ES_I3 | -0.41 | 0.88 | -1.29 | 6.9 | -7.2 | 0.96 | 4232 | -1.19 | -1.42 | -1.00 | 1.22 |
| ES_I4a | +0.13 | 0.85 | -0.73 | 5.4 | -6.1 | 0.88 | 1111 | -0.86 | -0.59 | -0.90 | 0.55 |
| ES_I4b | -0.09 | 0.87 | -0.96 | 8.7 | -7.2 | 1.21 | 1488 | -1.09 | -0.83 | -0.89 | 0.55 |

### B3. Trade shape and portfolio, daily (percent)
| Rule | avg win | avg loss | payoff | gross per trade | cost per trade | long net | short net | portfolio CAGR | vol | Sharpe | max DD | exposure | design Sharpe | holdout Sharpe | last 2y Sharpe | +1 day Sharpe | double cost Sharpe | alpha vs basket (ann, t) | placebo mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 3.30 | -2.48 | 1.33 | +0.52 | 0.05 | 0.47 | n/a | 1.5% | 4.6% | 0.35 | -16.7% | 16.1% | 0.13 | 0.52 | 1.07 | 0.34 | 0.30 | +0.6%, t 0.66 | +0.34 |
| D2 | 2.27 | -3.29 | 0.69 | -0.18 | 0.06 | -0.25 | n/a | 0.7% | 5.2% | 0.15 | -13.2% | 12.8% | 0.14 | 0.16 | 1.00 | 0.36 | 0.10 | -0.6%, t -0.60 | +0.27 |
| D2b | 2.76 | -3.15 | 0.88 | +0.03 | 0.06 | -0.03 | n/a | 1.7% | 6.6% | 0.28 | -19.8% | 14.3% | 0.48 | 0.13 | 0.81 | 0.25 | 0.24 | -0.1%, t -0.05 | +0.28 |
| D3a5 | 3.24 | -2.71 | 1.19 | +0.94 | 0.07 | 0.87 | n/a | 3.4% | 3.9% | 0.85 | -8.4% | 11.5% | 0.73 | 0.95 | 1.03 | 0.86 | 0.78 | +2.5%, t 3.00 | +0.29 |
| D3a20 | 6.72 | -5.10 | 1.32 | +2.45 | 0.07 | 2.38 | n/a | 7.2% | 7.4% | 0.96 | -17.2% | 32.8% | 0.82 | 1.07 | 0.87 | 1.00 | 0.93 | +3.9%, t 2.74 | +1.43 |
| D3b | 2.63 | -3.34 | 0.79 | -0.94 | 0.07 | n/a | -1.01 | -4.0% | 3.9% | -1.00 | -58.4% | 11.5% | -0.83 | -1.12 | -1.20 | -1.00 | -1.07 | n/a (short) | -0.45 |
| D4 | 4.57 | -2.88 | 1.59 | +0.87 | 0.07 | 0.80 | n/a | 1.2% | 3.6% | 0.35 | -7.6% | 8.8% | 0.30 | 0.39 | 0.82 | 0.51 | 0.32 | +0.6%, t 0.81 | +0.55 |
| IBS (desk reference, not in Holm) | 1.73 | -2.71 | 0.64 | +0.42 | 0.06 | 0.36 | n/a | 4.1% | 7.0% | 0.60 | -16.4% | 19.9% | 0.77 | 0.46 | 0.80 | 0.49 | 0.52 | +1.9%, t 1.42 | +0.15 |

Buy and hold equal weight basket of the same 10 markets: CAGR 26.0%, Sharpe 0.93, max drawdown -45.1% (crypto inflates it). The long rules are in the market only 9% to 33% of the time, so raw excess CAGR is negative for all of them; the alpha column (regression on the basket, Newey West lag 5) is the fair comparison. Only D3a5 (alpha +2.5% a year, t 3.0) and D3a20 (+3.9% a year, t 2.7) have alpha t above 2.

### B4. Robustness of the positive daily rules (exploratory, not in Holm, net % per trade and clustered t)
| Rule | all | ex crypto | ex 2020 | ex 2008 and 2009 | equity ETFs only (QQQ SPY IWM DIA) | without best 5% of trades |
|---|---|---|---|---|---|---|
| D1 | +0.47 (t 2.1, n 709) | +0.19 (t 1.1, n 648) | +0.42 (t 1.9, n 663) | +0.37 (t 1.7, n 653) | +0.25 (t 1.2, n 345) | -0.11 (t -0.6, n 673) |
| D3a5 | +0.87 (t 3.5, n 692) | +0.31 (t 1.7, n 531) | +0.95 (t 3.9, n 653) | +0.91 (t 3.6, n 653) | +0.40 (t 1.7, n 244) | +0.03 (t 0.2, n 657) |
| D3a20 | +2.38 (t 4.3, n 599) | +1.21 (t 3.1, n 470) | +2.20 (t 3.9, n 567) | +2.47 (t 4.5, n 565) | +1.18 (t 2.1, n 221) | +0.75 (t 1.7, n 569) |
| D4 | +0.80 (t 2.4, n 338) | +0.37 (t 1.4, n 270) | +0.61 (t 1.8, n 302) | +0.80 (t 2.3, n 324) | +0.12 (t 0.4, n 133) | +0.27 (t 0.9, n 321) |
| IBS | +0.36 (t 2.7, n 1799) | +0.50 (t 4.7, n 1530) | +0.35 (t 2.6, n 1715) | +0.26 (t 1.9, n 1620) | +0.56 (t 3.7, n 764) | +0.02 (t 0.2, n 1709) |

D3a20 survives every cut except the last (net +0.75%, t 1.7 without its best 5%), and is positive in all 10 markets (best: BTC +8.6%, NQ +2.0%, QQQ +1.8%, GLD +1.8%; weakest ES +0.3%, TLT +0.5%). D3a5 needs crypto and its tail: ex crypto net +0.31% (t 1.7), without the best 5% of trades about zero. The IBS desk reference replicates in direction (net +0.36% a trade, t 2.7, positive in 8 of 10 markets here, ETH negative) and is stronger ex crypto (+0.50%, t 4.7), though the holdout half (+0.17%) is weaker than the design half (+0.62%) in this literal next open version, so treat this only as a like for like comparison, not as a re test of the desk rule.

![example NQ I1 trade](chart_example_I1.png)

## What each rule showed
* **I1 (impulse, then first EMA20 touch that closes back): DEAD.** NQ I1a (target the extreme) gross about zero (-0.12 points) and net -1.37 (t -3.8). I1b (2R) NQ net -0.40 (t -0.8) is the least bad and the only one positive in the last 2 years (+0.24) and in shorts (+0.13), but negative with 1 bar latency (-1.16) and in the holdout. ES I1a and I1b lose 0.8 to 0.9 points a trade at t of -7 to -9. The random entry placebo with the same bracket is even worse (chance 0.005 for NQ I1b), so the structure has a real but small timing edge that costs eat.
* **I2 (Fibonacci 38.2 to 61.8 zone): DEAD.** Win rate 61% to 62% but the 78.6% stop is wide, average loss is 1.7 to 1.9 times the average win. NQ net -0.33 (t -0.6, chance 0.083), the best intraday result, and still negative in design, holdout and last 2 years.
* **I3 (fade a 3 ATR impulse to EMA20): DEAD and the worst.** NQ -2.70 points (t -4.1), ES -1.29 (t -8.2). It agrees with Part A: 3 ATR impulses continue, they do not snap back. Chance 0.99 means random entries do better.
* **I4 (15 minute I1 with 1.5 ATR): DEAD.** NQ net -1.26 and -2.24, ES -0.73 and -0.96; fewer trades (about 0.5 a day).
* **D1 (trend pullback to the 20 day average): WATCH.** Net +0.47% a trade (t 2.1), holdout +0.73%, last 2 years +1.15%, survives latency and double cost, but a random long entry with the same hold earns +0.34%, so chance is 0.22, Holm 0.27, and ex crypto it is t 1.1. Portfolio Sharpe 0.35, exposure 16%, alpha t 0.7. Not distinguishable from owning the market.
* **D2 and D2b (buy the bounce, or the sell off close): DEAD.** D2 net -0.25% (t -0.8), D2b -0.03% (t -0.1); random long entries earn +0.27%, so buying after a 2.5 sigma sell off is worse than buying any day. Crypto is where it hurts most (BTC -1.1%, ETH -2.5% a trade for D2). Waiting for the up close does not help versus the close.
* **D3 (continuation after a 2.5 sigma up day): EDGE CANDIDATE at 20 days, EDGE CANDIDATE but fragile at 5 days.** D3a20 +2.38% a trade over 599 trades (27 a year), win 63%, payoff 1.3, clustered t 4.28, design +1.23% and holdout +3.13%, last 2 years +1.92%, +1 day latency +2.44%, double cost +2.31%, chance 0.005, Holm 0.0002, portfolio Sharpe 0.96 at 33% exposure, alpha +3.9% a year (t 2.7), max drawdown 17%. D3a5 +0.87% (t 3.5), Sharpe 0.85, Holm 0.0045. D3b (fade it) loses in every market, -1.01% a trade, t -4.1.
* **D4 (pullback after a 52 week high): WATCH.** +0.80% a trade, t 2.4, holdout +1.05%, but chance 0.22 and Holm 0.15 (338 trades, 15 a year); about the same as random long entries with the same hold, positive mainly in GLD, BTC and ETH.

## Exploratory lead X1 (not frozen, not in Holm, one look only)
Part A shows 3 ATR impulses continue, so I asked the opposite of I3: enter in the impulse direction at the next open after a 3 ATR impulse, exit at the close 6 or 12 bars later (no stop, same day, no overlap, round trip cost only). Results in points per trade, clustered t by week, from results_X1_exploratory.json.

| Market | hold | trades | gross | net | t | design | holdout | last 2y |
|---|---|---|---|---|---|---|---|---|
| NQ | 6 bars | 3261 | +2.80 | +1.69 | +1.95 | -0.38 (t -0.6) | +3.57 (t 2.4) | +7.58 (t 2.3) |
| NQ | 12 bars | 2715 | +3.91 | +2.80 | +2.57 | -0.56 (t -0.7) | +5.86 (t 3.0) | +8.13 (t 2.0) |
| ES | 6 bars | 3069 | +0.50 | -0.24 | -1.21 | -0.80 (t -3.4) | +0.20 (t 0.7) | +0.55 (t 0.9) |
| ES | 12 bars | 2569 | +1.02 | +0.28 | +0.94 | -0.64 (t -1.8) | +1.01 (t 2.3) | +0.63 (t 0.7) |

Reading: NQ at 12 bars is +2.8 points net (t 2.6) but the design half is slightly negative (-0.56) and all the profit sits in the holdout and last 2 years. Costs are fixed in points while NQ moved from about 7 points of 5 minute ATR (2016 to 2018) to about 36 (last 2 years), so the same percentage edge looks bigger in points later; ES is flat (t 0.9). This is a lead for a properly frozen test (with costs scaled, a vol filter and a stop), not an edge.

## Comparison with prior desk results
* Consistent: intraday pullback and wave style rules, VWAP and EMA tools stay dead; this round adds I1 to I4 to the dead list. Fading impulses (I3) is the clearest loser. Daily IBS survives as a positive rule here too (like for like, weaker holdout than the desk's own version).
* New: the daily answer is on the momentum side. A big up day is a continuation signal (D3a), whereas deep sell offs do not give a better bounce than random days (D2 and D2b dead). This differs from the desk's earlier note that long/short momentum on single stocks is dead: D3a is a long only, index, metals, bonds and crypto signal on 10 markets, not a cross sectional stock ranking.
* The slow 15 minute EMA 20/50 cross made its money in 2020 to 2022; D3a20 does not depend on one year (ex 2020 net +2.20%, t 3.9; ex 2008 and 2009 +2.47%, t 4.5).

## Caveats, read before acting
* D3a is the only candidate and it is not independent of the market's drift or of crypto: random long entries earned +1.43% over 20 days in the placebo (crypto pulls this up), so the excess over placebo is about +0.9%, and the equity ETF only cut earns +1.18% (t 2.1, 221 trades). The Part A vol matched placebo agrees (3 sigma up days: +0.91% over placebo at 20 days, p 0.008). Overlapping 20 day holds across correlated markets mean the effective number of independent bets is far below 599, so the monthly clustering is a minimum correction, not a full one.
* Daily futures prices come from yfinance continuous contracts, unadjusted for roll gaps; roll days can create fake 2.5 sigma moves. The ETF and crypto rows are clean. Portfolio weights use inverse volatility with a cap, so the portfolio CAGR is small because exposure is low; it is not a sizing recommendation.
* D2b buys at the signal close, which is not causal and was included only as the requested comparator. Stop and target prices on intraday rules are not rounded to ticks.
* Intraday impulse definitions are mine within the frozen spec (closes based, 6 bar window, 6 bar cooldown); an extremes based definition would fire far more often, with weaker selection. The first EMA20 touch that fails to close back cancels the setup (frozen).
* Last 2 years means entries from 2024-10-10. Design and holdout split: 2021-06-01 (intraday) and 2015-12-31 (daily).

## Files
spec.json, r31lib.py, run_A.py, run_B1.py, run_B2.py, run_C.py, build_report.py, results_A.json, results_B_intra.json, results_B_daily.json, verdicts.json, chart_retracement.png, chart_example_I1.png, run logs. Bar caches are in /tmp/r31cache (not kept).
