# R19 Opening range breakout (15 minute) on NQ and ES, with Topstep 50K account simulation

Research only. No orders. Run on 8 Oct 2026. Spec master sha256: `0700f6a0924676722fc0415ac6b58a355153d0c1e4779bdad1c730f58b4adff1` (printed before the run; per variant hashes in `specs_hashes.txt`).

## 1. Data note

- Source: Dukascopy free 1 minute bid candles for USA500.IDX/USD (proxy for ES) and USATECH.IDX/USD (proxy for NQ), 1 Jan 2018 to 7 Oct 2026, downloaded straight from the Dukascopy datafeed (the npm package hit rate limits through the proxy, so a small Python downloader was used). 4,576 daily files, zero failed downloads.
- Time zone: raw timestamps are UTC, converted to America/New_York (daylight saving handled by the conversion). RTH is 09:30 to 15:59 ET bars (390 bars).
- Cleaning: kept only full NYSE sessions (exchange_calendars). Removed 85 weekday holidays (the CFD trades on them, futures do not) and 18 early close days. 2,185 sessions used, 2018 to 7 Oct 2026. Every kept day had all 390 RTH bars. About 3% of RTH bars had zero volume (flat minutes), filled with the previous close.
- Sanity check against Yahoo 5 minute NQ=F and ES=F (last 60 days, 49 overlapping sessions): 5 minute return correlation 0.978 (NQ) and 0.957 (ES); 15 minute opening range width correlation 0.999 on both; median opening range 131.5 pts futures vs 130.0 pts index (NQ) and 16.2 vs 15.9 (ES). The index CFD moves with the futures. Level gap is the futures basis (NQ about +113 pts, ES about +24 pts).
- Caveats: this is cash index CFD data, not futures. No overnight session nuance, no volume from the exchange (Dukascopy volume is CFD tick volume, used only for VWAP weights), slightly different prices, and the bid series is used for all fills (real spread not modelled beyond the 1 tick slippage). Treat results as a proxy, and confirm on real NQ/ES 1 minute data before any money.
- Costs: NQ and ES minis $1.89 per side (ES commission assumed the same as NQ), micros $0.61 per side, 1 tick (0.25 pt) slippage on every fill, 2 ticks on stop exits, stop assumed first if stop and target are in the same bar, gap through stop fills at the open. Point values NQ $20, MNQ $2, ES $50, MES $5.

## 2. Step 2 verdicts

Variants declared and run: 60 (2 instruments x 5 filter states x 6 base rule cells). Holm adjusted across all 60. Opening range = 09:30 to 09:45 bar. ORB enters on the first 1 minute close beyond the range from 09:45 to 11:30, flat 15:55. MR fades a break that closes back inside within 15 minutes, stop beyond break extreme plus 1 tick. Entry at the signal bar close; latency check enters one bar later. Placebo: same trades with random direction, 500 draws, percentile of the real average R (higher is better). Verdict rule (set in code before the final run): EDGE CANDIDATE needs positive average R, both halves positive, last 2 years positive, positive after latency, Holm p under 0.10 and placebo percentile 95 or more; WATCH is positive with raw clustered p under 0.05 or placebo percentile 95 or more; everything else DEAD.

Result: 0 EDGE CANDIDATE, 6 WATCH, 54 DEAD. Full 60 row table is in `step2_results.csv`. Base variants and all WATCH rows:

