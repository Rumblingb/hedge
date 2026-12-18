# Proof tracker

Generated 2026-12-09 21:46 UK. Forward evidence only: a forward trade is one whose decision was written before the entry. Replay and reconstructed rows are never counted. Report only, nothing here sizes or sends anything.

Headline: 25 PAPER or WATCH edges, 16 with at least one forward trade, 326 forward trades in all, 2 kill flag(s) (FUT_TREND, SHORT_VOL_GATE).

| edge | stage | fwd n | fwd mean per trade (se) | backtest mean | sd used | trades for t = 2 | still to come | trades a month | projected date | flag |
|---|---|---|---|---|---|---|---|---|---|---|
| INSIDER_BUY_100K | PAPER | 42 | -93.62 bp (112.60) | none | 729.72 bp (forward) | n/a (no positive reference mean) | n/a | 22.0 | unknown |  |
| BTC_TREND | PAPER | 26 | -42.69 bp (36.78) | +39.500 bp | 187.54 bp (forward) | 91 | 65 | 15.0 | 2027-04-19 |  |
| IBS_MULTI | PAPER | 20 | +45.76 bp (43.19) | +45.000 bp | 193.15 bp (forward) | 74 | 54 | 5.9 | 2027-09-13 |  |
| IBS_QQQ | PAPER | 6 | -78.28 bp (84.78) | +24.900 bp | 206.60 bp (reference) | 276 | 270 | 2.2 | 2037-03-25 |  |
| TURN_OF_MONTH | PAPER | 2 | +71.94 bp (22.96) | +37.080 bp | 160.38 bp (reference) | 75 | 73 | 1.2 | 2031-11-01 |  |
| ES_QUIET_ORB_NQ | PAPER | 0 | none yet | +9.180 bp | 88.98 bp (reference) | 376 | 376 | 4.3 | 2034-02-22 |  |
| IWM_OVERNIGHT_DIP | PAPER | 0 | none yet | +6.430 bp | 71.98 bp (reference) | 502 | 502 | 5.8 | 2034-02-23 |  |
| NOISE_NQ | PAPER | 0 | none yet | +4.700 bp | 55.00 bp (reference) | 548 | 548 | 1.3 | 2062-12-12 |  |
| ORB_LONG_1R_NQ | PAPER | 0 | none yet | +3.290 bp | 56.90 bp (reference) | 1,197 | 1,197 | 13.4 | 2034-05-21 |  |
| OVERNIGHT_SPY | PAPER | 0 | none yet | +2.020 bp | 66.64 bp (reference) | 4,354 | 4,354 | 20.4 | 2044-09-13 |  |
| SPY_OVERNIGHT_DIP | PAPER | 0 | none yet | +6.070 bp | 63.22 bp (reference) | 434 | 434 | 3.9 | 2036-04-15 |  |
| FUT_TREND | WATCH | 64 | -56.95 bp (42.45) | +4.120 bp | 339.58 bp (forward) | 27,175 | 27,111 | 39.0 | 2084-11-05 | KILL |
| NOISE_STOP05 | WATCH | 42 | +9.42 bp (11.83) | +5.370 bp | 76.67 bp (forward) | 816 | 774 | 19.9 | 2030-03-06 | POST_HOC_LEAD |
| NQ_ORB15_2R | WATCH | 36 | -0.04 R (0.18) | +0.047 R | 1.07 R (forward) | 2,082 | 2,046 | 20.4 | 2035-04-18 |  |
| SHORT_VOL_GATE | WATCH | 33 | -58.14 bp (55.71) | +10.700 bp | 320.02 bp (forward) | 3,579 | 3,546 | 22.1 | 2040-04-23 | KILL |
| NQ_PDH_PDL_BREAK | WATCH | 20 | +25.13 bp (9.96) | +5.370 bp | 44.53 bp (forward) | 276 | 256 | 9.7 | 2029-02-22 |  |
| BTC_SHOCK_FOLLOW_24H | WATCH | 13 | +242.94 bp (109.78) | +25.000 bp | 300.00 bp (reference) | 576 | 563 | 6.9 | 2033-09-11 | POST_HOC_LEAD |
| MOM_12_1 | WATCH | 12 | -543.61 bp (212.52) | +50.000 bp | 800.00 bp (reference) | 1,024 | 1,012 | 13.8 | 2033-01-11 |  |
| MONDAY_PM_REBOUND | WATCH | 4 | +115.51 bp (16.53) | +63.000 bp | 200.00 bp (reference) | 41 | 37 | 3.8 | 2027-10-01 |  |
| VIX_JUMP_QQQ | WATCH | 3 | -44.36 bp (17.24) | +43.940 bp | 221.52 bp (reference) | 102 | 99 | 0.8 | 2036-08-31 |  |
| BTC_DROP10_BOUNCE | WATCH | 2 | +116.15 bp (652.03) | +134.270 bp | 796.28 bp (reference) | 141 | 139 | 0.5 | 2050-04-21 |  |
| OPEX_WED | WATCH | 1 | -45.22 bp | -8.030 bp | 119.38 bp (reference) | n/a (no positive reference mean) | n/a | 1.1 | unknown |  |
| BTC_SUNDAY_REOPEN | WATCH | 0 | none yet | +8.880 bp | 135.29 bp (reference) | 929 | 929 | 3.3 | 2050-04-16 |  |
| ES_QUIET_ORB_ES | WATCH | 0 | none yet | +4.850 bp | 57.58 bp (reference) | 564 | 564 | 3.9 | 2039-02-05 |  |
| ODTE_QQQ | WATCH | 0 | none yet | none | n/a | n/a (no positive reference mean) | n/a | unknown | unknown |  |

## Ensemble of the PAPER edges

* 5 PAPER edges with forward trades (IBS_QQQ, BTC_TREND, TURN_OF_MONTH, INSIDER_BUY_100K, IBS_MULTI), 53 forward days, equal risk weights.
* Pooled forward t = -0.76, mean -0.0300 risk units a day, sd 0.2861.
* Days needed to reach t = 2 if the true mean equals the observed one: n/a, the observed mean is not positive.

## How to read this

* Trades for t = 2 is (2 x sd / mean) squared, taking the backtest mean as the truth. A smaller true mean needs many more trades, so these counts are a floor.
* The sd is the backtest sd until an edge has 20 forward trades, then the forward sd. Where the backtest sd was not measured the table says so in the registry (an estimate, marked ESTIMATE there).
* Trades a month comes from the registry where it is given, otherwise from the journal's own pace over the last 365 days (replay rows included, so it is a guess for a fresh rule).
* KILL means 30 or more forward trades with a forward mean below zero by more than one standard error. It is a flag for a person to look at, nothing is switched off automatically.
* POST_HOC_LEAD means the direction was chosen after seeing data. It is a lead to test forward, not a tested edge.

