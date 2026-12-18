# Earnings as a multi day trade: research results (research only, no orders)
Run date 2026-09-28. Universe: 63 US large caps (mega cap tech, semis, banks, consumer, health, energy, industrials). Events: 5300 with EPS estimate and reported EPS, June 2004 to Sept 2026.

## Method
- Earnings dates from yfinance get_earnings_dates. Release before 09:30 ET means the reaction day is that session. After 16:00 ET means the next session. A handful of odd timestamps (about 1.5%) were assigned to whichever of the two days had the larger move.
- Timing check: mean absolute abnormal move is 371bp on the reaction day against 99, 110, 137, 112bp on days -2, -1, +1, +2. Timing is right.
- Abnormal return = stock return minus beta times SPY return. Beta from the 250 days ending two sessions before the reaction day. Entry at the close of the reaction day.
- Costs: 5bp per side, 10bp round trip on the stock leg, subtracted from every trade. SPY hedge cost and borrow fees ignored (small for these names).
- Tercile cuts use only earlier events (expanding window, first 300 events skipped), so no lookahead.
- t stats clustered by earnings week (quarter clustered shown too). Halves split at the median event date (early is roughly 2004 to 2015, late roughly 2015 to 2026).
- Placebo: same stocks, same trade direction, same hold, random days at least a few sessions away from any earnings date, 300 redraws. Placebo p is the share of redraws with a mean at or above the real one.
- P(edge>0) = normal CDF of 0.5 times the mean divided by its clustered standard error. Needs at least 0.85, which is about t of 2.07. A rule SURVIVES only if mean after cost is above zero, P is at least 0.85, both halves are positive, and placebo p is 0.10 or lower.
- Gap = open of reaction day against prior close, beta adjusted. Reaction day move = close to close. Continuation in test b holds day 2 to day 10 (close of reaction day to close 9 sessions later).
- Implied vol crush after earnings is not testable without options data. Skipped.

## Caveats
- Survivorship: the universe is today's large caps. This flatters long trades over long holds. It is why every 60 day long leg looks great and then equals its placebo.
- Around 70 rules were tried. A t near 2.1 to 2.8 is weak evidence after that. Only the gap continuation family clears a strict multiple test level (t about 3.4).
- The surviving rules are one family: big beta adjusted reaction gaps tend to keep going for one to four weeks.
- Late half carries most of the edge. Early half is positive but mostly not significant for several rules.
- Yahoo future dates are estimates for some names. Confirm before trading.

