# Cross asset research, RESULTS (research only, no orders, no accounts). Run 2026-09-28.

## Protocol used
- Costs: index ETF 1bp per side (2bp round trip), BTC/ETH 10bp per side (20bp round trip). All "net" numbers are after cost, in basis points per trade.
- t stat: clustered by ISO week (for 20 day holds the block is a 28 day bucket). Overlapping holds still overstate n, so I also report a stricter quarter clustered excess confidence (ex_conf_q).
- Edge confidence = Normal CDF of (0.5 x mean net) / clustered standard error, i.e. P(mean>0) after a 50% haircut. Needs >= 0.85.
- Two halves: split at the median event date, reported separately (h1, h2).
- Placebo: 3000 random entries of the same count from all days of the same asset and horizon, same cost. plc_p = share of random draws that beat the signal mean (small is good).
- SURVIVOR = conf >= 0.85 AND both halves positive AND placebo p <= 0.10. For beta assets (QQQ, BTC) I also show excess over the unconditional mean, because drift alone can pass the bar.
- Roughly 190 signal by horizon by direction tests were run in total. At a 0.85 bar, several false passes are expected by luck. Treat every survivor as a lead, not proof.
- Data: yfinance daily (SPY, QQQ, VIX, VIX3M from 2006, BTC from 2014, ETH from 2017), 60m for last ~730 days. Binance futures API returned HTTP 451 and Bybit 403 (blocked). Funding came from BitMEX XBTUSD (2016 to Sep 2026) and Deribit BTC and ETH perpetual (2019 to now), both public read only.

## Bottom line
No candidate clears every bar cleanly. Closest: (1) BTC/ETH next day bounce after a 10% down day (conf 0.84), (2) long QQQ/SPY next day after a VIX jump over 20% (conf 0.82). Everything else is dead or is just beta.
Dead: VIX level and VIX term structure inversion as timing signals, intraday momentum and the closing imbalance proxy, weekend effect, US versus Asia session split, crypto funding as a fade signal, ETH funding.

