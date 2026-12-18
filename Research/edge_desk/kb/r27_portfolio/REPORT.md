# R27: running several rules together, walk forward

Research only. No orders, no broker calls. Written 27 Oct 2026 (UK). Spec frozen first, sha256 `05fd4ddd70baafec06e848a10870d9dbdc201049e0c7ab140de0f9569b20663b` (file spec.json).

## The short answer

- Combining the desk's rules works on paper. The best simple method is **P2, risk parity on a shrunk correlation matrix**: Sharpe 1.28 over 1995 to 2026 against 0.66 for SPY and 0.84 for 60/40, a worst drawdown of 4.1% against 55% for SPY, and 72% of months positive. It held up in both halves (Sharpe 1.29 then 1.28) and in the last two years (Sharpe 1.54).
- The catch is size, not quality. With the rules at unit notional and weights summing to 1, P2 earns only 3.2% a year at 2.5% volatility. To earn a return people care about you must lever the sleeves. The P5 recipe as specified (10% vol target, scale capped at 2x) never reaches 10%: forecast vol of P2 averaged 2.2%, so the cap bound in every month and the drawdown governor never fired (P5 is simply 2 x P2: 6.4% CAGR, 4.9% vol, max drawdown 8.2%). I added P5x, the same with the cap lifted to 10x, which runs at 11.5% vol with Sharpe 1.41 and 16.8% CAGR, but it averages 5.1x sleeve notional, and the marks carry no financing or margin cost for that leverage.
- Most of this is backtest. The rule histories are causal replays of rules whose list was chosen knowing the full history (the kept list, after demotions). Walk forward here protects the weights, not the choice of rules. About 30 forward trades exist, which is far too few to confirm anything. Treat every number below as an upper bound on what live trading will show.

## Setup

- Rules (12): IBS_MULTI, IBS_QQQ, TURN_OF_MONTH, BTC_TREND, SPY_NEG_GAMMA_5D, SPY_OVERNIGHT_DIP, IWM_OVERNIGHT_DIP, monday_rebound_qqq, GLD_DONCHIAN55, OVERNIGHT_QQQ, tlt_monthend_lastday, NOISE_NQ. FUT_TREND left out: only a card summary exists, no daily series.
- Data: algo/data/book_true_series.parquet. Each rule is a daily return on a constant 1.0 notional, net of the desk's costs and slippage, flat days are zero. NOISE_NQ is the intraday lab trades in return on a 1x NQ notional (already in that file, so trades_C30.csv was not needed). SPY and TLT are adjusted closes from the desk cache; 60/40 is rebalanced daily and starts 31 Jul 2002 when TLT begins.
- Walk forward: weights set on the first trading day of each month from data before it, 3 year lookback, 1 year minimum per rule. A rule gets weight only after 252 sessions of history. Evaluation starts 1995-01-03 (three rules eligible) and ends 26 Oct 2026. By the end all 12 are in. Returns use Sharpe with zero risk free rate and 252 days a year.
- Covariance: each rule's vol from its own window, correlations from pairwise overlaps, shrunk toward constant correlation with a Ledoit Wolf intensity (average 0.41), then forced positive definite. Weights are long only and sum to 1. The halves split at 2010-11-23; last 2 years starts 2024-10-22.

## Table 1. Portfolios as specified (weights sum to 1)

| method | CAGR | vol | Sharpe | Sortino | max DD | Calmar | worst day | worst month | months up | days up | turnover a year (one way) | effective bets | deflated Sharpe (6 trials) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P0 equal weight | 5.8% | 4.7% | 1.22 | 1.93 | -8.0% | 0.72 | -3.26% | -5.5% | 69% | 53% | 0.04 | 3.5 | 1.000 |
| P1 inverse vol | 3.2% | 2.6% | 1.21 | 1.90 | -4.2% | 0.74 | -1.90% | -3.1% | 73% | 52% | 0.16 | 7.9 | 1.000 |
| P2 risk parity | 3.2% | 2.5% | 1.28 | 2.02 | -4.1% | 0.77 | -1.77% | -3.0% | 72% | 53% | 0.18 | 8.4 | 1.000 |
| P3 hier. risk parity | 2.5% | 2.2% | 1.13 | 1.78 | -3.7% | 0.66 | -1.93% | -2.8% | 71% | 51% | 0.37 | 4.9 | 1.000 |
| P4 P2 + Sharpe gate | 3.5% | 3.0% | 1.15 | 1.88 | -4.7% | 0.74 | -2.33% | -3.1% | 73% | 50% | 0.89 | 5.9 | 1.000 |
| P5 P2 + 10% vol target + governor | 6.4% | 4.9% | 1.28 | 2.02 | -8.2% | 0.79 | -3.53% | -6.0% | 72% | 53% | 0.37 | 8.4 | 1.000 |
| P5x (extra: cap 10x) | 16.8% | 11.5% | 1.41 | 2.25 | -13.9% | 1.21 | -8.04% | -8.5% | 72% | 53% | n/a | n/a | n/a |
| SPY buy and hold | 11.2% | 18.9% | 0.66 | 0.93 | -55.2% | 0.20 | -10.94% | -16.5% | 65% | 55% | n/a | n/a | n/a |
| 60/40 SPY/TLT | 9.0% | 11.0% | 0.84 | 1.21 | -29.9% | 0.30 | -5.52% | -10.1% | 67% | 55% | n/a | n/a | n/a |