| Inst | Rule | Stop | Target | Filter | Trades | Win % | Avg R net | Total R | PF | t (weekly cluster) | Holm p | Half 1 | Half 2 | Last 2y | Placebo pct | +1 min avg R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ | ORB | S1 | 1R | base | 2161 | 51.8 | 0.014 | 30.6 | 1.03 | 0.78 | 1.00 | -0.006 | 0.034 | 0.048 | 91.2 | 0.004 | DEAD |
| NQ | ORB | S1 | 2R | base | 2161 | 43.4 | 0.047 | 102.4 | 1.09 | 2.14 | 1.00 | 0.039 | 0.056 | 0.050 | 97.0 | 0.048 | WATCH |
| NQ | ORB | S2 | 1R | base | 2161 | 49.2 | -0.040 | -86.5 | 0.92 | -1.99 | 1.00 | -0.064 | -0.016 | -0.000 | 29.6 | -0.049 | DEAD |
| NQ | ORB | S2 | 2R | base | 2161 | 36.2 | 0.018 | 39.4 | 1.03 | 0.65 | 1.00 | 0.012 | 0.024 | 0.007 | 59.6 | -0.003 | DEAD |
| NQ | MR | EXT+1T | 1R | base | 1566 | 50.1 | -0.062 | -97.7 | 0.88 | -2.40 | 0.76 | -0.076 | -0.049 | -0.082 | 63.2 | -0.088 | DEAD |
| NQ | MR | EXT+1T | 2R | base | 1566 | 34.5 | -0.034 | -53.7 | 0.95 | -0.95 | 1.00 | -0.039 | -0.029 | -0.105 | 86.4 | -0.043 | DEAD |
| NQ | ORB | S1 | 2R | F1 | 2161 | 43.4 | 0.047 | 102.4 | 1.09 | 2.14 | 1.00 | 0.039 | 0.056 | 0.050 | 98.0 | 0.048 | WATCH |
| NQ | ORB | S1 | 2R | F2 | 1750 | 44.0 | 0.049 | 86.0 | 1.10 | 1.99 | 1.00 | 0.036 | 0.062 | 0.074 | 97.8 | 0.031 | WATCH |
| NQ | ORB | S1 | 2R | F3H | 892 | 43.5 | 0.068 | 60.5 | 1.13 | 1.99 | 1.00 | 0.033 | 0.103 | 0.096 | 88.2 | 0.075 | WATCH |
| ES | ORB | S1 | 1R | base | 2164 | 50.6 | -0.053 | -114.1 | 0.90 | -2.51 | 0.60 | -0.094 | -0.011 | 0.029 | 69.6 | -0.063 | DEAD |
| ES | ORB | S1 | 2R | base | 2164 | 40.4 | 0.001 | 2.2 | 1.00 | 0.04 | 1.00 | -0.041 | 0.043 | 0.076 | 90.6 | 0.007 | DEAD |
| ES | ORB | S2 | 1R | base | 2164 | 50.4 | -0.110 | -237.6 | 0.81 | -4.96 | 0.00 | -0.157 | -0.062 | -0.047 | 64.0 | -0.139 | DEAD |
| ES | ORB | S2 | 2R | base | 2164 | 35.4 | -0.083 | -179.9 | 0.89 | -2.73 | 0.33 | -0.168 | 0.002 | 0.067 | 87.8 | -0.119 | DEAD |
| ES | MR | EXT+1T | 1R | base | 1480 | 52.4 | -0.171 | -253.5 | 0.71 | -6.35 | 0.00 | -0.202 | -0.140 | -0.100 | 96.8 | -0.194 | DEAD |
| ES | MR | EXT+1T | 2R | base | 1480 | 34.9 | -0.185 | -273.7 | 0.77 | -4.84 | 0.00 | -0.190 | -0.180 | -0.099 | 93.6 | -0.173 | DEAD |
| ES | ORB | S1 | 2R | F2 | 1748 | 42.1 | 0.009 | 15.8 | 1.02 | 0.32 | 1.00 | -0.017 | 0.035 | 0.037 | 95.0 | 0.005 | WATCH |
| ES | ORB | S1 | 2R | F3L | 997 | 41.6 | 0.025 | 25.2 | 1.04 | 0.60 | 1.00 | 0.050 | 0.000 | 0.061 | 97.6 | 0.041 | WATCH |

Notes on the verdicts:
- Best cell is NQ ORB S1 2R: +0.047R per trade, 2,161 trades, raw p 0.033, Holm p 1.00 after 60 tests, placebo 97th percentile, both halves and the last 2 years positive, unchanged after +1 minute latency. That is a hint, not a proven edge. By year: 2018 +0.00, 2019 +0.03, 2020 -0.02, 2021 +0.17, 2022 +0.06, 2023 +0.01, 2024 +0.07, 2025 +0.13, 2026 YTD -0.04.
- The two ES WATCH rows are only there through the placebo percentile; their average R is about zero (+0.009 and +0.025, raw p above 0.5). Practically dead.
- ES ORB, all S2 stops, and every MR cell are zero or negative net of costs. ES MR base is clearly negative (-0.17R, t -6). ORB beats a random direction, which shows a little directional information, but not enough to pay the costs on ES.
- F1 VWAP is vacuous for ORB: a close above the whole morning range is always above VWAP, so F1 rows equal the base rows. For MR, F1 leaves only 51 to 54 trades, too few to test (counted in Holm as p = 1). F2 (ES/NQ agreement, entry at the later of the two signals) and F3 (correlation regime) change nothing material.
- Versus the desk's earlier work: VWAP setups are dead here too (the VWAP filter adds nothing, and the one testable VWAP form, MR, has almost no trades). The noise band breakout was marginal and decayed with latency. ORB15 on NQ is also marginal in statistics (raw t about 2, nothing survives Holm) but does not decay at +1 minute latency (+0.048R versus +0.047R), because entries are on 15 minute range breaks not a tight band. So it differs in latency robustness, not in significance.

## 3. Step 3 prop account simulation