## Task 1 High volatility regimes (SPY, QQQ, 2008 to 2026; percentile is expanding, no lookahead)
Columns: mean_bp net; uncond_bp = average net return of a random day; ex_bp = excess over that; h1/h2_ex = excess by half; trim3 = mean after dropping the 3 best events.
                          label   n  mean_bp     t  conf   h1_bp  h2_bp  uncond_bp   ex_bp  ex_conf_q   h1_ex   h2_ex  trim3_bp  plc_p  surv
        SPY VIX>exp80pct h1 all 689     6.44  0.75  0.65   -7.15  20.00       3.03    3.41       0.60   -8.43   13.68      1.13   0.24 False
      SPY VIX>exp80pct h1 first  35   -11.02 -0.39  0.42  -23.44   0.71       3.03  -14.05       0.41  -25.88   -3.56    -31.74   0.75 False
           SPY VIX>VIX3M h1 all 477     4.81  0.42  0.58   -1.70  11.30       3.03    1.78       0.54   -3.10    7.48     -2.89   0.38 False
         SPY VIX>VIX3M h1 first  57    -0.34 -0.02  0.50   12.79 -13.02       3.03   -3.37       0.47   11.31  -17.34    -16.24   0.58 False
         SPY VIXjump>20% h1 all 103    42.89  1.83  0.82   42.24  43.54       3.03   39.86       0.82   40.33   39.18     25.12   0.00 False
       SPY VIXjump>20% h1 first  64    30.61  1.63  0.79   45.34  15.88       3.03   27.58       0.75   43.27   11.70     12.00   0.04 False
   SPY VIX>80 & inverted h1 all 340     5.19  0.35  0.57  -12.89  23.27       3.03    2.16       0.54  -10.61   18.96     -5.64   0.38 False
 SPY VIX>80 & inverted h1 first  33     9.43  0.30  0.56   21.06  -1.52       3.03    6.39       0.54   19.17   -6.41    -19.51   0.39 False
        SPY VIX>exp80pct h5 all 689    36.44  1.25  0.73  -24.58  97.29      22.79   13.65       0.59  -38.60   58.06     28.97   0.08 False
      SPY VIX>exp80pct h5 first  35   -16.25 -0.34  0.43    3.79 -35.17      22.79  -39.04       0.34  -15.92  -64.42    -54.84   0.83 False
           SPY VIX>VIX3M h5 all 477    45.30  1.21  0.73   -8.48  98.86      22.79   22.51       0.62  -22.87   72.04     34.54   0.02 False
         SPY VIX>VIX3M h5 first  57    65.31  1.74  0.81   72.66  58.22      22.79   42.52       0.69   58.01   28.69     40.00   0.09 False
         SPY VIXjump>20% h5 all 103    40.21  1.03  0.70   99.11 -17.55      22.79   17.42       0.57   81.44  -46.37     16.63   0.25 False
       SPY VIXjump>20% h5 first  64    43.33  1.28  0.74   60.94  25.72      22.79   20.54       0.61   43.16   -3.10     11.28   0.25 False
   SPY VIX>80 & inverted h5 all 340    47.06  0.96  0.68  -31.49 125.60      22.79   24.26       0.60  -29.08   96.72     31.93   0.03 False
 SPY VIX>80 & inverted h5 first  33    77.92  1.50  0.77   56.31  98.25      22.79   55.12       0.70   38.85   66.78     32.55   0.10 False
       SPY VIX>exp80pct h20 all 689   154.06  1.68  0.80  -68.65 376.13      97.36   56.70       0.64 -135.05  220.19    144.57   0.00 False
     SPY VIX>exp80pct h20 first  35    -3.18 -0.02  0.50  -85.09  74.18      97.36 -100.54       0.35 -168.53  -52.65    -77.75   0.89 False
          SPY VIX>VIX3M h20 all 477   142.71  1.21  0.73  -48.18 332.79      97.36   45.34       0.59 -114.16  220.32    128.89   0.01 False
        SPY VIX>VIX3M h20 first  57    97.99  1.16  0.72  111.37  85.07      97.36    0.63       0.50   43.61  -36.94     61.33   0.51 False
        SPY VIXjump>20% h20 all 103    72.67  0.98  0.69   19.43 124.90      97.36  -24.69       0.44  -59.51    5.74     31.59   0.72 False
      SPY VIXjump>20% h20 first  64    40.75  0.55  0.61   29.20  52.31      97.36  -56.61       0.36  -47.45  -70.10     -1.32   0.83 False
  SPY VIX>80 & inverted h20 all 340   134.78  0.87  0.67 -141.73 411.28      97.36   37.41       0.56 -146.38  291.43    115.27   0.07 False