Notes. Average correlation between the rules that each method holds (time average of the daily correlation among rules with more than 0.5% weight): P0 0.11, P1 0.11, P2 0.11, P3 0.11, P4 0.11. Full history average over all 66 rule pairs: 0.10. Effective bets is 1 divided by the sum of squared risk contributions, averaged over months, out of up to 12 rules (P5 shares P2's). Turnover is the average yearly one way change in monthly target weights; P5 includes the scale. P5x is not one of the six methods. For 60/40 and SPY the DSR and effective bets are not applicable.

Deflated Sharpe: with 6 trials the six methods have almost the same Sharpe (variance across them is tiny), so the bar (SR0) is only 0.08 a year and every method scores about 1.000. That is not strong evidence, because it only counts method choices and ignores how the 12 rules were picked. A harsher stress that counts 50 trials with the spread of Sharpe across the single rules sets SR0 at 0.62: DSR is still 1.000 for P2 (0.998 for P3). With 500 trials, SR0 is 0.83 and P2 scores 0.995, P3 0.955. The 32 year length does most of the work. It still assumes returns are independent; the lag one autocorrelation is about -0.06, so that is a fair simplification here. Block bootstrap 5th to 95th percentile of Sharpe: P0 0.95 to 1.49, P2 1.01 to 1.53, P5x 1.14 to 1.67. The differences between P0, P1, P2 and P5x sit inside those intervals, so do not read much into which of them is first.

## Table 2. Two halves and the last 2 years

| method | first half to 2010-11-23 (CAGR / Sharpe) | second half (CAGR / Sharpe) | last 2 years (CAGR / Sharpe / max DD) |
|---|---|---|---|
| P0 equal weight | 4.3% / 0.99 | 7.2% / 1.43 | 7.5% / 1.52 / -4.8% |
| P1 inverse vol | 3.4% / 1.27 | 3.0% / 1.16 | 4.7% / 1.50 / -2.5% |
| P2 risk parity | 3.3% / 1.29 | 3.1% / 1.28 | 4.6% / 1.54 / -2.0% |
| P3 hier. risk parity | 2.8% / 1.27 | 2.1% / 0.99 | 3.0% / 1.32 / -1.2% |
| P4 P2 + Sharpe gate | 3.4% / 1.34 | 3.5% / 1.03 | 7.1% / 1.25 / -4.1% |
| P5 P2 + 10% vol target + governor | 6.7% / 1.29 | 6.2% / 1.28 | 9.3% / 1.54 / -3.9% |
| P5x (extra: cap 10x) | 19.3% / 1.53 | 14.3% / 1.28 | 18.3% / 1.51 / -7.9% |
| SPY buy and hold | 8.1% / 0.48 | 14.4% / 0.88 | 15.8% / 0.97 / -18.8% |
| 60/40 SPY/TLT | 7.1% / 0.62 | 10.0% / 0.98 | 9.0% / 0.80 / -12.7% |

60/40 has no first half before 2002 so its first half covers 2002 to 2010. 

## Table 3. Fair comparison: everything scaled to 10% volatility

The raw table mixes sizes. Here every series is multiplied by one constant so its full history vol is 10% (hindsight scaling, for comparison only, not tradable as is). Single rules are measured from their own start inside the window.

| series | from | CAGR at 10% vol | Sharpe | max DD | Calmar | worst day | worst month |
|---|---|---|---|---|---|---|---|
| P0 equal weight | 1995-01-03 | 12.4% | 1.22 | -16.5% | 0.75 | -6.96% | -11.6% |
| P1 inverse vol | 1995-01-03 | 12.3% | 1.21 | -15.6% | 0.79 | -7.36% | -11.7% |
| P2 risk parity | 1995-01-03 | 13.1% | 1.28 | -16.0% | 0.82 | -7.15% | -12.0% |
| P3 hier. risk parity | 1995-01-03 | 11.4% | 1.13 | -16.3% | 0.70 | -8.86% | -12.4% |
| P4 P2 + Sharpe gate | 1995-01-03 | 11.6% | 1.15 | -15.0% | 0.78 | -7.76% | -10.2% |
| P5 P2 + 10% vol target + governor | 1995-01-03 | 13.1% | 1.28 | -16.0% | 0.82 | -7.15% | -12.0% |
| P5x (extra: cap 10x) | 1995-01-03 | 14.6% | 1.41 | -12.2% | 1.20 | -7.01% | -7.4% |
| SPY buy and hold | 1995-01-03 | 6.2% | 0.66 | -32.9% | 0.19 | -5.79% | -8.3% |
| 60/40 SPY/TLT | 2002-07-31 | 8.2% | 0.84 | -27.5% | 0.30 | -5.03% | -9.1% |
| rule IBS_MULTI | 1995-01-03 | 6.2% | 0.65 | -24.0% | 0.26 | -12.79% | -13.5% |
| rule IBS_QQQ | 1999-03-23 | 7.0% | 0.73 | -15.3% | 0.46 | -6.68% | -9.8% |
| rule TURN_OF_MONTH | 1995-01-03 | 6.4% | 0.67 | -24.3% | 0.26 | -8.54% | -12.8% |
| rule BTC_TREND | 2015-03-10 | 12.5% | 1.23 | -15.9% | 0.79 | -3.71% | -5.6% |
| rule SPY_NEG_GAMMA_5D | 2020-06-24 | 8.0% | 0.82 | -16.4% | 0.49 | -4.46% | -7.2% |
| rule SPY_OVERNIGHT_DIP | 1995-01-03 | 4.7% | 0.51 | -21.4% | 0.22 | -10.74% | -9.0% |
| rule IWM_OVERNIGHT_DIP | 2001-05-03 | 3.9% | 0.43 | -30.7% | 0.13 | -11.05% | -9.4% |
| rule monday_rebound_qqq | 1999-03-22 | 4.9% | 0.53 | -20.0% | 0.25 | -9.97% | -14.1% |
| rule GLD_DONCHIAN55 | 2005-06-24 | 5.0% | 0.54 | -17.6% | 0.28 | -12.01% | -5.7% |
| rule OVERNIGHT_QQQ | 1999-03-10 | 2.2% | 0.27 | -34.4% | 0.06 | -6.66% | -10.8% |
| rule tlt_monthend_lastday | 2002-07-30 | 4.3% | 0.47 | -27.1% | 0.16 | -8.29% | -8.4% |
| rule NOISE_NQ | 2016-07-08 | 10.8% | 1.07 | -8.5% | 1.27 | -3.80% | -4.5% |

## Table 4. Single rules as they stand (unit notional, raw)

| rule | from | CAGR | vol | Sharpe | max DD | worst day | days in the market | Sharpe first half | Sharpe second half | last 2y Sharpe (CAGR) |
|---|---|---|---|---|---|---|---|---|---|---|
| IBS_MULTI | 1995-01-03 | 2.8% | 4.4% | 0.65 | -11.0% | -5.6% | 35% | 1.02 | 0.39 | 1.29 (7.1%) |
| IBS_QQQ | 1999-03-23 | 9.0% | 13.0% | 0.73 | -19.5% | -8.7% | 16% | 0.78 | 0.74 | 0.89 (10.8%) |
| TURN_OF_MONTH | 1995-01-03 | 3.2% | 4.9% | 0.67 | -12.5% | -4.2% | 15% | 0.96 | 0.38 | 1.27 (5.3%) |
| BTC_TREND | 2015-03-10 | 63.9% | 50.5% | 1.23 | -61.4% | -18.7% | 61% | n/a | 1.23 | 0.89 (24.4%) |
| SPY_NEG_GAMMA_5D | 2020-06-24 | 10.5% | 13.1% | 0.82 | -21.4% | -5.9% | 76% | n/a | 0.82 | 0.83 (11.1%) |
| SPY_OVERNIGHT_DIP | 1995-01-03 | 1.9% | 3.8% | 0.51 | -8.2% | -4.0% | 26% | 0.64 | 0.37 | 0.75 (2.9%) |
| IWM_OVERNIGHT_DIP | 2001-05-03 | 2.0% | 4.8% | 0.43 | -15.6% | -5.3% | 31% | 0.94 | 0.19 | 0.61 (3.6%) |
| monday_rebound_qqq | 1999-03-22 | 3.7% | 7.4% | 0.53 | -15.0% | -7.4% | 10% | 0.42 | 0.72 | 0.63 (2.4%) |
| GLD_DONCHIAN55 | 2005-06-24 | 4.3% | 8.6% | 0.54 | -15.2% | -10.3% | 21% | 0.59 | 0.52 | 0.69 (9.0%) |
| OVERNIGHT_QQQ | 1999-03-10 | 2.9% | 14.3% | 0.27 | -46.6% | -9.5% | 100% | 0.35 | 0.20 | 0.36 (4.1%) |
| tlt_monthend_lastday | 2002-07-30 | 1.4% | 3.0% | 0.47 | -8.5% | -2.5% | 10% | 1.03 | 0.19 | -0.95 (-2.2%) |
| NOISE_NQ | 2016-07-08 | 8.6% | 8.0% | 1.07 | -6.8% | -3.0% | 52% | n/a | 1.07 | 0.69 (5.8%) |

Months up for a rule that sits flat most of the time is low by construction, so the portfolio's months up column in Table 1 is the better win rate figure.

## Rolling 1 year correlation with SPY

| series | full history | mean of rolling | lowest | highest | latest (26 Oct 2026) |
|---|---|---|---|---|---|
| P0 equal weight | 0.50 | 0.54 | 0.05 | 0.82 | 0.65 |
| P1 inverse vol | 0.58 | 0.58 | 0.37 | 0.79 | 0.63 |
| P2 risk parity | 0.55 | 0.55 | 0.27 | 0.76 | 0.58 |
| P3 hier. risk parity | 0.44 | 0.48 | 0.15 | 0.69 | 0.49 |
| P4 P2 + Sharpe gate | 0.50 | 0.52 | 0.08 | 0.76 | 0.57 |
| P5 P2 + 10% vol target + governor | 0.55 | 0.55 | 0.27 | 0.76 | 0.58 |
| 60/40 SPY/TLT | 0.87 | 0.84 | 0.57 | 0.97 | 0.92 |

The portfolio is not market neutral. P2 moves with SPY about half the time (correlation about 0.55, ranging from 0.27 to 0.76), though its beta is only 0.07 because it is so small. Regressing P2 on SPY leaves alpha of 2.3% a year (t 6.2); for P5x beta is 0.32, alpha 12.2% a year (t 7.1). The desk's own SPY_NEG_GAMMA_5D has a 0.89 correlation with SPY, OVERNIGHT_QQQ 0.52 and IBS_MULTI 0.51: the equity dip rules are long beta in disguise. The drawdown protection is real in the history: in 2000 to 2002 SPY lost 33% while P2 gained 3.7%; in 2008 SPY lost 37% and P2 gained 2.2%; in 2022 SPY lost 18% and P2 lost -0.6%. The risk is a regime where the dip rules and BTC trend all fail at once: the worst day in the 12 rule history for any rule was -18.7% (BTC_TREND, unit notional).

## Why combining helps, in plain words

A portfolio's risk falls when its parts do not move together. The 12 rules have an average daily correlation of only 0.10, and 56 of the 66 pairs sit below 0.2 and the median pair is 0.04 (see the heatmap). With low correlation, their good and bad days do not line up, so volatility adds up much more slowly than return. Textbook arithmetic: 12 equal risk rules each at Sharpe 0.6 with correlation 0.1 would combine to a Sharpe above 1.2. We see P2 at 1.28 while the median single rule is about 0.6, so the result is in line with the correlations.
Two honest cautions. First, the low correlation is partly mechanical: most rules are flat most days (IBS_QQQ is in the market 16% of days, monday_rebound_qqq 10%, tlt_monthend_lastday 10%), so on any day most pairs have nothing in common. On days when both rules of a pair are on, the average correlation is 0.23. Second, correlations rise in stress, and the equity cluster (IBS_MULTI, IBS_QQQ, SPY_NEG_GAMMA_5D, OVERNIGHT_QQQ, and the two overnight dip rules) at 0.3 to 0.6 internally is where a bad week will hurt together. That cluster is six of twelve rules.

Which rules add the most diversification, two measures. (a) Average correlation with the other 11, lower is better. (b) What happens to P2's Sharpe when the rule is removed and everything is re run walk forward (window 2003 onward, so every version has at least 3 rules; base P2 Sharpe 1.35, effective bets 9.9). A negative change means the rule was helping.

| rule (ordered by average correlation) | avg corr with other rules | corr with SPY | change in P2 Sharpe if removed | effective bets without it | P2 weight now |
|---|---|---|---|---|---|
| tlt_monthend_lastday | -0.004 | -0.04 | -0.085 | 8.9 | 23.1% |
| GLD_DONCHIAN55 | 0.007 | -0.02 | -0.086 | 9.0 | 5.0% |
| NOISE_NQ | 0.008 | -0.01 | -0.113 | 9.5 | 7.0% |
| BTC_TREND | 0.029 | 0.07 | -0.101 | 9.4 | 1.7% |
| monday_rebound_qqq | 0.072 | 0.27 | -0.092 | 8.9 | 17.5% |
| TURN_OF_MONTH | 0.072 | 0.26 | -0.052 | 8.9 | 10.7% |
| IWM_OVERNIGHT_DIP | 0.134 | 0.17 | +0.043 | 8.9 | 6.2% |
| SPY_OVERNIGHT_DIP | 0.142 | 0.19 | +0.031 | 8.9 | 10.0% |
| OVERNIGHT_QQQ | 0.171 | 0.52 | +0.081 | 8.9 | 3.4% |
| IBS_QQQ | 0.172 | 0.42 | -0.040 | 8.9 | 3.8% |
| IBS_MULTI | 0.191 | 0.51 | +0.002 | 8.9 | 8.3% |
| SPY_NEG_GAMMA_5D | 0.220 | 0.89 | +0.002 | 9.7 | 3.1% |

Reading it. The biggest diversifiers are tlt_monthend_lastday, GLD_DONCHIAN55, NOISE_NQ and BTC_TREND: near zero correlation with everything else. Removing NOISE_NQ, BTC_TREND, monday_rebound_qqq, GLD_DONCHIAN55 or tlt_monthend_lastday each cuts the Sharpe by 0.09 to 0.11, which is the clearest evidence that they earn their place. NOISE_NQ and BTC_TREND have standalone Sharpes above 1 as well (1.07 and 1.23), so they help both ways; the others (GLD, tlt) help mainly by being uncorrelated. Removing OVERNIGHT_QQQ, IWM_OVERNIGHT_DIP or SPY_OVERNIGHT_DIP would have raised Sharpe slightly (+0.08, +0.04, +0.03): they overlap heavily with the equity cluster and are the weakest standalone (Sharpe 0.27, 0.43, 0.51). The desk's own shadow book already gives OVERNIGHT_QQQ zero weight, which agrees. Caveat: NOISE_NQ exists only since July 2016, BTC_TREND since 2015, SPY_NEG_GAMMA_5D since 2020, so their effect is averaged over short spans.

## What each method did

- P0 equal weight: looks fine on Sharpe (1.22) but is not diversified in risk terms. BTC_TREND has 50% vol against 3 to 5% for most rules, so it dominates (effective bets only 3.5 of 12). Its 2017 return of 31.6% is almost all BTC. Fragile to one rule.
- P1 inverse vol: Sharpe 1.21, risk spread much better (7.9 bets), low turnover (0.16 a year).
- P2 risk parity: best Sharpe (1.28), best Calmar of the five unlevered methods (0.77), 8.4 effective bets, turnover 0.18 a year. Its weights lean on the quiet rules: tlt_monthend_lastday (23%), monday_rebound_qqq (18%) and TURN_OF_MONTH (11%) now; BTC_TREND gets 1.7%. That is the method working as designed, but it also means the portfolio's return rests on small, quiet sleeves with few trades (tlt_monthend_lastday is in the market 10% of days, and its last two year Sharpe is -0.95).
- P3 hierarchical risk parity: Sharpe 1.13, worst of the six. The clustering concentrates on a few big branches (4.9 bets). Its low drawdown (3.7%) just reflects low vol.
- P4 Sharpe gate: Sharpe 1.15 and turnover 0.89 a year, five times P2's. Chasing the trailing 3 year Sharpe means weights flip on noise, and when BTC_TREND passes the gate it dominates (return skew 4.1, kurtosis 149). The quality gate hurt. Do not use it.
- P5 (P2 + 10% vol target, cap 2x, governor): the cap bound in 100% of months, so it equals 2 x P2. The governor never engaged because the worst drawdown was 8.2%, under the 10% trigger. Calmar 0.79. The method as specified is therefore untested on the governor side. Run honestly it shows only that doubling a low risk portfolio doubles return and risk.
- P5x (extra, cap 10x): average scale 5.1x on weights that sum to 1, reaching the 10x cap in some months; realised vol 11.5% (a bit over the 10% target, probably because 3 year forecasts understate stress vol), Sharpe 1.41, max drawdown 13.9%, Calmar 1.21, last 2 years 18.3% CAGR with a 7.9% max drawdown. Volatility scaling and the governor together lift Sharpe from 1.28 to 1.41, but the bootstrap bands overlap, so call it plausible, not proven.

Calendar years worst for P2: 2022 (-0.6%) and 2002/2001 near flat. P2 has had one negative calendar year in 32. P5x: negative in 2001 (0.0%), 2002 (-0.2%), 2022 (-2.6%).

## Charts

- cum_return_P0_P5.png: left, growth of 1 as specified (SPY wins on raw growth because the portfolios are unlevered and small); right, all scaled to 10% vol (ex post), where P5 and P2 sit far above SPY and 60/40.
- rule_corr_heatmap.png: the correlation heatmap of the 12 rules. The three clusters stand out: the equity dip group, the two overnight dip rules at 0.59 with each other, and a block of near zero rules (BTC, GLD, tlt, NOISE).

## Honest limits

1. Backtests. Almost all the history is replay, not live. Only about 30 forward trades exist, nowhere near enough to confirm any rule, let alone the blend.
2. Selection bias. The 12 rules are the ones the desk kept after seeing their full histories (and some were demoted on the same data). Walk forward fixes weight choice only. A portfolio of survivors always looks better than a portfolio of everything the desk ever tried.
3. Costs and leverage. Rule marks include card costs and slippage. They do not include financing, margin, borrow or the cost of running up to 5x sleeve notional (P5x). NOISE_NQ and BTC trend are in futures or spot with real capacity limits.
4. Few trades behind the quiet rules. tlt_monthend_lastday, monday_rebound_qqq, TURN_OF_MONTH and GLD_DONCHIAN55 trade rarely; risk parity gives them the biggest weights precisely because they look calm, and calm is not safe when the sample holds few events.
5. Correlation breaks. The matrix is estimated from calm and busy days alike. In a crash day (Aug 2024, Feb 2018 type) several rules lost together in the desk's own stress study.
6. Rule start dates differ, so early results come from 3 to 7 rules and the later ones from all 12. Halves are not like for like in rule count.
7. Win rate. The portfolio is up on 53% of days and 72% of months. That is a good, not extreme, hit rate; the Sharpe comes mainly from low volatility and low correlation, not from a high daily win rate.

## Recommended allocation method

Use **P2 (equal risk contribution on a shrunk covariance, rebuilt monthly, 3 year lookback)** as the weighting method. It had the best or equal best Sharpe among the six, spreads risk best (8.4 effective bets), has low turnover, and was stable across halves and the last two years. Then set the overall size separately, from the drawdown you can stand, not from a Sharpe target: use a vol target (as in P5) but with the cap and the leverage you can actually finance, and keep the desk governor (it did not trigger in any unlevered run, so it is untested). Do not use P4 (turnover, spikes) or P0 (one rule dominates). P1 is a fine fallback if P2's quiet rule weights worry you. Before any live use, consider capping any single rule's weight (tlt_monthend_lastday is 23% in P2 now) and dropping or down weighting OVERNIGHT_QQQ, which only adds equity beta.

## Files

In /Users/brain/data/research/edge_desk_kb/r27_portfolio/: spec.json, r27.py (the run), gen_report.py, REPORT.md, results.json, extras.json, daily_returns.csv, rolling_corr_spy_1y_every5d.csv, rule_corr.csv, weights_P2.csv, weights_P3.csv, weights_P5.csv, monthly_diagnostics.csv, cum_return_P0_P5.png, rule_corr_heatmap.png, run.log.