Assumptions (all explicit):
- Combine: start 50,000, target +3,000 on end of day balance, minimum 2 trading days, no consistency rule in the headline (a 50% best day rule was tested as a sensitivity in `prop_cons.csv`; it matters only for 1 NQ sizing). Maximum loss limit $2,000 trailing the highest end of day balance, locking at the starting balance once reached; breach tested intraday using the trade's worst adverse excursion from the bar highs and lows. Daily loss limit $1,000 run on and off; with one trade a day it barely changes anything (results differ by under $5 except none at all for micros).
- Fees: $109 per combine attempt (every start and every re-buy after a blow) and $149 activation on each pass. No monthly data fees, no reset discount. Express Funded: balance starts at 0, same $2,000 trailing MLL locking at 0, payout request after 5 winning days of $150 or more since the last payout, payout is 50% of balance above start, trader receives 90%, MLL stays locked at 0 after payouts. Open XFA balance at day 250 is not counted as cash.
- Sizing: (i) 1 NQ with the rule's own stop, skip trades whose risk exceeds $1,000 (only 630 of about 2,160 signals qualify because the median NQ stop is about 71 pts = $1,400); (ii) MNQ count rounded to give about $300 risk, minimum 1, maximum 50, skip if one micro already risks over $450; (iii) the same for $500. Typical size is 2 MNQ at $300 and 3 MNQ at $500.
- Paths: 5,000 block bootstrap paths, 5 day blocks, 250 trading days (about 11.9 months). Real chronological: rolling 250 day windows every 10 days (`rolling250`) and the single full history run (`fullhist`, 8.7 years, one draw, very noisy).
- Trade series: NQ ORB S1 2R base (the best honest rule is the same cell as the required base ORB S1 2R). P3 mixes NQ ORB S1 2R, ES ORB S1 2R, NQ MR 2R base; two of those three have no positive edge.

Bootstrap results, daily loss limit off, per 250 day path (RA = P1 but the account picked at random, the control for the switching rule):

| Series | Sizing | Policy | P(pass a combine) | Median days to first pass | Combines blown per path | Fees paid | Payouts received | Net cash mean | Net 5th pct | Worst path | P(no payout) | Net per month, bootstrap | Net per month, real rolling windows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ ORB S1 2R | 1 NQ | P0 | 0.94 | 25 | 4.83 | $1093 | $1045 | -$48 | -$1497 | -$2162 | 0.57 | -$4 | -$79 |
| NQ ORB S1 2R | 1 NQ | P1 | 0.94 | 51 | 5.14 | $1320 | $696 | -$623 | -$1715 | -$2300 | 0.65 | -$52 | -$80 |
| NQ ORB S1 2R | 1 NQ | P2 | 0.94 | 25 | 14.49 | $3279 | $3134 | -$145 | -$4491 | -$6486 | 0.57 | -$12 | -$237 |
| NQ ORB S1 2R | 1 NQ | RA | 0.95 | 54 | 5.37 | $1351 | $648 | -$703 | -$1755 | -$2558 | 0.66 | -$59 | -$68 |
| NQ ORB S1 2R | MNQ $300 | P0 | 0.91 | 40 | 3.48 | $861 | $1314 | $453 | -$1021 | -$1537 | 0.24 | $38 | $22 |
| NQ ORB S1 2R | MNQ $300 | P1 | 0.90 | 80 | 3.83 | $1087 | $958 | -$129 | -$1279 | -$1795 | 0.30 | -$11 | -$7 |
| NQ ORB S1 2R | MNQ $300 | P2 | 0.91 | 40 | 10.43 | $2584 | $3943 | $1360 | -$3063 | -$4611 | 0.24 | $114 | $65 |
| NQ ORB S1 2R | MNQ $300 | RA | 0.90 | 82 | 4.00 | $1105 | $934 | -$171 | -$1279 | -$1864 | 0.31 | -$14 | -$17 |
| NQ ORB S1 2R | MNQ $500 | P0 | 1.00 | 15 | 8.88 | $2042 | $3136 | $1094 | -$2162 | -$2965 | 0.09 | $92 | $91 |
| NQ ORB S1 2R | MNQ $500 | P1 | 1.00 | 31 | 9.36 | $2305 | $2987 | $682 | -$2398 | -$3332 | 0.08 | $57 | $39 |
| NQ ORB S1 2R | MNQ $500 | P2 | 1.00 | 15 | 26.64 | $6125 | $9408 | $3282 | -$6486 | -$8895 | 0.09 | $276 | $274 |
| NQ ORB S1 2R | MNQ $500 | RA | 1.00 | 32 | 9.62 | $2338 | $2957 | $619 | -$2478 | -$3470 | 0.10 | $52 | $46 |
| P3 mix | 1 NQ | P3 | 1.00 | 12 | 22.41 | $4905 | $6088 | $1183 | -$4809 | -$6533 | 0.03 | $99 | -$58 |
| P3 mix | MNQ $300 | P3 | 1.00 | 30 | 15.41 | $3077 | $2950 | -$127 | -$3036 | -$3989 | 0.04 | -$11 | -$34 |
| P3 mix | MNQ $500 | P3 | 1.00 | 11 | 34.82 | $6922 | $7222 | $299 | -$6046 | -$8667 | 0.01 | $25 | -$105 |