SPY VIX>80 & inverted h20 first  33    40.05  0.31  0.56   48.33  32.25      97.36  -57.32       0.41  -27.78  -99.98    -35.11   0.78 False
        QQQ VIX>exp80pct h1 all 689    10.94  1.22  0.73   -3.56  25.40       5.01    5.93       0.66   -6.81   17.11      5.86   0.13 False
      QQQ VIX>exp80pct h1 first  35     1.25  0.04  0.51  -15.92  17.48       5.01   -3.75       0.48  -20.81   12.22    -27.03   0.57 False
           QQQ VIX>VIX3M h1 all 477     7.66  0.65  0.63   -5.45  20.72       5.01    2.65       0.56   -8.50   14.77      0.29   0.34 False
         QQQ VIX>VIX3M h1 first  57    -3.80 -0.18  0.46  -14.21   6.24       5.01   -8.81       0.42  -17.11   -0.50    -23.22   0.68 False
         QQQ VIXjump>20% h1 all 103    44.86  1.80  0.82   26.54  62.83       5.01   39.85       0.79   22.91   56.21     24.77   0.00 False
       QQQ VIXjump>20% h1 first  64    30.25  1.42  0.76   28.80  31.70       5.01   25.24       0.71   24.88   25.39     10.49   0.08 False
   QQQ VIX>80 & inverted h1 all 340    10.00  0.67  0.63  -15.88  35.89       5.01    5.00       0.59  -15.63   29.61     -0.34   0.27 False
 QQQ VIX>80 & inverted h1 first  33    15.29  0.43  0.58   24.49   6.63       5.01   10.28       0.55   20.86   -0.63    -20.76   0.33 False
        QQQ VIX>exp80pct h5 all 689    53.89  1.80  0.82    0.59 107.05      32.85   21.05       0.63  -24.18   59.06     48.17   0.03 False
      QQQ VIX>exp80pct h5 first  35   -16.86 -0.29  0.44   29.56 -60.71      32.85  -49.71       0.33   -2.64  -94.91    -64.09   0.85 False
           QQQ VIX>VIX3M h5 all 477    58.43  1.59  0.79  -12.97 129.53      32.85   25.58       0.63  -36.42   92.18     50.16   0.03 False
         QQQ VIX>VIX3M h5 first  57    69.77  1.67  0.80   49.61  89.24      32.85   36.92       0.65   27.13   47.81     35.36   0.16 False
         QQQ VIXjump>20% h5 all 103    66.66  1.66  0.80   94.46  39.40      32.85   33.81       0.66   67.43   -0.29     41.53   0.11 False
       QQQ VIXjump>20% h5 first  64    49.44  1.28  0.74   39.40  59.48      32.85   16.59       0.58   11.81   20.32     15.61   0.34 False
   QQQ VIX>80 & inverted h5 all 340    58.33  1.21  0.73  -49.16 165.82      32.85   25.48       0.60  -58.82  127.37     46.71   0.05 False
 QQQ VIX>80 & inverted h5 first  33    96.12  1.69  0.80   59.34 130.74      32.85   63.27       0.70   32.69   87.80     46.41   0.11 False
       QQQ VIX>exp80pct h20 all 689   236.24  2.38  0.88   31.42 440.47     137.89   98.35       0.69  -79.83  252.18    226.22   0.00  True
     QQQ VIX>exp80pct h20 first  35   -10.46 -0.08  0.48  -24.85   3.13     137.89 -148.36       0.29 -158.63 -143.48   -107.08   0.94 False
          QQQ VIX>VIX3M h20 all 477   217.30  1.69  0.80   -1.81 435.48     137.89   79.40       0.63 -109.20  282.91    202.68   0.00 False
        QQQ VIX>VIX3M h20 first  57    97.27  1.11  0.71   91.66 102.69     137.89  -40.62       0.41  -10.67  -64.81     43.00   0.71 False
        QQQ VIXjump>20% h20 all 103   140.68  1.73  0.81   91.40 189.02     137.89    2.79       0.51  -28.63   29.99     91.08   0.49 False
      QQQ VIXjump>20% h20 first  64    65.71  0.88  0.67   50.94  80.47     137.89  -72.19       0.32  -66.35  -82.35     17.02   0.85 False
  QQQ VIX>80 & inverted h20 all 340   231.98  1.36  0.75 -100.86 564.81     137.89   94.08       0.62 -164.19  408.84    211.55   0.00 False
QQQ VIX>80 & inverted h20 first  33    58.52  0.42  0.58   92.74  26.30     137.89  -79.38       0.38  -22.18 -149.28    -51.57   0.81 False

Read:
- VIX above its 80th percentile and VIX > VIX3M inversion: 1 day is noise (SPY +6bp, QQQ +11bp, t under 1.3). 5 and 20 day means look big, but they are mostly drift plus rebounds. The first half is NEGATIVE for SPY (5d -25bp, 20d -69bp net), so buying elevated VIX has been a knife catching trap in 2008 to 2017 and only paid in 2020 to 2026. Excess over a random day is 14 to 100bp with quarter clustered confidence 0.55 to 0.69. Dead as a timing signal.
- The only nominal pass, QQQ VIX>80pct 20 day (conf 0.88), fails the excess test: excess 98bp, ex_conf 0.69, first half excess -80bp, and the first day of an episode has a 20 day mean of -10bp (n=35). It is beta and a few crisis episodes.
- 1 day VIX jump above 20% is the only buy signal: next day +43bp SPY, +45bp QQQ net, both halves positive (SPY 42/44, QQQ 27/63), placebo p under 0.01, 25bp left after dropping the 3 best. But conf is 0.82 for both (t about 1.8), below 0.85. Not confirmed. Its 5 and 20 day follow through is not distinguishable from drift.
- Shorting any of these regimes loses 40 to 240bp. No short side edge.