## Full results (bp = basis points, after 10bp round trip)
| rule | hold (days) | n | mean after cost (bp) | t (week cluster) | t (quarter cluster) | halves mean bp (early / late) | halves t | P(edge>0, 50% haircut) | placebo mean bp | placebo p | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a PEAD abn open gap long top third | 60 | 1748 | 124 | 4.03 | 3.62 | 58 / 186 | 1.35 / 4.30 | 0.978 | 138 | 0.66 | dead |
| b gap>5% CONTINUE all | 9 | 960 | 72 | 4.02 | 4.07 | 56 / 84 | 1.91 / 3.72 | 0.978 | -7 | 0.00 | SURVIVES |
| b gap>5% CONTINUE weak+vol high | 9 | 139 | 156 | 3.76 | 4.34 | 97 / 205 | 1.73 / 3.46 | 0.970 | -10 | 0.00 | SURVIVES |
| a PEAD abn open gap long top third | 20 | 1769 | 59 | 3.57 | 3.45 | 27 / 89 | 1.24 / 3.63 | 0.963 | 30 | 0.07 | SURVIVES |
| b gap>5% CONTINUE close weak (against gap) | 9 | 325 | 111 | 3.54 | 3.84 | 90 / 125 | 1.68 / 3.25 | 0.962 | -8 | 0.00 | SURVIVES |
| b gap>5% CONTINUE gap up | 9 | 539 | 82 | 3.32 | 3.69 | 75 / 87 | 1.95 / 2.69 | 0.951 | 13 | 0.00 | SURVIVES |
| b gap>5% CONTINUE vol high | 9 | 480 | 74 | 3.28 | 3.73 | 42 / 98 | 1.27 / 3.28 | 0.950 | -11 | 0.00 | SURVIVES |
| a PEAD abn open gap L/S | 20 | 3578 | 37 | 3.21 | 3.01 | 15 / 56 | 0.91 / 3.53 | 0.946 | -11 | 0.00 | SURVIVES |
| a PEAD abn reaction day long top third | 60 | 1708 | 96 | 2.99 | 2.93 | 98 / 95 | 2.03 / 2.20 | 0.932 | 139 | 0.90 | dead |
| a PEAD EPS surprise long top third | 60 | 1816 | 102 | 2.92 | 2.57 | 36 / 159 | 0.77 / 3.09 | 0.928 | 114 | 0.62 | dead |
| c pre-earnings run-up long | 10 | 5300 | 21 | 2.76 | 2.37 | 18 / 23 | 1.65 / 2.28 | 0.916 | 3 | 0.00 | SURVIVES |
| b gap>5% CONTINUE vol low | 9 | 480 | 71 | 2.47 | 2.51 | 71 / 70 | 1.47 / 1.98 | 0.891 | -5 | 0.00 | SURVIVES |
| a PEAD abn open gap L/S | 5 | 3580 | 15 | 2.45 | 2.45 | 3 / 25 | 0.33 / 3.02 | 0.890 | -10 | 0.00 | SURVIVES |
| b gap>5% CONTINUE weak, gap up | 9 | 186 | 98 | 2.41 | 2.71 | 103 / 96 | 1.44 / 1.93 | 0.886 | 14 | 0.01 | SURVIVES |
| d SHORT miss & abn open gap<0 | 5 | 546 | 37 | 2.30 | 2.31 | 19 / 60 | 0.90 / 2.45 | 0.875 | -20 | 0.00 | SURVIVES |
| b gap>5% CONTINUE close mid | 9 | 265 | 82 | 2.25 | 2.54 | 63 / 95 | 1.05 / 2.07 | 0.869 | -6 | 0.00 | SURVIVES |
| a PEAD abn reaction day long top third | 20 | 1731 | 38 | 2.24 | 2.39 | 22 / 52 | 0.90 / 2.24 | 0.868 | 27 | 0.29 | dead |
| b gap>5% CONTINUE gap down | 9 | 421 | 60 | 2.18 | 2.22 | 32 / 79 | 0.69 / 2.36 | 0.862 | -35 | 0.00 | SURVIVES |
| d SHORT miss & abn reaction<0 | 5 | 557 | 35 | 2.17 | 2.04 | 43 / 23 | 2.07 / 0.96 | 0.861 | -17 | 0.00 | SURVIVES |
| a PEAD abn reaction day L/S | 20 | 3498 | 25 | 2.14 | 2.03 | 10 / 38 | 0.61 / 2.37 | 0.857 | -9 | 0.01 | SURVIVES |
| d SHORT miss & gap<-3% | 20 | 246 | 102 | 2.10 | 2.02 | -32 / 249 | -0.50 / 3.55 | 0.853 | -57 | 0.00 | dead |
| d SHORT miss & abn open gap<0 | 20 | 546 | 60 | 2.00 | 1.91 | 9 / 125 | 0.24 / 2.57 | 0.841 | -42 | 0.00 | dead |
| d SHORT miss & abn reaction<0 | 20 | 557 | 56 | 1.94 | 1.71 | 38 / 80 | 1.09 / 1.62 | 0.834 | -40 | 0.00 | dead |
| a PEAD abn open gap short bottom third | 5 | 1810 | 17 | 1.92 | 1.85 | 15 / 18 | 1.12 / 1.58 | 0.831 | -19 | 0.00 | dead |
| d SHORT miss & gap<-3% | 5 | 246 | 48 | 1.86 | 2.32 | 4 / 97 | 0.12 / 2.63 | 0.823 | -22 | 0.00 | dead |
| a PEAD abn reaction day L/S | 5 | 3499 | 11 | 1.76 | 1.49 | 8 / 13 | 0.93 / 1.55 | 0.811 | -10 | 0.00 | dead |
| d SHORT miss & gap<-5% | 5 | 124 | 76 | 1.76 | 1.70 | -22 / 178 | -0.38 / 2.94 | 0.811 | -24 | 0.00 | dead |
| b gap>5% CONTINUE strong+vol high | 9 | 211 | 51 | 1.58 | 1.71 | 63 / 41 | 1.52 / 0.84 | 0.785 | -7 | 0.04 | dead |
| a PEAD abn reaction day short bottom third | 5 | 1768 | 14 | 1.55 | 1.31 | 21 / 7 | 1.66 / 0.61 | 0.781 | -19 | 0.00 | dead |
| a PEAD abn open gap long top third | 5 | 1770 | 13 | 1.49 | 1.51 | -9 / 33 | -0.68 / 2.84 | 0.772 | -2 | 0.04 | dead |
| b gap>5% CONTINUE close strong (in gap dir) | 9 | 370 | 31 | 1.12 | 1.10 | 24 / 37 | 0.68 / 0.90 | 0.713 | -9 | 0.07 | dead |
| a PEAD EPS surprise L/S | 60 | 3204 | 25 | 1.02 | 0.99 | -21 / 72 | -0.70 / 1.85 | 0.696 | -11 | 0.06 | dead |
| a PEAD abn open gap L/S | 60 | 3531 | 21 | 0.97 | 0.88 | -11 / 49 | -0.35 / 1.59 | 0.687 | -4 | 0.15 | dead |
| d SHORT miss & gap<-5% | 20 | 124 | 74 | 0.94 | 0.78 | -200 / 358 | -2.03 / 3.22 | 0.680 | -72 | 0.02 | dead |
| a PEAD abn open gap short bottom third | 20 | 1809 | 15 | 0.86 | 0.79 | 2 / 25 | 0.07 / 1.08 | 0.667 | -47 | 0.00 | dead |
| a PEAD abn reaction day long top third | 5 | 1731 | 8 | 0.84 | 0.80 | -4 / 18 | -0.29 / 1.52 | 0.663 | -2 | 0.10 | dead |
| a PEAD abn reaction day short bottom third | 20 | 1767 | 13 | 0.73 | 0.64 | -1 / 24 | -0.05 / 1.00 | 0.643 | -47 | 0.00 | dead |
| a PEAD EPS surprise short bottom third | 5 | 1397 | 7 | 0.69 | 0.73 | 18 / -6 | 1.25 / -0.37 | 0.635 | -20 | 0.00 | dead |
| a PEAD EPS surprise L/S | 20 | 3239 | 9 | 0.67 | 0.67 | -6 / 23 | -0.36 / 1.19 | 0.631 | -10 | 0.08 | dead |
| a PEAD EPS surprise long top third | 20 | 1843 | 9 | 0.49 | 0.46 | -15 / 30 | -0.55 / 1.07 | 0.596 | 22 | 0.74 | dead |
| a PEAD EPS surprise short bottom third | 20 | 1396 | 8 | 0.43 | 0.41 | 3 / 13 | 0.14 / 0.45 | 0.585 | -55 | 0.00 | dead |
| b gap>5% CONTINUE strong, gap down | 9 | 170 | 17 | 0.39 | 0.44 | 44 / -3 | 0.76 / -0.05 | 0.577 | -35 | 0.10 | dead |
| a PEAD abn reaction day L/S | 60 | 3453 | 3 | 0.13 | 0.12 | 14 / -7 | 0.43 / -0.21 | 0.526 | -6 | 0.37 | dead |
| b gap>5% FADE strong, gap down | 9 | 170 | -37 | -0.86 | -0.96 | -64 / -17 | -1.10 / -0.29 | 0.334 | 13 | 0.87 | dead |
| a PEAD EPS surprise L/S | 5 | 3241 | -8 | -1.20 | -1.26 | -4 / -11 | -0.46 / -1.21 | 0.274 | -11 | 0.35 | dead |
| b gap>5% FADE close strong (in gap dir) | 9 | 370 | -51 | -1.84 | -1.81 | -44 / -57 | -1.24 / -1.39 | 0.179 | -12 | 0.93 | dead |
| a PEAD EPS surprise short bottom third | 60 | 1388 | -75 | -1.99 | -1.95 | -84 / -64 | -1.65 / -1.14 | 0.160 | -170 | 0.00 | dead |
| a PEAD EPS surprise long top third | 5 | 1844 | -19 | -2.08 | -2.18 | -24 / -15 | -1.73 / -1.22 | 0.150 | -3 | 0.96 | dead |
| b gap>5% FADE strong+vol high | 9 | 211 | -71 | -2.19 | -2.39 | -83 / -61 | -2.00 / -1.25 | 0.136 | -13 | 0.94 | dead |
| a PEAD abn open gap short bottom third | 60 | 1783 | -79 | -2.39 | -2.06 | -82 / -77 | -1.73 / -1.66 | 0.116 | -146 | 0.01 | dead |
| a PEAD abn reaction day short bottom third | 60 | 1745 | -88 | -2.54 | -2.31 | -72 / -102 | -1.49 / -2.06 | 0.102 | -147 | 0.03 | dead |
| b gap>5% FADE close mid | 9 | 265 | -102 | -2.80 | -3.17 | -83 / -115 | -1.38 / -2.51 | 0.081 | -15 | 0.99 | dead |
| b gap>5% FADE gap down | 9 | 421 | -80 | -2.90 | -2.96 | -52 / -99 | -1.12 / -2.95 | 0.073 | 13 | 1.00 | dead |
| b gap>5% FADE weak, gap up | 9 | 186 | -118 | -2.90 | -3.27 | -123 / -116 | -1.72 / -2.34 | 0.073 | -31 | 0.99 | dead |
| b gap>5% FADE vol low | 9 | 480 | -91 | -3.16 | -3.22 | -91 / -90 | -1.89 / -2.54 | 0.057 | -13 | 1.00 | dead |
| b gap>5% FADE gap up | 9 | 539 | -102 | -4.13 | -4.59 | -95 / -107 | -2.48 / -3.30 | 0.020 | -31 | 1.00 | dead |
| b gap>5% FADE vol high | 9 | 480 | -94 | -4.17 | -4.74 | -62 / -118 | -1.86 / -3.94 | 0.018 | -12 | 1.00 | dead |
| b gap>5% FADE close weak (against gap) | 9 | 325 | -131 | -4.18 | -4.53 | -110 / -145 | -2.06 / -3.77 | 0.018 | -14 | 1.00 | dead |
| b gap>5% FADE weak+vol high | 9 | 139 | -176 | -4.25 | -4.89 | -117 / -225 | -2.09 / -3.80 | 0.017 | -9 | 1.00 | dead |
| b gap>5% FADE all | 9 | 960 | -92 | -5.14 | -5.20 | -76 / -104 | -2.59 / -4.61 | 0.005 | -13 | 1.00 | dead |
| c pre-earnings run-up short | 10 | 5300 | -41 | -5.44 | -4.67 | -38 / -43 | -3.47 / -4.25 | 0.003 | -24 | 1.00 | dead |