Zero edge control (same NQ ORB S1 2R trades with the average net R subtracted so the rule has exactly zero edge after costs; shows how much of the cash comes from the in-sample edge):

| Sizing | Policy | Net per month with in-sample edge | Net per month, zero edge | P(no payout) with edge | P(no payout) zero edge |
|---|---|---|---|---|---|
| 1 NQ | P0 | -$4 | -$33 | 0.57 | 0.65 |
| 1 NQ | P1 | -$52 | -$70 | 0.65 | 0.71 |
| 1 NQ | P2 | -$12 | -$100 | 0.57 | 0.65 |
| MNQ $300 | P0 | $38 | -$16 | 0.24 | 0.40 |
| MNQ $300 | P1 | -$11 | -$46 | 0.30 | 0.45 |
| MNQ $300 | P2 | $114 | -$47 | 0.24 | 0.40 |
| MNQ $500 | P0 | $92 | -$10 | 0.09 | 0.18 |
| MNQ $500 | P1 | $57 | -$29 | 0.08 | 0.16 |
| MNQ $500 | P2 | $276 | -$29 | 0.09 | 0.18 |

## 4. Honesty test for P1 (switch accounts after 1 loss or 2 wins)

- MNQ $300, NQ ORB S1 2R, 5,000 paths: P1 net mean -$129 versus random account assignment -$171 (paired difference $42, standard error $17, about 2.5 standard errors). Spread of outcomes is the same (sd $1198 vs $1181, 5th percentile identical).
- Real chronological order versus 500 random permutations of the same 2,185 days: P1 real net $8613 sits at the 67th percentile of shuffles (mean $7115); P0 real sits at the 29th. Order is not special.
- Plain reading: the switching rule does not create edge. It decides which account eats a loss. The small gain over random assignment (about $42 per 250 days) comes from how losses and gains fall across separate $2,000 drawdown buffers, not from better trade selection, and it is tiny next to the cost of running three accounts. P1 is worse than P0 on the same signals (net -$129 vs $453 per 250 days) because three accounts mean three combine fees up front, three activations, and each account sees only a third of the trades so it reaches payouts later inside the 250 day window. P2 (copy to three accounts) simply triples both the cash and the fees with the same pass probability and the same chance of no payout: it is one bet three times, not diversification. P1 is not hedging (one account trades each signal, never opposite positions).

## 5. Conclusions

1. Nothing here clears the bar for an edge. No variant survives Holm over 60 tests. The one WATCH worth tracking is NQ ORB15, stop at the far side of the range, 2R target, base rule: +0.047R, stable across both halves, the last 2 years and +1 minute latency, but only raw p 0.03 and a negative 2026.
2. Trade size: if it is traded at all, micros at about $300 risk (typically 2 MNQ), single account (P0). 1 NQ with its own stop is mostly impossible: the median stop is $1,400, so the $1,000 skip rule removes about 70% of signals and the remaining small range days do not pay (about -$4 a month).
3. Account policy: one account. P1 rotation loses to P0 and is not better than random assignment by any amount worth having. P2 copying scales the same bet and the same fee risk by three. P3 mixing in ES ORB and NQ MR adds two rules with no edge and loses about $11 a month.
4. Expected net per month (P0, after all fees): MNQ $300 about $38 if the in-sample edge is real, about -$16 if the true edge is zero. MNQ $500: $92 versus -$10. Given Holm p of 1.00, plan on the zero edge column and treat the positive column as upside.
5. Chance of losing all fees (no payout inside 250 days): 24% with the edge, 40% with zero edge at $300; 9% and 18% at $500. Chance net cash is below zero: 51% and 72% at $300. Bigger size passes faster (median 15 days vs 40) and blows more combines (8.9 vs 3.5 per year), which suits a fee based game only if the edge is real.
6. Caveats that could change the answer: cash index CFD proxy not futures; bid only prices; all 60 variants were looked at, so the best cell is selected from a larger set; Topstep rules (consistency target, payout caps, fees, scaling) may differ from the assumptions above; 2026 YTD is negative for the best cell.

Files: `engine.py` (signals, specs, hashes), `stats.py` (step 2 table), `propsim.py` and `prop_run.py` (step 3), `null_run.py`, `step2_results.csv`, `prop_main.csv`, `prop_null.csv`, `prop_cons.csv`, `honesty.json`, `trades.pkl`.