## Task 2 Intraday momentum and closing imbalance proxy (60m bars, SPY and QQQ, 712 full days 2023-10 to 2026-09)
Limit: the 60m grid is 09:30, 10:30 ... 14:30, 15:30. The last bar is only 30 minutes (15:30 to 16:00), so "last hour" is the last half hour, and "first 5.5 hours" is prior close to 15:30 (6 hours). Real MOC imbalance feeds (NYSE and Nasdaq order imbalance publications at 15:50) are not free, so this is only a price proxy.
Regression of last bar return on the prior close to 10:30 return: slope about -0.6bp per 1sd (SPY, t=-0.5) and -0.07bp (QQQ, t=-0.05). Prior close to 15:30 move: -0.9bp per 1sd (t -0.7) and -0.7bp (t -0.5). The Gao Han Li Zhou effect is not present in this sample.
                    label   n  gross_bp  mean_bp     t  conf  h1_bp  h2_bp  surv
      SPY r_first all mom 712     -0.42    -2.42 -2.91  0.07  -2.79  -2.04 False
     SPY r_first all fade 712      0.42    -1.58 -1.90  0.17  -1.21  -1.96 False
   SPY r_first top1sd mom 162     -2.89    -4.89 -2.19  0.14  -7.24  -2.54 False
  SPY r_first top1sd fade 162      2.89     0.89  0.40  0.58   3.24  -1.46 False
 SPY r_first top0.5sd mom 334     -0.99    -2.99 -2.45  0.11  -3.17  -2.82 False
SPY r_first top0.5sd fade 334      0.99    -1.01 -0.82  0.34  -0.83  -1.18 False
         SPY r_am all mom 712     -1.93    -3.93 -5.22  0.00  -3.73  -4.14 False
        SPY r_am all fade 712      1.93    -0.07 -0.09  0.48  -0.27   0.14 False
      SPY r_am top1sd mom 166     -2.26    -4.26 -2.15  0.14  -5.14  -3.39 False
     SPY r_am top1sd fade 166      2.26     0.26  0.13  0.53   1.14  -0.61 False
    SPY r_am top0.5sd mom 367     -2.44    -4.44 -3.83  0.03  -4.23  -4.65 False
   SPY r_am top0.5sd fade 367      2.44     0.44  0.38  0.58   0.23   0.65 False
      QQQ r_first all mom 712     -0.46    -2.46 -2.25  0.13  -2.94  -1.98 False
     QQQ r_first all fade 712      0.46    -1.54 -1.41  0.24  -1.06  -2.02 False
   QQQ r_first top1sd mom 190     -1.89    -3.89 -1.69  0.20  -6.39  -1.39 False
  QQQ r_first top1sd fade 190      1.89    -0.11 -0.05  0.49   2.39  -2.61 False
 QQQ r_first top0.5sd mom 367      0.81    -1.19 -0.74  0.36  -2.66   0.27 False
QQQ r_first top0.5sd fade 367     -0.81    -2.81 -1.73  0.19  -1.34  -4.27 False
         QQQ r_am all mom 712     -1.83    -3.83 -3.88  0.03  -4.51  -3.15 False
        QQQ r_am all fade 712      1.83    -0.17 -0.17  0.47   0.51  -0.85 False
      QQQ r_am top1sd mom 187     -0.97    -2.97 -1.57  0.22  -3.13  -2.81 False
     QQQ r_am top1sd fade 187      0.97    -1.03 -0.55  0.39  -0.87  -1.19 False
    QQQ r_am top0.5sd mom 370     -2.94    -4.94 -3.25  0.05  -5.72  -4.16 False
   QQQ r_am top0.5sd fade 370      2.94     0.94  0.62  0.62   1.72   0.16 False
Read: momentum direction loses (gross -0.4 to -2.9bp, less than the 2bp cost). The fade direction has gross +1 to +3bp at best, which the 2bp cost erases (best net +0.9bp, t 0.6, conf under 0.62, halves flip sign). Dead.

## Task 3 Crypto
Day of week (UTC daily bars, bp per day, t, halves) and rules:

== BTC daily 2014-09-18..2026-09-28 n=4394
dow  mean_bp    t   h1    h2
Mon     49.8 3.34 67.6  32.0
Tue      4.9 0.35 10.1  -0.3
Wed     25.7 1.71  8.3  43.0
Thu      0.1 0.01 13.9 -13.7
Fri     21.1 1.54 29.5  12.6
Sat     16.8 1.59 25.9   7.8
Sun      6.9 0.64 -2.3  16.1

== ETH daily 2017-11-10..2026-09-28 n=3245
dow  mean_bp     t    h1    h2
Mon     29.7  1.31  30.4  28.9
Tue     -4.7 -0.23  24.4 -33.7
Wed     36.8  1.66  29.3  44.2
Thu    -27.8 -1.18 -33.6 -22.1
Fri     25.2  1.23  43.5   6.9
Sat     41.0  2.83  76.0   6.0
Sun     14.5  0.81  20.1   9.0
                    label   n  gross_bp  mean_bp     t  conf   h1_bp   h2_bp  plc_p  surv
BTC weekend Fri->Sun long 628     22.75     2.75  0.20  0.54    1.84    3.66   0.75 False
BTC weekday Sun->Fri long 627    103.88    83.88  2.51  0.90  115.60   52.25   0.32 False
   BTC after +10% h1 long  57    -31.09   -51.09 -0.72  0.36   17.67 -117.49   0.85 False
  BTC after +10% h1 short  57     31.09    11.09  0.16  0.53  -57.67   77.49   0.14 False
   BTC after +10% h3 long  57    -79.12   -99.12 -0.83  0.34  -19.18 -176.31   0.95 False
  BTC after +10% h3 short  57     79.12    59.12  0.49  0.60  -20.82  136.31   0.05 False
   BTC after -10% h1 long  44    194.34   174.34  1.88  0.83  113.53  235.15   0.00 False
  BTC after -10% h1 short  44   -194.34  -214.34 -2.31  0.12 -153.53 -275.15   1.00 False
   BTC after -10% h3 long  44    177.51   157.51  1.23  0.73  284.14   30.88   0.09 False
  BTC after -10% h3 short  44   -177.51  -197.51 -1.55  0.22 -324.14  -70.88   0.91 False
ETH weekend Fri->Sun long 464     54.69    34.69  1.55  0.78   74.78   -5.39   0.21 False
ETH weekday Sun->Fri long 463     58.13    38.13  0.79  0.65   74.50    1.92   0.72 False
   ETH after +10% h1 long  74      0.05   -19.95 -0.27  0.45   11.72  -51.62   0.63 False
  ETH after +10% h1 short  74     -0.05   -20.05 -0.27  0.45  -51.72   11.62   0.37 False
   ETH after +10% h3 long  74    136.57   116.57  1.05  0.70  193.20   39.94   0.15 False
  ETH after +10% h3 short  74   -136.57  -156.57 -1.41  0.24 -233.20  -79.94   0.84 False
   ETH after -10% h1 long  59    169.71   149.71  2.03  0.85  241.85   60.65   0.00 False
  ETH after -10% h1 short  59   -169.71  -189.71 -2.58  0.10 -281.85 -100.65   1.00 False
   ETH after -10% h3 long  59    159.62   139.62  1.03  0.70   35.74  240.03   0.13 False
  ETH after -10% h3 short  59   -159.62  -179.62 -1.33  0.25  -75.74 -280.03   0.86 False

BTC Monday median bp 26.0 trim top3 bp 42.2 all-day median 10.4
ETH Monday median bp 22.3 trim top3 bp 16.3 all-day median 7.2
                                        label   n  gross_bp  mean_bp     t  conf   h1_bp   h2_bp  plc_p  surv
   BTC long Monday bar (Sun close->Mon close) 628    49.805   29.805 2.001 0.842  47.635  11.976  0.009 False
                            BTC Monday last3y 157    59.355   39.355 1.656 0.796  54.228  24.671  0.011 False
                            BTC Monday last2y 105    30.404   10.404 0.411 0.581  -9.237  29.674  0.134 False
   ETH long Monday bar (Sun close->Mon close) 464    29.663    9.663 0.427 0.584  10.449   8.877  0.255 False
                            ETH Monday last3y 157    51.703   31.703 0.999 0.691  28.541  34.824  0.077 False
                            ETH Monday last2y 105    25.572    5.572 0.152 0.530 -45.967  56.139  0.285 False
