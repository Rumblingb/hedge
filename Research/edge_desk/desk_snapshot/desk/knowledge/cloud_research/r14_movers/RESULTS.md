# R14 Big single stock days (5% to 20%) and how they spread across an industry

Research only. No orders, no accounts, no credentials, no Reddit. Data: 503 current S&P 500 members (Wikipedia list with GICS sector and sub industry), daily prices 2010 to 2 Oct 2026 via yfinance (adjusted), 11 sector ETFs, SPY, VIX. Earnings dates from yfinance get_earnings_dates for all 503 names (about 31,000 reports). Reaction day is the day with the bigger open gap among the report date and the next trading day, so before open and after close reporters are both handled.

Protocol: week clustered t stats, 5bp per side costs on each leg (stock leg plus SPY or ETF hedge, so 20bp round trip), beta hedge vs SPY (trailing 250 day beta) or vs the sector ETF, two time halves (before and after 1 Jul 2018), random date placebo, P(mean>0) after a 50% haircut of the net mean (normal approximation using the clustered standard error), gate 0.85. A rule survives only if P is at least 0.85 and both halves are positive.

## Bottom line
1. Nothing new survives. No spillover, continuation or reversal rule clears the gate after costs.
2. The known candidate (earnings gap beyond 5% continues days 2 to 10) does not survive a fair test here. Unhedged, long up gaps for 10 days earns +73bp (t 3.6), which looks like the +49bp finding. But the same stocks on random dates earn +77bp over 10 days. That is today's membership survivorship plus market drift, not an event effect. Hedged against SPY with each stock's own average drift removed, the effect is +4bp gross over 10 days (t 0.6), and negative after costs in both halves. Treat that candidate as dead unless it is retested on point in time membership.
3. Industry information transfer is instant. Peers move the same day (+48bp in the leader's direction after an earnings leader, vs sector ETF). From the leader's close onward there is nothing: next day gross +2bp, 5 days +1bp, 20 days +13bp (not significant). Peers that have not yet reported behave the same as peers that have.
4. The leader's move does not predict peers' own earnings reactions later in the season. Same sign hit rate 50.2%, correlation minus 0.03. Peers just show the usual earnings day premium (about +20 to +45bp).
5. Big days are predictable, but mostly from trailing volatility, which options already price. Earnings days are the other predictor (known calendar).

## Task 1: counts
- 53,193 days with a 5% to 20% close to close move across 2010 to Oct 2026. Average 2,599 per year excluding 2020. By year: 8 to 9 per 1000 stock days in calm years (2013, 2014, 2017), 95 in 2020, 46 in 2022 and 2026, 35 in 2025.
- Up share 52.1% overall. Earnings reaction days that are 5% to 20%: 26.3% of all earnings days (8,156 events, 54.8% up). Earnings window days are only 17.8% of all big days because stress days dominate the count.
- By sector (events per 1000 stock days): IT 44.8, Energy 40.8, Consumer Discretionary 36.9, Communication 33.3, Materials 29.8, Industrials 23.8, Health Care 22.4, Financials 22.4, Real Estate 15.2, Staples 11.0, Utilities 10.4. Staples has the highest earnings share (38%).
- By VIX: under 15 gives 11.2 per 1000 stock days (60.6% up), 15 to 20 gives 18.9 (58.2% up), 20 to 30 gives 35.2 (52.9% up), over 30 gives 132.8 (41.8% up, and 95% of those are not earnings related). The earnings rate barely changes with VIX (3.9 to 6.1), the non earnings rate explodes 17 fold.

## Task 2: industry spillover (main question)
Leader: a stock with a 5% to 20% earnings reaction. Peers: other members of its GICS sub industry (sub industries with at least 3 members), equal weighted, excess vs their sector ETF, signed by the leader direction, measured from the leader's close, peers with their own report inside the window removed. Net is after 20bp. Gross means in bp (all leaders, n about 6,700 events):

| Peers | Day 0 (same day) | Day 1 | 5 days | 20 days |
|---|---|---|---|---|
| All clean peers | +48 (t 24) | +2 | +1 | +13 |
| Not yet reported peers | n/a | +4 | +7 | +27 (n 749) |
| Already reported peers | n/a | minus 1 | +1 | +13 |

Net of cost the long short is negative at 1 and 5 days in both halves (about minus 18 and minus 19bp, which is just the cost). Split by direction at 20 days: up leaders +32bp gross (unreported peers +86bp, n 431, t 1.7, net P 0.79, H1 and H2 both positive), down leaders minus 11bp gross. The up leader result is the best looking but fails the gate, has few events, and is a one sided long result, so survivorship drift in today's members flatters it (the same trap that explained the Task 3 near pass). Idiosyncratic leaders (move beyond 4% vs sector ETF) give the same picture. Non earnings leaders: same story (day 1 gross +5bp, 5 days minus 4bp).

Peers' own later earnings reaction (not yet reported peers, reaction day, vs sector ETF): after an up leader peers react +21.7bp raw, after a down leader +44.2bp raw. Up minus down is minus 22bp (t minus 1.5), so if anything a slight fade, not information transfer. Both halves have the same sign. Placebo draws centre on zero.

Verdict: no tradeable spillover. Peers already moved on the leader's day.

## Task 3: non earnings big moves, continuation or reversal
42,454 events with no earnings inside the window, hedged vs SPY, survivor drift removed, signed so plus means continuation, from the close of the move day, windows containing the next earnings dropped.
- Overall: day 1 +6bp, 5 days minus 17bp, 10 days minus 13bp, 20 days minus 14bp (all t between minus 1.3 and 1.4). That is mild reversal, smaller than costs.
- Conditioning on volume vs 20 day average (under 1.5x, 1.5 to 3x, 3x and above), close location, market move that day, whether peers moved (sector news vs idiosyncratic), and VIX gives 28 cuts. No cut passes the gate after costs in any horizon with both halves positive.
- Closest calls (all fail): idiosyncratic up move with flat peers over 20 days showed +170bp gross (t 2.7, P 0.88) but the same stocks on random dates earn +139bp, and after removing each stock's own drift it is +53bp (t 0.8). Pure survivorship. Moves against the market (stock down 5%+ while market up 1%+) rebound about 3% in 10 days (t minus 3.5 clustered by month, 535 events) but the first half is flat (minus 0.2 t) and all of it sits in the second half, so unstable.
- High volume days (3x and above) show slight day 1 reversal (minus 16bp gross, t minus 1.9). Closing at the extreme of the day continues nothing.

## Task 4: what precedes big days
Target: non earnings 5% to 20% day, base rate 2.2% of stock days. Train on one half, test on the other (and swapped), logit and gradient boosting.
- Trailing 20 day volatility alone: AUC 0.84. Adding VIX, volatility, breadth: 0.85. Everything (volume build up, compression, prior day range, gap, 52 week high and low distance, sector volatility, days since earnings): 0.87.
- Within a day, the top decile of names by score hits 3.3x to 4.3x the base rate. About 80% of that lift comes from the trailing volatility level alone.
- Volatility compression does not precede big days. The opposite: vol expanding (10 day vs 60 day) raises odds (hit 1.0% to 1.6% from bottom to top quintile, calm regime). Volume build up is weak (1.0% to 1.75%). Prior day range is strong (0.16% to 4.0%) but it is volatility again. Far below the 52 week high gives 3.3% vs 0.6% when near the high, also volatility.
- Earnings days: 26.5% hit rate vs 2.2%. The average of the last four reaction sizes splits odds from 10% (bottom fifth) to 46% (top fifth), AUC 0.69, better than volatility (0.62). Useful for choosing which earnings straddles to avoid or buy, but option prices already reflect this. No option data was tested, so edge for options buying is unproven.

## Task 5: entry and exit
No survivor exists, so there is no rule to specify. For the record, the known earnings continuation tested with every variant: entry at close of reaction day, close of day 2, open of day 2; holds 1 to 20 days; stops at 3, 5, 8 percent and targets at 5 and 10 percent (closes only, hedged). Every variant has negative net expectation, best case minus 10bp (stop 5 percent plus target 5 percent) vs minus 16bp with no stop. Stops reduce the win rate (44% to 48%) and do not help. Short side (down gaps) is the better half (+15bp gross at 10 days, t 1.3, net minus 5bp) but it is not significant.

## Caveats
- Survivorship: current members only. It biases every long side upward and was the cause of both near passes. The fix used here is placebo dates and removing each stock's own average drift, which is mild look ahead but only makes the test stricter.
- Earnings timing depends on yfinance dates, which can be off by a day for old reports. Reaction day is picked from the gap, which should fix most of that.
- Costs are conservative at 20bp round trip for stock plus hedge. At 10bp nothing changes: the best gross effects are below 10bp or not significant.
- Overlapping 20 day windows make week clustering generous. Month clustering was used for the closest calls.
- Many cuts were tried (about 28 cuts times 4 horizons in Task 3, 8 sets times 11 columns in Task 2), so any single t near 2.5 is expected by chance.
- Not tested: intraday data, options data, point in time membership, and delisted stocks.

## Files
Code: get_data.py, get_earn.py, build.py, events.py, task1.py to task5.py, t2b.py, t3b.py, lib.py. Data: px.parquet, earn.parquet, er.parquet, events.parquet, panel.pkl. Raw outputs follow.


### raw output t1
```
## T1 counts (2010 to Oct 2026, today's S&P 500 members, 5% to 20% abs daily close to close)
          n    up  earn  down    non  stockdays  per1000sd
year                                                      
2010   2428  1424   438  1004   1990     106777      22.74
2011   4467  2235   521  2232   3946     109138      40.93
2012   1495   897   425   598   1070     109831      13.61
2013   1062   642   379   420    683     113011       9.40
2014   1095   580   368   515    727     114692       9.55
2015   1620   808   454   812   1166     116108      13.95
2016   2175  1039   493  1136   1682     117500      18.51
2017    988   506   446   482    542     118279       8.35
2018   2220   973   596  1247   1624     118949      18.66
2019   1739   911   535   828   1204     121082      14.36
2020  11604  6105   690  5499  10914     122690      94.58
2021   2636  1477   482  1159   2154     123672      21.31
2022   5672  2709   778  2963   4894     123741      45.84
2023   2486  1412   648  1074   1838     123725      20.09
2024   2719  1437   796  1282   1923     125573      21.65
2025   4406  2136   785  2270   3621     125014      35.24
2026   4381  2403   654  1978   3727      93850      46.68
Total 53193, up share 0.521, earnings window share 0.178, rate 26.82 per 1000 stock days
Excluding 2020: avg per year 2599
Earnings reaction days 30959, of which 5-20pct 8156 (26.3%); up share of those 0.548; non earnings up share 0.516
                            n     up  earnshare  per1000sd
sector                                                    
Communication Services   2777  0.532      0.183      33.27
Consumer Discretionary   6936  0.533      0.186      36.90
Consumer Staples         1478  0.478      0.384      11.01
Energy                   3405  0.524      0.080      40.79
Financials               6875  0.500      0.145      22.38
Health Care              5374  0.525      0.230      22.40
Industrials              7493  0.529      0.213      23.76
Information Technology  12712  0.525      0.174      44.81
Materials                2979  0.523      0.144      29.82
Real Estate              1856  0.507      0.130      15.15
Utilities                1308  0.486      0.105      10.40
           n     up  earnshare  per1000sd  earn_per1000sd  non_per1000sd  days%
reg                                                                            
<15     7682  0.606      0.346      11.22            3.89           7.34   34.5
15-20  13774  0.582      0.268      18.92            5.07          13.85   36.7
20-30  15888  0.529      0.151      35.18            5.33          29.85   22.7
>30    15849  0.418      0.046     132.75            6.11         126.63    6.1
             mean   size
reg   kind              
<15   earn  0.573   2660
      non   0.624   5022
15-20 earn  0.557   3691
      non   0.591  10083
20-30 earn  0.522   2407
      non   0.530  13481
>30   earn  0.448    730
      non   0.416  15119```

### raw output t2
```
EARN leaders all             all0     n= 6743 gross=   47.9bp net=   47.9bp t=23.76 | H1   39.9 (t18.0) H2   53.4 (t17.6) P50h=1.00
EARN leaders all             all1     n= 6740 gross=    1.8bp net=  -18.2bp t=-12.18 | H1  -18.5 (t-9.9) H2  -18.0 (t-8.3) P50h=0.00
EARN leaders all             unrep1   n= 4824 gross=    3.8bp net=  -16.2bp t=-7.67 | H1  -15.8 (t-5.6) H2  -16.4 (t-5.5) P50h=0.00
EARN leaders all             rep1     n= 5847 gross=   -1.0bp net=  -21.0bp t=-12.83 | H1  -19.6 (t-9.2) H2  -22.0 (t-9.3) P50h=0.00
EARN leaders all             all5     n= 6479 gross=    0.8bp net=  -19.2bp t=-6.16 | H1  -17.3 (t-3.9) H2  -20.6 (t-4.8) P50h=0.00
EARN leaders all             unrep5   n= 3663 gross=    6.6bp net=  -13.4bp t=-2.67 | H1   -1.6 (t-0.2) H2  -21.8 (t-3.1) P50h=0.09
EARN leaders all             rep5     n= 5844 gross=    0.9bp net=  -19.1bp t=-5.60 | H1  -20.7 (t-4.2) H2  -18.0 (t-3.8) P50h=0.00
EARN leaders all             all20    n= 5894 gross=   12.9bp net=   -7.1bp t=-1.03 | H1   -6.0 (t-0.6) H2   -7.9 (t-0.8) P50h=0.30
EARN leaders all             unrep20  n=  749 gross=   26.8bp net=    6.8bp t= 0.24 | H1    6.8 (t0.2) H2    6.9 (t0.2) P50h=0.55
EARN leaders all             rep20    n= 5784 gross=   12.7bp net=   -7.3bp t=-1.06 | H1   -4.8 (t-0.5) H2   -9.2 (t-1.0) P50h=0.30
EARN leaders all             own      n= 5130 gross=   -8.1bp net=   -8.1bp t=-1.20 | H1   -0.4 (t-0.0) H2  -13.2 (t-1.5) P50h=0.27

EARN up                      all0     n= 3689 gross=   50.2bp net=   50.2bp t=18.29 | H1   40.1 (t13.4) H2   57.7 (t13.7) P50h=1.00
EARN up                      all1     n= 3688 gross=    1.3bp net=  -18.7bp t=-8.82 | H1  -20.7 (t-7.5) H2  -17.3 (t-5.6) P50h=0.00
EARN up                      unrep1   n= 2649 gross=    8.0bp net=  -12.0bp t=-4.10 | H1  -13.5 (t-3.4) H2  -10.8 (t-2.6) P50h=0.02
EARN up                      rep1     n= 3185 gross=   -3.3bp net=  -23.3bp t=-10.08 | H1  -23.2 (t-7.9) H2  -23.4 (t-6.9) P50h=0.00
EARN up                      all5     n= 3555 gross=    7.8bp net=  -12.2bp t=-2.59 | H1  -15.7 (t-2.5) H2   -9.6 (t-1.4) P50h=0.10
EARN up                      unrep5   n= 2027 gross=   19.4bp net=   -0.6bp t=-0.08 | H1   -2.4 (t-0.2) H2    0.8 (t0.1) P50h=0.48
EARN up                      rep5     n= 3183 gross=    7.6bp net=  -12.4bp t=-2.39 | H1  -18.5 (t-2.6) H2   -7.9 (t-1.1) P50h=0.12
EARN up                      all20    n= 3215 gross=   32.4bp net=   12.4bp t= 1.19 | H1   18.0 (t1.2) H2    8.3 (t0.6) P50h=0.72
EARN up                      unrep20  n=  431 gross=   85.5bp net=   65.5bp t= 1.65 | H1   67.1 (t1.3) H2   63.9 (t1.0) P50h=0.79
EARN up                      rep20    n= 3151 gross=   31.3bp net=   11.3bp t= 1.07 | H1   19.9 (t1.3) H2    4.8 (t0.3) P50h=0.70
EARN up                      own      n= 2812 gross=   21.7bp net=   21.7bp t= 2.20 | H1   42.5 (t3.0) H2    6.5 (t0.5) P50h=0.86

EARN down                    all0     n= 3054 gross=   45.0bp net=   45.0bp t=16.62 | H1   39.7 (t11.7) H2   48.5 (t12.5) P50h=1.00
EARN down                    all1     n= 3052 gross=    2.4bp net=  -17.6bp t=-8.14 | H1  -15.7 (t-5.6) H2  -18.8 (t-6.2) P50h=0.00
EARN down                    unrep1   n= 2175 gross=   -1.3bp net=  -21.3bp t=-6.04 | H1  -19.0 (t-4.2) H2  -22.6 (t-4.6) P50h=0.00
EARN down                    rep1     n= 2662 gross=    1.8bp net=  -18.2bp t=-7.65 | H1  -15.0 (t-4.4) H2  -20.4 (t-6.3) P50h=0.00
EARN down                    all5     n= 2924 gross=   -7.8bp net=  -27.8bp t=-4.91 | H1  -19.4 (t-2.3) H2  -33.3 (t-4.4) P50h=0.01
EARN down                    unrep5   n= 1636 gross=   -9.3bp net=  -29.3bp t=-3.03 | H1   -0.5 (t-0.0) H2  -47.6 (t-3.4) P50h=0.06
EARN down                    rep5     n= 2661 gross=   -7.2bp net=  -27.2bp t=-4.74 | H1  -23.6 (t-2.6) H2  -29.6 (t-3.9) P50h=0.01
EARN down                    all20    n= 2679 gross=  -10.6bp net=  -30.6bp t=-2.72 | H1  -36.8 (t-2.4) H2  -26.5 (t-1.7) P50h=0.09
EARN down                    unrep20  n=  318 gross=  -52.6bp net=  -72.6bp t=-1.69 | H1  -91.9 (t-2.0) H2  -59.2 (t-0.9) P50h=0.20
EARN down                    rep20    n= 2633 gross=   -9.6bp net=  -29.6bp t=-2.63 | H1  -36.1 (t-2.3) H2  -25.2 (t-1.6) P50h=0.09
EARN down                    own      n= 2318 gross=  -44.2bp net=  -44.2bp t=-3.99 | H1  -58.4 (t-3.6) H2  -35.5 (t-2.4) P50h=0.02

EARN idio                    all0     n= 6293 gross=   49.4bp net=   49.4bp t=23.92 | H1   41.4 (t17.6) H2   55.0 (t17.8) P50h=1.00
EARN idio                    all1     n= 6290 gross=    0.8bp net=  -19.2bp t=-12.68 | H1  -19.4 (t-9.9) H2  -19.0 (t-8.7) P50h=0.00
EARN idio                    unrep1   n= 4510 gross=    2.5bp net=  -17.5bp t=-8.44 | H1  -17.3 (t-5.9) H2  -17.7 (t-6.2) P50h=0.00
EARN idio                    rep1     n= 5477 gross=   -1.6bp net=  -21.6bp t=-13.03 | H1  -20.1 (t-9.4) H2  -22.7 (t-9.4) P50h=0.00
EARN idio                    all5     n= 6061 gross=    1.8bp net=  -18.2bp t=-5.89 | H1  -13.8 (t-3.5) H2  -21.3 (t-4.8) P50h=0.00
EARN idio                    unrep5   n= 3442 gross=    5.2bp net=  -14.8bp t=-2.86 | H1   -1.1 (t-0.2) H2  -24.7 (t-3.3) P50h=0.08
EARN idio                    rep5     n= 5474 gross=    2.1bp net=  -17.9bp t=-5.33 | H1  -17.2 (t-3.9) H2  -18.4 (t-3.8) P50h=0.00
EARN idio                    all20    n= 5521 gross=   10.5bp net=   -9.5bp t=-1.33 | H1   -5.2 (t-0.6) H2  -12.6 (t-1.2) P50h=0.25
EARN idio                    unrep20  n=  705 gross=   26.5bp net=    6.5bp t= 0.23 | H1   -5.1 (t-0.2) H2   16.6 (t0.4) P50h=0.55
EARN idio                    rep20    n= 5418 gross=   10.3bp net=   -9.7bp t=-1.36 | H1   -3.8 (t-0.4) H2  -13.9 (t-1.4) P50h=0.25
EARN idio                    own      n= 4786 gross=   -8.6bp net=   -8.6bp t=-1.24 | H1   -2.9 (t-0.3) H2  -12.4 (t-1.3) P50h=0.27

EARN idio up                 all0     n= 3454 gross=   51.5bp net=   51.5bp t=18.12 | H1   41.5 (t13.4) H2   59.0 (t13.5) P50h=1.00
EARN idio up                 all1     n= 3453 gross=    0.7bp net=  -19.3bp t=-8.64 | H1  -20.5 (t-7.2) H2  -18.3 (t-5.6) P50h=0.00
EARN idio up                 unrep1   n= 2479 gross=    7.1bp net=  -12.9bp t=-4.27 | H1  -14.6 (t-3.6) H2  -11.5 (t-2.7) P50h=0.02
EARN idio up                 rep1     n= 2991 gross=   -3.9bp net=  -23.9bp t=-10.04 | H1  -22.3 (t-7.7) H2  -25.1 (t-7.1) P50h=0.00
EARN idio up                 all5     n= 3334 gross=    7.8bp net=  -12.2bp t=-2.59 | H1  -12.8 (t-2.0) H2  -11.6 (t-1.8) P50h=0.10
EARN idio up                 unrep5   n= 1900 gross=   17.0bp net=   -3.0bp t=-0.40 | H1   -0.5 (t-0.0) H2   -4.9 (t-0.5) P50h=0.42
EARN idio up                 rep5     n= 2989 gross=    7.5bp net=  -12.5bp t=-2.39 | H1  -16.4 (t-2.2) H2   -9.5 (t-1.3) P50h=0.12
EARN idio up                 all20    n= 3021 gross=   26.8bp net=    6.8bp t= 0.64 | H1   16.3 (t1.0) H2   -0.4 (t-0.0) P50h=0.63
EARN idio up                 unrep20  n=  400 gross=   77.7bp net=   57.7bp t= 1.46 | H1   47.6 (t1.0) H2   68.3 (t1.1) P50h=0.77
EARN idio up                 rep20    n= 2961 gross=   26.4bp net=    6.4bp t= 0.60 | H1   19.0 (t1.2) H2   -3.2 (t-0.2) P50h=0.62
EARN idio up                 own      n= 2628 gross=   21.7bp net=   21.7bp t= 2.18 | H1   40.4 (t2.8) H2    7.9 (t0.6) P50h=0.86

EARN idio down               all0     n= 2839 gross=   46.8bp net=   46.8bp t=16.66 | H1   41.3 (t11.4) H2   50.3 (t12.6) P50h=1.00
EARN idio down               all1     n= 2837 gross=    0.9bp net=  -19.1bp t=-8.83 | H1  -17.9 (t-6.0) H2  -19.8 (t-6.6) P50h=0.00
EARN idio down               unrep1   n= 2031 gross=   -3.2bp net=  -23.2bp t=-6.84 | H1  -20.9 (t-4.3) H2  -24.6 (t-5.4) P50h=0.00
EARN idio down               rep1     n= 2486 gross=    1.1bp net=  -18.9bp t=-7.79 | H1  -17.2 (t-4.9) H2  -20.0 (t-6.1) P50h=0.00
EARN idio down               all5     n= 2727 gross=   -5.6bp net=  -25.6bp t=-4.72 | H1  -15.1 (t-2.0) H2  -32.5 (t-4.3) P50h=0.01
EARN idio down               unrep5   n= 1542 gross=   -9.4bp net=  -29.4bp t=-3.04 | H1   -2.0 (t-0.2) H2  -47.0 (t-3.4) P50h=0.06
EARN idio down               rep5     n= 2485 gross=   -4.5bp net=  -24.5bp t=-4.44 | H1  -18.3 (t-2.3) H2  -28.6 (t-3.8) P50h=0.01
EARN idio down               all20    n= 2500 gross=   -9.2bp net=  -29.2bp t=-2.49 | H1  -33.4 (t-2.1) H2  -26.4 (t-1.6) P50h=0.11
EARN idio down               unrep20  n=  305 gross=  -40.8bp net=  -60.8bp t=-1.43 | H1  -91.1 (t-2.0) H2  -39.7 (t-0.6) P50h=0.24
EARN idio down               rep20    n= 2457 gross=   -9.0bp net=  -29.0bp t=-2.48 | H1  -33.5 (t-2.1) H2  -26.1 (t-1.6) P50h=0.11
EARN idio down               own      n= 2158 gross=  -45.5bp net=  -45.5bp t=-3.89 | H1  -62.4 (t-3.8) H2  -35.2 (t-2.2) P50h=0.03

NON-earn all                 all0     n=37888 gross=   98.9bp net=   98.9bp t=25.47 | H1   82.3 (t23.1) H2  105.3 (t20.2) P50h=1.00
NON-earn all                 all1     n=37844 gross=    5.0bp net=  -15.0bp t=-5.39 | H1  -12.2 (t-3.3) H2  -16.0 (t-4.4) P50h=0.00
NON-earn all                 unrep1   n=21221 gross=    7.5bp net=  -12.5bp t=-3.32 | H1   -9.2 (t-2.1) H2  -13.8 (t-2.8) P50h=0.05
NON-earn all                 rep1     n=33624 gross=    5.9bp net=  -14.1bp t=-4.86 | H1  -11.3 (t-2.8) H2  -15.2 (t-4.1) P50h=0.01
NON-earn all                 all5     n=37487 gross=   -3.5bp net=  -23.5bp t=-3.07 | H1  -20.1 (t-3.0) H2  -24.8 (t-2.4) P50h=0.06
NON-earn all                 unrep5   n=18958 gross=    3.5bp net=  -16.5bp t=-1.94 | H1  -14.2 (t-1.7) H2  -17.4 (t-1.5) P50h=0.17
NON-earn all                 rep5     n=33594 gross=   -3.5bp net=  -23.5bp t=-2.81 | H1  -21.1 (t-2.8) H2  -24.5 (t-2.2) P50h=0.08
NON-earn all                 all20    n=33719 gross=   -1.7bp net=  -21.7bp t=-1.89 | H1  -22.5 (t-2.6) H2  -21.4 (t-1.4) P50h=0.17
NON-earn all                 unrep20  n= 6444 gross=    4.0bp net=  -16.0bp t=-0.77 | H1   -4.5 (t-0.2) H2  -21.0 (t-0.7) P50h=0.35
NON-earn all                 rep20    n=32529 gross=   -2.2bp net=  -22.2bp t=-1.90 | H1  -24.1 (t-2.7) H2  -21.4 (t-1.3) P50h=0.17
NON-earn all                 own      n=21988 gross=   -2.3bp net=   -2.3bp t=-0.36 | H1   -5.6 (t-0.7) H2   -1.0 (t-0.1) P50h=0.43

NON-earn idio                all0     n=20401 gross=  122.5bp net=  122.5bp t=26.33 | H1   94.3 (t22.6) H2  133.3 (t23.2) P50h=1.00
NON-earn idio                all1     n=20356 gross=    4.8bp net=  -15.2bp t=-5.80 | H1  -10.2 (t-4.2) H2  -17.1 (t-4.9) P50h=0.00
NON-earn idio                unrep1   n=12015 gross=    7.7bp net=  -12.3bp t=-3.13 | H1   -9.3 (t-2.8) H2  -13.5 (t-2.5) P50h=0.06
NON-earn idio                rep1     n=17924 gross=    5.7bp net=  -14.3bp t=-5.34 | H1  -10.0 (t-3.6) H2  -15.9 (t-4.5) P50h=0.00
NON-earn idio                all5     n=20166 gross=   -8.5bp net=  -28.5bp t=-4.27 | H1  -15.2 (t-3.4) H2  -33.5 (t-3.8) P50h=0.02
NON-earn idio                unrep5   n=10771 gross=   -0.4bp net=  -20.4bp t=-2.75 | H1  -12.3 (t-1.5) H2  -23.7 (t-2.4) P50h=0.08
NON-earn idio                rep5     n=17899 gross=   -9.5bp net=  -29.5bp t=-4.06 | H1  -17.0 (t-3.6) H2  -34.2 (t-3.5) P50h=0.02
NON-earn idio                all20    n=18060 gross=   -4.0bp net=  -24.0bp t=-2.23 | H1  -17.7 (t-1.7) H2  -26.4 (t-1.8) P50h=0.13
NON-earn idio                unrep20  n= 3704 gross=   21.8bp net=    1.8bp t= 0.08 | H1    2.0 (t0.1) H2    1.7 (t0.1) P50h=0.52
NON-earn idio                rep20    n=17365 gross=   -5.1bp net=  -25.1bp t=-2.28 | H1  -20.9 (t-2.0) H2  -26.7 (t-1.8) P50h=0.13
NON-earn idio                own      n=12368 gross=   -0.0bp net=   -0.0bp t=-0.01 | H1   -1.3 (t-0.2) H2    0.5 (t0.1) P50h=0.50

PLACEBO EARN leaders all     all0     n= 6518 gross=    0.1bp net=    0.1bp t= 0.10 | H1   -3.2 (t-1.9) H2    2.4 (t1.3) P50h=0.52
PLACEBO EARN leaders all     all1     n= 6518 gross=    0.0bp net=  -20.0bp t=-15.40 | H1  -21.8 (t-13.1) H2  -18.8 (t-10.1) P50h=0.00
PLACEBO EARN leaders all     unrep1   n= 4102 gross=   -2.0bp net=  -22.0bp t=-11.45 | H1  -20.8 (t-7.4) H2  -22.9 (t-8.7) P50h=0.00
PLACEBO EARN leaders all     rep1     n= 5704 gross=   -0.0bp net=  -20.0bp t=-12.88 | H1  -23.0 (t-12.5) H2  -17.9 (t-7.9) P50h=0.00
PLACEBO EARN leaders all     all5     n= 6444 gross=    4.6bp net=  -15.4bp t=-5.18 | H1  -17.6 (t-4.2) H2  -13.9 (t-3.4) P50h=0.00
PLACEBO EARN leaders all     unrep5   n= 3599 gross=    8.4bp net=  -11.6bp t=-2.32 | H1   -9.5 (t-1.3) H2  -13.1 (t-1.9) P50h=0.12
PLACEBO EARN leaders all     rep5     n= 5702 gross=    3.7bp net=  -16.3bp t=-4.76 | H1  -19.3 (t-4.0) H2  -14.2 (t-3.0) P50h=0.01
PLACEBO EARN leaders all     all20    n= 5825 gross=   -0.2bp net=  -20.2bp t=-3.15 | H1  -11.6 (t-1.4) H2  -26.3 (t-2.9) P50h=0.06
PLACEBO EARN leaders all     unrep20  n= 1173 gross=  -11.4bp net=  -31.4bp t=-1.65 | H1    2.5 (t0.1) H2  -55.7 (t-2.0) P50h=0.20
PLACEBO EARN leaders all     rep20    n= 5593 gross=    1.3bp net=  -18.7bp t=-2.92 | H1   -9.8 (t-1.1) H2  -25.1 (t-2.8) P50h=0.07
PLACEBO EARN leaders all     own      n= 4247 gross=   -3.9bp net=   -3.9bp t=-0.57 | H1   -1.3 (t-0.1) H2   -5.7 (t-0.6) P50h=0.39
PLACEBO EARN leaders all     all0     n= 6524 gross=    0.3bp net=    0.3bp t= 0.20 | H1    1.3 (t0.7) H2   -0.5 (t-0.3) P50h=0.54
PLACEBO EARN leaders all     all1     n= 6525 gross=   -2.1bp net=  -22.1bp t=-16.14 | H1  -22.6 (t-12.1) H2  -21.7 (t-11.3) P50h=0.00
PLACEBO EARN leaders all     unrep1   n= 4090 gross=   -3.7bp net=  -23.7bp t=-11.03 | H1  -21.0 (t-7.6) H2  -25.6 (t-8.3) P50h=0.00
PLACEBO EARN leaders all     rep1     n= 5733 gross=   -1.6bp net=  -21.6bp t=-13.49 | H1  -23.5 (t-10.5) H2  -20.2 (t-9.1) P50h=0.00
PLACEBO EARN leaders all     all5     n= 6457 gross=    1.7bp net=  -18.3bp t=-6.57 | H1  -19.5 (t-5.3) H2  -17.4 (t-4.4) P50h=0.00
PLACEBO EARN leaders all     unrep5   n= 3637 gross=   -0.8bp net=  -20.8bp t=-4.36 | H1  -13.6 (t-2.2) H2  -25.9 (t-3.8) P50h=0.01
PLACEBO EARN leaders all     rep5     n= 5731 gross=   -1.0bp net=  -21.0bp t=-6.10 | H1  -23.5 (t-5.0) H2  -19.2 (t-4.0) P50h=0.00
PLACEBO EARN leaders all     all20    n= 5847 gross=   -1.1bp net=  -21.1bp t=-3.31 | H1  -14.0 (t-1.6) H2  -26.0 (t-2.9) P50h=0.05
PLACEBO EARN leaders all     unrep20  n= 1160 gross=   -6.4bp net=  -26.4bp t=-1.38 | H1  -37.7 (t-1.4) H2  -18.3 (t-0.7) P50h=0.24
PLACEBO EARN leaders all     rep20    n= 5622 gross=   -1.0bp net=  -21.0bp t=-3.29 | H1  -12.3 (t-1.4) H2  -27.1 (t-3.0) P50h=0.05
PLACEBO EARN leaders all     own      n= 4222 gross=    4.6bp net=    4.6bp t= 0.61 | H1    6.1 (t0.6) H2    3.5 (t0.3) P50h=0.62
PLACEBO EARN idio            all0     n= 6061 gross=    2.1bp net=    2.1bp t= 1.60 | H1    4.3 (t2.6) H2    0.6 (t0.3) P50h=0.79
PLACEBO EARN idio            all1     n= 6062 gross=   -0.2bp net=  -20.2bp t=-15.42 | H1  -16.9 (t-9.2) H2  -22.6 (t-12.5) P50h=0.00
PLACEBO EARN idio            unrep1   n= 3808 gross=    2.8bp net=  -17.2bp t=-7.43 | H1  -15.7 (t-5.3) H2  -18.3 (t-5.4) P50h=0.00
PLACEBO EARN idio            rep1     n= 5334 gross=   -0.6bp net=  -20.6bp t=-13.37 | H1  -17.9 (t-8.1) H2  -22.5 (t-10.7) P50h=0.00
PLACEBO EARN idio            all5     n= 5988 gross=    5.4bp net=  -14.6bp t=-5.15 | H1  -14.4 (t-3.6) H2  -14.7 (t-3.8) P50h=0.01
PLACEBO EARN idio            unrep5   n= 3328 gross=    9.9bp net=  -10.1bp t=-2.02 | H1  -13.0 (t-2.0) H2   -8.0 (t-1.1) P50h=0.16
PLACEBO EARN idio            rep5     n= 5326 gross=    1.6bp net=  -18.4bp t=-5.20 | H1  -20.0 (t-4.1) H2  -17.2 (t-3.5) P50h=0.00
PLACEBO EARN idio            all20    n= 5459 gross=    8.7bp net=  -11.3bp t=-1.71 | H1  -18.4 (t-2.0) H2   -6.3 (t-0.7) P50h=0.20
PLACEBO EARN idio            unrep20  n= 1142 gross=   25.8bp net=    5.8bp t= 0.25 | H1   -8.7 (t-0.3) H2   17.2 (t0.5) P50h=0.55
PLACEBO EARN idio            rep20    n= 5235 gross=    4.4bp net=  -15.6bp t=-2.42 | H1  -19.6 (t-2.1) H2  -12.8 (t-1.5) P50h=0.11
PLACEBO EARN idio            own      n= 3925 gross=    1.8bp net=    1.8bp t= 0.25 | H1    3.2 (t0.3) H2    0.8 (t0.1) P50h=0.55
PLACEBO EARN idio            all0     n= 6075 gross=    0.3bp net=    0.3bp t= 0.24 | H1    1.9 (t1.1) H2   -0.8 (t-0.5) P50h=0.55
PLACEBO EARN idio            all1     n= 6070 gross=    1.2bp net=  -18.8bp t=-14.77 | H1  -18.4 (t-11.0) H2  -19.1 (t-10.5) P50h=0.00
PLACEBO EARN idio            unrep1   n= 3811 gross=    0.3bp net=  -19.7bp t=-9.29 | H1  -17.3 (t-5.8) H2  -21.5 (t-7.3) P50h=0.00
PLACEBO EARN idio            rep1     n= 5343 gross=    1.8bp net=  -18.2bp t=-12.61 | H1  -18.1 (t-9.4) H2  -18.3 (t-8.9) P50h=0.00
PLACEBO EARN idio            all5     n= 6021 gross=    2.0bp net=  -18.0bp t=-6.08 | H1  -16.8 (t-4.4) H2  -18.7 (t-4.4) P50h=0.00
PLACEBO EARN idio            unrep5   n= 3373 gross=    2.7bp net=  -17.3bp t=-3.41 | H1   -8.8 (t-1.5) H2  -23.4 (t-3.1) P50h=0.04
PLACEBO EARN idio            rep5     n= 5347 gross=    1.3bp net=  -18.7bp t=-5.57 | H1  -18.4 (t-4.2) H2  -18.9 (t-3.9) P50h=0.00
PLACEBO EARN idio            all20    n= 5462 gross=   -5.6bp net=  -25.6bp t=-3.91 | H1  -20.3 (t-2.3) H2  -29.2 (t-3.2) P50h=0.03
PLACEBO EARN idio            unrep20  n= 1146 gross=   -9.1bp net=  -29.1bp t=-1.46 | H1   -8.1 (t-0.3) H2  -44.9 (t-1.5) P50h=0.23
PLACEBO EARN idio            rep20    n= 5253 gross=   -5.6bp net=  -25.6bp t=-3.87 | H1  -18.9 (t-2.0) H2  -30.3 (t-3.3) P50h=0.03
PLACEBO EARN idio            own      n= 3916 gross=   -0.1bp net=   -0.1bp t=-0.01 | H1   21.6 (t2.2) H2  -15.6 (t-1.5) P50h=0.50```

### raw output t2b
```
## T2b peers own earnings reaction (raw excess vs sector ETF, unreported peers, reaction day), by leader direction
EARN leaders all: peers raw reaction after UP leader 21.7bp (t2.2, n2812), after DOWN leader 44.2bp (t4.0, n2318); up minus down -22.4bp t=-1.51
   H1: up 42.5 down 58.4 diff -16.0 t=-0.75
   H2: up 6.5 down 35.5 diff -29.0 t=-1.43
EARN idio: peers raw reaction after UP leader 21.7bp (t2.2, n2628), after DOWN leader 45.5bp (t3.9, n2158); up minus down -23.7bp t=-1.54
   H1: up 40.4 down 62.4 diff -22.0 t=-1.01
   H2: up 7.9 down 35.2 diff -27.3 t=-1.30
corr(leader ret, peer own reaction) = -0.026 (n=5130)
same sign hit rate of peer reaction vs leader direction: 0.502```

### raw output t3_demeaned
```
## T3 (SURVIVOR-ALPHA REMOVED: each stock own average fwd return subtracted) non-earnings 5-20% moves. signed so + = continuation. beta adj vs SPY, from close t, windows containing earnings dropped. cost 20bp (stock+hedge, 5bp/side each). cells: gross bp (t) ; net P50h
cut                              n | h=1  gross(t) net/P        | h=5  gross(t) net/P        | h=10 gross(t) net/P        | h=20 gross(t) net/P       
ALL                          42454 |    5.6(  1.4)  -14.4/0.04  |  -17.5( -1.3)  -37.5/0.09  |  -13.3( -0.9)  -33.3/0.13  |  -13.9( -0.6)  -33.9/0.22 
up                           21842 |    6.8(  1.2)  -13.2/0.13  |  -31.2( -2.2)  -51.2/0.04  |  -21.7( -1.2)  -41.7/0.13  |  -32.4( -1.0)  -52.4/0.21 
down                         20612 |    4.3(  0.7)  -15.7/0.11  |   -3.0( -0.1)  -23.0/0.35  |   -4.3( -0.2)  -24.3/0.33  |    5.2(  0.1)  -14.8/0.43 
vr<1.5                       24899 |    7.5(  1.7)  -12.5/0.08  |  -29.3( -2.1)  -49.3/0.04  |  -20.1( -1.2)  -40.1/0.11  |  -27.8( -1.0)  -47.8/0.20 
vr1.5-3                      14396 |    7.0(  1.2)  -13.0/0.12  |    2.6(  0.1)  -17.4/0.33  |   -0.7( -0.0)  -20.7/0.29  |    7.2(  0.3)  -12.8/0.39 
vr>=3                         3159 |  -16.1( -1.9)  -36.1/0.01  |  -15.1( -1.1)  -35.1/0.10  |  -15.7( -0.8)  -35.7/0.18  |    1.2(  0.0)  -18.8/0.38 
vr>=5                          918 |   -3.8( -0.3)  -23.8/0.16  |  -25.5( -1.1)  -45.5/0.15  |  -37.3( -1.0)  -57.3/0.22  |  -20.5( -0.4)  -40.5/0.36 
sclv<.33 (faded)               963 |   36.9(  1.9)   16.9/0.67  |  -19.6( -0.5)  -39.6/0.32  |  -52.6( -0.9)  -72.6/0.27  |   22.0(  0.3)    2.0/0.50 
sclv mid                      4776 |   21.4(  2.1)    1.4/0.53  |  -24.1( -0.7)  -44.1/0.27  |  -26.4( -0.7)  -46.4/0.26  |    4.8(  0.1)  -15.2/0.44 
sclv>=.67 (held)             36715 |    2.7(  0.7)  -17.3/0.02  |  -16.6( -1.4)  -36.6/0.06  |  -10.5( -0.8)  -30.5/0.13  |  -17.3( -0.8)  -37.3/0.19 
sclv>=.9                     20239 |   -3.5( -0.8)  -23.5/0.00  |  -23.7( -2.5)  -43.7/0.01  |  -13.2( -1.0)  -33.2/0.11  |  -15.1( -0.7)  -35.1/0.21 
mkt calm |m|<.5%              8809 |   10.3(  1.1)   -9.7/0.31  |   -2.0( -0.1)  -22.0/0.29  |  -10.6( -0.5)  -30.6/0.23  |  -15.6( -0.6)  -35.6/0.25 
mkt same dir >=1.5%          21291 |    2.7(  0.4)  -17.3/0.13  |  -19.7( -0.8)  -39.7/0.22  |  -16.2( -0.7)  -36.2/0.23  |  -27.0( -0.8)  -47.0/0.24 
mkt opp >=1%                  1000 |   27.7(  0.7)    7.7/0.54  | -127.0( -2.4) -147.0/0.08  | -222.2( -3.1) -242.2/0.04  | -223.6( -2.4) -243.6/0.10 
idio |x|>=5%                 17313 |    9.8(  1.7)  -10.2/0.19  |  -34.3( -2.0)  -54.3/0.06  |  -35.4( -1.7)  -55.4/0.09  |  -28.9( -1.0)  -48.9/0.21 
idio<3%(mkt driven)          13067 |    3.6(  0.5)  -16.4/0.12  |    3.7(  0.2)  -16.3/0.30  |   20.5(  1.2)    0.5/0.51  |    4.8(  0.2)  -15.2/0.38 
peers flat <.5%               3151 |   -5.4( -0.7)  -25.4/0.04  |    8.8(  0.5)  -11.2/0.37  |   13.4(  0.6)   -6.6/0.44  |   24.0(  0.6)    4.0/0.52 
peers same dir>=1.5%         30195 |    7.5(  1.6)  -12.5/0.10  |  -21.4( -1.3)  -41.4/0.11  |  -16.4( -0.9)  -36.4/0.15  |  -19.8( -0.7)  -39.8/0.23 
peers opp<=-1%                1200 |   11.6(  0.7)   -8.4/0.40  |   16.6(  0.6)   -3.4/0.48  |   -7.8( -0.2)  -27.8/0.37  |   -4.5( -0.1)  -24.5/0.42 
vix<20                       14103 |    4.2(  0.9)  -15.8/0.05  |  -11.6( -1.3)  -31.6/0.04  |    9.0(  0.7)  -11.0/0.33  |    8.5(  0.4)  -11.5/0.38 
vix20-30                     13303 |    4.1(  0.6)  -15.9/0.14  |   -8.4( -0.6)  -28.4/0.17  |  -10.0( -0.5)  -30.0/0.24  |  -10.2( -0.3)  -30.2/0.33 
vix>=30                      15048 |    8.2(  1.0)  -11.8/0.23  |  -30.8( -0.9)  -50.8/0.23  |  -35.6( -1.1)  -55.6/0.19  |  -37.0( -0.8)  -57.0/0.27 
idio&vr>=3&calm               2051 |  -10.8( -1.4)  -30.8/0.03  |   -7.3( -0.5)  -27.3/0.18  |  -18.7( -0.9)  -38.7/0.17  |  -26.0( -0.8)  -46.0/0.23 
down&vr>=3&faded(close hi)     147 |  -31.8( -1.2)  -51.8/0.16  |   -1.7( -0.0)  -21.7/0.46  |  -69.2( -0.6)  -89.2/0.34  |  -50.8( -0.3)  -70.8/0.41 
up&vr>=3&held                  942 |  -21.6( -1.7)  -41.6/0.05  |  -28.4( -1.3)  -48.4/0.14  |  -23.9( -0.8)  -43.9/0.22  |  -33.5( -0.7)  -53.5/0.28 
up idio peers flat            1372 |   -4.3( -0.4)  -24.3/0.12  |   -9.4( -0.4)  -29.4/0.29  |   -0.4( -0.0)  -20.4/0.39  |   52.8(  0.8)   32.8/0.60 
down idio peers flat          1125 |    5.5(  0.4)  -14.5/0.29  |   38.1(  1.5)   18.1/0.64  |   45.9(  1.2)   25.9/0.64  |   15.4(  0.2)   -4.6/0.49 ```

### raw output t3b
```
UP idio peersflat h=10 cl=week n=1205 gross=55bp t=1.45 net=35 P50h=0.68 | H1 40(t1.1,n457) H2 64(t1.1,n748)
UP idio peersflat h=10 cl=month n=1205 gross=55bp t=1.16 net=35 P50h=0.64 | H1 40(t1.0,n457) H2 64(t0.9,n748)
UP idio peersflat h=20 cl=week n=1018 gross=170bp t=2.69 net=150 P50h=0.88 | H1 175(t3.0,n384) H2 167(t1.8,n634)
UP idio peersflat h=20 cl=month n=1018 gross=170bp t=2.08 net=150 P50h=0.82 | H1 175(t2.8,n384) H2 167(t1.3,n634)
UP peersflat (any idio) h=20 cl=month n=1281 gross=147bp t=2.14 net=127 P50h=0.82 | H1 128(t2.1,n454) H2 157(t1.6,n827)
UP idio peers<1% h=20 cl=month n=1911 gross=147bp t=2.39 net=127 P50h=0.85 | H1 133(t2.4,n699) H2 155(t1.7,n1212)
UP idio peers<.3% h=20 cl=month n=635 gross=216bp t=2.11 net=196 P50h=0.83 | H1 147(t2.0,n253) H2 263(t1.6,n382)
UP idio peers>=.5 h=20 cl=month n=5257 gross=66bp t=1.12 net=46 P50h=0.65 | H1 37(t0.8,n1277) H2 76(t1.0,n3980)
UP idio all h=20 cl=month n=6682 gross=83bp t=1.53 net=63 P50h=0.72 | H1 81(t1.8,n1805) H2 84(t1.2,n4877)
c1 h20 by year (n, mean bp): 2010:69,383, 2011:58,-113, 2012:64,62, 2013:56,59, 2014:56,319, 2015:71,93, 2016:54,173, 2017:59,237, 2018:66,-62, 2019:70,422, 2020:118,375, 2021:93,14, 2022:65,-25, 2023:91,717, 2024:152,-201, 2025:128,386, 2026:102,60
c1 h20 vs sector ETF: mean 210bp t=2.54 n=1018
placebo c1 h20 mean over 20 draws: 139bp, sd of draws 41bp, max 201
MKT opp>=1% up stock h=5 cl=month n=400 gross=-12bp t=-0.23 net=-32 P50h=0.38 | H1 -3(t-0.0,n82) H2 -14(t-0.2,n318)
MKT opp>=1% up stock h=10 cl=month n=380 gross=-68bp t=-0.54 net=-88 P50h=0.36 | H1 99(t0.7,n77) H2 -110(t-0.8,n303)
MKT opp>=1% down stock h=5 cl=month n=535 gross=-213bp t=-2.25 net=-233 P50h=0.11 | H1 90(t1.6,n95) H2 -279(t-2.7,n440)
MKT opp>=1% down stock h=10 cl=month n=499 gross=-339bp t=-3.49 net=-359 P50h=0.03 | H1 -16(t-0.2,n86) H2 -406(t-4.0,n413)```

### raw output t4
```
## T4 predict non earnings 5-20pct move on day t from info at close t-1. earnings window days excluded. train/test swapped halves. base rate 0.0220
vol20 only                 train H1 test H2: AUC logit 0.841 gbm 0.840 | gbm AUC vix<25 only 0.817 | within-day top decile lift 3.33x (hit 10.2% vs base 3.1%)
vol20 only                 train H2 test H1: AUC logit 0.835 gbm 0.834 | gbm AUC vix<25 only 0.817 | within-day top decile lift 3.80x (hit 4.6% vs base 1.2%)
vol20+vix                  train H1 test H2: AUC logit 0.851 gbm 0.846 | gbm AUC vix<25 only 0.809 | within-day top decile lift 3.29x (hit 10.1% vs base 3.1%)
vol20+vix                  train H2 test H1: AUC logit 0.845 gbm 0.838 | gbm AUC vix<25 only 0.810 | within-day top decile lift 3.62x (hit 4.4% vs base 1.2%)
vol20+vol60+vix            train H1 test H2: AUC logit 0.858 gbm 0.848 | gbm AUC vix<25 only 0.830 | within-day top decile lift 3.36x (hit 10.3% vs base 3.1%)
vol20+vol60+vix            train H2 test H1: AUC logit 0.855 gbm 0.851 | gbm AUC vix<25 only 0.833 | within-day top decile lift 4.08x (hit 4.9% vs base 1.2%)
ALL                        train H1 test H2: AUC logit 0.871 gbm 0.866 | gbm AUC vix<25 only 0.847 | within-day top decile lift 3.70x (hit 11.4% vs base 3.1%)
ALL                        train H2 test H1: AUC logit 0.871 gbm 0.874 | gbm AUC vix<25 only 0.856 | within-day top decile lift 4.27x (hit 5.1% vs base 1.2%)
ALL minus vol/vix level    train H1 test H2: AUC logit 0.855 gbm 0.858 | gbm AUC vix<25 only 0.838 | within-day top decile lift 3.57x (hit 11.0% vs base 3.1%)
ALL minus vol/vix level    train H2 test H1: AUC logit 0.852 gbm 0.868 | gbm AUC vix<25 only 0.848 | within-day top decile lift 4.13x (hit 5.0% vs base 1.2%)
univariate AUC (full, vix<25 only):
lvol20 0.828, lvol60 0.840, compress 0.551, compress5 0.536, vr1 0.561, vr5 0.552, range1 0.810, rangeavg 0.579, absret1 0.682, gap1 0.664, d52h 0.715, d52l 0.602, ret5 0.509, ret20 0.522, secvol 0.642, lvix 0.635, dvix5 0.508, breadth 0.635, dsl 0.508
lvol20 quintile hit% (vix<25): 0.11, 0.25, 0.50, 1.02, 4.21
vr1 quintile hit% (vix<25): 1.01, 1.05, 1.06, 1.22, 1.75
compress quintile hit% (vix<25): 1.00, 1.06, 1.18, 1.24, 1.62
range1 quintile hit% (vix<25): 0.16, 0.30, 0.54, 1.06, 4.04
d52h quintile hit% (vix<25): 3.25, 1.04, 0.70, 0.53, 0.57
d52l quintile hit% (vix<25): 1.30, 0.73, 0.67, 0.80, 2.59
secvol quintile hit% (vix<25): 0.62, 0.80, 1.07, 1.25, 2.35
dsl quintile hit% (vix<25): 1.39, 1.14, 1.14, 1.15, 1.27
EARNINGS days: n=28996, hit rate (5-20% close-to-close) 26.5% (vs non-earn base 2.20%); AUC prior4 avg abs reaction 0.690, AUC vol20 0.621
earn hit% by quintile of prior 4 avg abs reaction: 10.0, 17.9, 24.7, 33.6, 46.2```

### raw output t5
```
## T5 KNOWN candidate (earnings 5-20pct gap continuation) re-tested with survivor drift removed; entry on day 1 = reaction day. signed, hedged vs SPY beta, cost 20bp
entry close day1 (reaction day) hold 1d ALL n= 8146 gross=   7.2 t= 2.45 net= -12.8 P50h=0.02 | netH1   -5.5(t-1.4) netH2  -17.8(t-4.3)
entry close day1 (reaction day) hold 3d ALL n= 8146 gross=   6.9 t= 1.53 net= -13.1 P50h=0.07 | netH1   -8.2(t-1.3) netH2  -16.4(t-2.6)
entry close day1 (reaction day) hold 5d ALL n= 8149 gross=   2.2 t= 0.42 net= -17.8 P50h=0.05 | netH1  -12.2(t-1.6) netH2  -21.6(t-3.0)
entry close day1 (reaction day) hold 10d ALL n= 8147 gross=   3.8 t= 0.55 net= -16.2 P50h=0.12 | netH1  -10.6(t-1.2) netH2  -20.1(t-2.0)
entry close day1 (reaction day) hold 20d ALL n= 8148 gross=   7.0 t= 0.72 net= -13.0 P50h=0.25 | netH1   -0.6(t-0.0) netH2  -21.5(t-1.5)
entry close day1 (reaction day) hold 10d UP long n= 4468 gross=  -5.5 t=-0.57 net= -25.5 P50h=0.09 | netH1  -11.0(t-1.0) netH2  -36.2(t-2.5)
entry close day1 (reaction day) hold 10d DOWN short n= 3679 gross=  15.0 t= 1.26 net=  -5.0 P50h=0.42 | netH1  -10.0(t-0.7) netH2   -1.7(t-0.1)
entry close day2 hold 1d ALL       n= 8141 gross=   0.4 t= 0.15 net= -19.6 P50h=0.00 | netH1  -24.1(t-7.1) netH2  -16.6(t-5.1)
entry close day2 hold 3d ALL       n= 8146 gross=  -4.7 t=-1.13 net= -24.7 P50h=0.00 | netH1  -27.7(t-4.6) netH2  -22.7(t-4.0)
entry close day2 hold 5d ALL       n= 8145 gross=  -2.8 t=-0.55 net= -22.8 P50h=0.01 | netH1  -27.7(t-4.3) netH2  -19.4(t-2.7)
entry close day2 hold 10d ALL      n= 8138 gross=  -2.5 t=-0.35 net= -22.5 P50h=0.05 | netH1  -22.9(t-2.8) netH2  -22.1(t-2.1)
entry close day2 hold 20d ALL      n= 8138 gross=  -2.2 t=-0.22 net= -22.2 P50h=0.13 | netH1  -13.8(t-1.2) netH2  -28.0(t-1.9)
entry close day2 hold 10d UP long  n= 4464 gross=  -7.2 t=-0.72 net= -27.2 P50h=0.09 | netH1  -21.5(t-1.9) netH2  -31.3(t-2.1)
entry close day2 hold 10d DOWN short n= 3674 gross=   3.2 t= 0.28 net= -16.8 P50h=0.24 | netH1  -24.8(t-1.7) netH2  -11.6(t-0.7)
PLACEBO hold 5d: mean 0.2bp sd 5.1 | real 2.2bp | z=0.4
PLACEBO hold 10d: mean -2.8bp sd 5.4 | real 3.8bp | z=1.2
entry OPEN day2, exit close day11  n= 8146 gross=   4.1 t= 0.61 net= -15.9 P50h=0.12 | netH1   -6.1(t-0.7) netH2  -22.7(t-2.3)
stop/target grid (entry close day1, max hold 10d, closes only, hedged): n, mean net bp, win%, avg hold
stop None  target None : n=8129 net= -16.0bp win=49.1% hold=10.0 sd=581bp
stop None  target 0.05 : n=8129 net= -11.4bp win=51.0% hold=8.9 sd=528bp
stop None  target 0.1  : n=8129 net= -14.4bp win=49.3% hold=9.8 sd=562bp
stop 0.03  target None : n=8129 net= -19.3bp win=44.1% hold=7.7 sd=485bp
stop 0.03  target 0.05 : n=8129 net= -13.8bp win=46.1% hold=6.6 sd=435bp
stop 0.03  target 0.1  : n=8129 net= -17.5bp win=44.3% hold=7.5 sd=470bp
stop 0.05  target None : n=8129 net= -16.9bp win=47.6% hold=8.9 sd=522bp
stop 0.05  target 0.05 : n=8129 net= -10.6bp win=49.6% hold=7.8 sd=469bp
stop 0.05  target 0.1  : n=8129 net= -15.1bp win=47.8% hold=8.7 sd=504bp
stop 0.08  target None : n=8129 net= -15.7bp win=48.8% hold=9.6 sd=550bp
stop 0.08  target 0.05 : n=8129 net= -10.4bp win=50.7% hold=8.5 sd=496bp
stop 0.08  target 0.1  : n=8129 net= -14.1bp win=49.0% hold=9.4 sd=531bp
RAW no drift removal, close day1 hold 5d n= 8152 gross=   4.2 t= 0.81 net=   4.2 P50h=0.66 | netH1    9.8(t1.3) netH2    0.4(t0.1)
RAW no drift removal, close day1 hold 10d n= 8149 gross=   7.5 t= 1.10 net=   7.5 P50h=0.71 | netH1   13.5(t1.6) netH2    3.4(t0.3)
RAW UNHEDGED UP only close day1 hold 5d n= 4470 gross=  33.7 t= 2.44 net=  33.7 P50h=0.89 | netH1   23.7(t1.3) netH2   41.0(t2.1)
RAW UNHEDGED UP only close day1 hold 10d n= 4468 gross=  73.5 t= 3.64 net=  73.5 P50h=0.97 | netH1   54.4(t2.1) netH2   87.6(t3.0)```