## Incremental check on test d
Short gap below 0 and EPS beat, 5 days: +4bp (t 0.52). Short gap below 0 and EPS miss, 5 days: +37bp (t 2.30). So the miss adds something beyond the gap, but it is small n (546) and borderline. Short miss with gap at or above zero loses money.

## Gap continuation by year (gap above 5% or below -5%, after cost, bp)
Positive in 21 of 23 years. Excluding 2008, 2009, 2020: +70bp, t 3.8. Excluding TSLA, NVDA, META, NFLX, AMD: +55bp, t 2.96. Excluding the five top contributors: +42bp, t 2.27. 2004 to 2014 only: +57bp, t 1.75. Since 2015: +81bp, t 3.81.

## Upcoming earnings, next 3 weeks (to 19 Oct 2026), UK time
UK is on BST until 25 Oct. Times are Yahoo's, may be estimates.
```
   t                  et                   UK   est
  MU Wed 30 Sep 16:00 ET Wed 30 Sep 21:00 BST 31.59
 NKE Thu 01 Oct 16:00 ET Thu 01 Oct 21:00 BST  0.44
 PEP Thu 08 Oct 08:00 ET Thu 08 Oct 13:00 BST  2.30
 JPM Tue 13 Oct 08:00 ET Tue 13 Oct 13:00 BST  5.91
 WFC Tue 13 Oct 08:00 ET Tue 13 Oct 13:00 BST  1.85
   C Tue 13 Oct 08:00 ET Tue 13 Oct 13:00 BST  2.64
  GS Tue 13 Oct 08:00 ET Tue 13 Oct 13:00 BST 15.39
 UNH Tue 13 Oct 08:00 ET Tue 13 Oct 13:00 BST  4.15
 JNJ Tue 13 Oct 08:00 ET Tue 13 Oct 13:00 BST  2.45
 BAC Wed 14 Oct 08:00 ET Wed 14 Oct 13:00 BST  1.17
  MS Wed 14 Oct 08:00 ET Wed 14 Oct 13:00 BST  3.12
 BLK Wed 14 Oct 08:00 ET Wed 14 Oct 13:00 BST 14.25
 ABT Wed 14 Oct 08:00 ET Wed 14 Oct 13:00 BST  1.42
SCHW Thu 15 Oct 08:00 ET Thu 15 Oct 13:00 BST  1.67
next dates outside window (earliest 12): [('GE', '20 Oct'), ('KO', '20 Oct'), ('NFLX', '20 Oct'), ('TMO', '21 Oct'), ('TSLA', '21 Oct'), ('LRCX', '21 Oct'), ('PG', '22 Oct'), ('HON', '22 Oct'), ('INTC', '22 Oct'), ('AXP', '23 Oct'), ('SLB', '23 Oct'), ('UPS', '27 Oct')]
no future date: []
```