BTC/ETH basket next day long after >=10% drop  82   146.737  126.737 2.002 0.842 134.066 119.408  0.001 False
                BTC next day long after <=-5% 242    43.625   23.625 0.821 0.659  -8.613  55.863  0.120 False
                ETH next day long after <=-5% 266    50.155   30.155 0.828 0.660  51.106   9.204  0.107 False
                BTC next day long after <=-7% 105    77.299   57.299 1.132 0.714 -15.155 128.385  0.033 False
                ETH next day long after <=-7% 144    86.832   66.832 1.336 0.748 112.074  21.590  0.032 False
                BTC next day long after <=-8%  76   110.849   90.849 1.448 0.766  34.148 147.549  0.011 False
                ETH next day long after <=-8% 100   172.233  152.233 2.550 0.899 199.321 105.145  0.000  True
               BTC next day long after <=-12%  20   451.882  431.882 2.623 0.905 313.725 550.040  0.000  True
               ETH next day long after <=-12%  37   181.541  161.541 1.590 0.787 103.217 216.796  0.012 False
BTC US minus Asia gross bp/day -3.5 t=-0.48 n=727
ETH US minus Asia gross bp/day -8.9 t=-0.76 n=727
SESSIONS (60m, last 730d), gross per day before cost, net after 20bp round trip/day:
                         label   n  gross_bp  t_gross    gh1   gh2  mean_bp     t  conf  surv
  BTC long Asia 20-04 ET daily 727      1.27     0.32   6.77 -4.21   -18.73 -4.75  0.01 False
BTC long Europe 04-09 ET daily 727      2.30     0.78   3.14  1.45   -17.70 -6.05  0.00 False
  BTC long Late 16-20 ET daily 727      2.26     0.68   2.47  2.05   -17.74 -5.35  0.00 False
    BTC long US 09-16 ET daily 727     -2.21    -0.36   1.76 -6.17   -22.21 -3.59  0.04 False
  ETH long Asia 20-04 ET daily 727      0.34     0.05   8.70 -7.99   -19.66 -2.98  0.07 False
ETH long Europe 04-09 ET daily 727      2.85     0.73   5.41  0.30   -17.15 -4.36  0.01 False
  ETH long Late 16-20 ET daily 727      6.11     1.24   9.13  3.10   -13.89 -2.82  0.08 False
    ETH long US 09-16 ET daily 727     -8.58    -0.93 -11.84 -5.32   -28.58 -3.08  0.06 False

Read:
- Weekend: BTC Fri to Sun long gross 23bp, net +3bp, t 0.2, placebo p 0.75. No weekend effect. Weekday long is just BTC drift (placebo p 0.32). ETH weekend 35bp net, conf 0.78, second half -5bp. Dead. Side finding: Monday bar (Sun close to Mon close) BTC gross +50bp, net +30bp, t 2.0, conf 0.84, halves 48/12bp, last 2 years net +10bp (conf 0.58). Decaying, ETH does not confirm. Not confirmed.
- Sessions (60m, last 730 days): gross return per bucket per day is between -9bp and +6bp with t under 1.3, and a daily round trip costs 20bp. US minus Asia spread -3.5bp (BTC) and -8.9bp (ETH), t -0.5 and -0.8. Dead.
- After a 10% day: after UP 10% days there is no clean edge (BTC fade next day +11bp net, t 0.2; ETH nothing). After DOWN 10% days the next day BOUNCES: BTC +174bp net (n=44, t 1.9, conf 0.83, halves 114/235, placebo p 0.002), ETH +150bp (n=59, t 2.0, conf 0.845, halves 242/61, p 0.004), pooled basket +127bp (n=82, t 2.0, conf 0.84, halves 134/119, p 0.001). Continuation (short) loses. It is right at the threshold and fails 0.85 at the pre set 10% cut. Threshold scan (post hoc, forking paths): every cut from -5% to -12% is positive; ETH at -8% (conf 0.90) and BTC at -12% (0.905) pass but I do not count those. 71% of these days come when BTC is BELOW its 100 day SMA, so it would trade when the trend candidate is flat or out.

Funding (survivors and h3 non overlap rows shown; 72 tests, 7 pass):
                                          label  n  gross_bp  mean_bp     t  conf   h1_bp   h2_bp  plc_p  surv
          BTC bitmex h3 low funding -> long all 90    341.23   321.23  3.06  0.94  337.74  304.72   0.00  True
   BTC bitmex h3 low funding -> long nonoverlap 39    362.46   342.46  2.10  0.85  489.05  203.21   0.00  True
 BTC bitmex h3 high funding -> short nonoverlap 31   -310.55  -330.55 -1.97  0.16 -507.35 -164.79   0.99 False
  BTC bitmex h3 high funding -> long nonoverlap 31    310.55   290.55  1.73  0.81  467.35  124.79   0.01 False
  BTC bitmex h3 low funding -> short nonoverlap 39   -362.46  -382.46 -2.35  0.12 -529.05 -243.21   1.00 False
          BTC bitmex h7 low funding -> long all 90    601.18   581.18  2.84  0.92  678.93  483.42   0.00  True
 BTC deribit h1 high funding -> long nonoverlap 49    141.47   121.47  2.16  0.86   61.91  178.64   0.00  True
  BTC deribit h3 low funding -> long nonoverlap 43    177.96   157.96  1.72  0.81  254.74   65.58   0.05 False
BTC deribit h3 high funding -> short nonoverlap 31   -278.72  -298.72 -2.88  0.08 -349.33 -251.28   1.00 False
        BTC deribit h3 high funding -> long all 99    187.84   167.84  2.46  0.89  208.29  128.19   0.00  True
 BTC deribit h3 high funding -> long nonoverlap 31    278.72   258.72  2.49  0.89  309.33  211.28   0.01  True
 BTC deribit h3 low funding -> short nonoverlap 43   -177.96  -197.96 -2.16  0.14 -294.74 -105.58   0.96 False
 BTC deribit h7 high funding -> long nonoverlap 20    352.23   332.23  2.21  0.87  472.85  191.61   0.09  True
  ETH deribit h3 low funding -> long nonoverlap 29    127.52   107.52  0.78  0.65  -85.97  288.12   0.29 False
ETH deribit h3 high funding -> short nonoverlap 34   -106.05  -126.05 -1.28  0.26 -143.86 -108.25   0.68 False
 ETH deribit h3 high funding -> long nonoverlap 34    106.05    86.05  0.87  0.67  103.86   68.25   0.34 False
 ETH deribit h3 low funding -> short nonoverlap 29   -127.52  -147.52 -1.07  0.30   45.97 -328.12   0.70 False
Read: fading crowded longs (short after top decile funding) is dead, every version loses. The passes are all LONG after extremes at BOTH ends, which points to volatility and drift, not a funding signal. BitMEX low funding long: 48 of 90 events are in 2017 and 23 in 2018; from 2019 on n=19, conf 0.68. Deribit high funding long (2019 to now, n 99): 100% of the signals occur when BTC is above its 100 day SMA, so it is the trend candidate in disguise; excluding 2020 and 2021 conf is 0.83. ETH funding does not replicate anything. Verdict: not additive, not confirmed.

## Task 4 Prediction markets (read only, snapshot 2026-09-28 evening UK; nothing placed)
Current Fed target range 3.75 to 4.00 after the Sep 16 decision. Next FOMC Oct 27 to 28.
- Fed October. Polymarket: hike 25bp 68.5% (plus 50bp+ hike 0.9%), no change 30.5%, cut 0.9% total. Kalshi (upper bound above 4.00): 69 to 70%, above 4.25: 1 to 2%, not a cut: 99 to 100%. Venue gap under 2 points.
- Fed funds futures (CME FedWatch). I could not read CME's own page (needs a browser). Third party sites that mirror it: 65.4% hike (as of Sep 25, centralbank.watch), 66% hike and 34% hold (Sep 28, predictionmarketspicks.com), 72.3% hike (Sep 28, growbeansprout.com). Markets at 68 to 70% sit inside that 65 to 72 range. No gap above 5 points versus futures, but the futures figure itself is uncertain by about 7 points across sources. Check CME directly before acting.
- Kalshi and Polymarket CPI YoY (Sept, released about Oct 14 to 15), payrolls (Sept, Oct 2): agree within 3 points except Kalshi "above 3.7%" 15.5% versus Polymarket cumulative 3.8% or more 9.1% (gap 6.4 points, it is outside the Polymarket bid and ask sums by about 2 points, so it is roughly 1 to 2 points after spreads; not a real arbitrage). Median CPI YoY about 3.6%. Payrolls: 45% for above 100k on Kalshi, 42% on Polymarket.
- Recession 2026: Kalshi 5 to 6% (NBER, starts 2026), Polymarket 8.5% (US recession by end of 2026, different definition). Gap about 3 points, flagged only as a definition difference. Kalshi 2027: 23 to 24%.
- BTC price levels (spot 83,861, 30 day realized vol 41%). Kalshi Oct 2 17:00 ET ladder versus Polymarket Oct 2 12:00 ET ladder: gaps 0.1 to 2.5 points, all below the 5 point flag. Market implied vol looks lower than realized at the money (touch prices imply about 25 to 30%).
- Favourite long shot bias likely: Polymarket "BTC hit in September" tails of 0.1 to 0.4c (at 100k, 97.5k, 72.5k and lower) are priced at the tick floor while the lognormal model is near zero, and 92.5k at 1.3c (model 0.5c) and 75k at 1.1c (model 0.14c) look rich: classic long shot overpricing, do not buy. Mid strikes (87.5k at 9.5c, 85k at 52.5c) are priced BELOW my zero drift model (22c, 70c): consistent with the market using lower vol, so favourites are not obviously overpriced. Kalshi Fed above 4.25% at 1 to 2c and CPI above 3.8% at 3c are also long shot tails with large volume. Kalshi "recession 2027" 23% is the largest thin evidence long shot to watch.

Full ladders: t4.txt.

## Task 5 Ranking (no rule meets every protocol bar; ranked by how close and how additive)
Correlation columns: daily P&L of the rule (flat = 0) versus QQQ daily return.
| # | Rule (one line) | n | Net mean bp | t | Halves bp (h1/h2) | P(edge>0) 50% haircut | Hold | Book fit (corr QQQ) | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Long BTC (and ETH) at the close after a daily drop of 10% or more, sell next close | 82 basket (BTC 44, ETH 59) | +127 (BTC +174, ETH +150) | 2.0 | 134 / 119 | 0.84 (BTC 0.83, ETH 0.845) | 1 day | 0.10 to QQQ, 0.26 to BTC hold; only 29% of signals when BTC above 100d SMA so it fires when trend book is out | Near miss, paper trade. Do not count as confirmed |
| 2 | Long QQQ (or SPY) at close after VIX jumps more than 20% in a day, sell next close | 103 | +45 QQQ, +43 SPY | 1.8 | QQQ 27/63, SPY 42/44 | 0.82 | 1 day | 0.23 to QQQ; fires on 2% of days; adds a crash day bounce to the IBS book | Near miss, paper trade |
| 3 | Long BTC on the Monday bar (Sun close to Mon close) | 628 | +30 | 2.0 | 48 / 12 | 0.84 (last 2 years 0.58) | 1 day | 0.10 to QQQ, 0.41 to BTC hold | Decaying, fails |
| 4 | Long QQQ 20 days when VIX above expanding 80th pct | 689 | +236 | 2.4 (week) | 31 / 440 | 0.88 protocol, 0.69 on excess | 20 days | 0.82 to QQQ | Beta, not an edge |
| 5 | Long BTC 3 days after top decile Deribit funding | 99 | +168 | 2.5 | 208 / 128 | 0.89 (0.83 ex 2020 and 2021) | 3 days | 0.01 to QQQ, but 100% in uptrend, duplicates the SMA trend candidate | Not additive |
Dead: VIX percentile and inversion timing, intraday momentum and MOC proxy, weekend effect, session split, funding fade, BitMEX low funding (2017 to 2018 artifact), ETH funding, short side of every regime signal.

Files (all in /home/claude/research/xasset/): t1.py to t5.py, lib.py, dl.py, fund.py, *_res.csv, t3b.txt, t4.txt, t5.txt.
