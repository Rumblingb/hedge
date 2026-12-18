# R22 Combining many weak intraday signals (Kakushadze and Yu, "How to Combine a Billion Alphas")

Research only. No orders. Run 12 Oct 2026. Question: does combining 60 weak alphas (12 signals on 5 Topstep instruments) give a tradable edge at 2 to 3 trades a day? Short answer: no.

## 1. Frozen spec and hashes

- Main spec (`spec.json`), sha256 printed and saved before any result: `111218ef23917f4ecf6ba1c2f83db7def06d652a4137f8cabbf93a3395e05d51`
- Addendum (`addendum.json`), POST HOC, written after the 12 variant A series was run and its weights were seen to track cost drag, frozen before the 3 variant B series was run: `5740ed09921d1c1d1e45aed50edc8995e2745fe7866ad76806c47a4fa3797133`
- Variants run: 15 = {main M40 d20, alt M60 d30, equal weight EW, inverse volatility IV} x {X1, X2, X3} = 12 (A series), plus mainG (main settings, weights fitted on gross alpha returns) x 3 exits = 3 (B series). Holm family = 15. A wider Holm that adds the 60 single alphas (75 tests) is also in `results.csv` and changes nothing.
- Everything was run once. No signal, threshold rule or exit was tuned after seeing results. The only change after seeing results is the labelled B series.

## 2. Data and problems found

- Dukascopy 1 minute BID candles, index CFD proxies (not futures): NQ=USATECH, ES=USA500, YM=US30, RTY=USSC2000, GC=XAUUSD spot. DEU, GBR, JPN, EUS used as features only. NYSE full sessions only: 2,185 sessions (18 half days dropped), 2 Jan 2018 to 7 Oct 2026. OOS walk forward from 1 Jan 2019 (1,937 sessions).
- RTY: 150 sessions have no file (RTY starts Aug 2018), so no RTY signals or trades on 2,035 of 2,185 days. Foreign feature files missing: DEU 41, GBR 51, JPN 141, EUS 41 sessions. S8 uses only markets with a live bar at the slot; S12 uses DEU and EUS when present (S12 is nonzero only from 12:00, so 64 percent of z values are nonzero, as designed).
- VWAP (S4) uses Dukascopy tick volume (typical price weighted by tick volume); 99.7 to 100 percent of US index bars carry volume.
- 60 minute ATR (the R unit) = average over the previous 20 sessions of the high minus low of the same slot window. Slot 15:00 holds 55 minutes (everything is flat at the 15:55 open).
- Costs per side in points (tick plus $0.61 commission over micro point value): NQ 0.555, ES 0.372, YM 2.22, RTY 0.222, GC 0.161; stress case uses 2 ticks; stop exits pay one extra tick. In R units the round trip costs about 0.016 (NQ), 0.036 to 0.047 (ES, YM, RTY) and 0.063 (GC) per trade; the average trade here pays 0.038 R. A hand re check of 8 trades against the raw bars matched the stored R to 4 decimals.
- Bid prices only, CFD not futures, gold is spot not GC. Treat as a proxy; confirm on real futures data before anything else.

## 3. Method points that matter

- Alpha return = sum over the 6 slots of sign(z) times the 60 minute forward return in ATR60 units, net of a full round trip cost on every taken slot (conservative, no netting).
- Combination steps 1 to 11 implemented exactly as listed (drop the oldest of the M days at step 4, clip to plus or minus 3 at step 6, minimum norm least squares at step 9, eta = 1).
- Score for instrument k is rescaled by its training window rms so one common threshold works. Threshold found by bisection on the previous 250 sessions only (range 1.01 to 1.37 for main X1); realised trades per day came out 2.50 to 2.54 in every variant (cap of 3 binds rarely).
- Structural finding on the alt setting (M=60): with 60 alphas and 59 regressors the regression is exactly determined. The residual is 1e-14 of the size of E_norm in all 94 months, so the alt weights are rounding noise normalised to sum 1 (month to month cosine -0.01). The alt variant is therefore not a real test of the framework. The framework needs far more alphas than days, which is the paper's setting (a very large number of alphas); 60 alphas cannot supply it.
- Main (M=40): regression rank 39, residual keeps a median 52 percent of the E_norm norm. This one is a proper test.

## 4. Verdict table (OOS 2019 to 7 Oct 2026, base costs, R = ATR60 units)

| Variant | Trades | Per day | Win % | Avg R net | Total R | PF | Max DD R | Worst day R | t (week) | raw p | Holm p (15) | Half 1 | Half 2 | Last 2y | +1 min | Stress | Placebo pct | SPY corr | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main_X1 | 4896 | 2.53 | 47.2 | -0.061 | -297 | 0.81 | 310 | -13.6 | -4.34 | 0.000 | 0.000 | -0.069 | -0.052 | -0.056 | -0.051 | -0.082 | 4 | -0.000 | DEAD |
| main_X2 | 4896 | 2.53 | 46.8 | -0.059 | -290 | 0.80 | 293 | -3.6 | -5.21 | 0.000 | 0.000 | -0.076 | -0.042 | -0.036 | -0.051 | -0.081 | 2 | -0.040 | DEAD |
| main_X3 | 4907 | 2.53 | 44.4 | -0.065 | -320 | 0.82 | 327 | -3.6 | -4.52 | 0.000 | 0.000 | -0.090 | -0.039 | -0.032 | -0.055 | -0.087 | 3 | -0.054 | DEAD |
| alt_X1 | 4884 | 2.52 | 47.2 | -0.042 | -204 | 0.86 | 240 | -8.0 | -3.48 | 0.000 | 0.004 | -0.020 | -0.064 | -0.053 | -0.040 | -0.063 | 40 | -0.007 | DEAD |
| alt_X2 | 4884 | 2.52 | 47.4 | -0.041 | -202 | 0.86 | 225 | -3.4 | -4.24 | 0.000 | 0.000 | -0.036 | -0.047 | -0.038 | -0.040 | -0.063 | 46 | -0.002 | DEAD |
| alt_X3 | 4901 | 2.53 | 46.3 | -0.034 | -167 | 0.91 | 209 | -3.4 | -2.66 | 0.008 | 0.055 | -0.037 | -0.031 | -0.023 | -0.038 | -0.056 | 68 | -0.030 | DEAD |
| EW_X1 | 4836 | 2.50 | 49.1 | -0.017 | -84 | 0.94 | 117 | -8.3 | -1.21 | 0.225 | 0.568 | -0.020 | -0.015 | -0.020 | -0.031 | -0.039 | 97 | 0.017 | DEAD |
| EW_X2 | 4836 | 2.50 | 49.4 | -0.024 | -114 | 0.92 | 132 | -3.7 | -2.03 | 0.042 | 0.211 | -0.015 | -0.032 | -0.042 | -0.033 | -0.045 | 97 | 0.038 | DEAD |
| EW_X3 | 4863 | 2.51 | 47.1 | -0.024 | -118 | 0.93 | 135 | -3.7 | -1.56 | 0.119 | 0.478 | -0.014 | -0.035 | -0.048 | -0.033 | -0.046 | 88 | 0.019 | DEAD |
| IV_X1 | 4864 | 2.51 | 49.1 | -0.019 | -91 | 0.94 | 122 | -8.3 | -1.29 | 0.198 | 0.568 | -0.020 | -0.017 | -0.024 | -0.032 | -0.040 | 96 | 0.008 | DEAD |
| IV_X2 | 4864 | 2.51 | 49.4 | -0.026 | -125 | 0.91 | 146 | -3.7 | -2.17 | 0.030 | 0.179 | -0.017 | -0.035 | -0.042 | -0.036 | -0.047 | 94 | 0.038 | DEAD |
| IV_X3 | 4849 | 2.50 | 47.1 | -0.021 | -101 | 0.94 | 120 | -3.7 | -1.31 | 0.189 | 0.568 | -0.009 | -0.033 | -0.047 | -0.030 | -0.042 | 94 | 0.018 | DEAD |
| mainG_X1 | 4891 | 2.53 | 48.1 | -0.055 | -271 | 0.82 | 271 | -9.6 | -4.18 | 0.000 | 0.000 | -0.055 | -0.055 | -0.059 | -0.049 | -0.076 | 7 | 0.028 | DEAD |
| mainG_X2 | 4891 | 2.53 | 48.0 | -0.044 | -215 | 0.85 | 216 | -3.6 | -4.10 | 0.000 | 0.000 | -0.050 | -0.038 | -0.041 | -0.044 | -0.065 | 34 | 0.009 | DEAD |
| mainG_X3 | 4911 | 2.54 | 45.6 | -0.062 | -303 | 0.83 | 304 | -3.7 | -4.20 | 0.000 | 0.000 | -0.055 | -0.068 | -0.057 | -0.056 | -0.083 | 2 | 0.015 | DEAD |

Columns: Half 1 and Half 2 split the OOS period at its midpoint; Last 2y is from 8 Oct 2024; +1 min is entry and exit one minute later; Stress is 2 ticks per side; Placebo pct is the percentile of the real average R among 500 random sign draws on the same trades (95 or more is good; seed 2210); SPY corr is the daily R series against SPY close to close returns (all within plus or minus 0.06, so no beta effect). Holm p uses two sided clustered p values, so it is also small for variants that are significantly negative.

Verdict rule (frozen): EDGE CANDIDATE needs avg R above 0 at base and stress costs, both halves, last 2y and +1 minute positive, Holm p under 0.10 and placebo pct 95 or more. WATCH is avg R above 0 and (raw p under 0.05 or placebo 95 or more). Else DEAD.

Result: 0 EDGE CANDIDATE, 0 WATCH, 15 DEAD. No variant has a positive average R after costs.

Average R by year:

| Variant | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 YTD |
|---|---|---|---|---|---|---|---|---|
| main_X1 | -0.161 | -0.006 | -0.083 | -0.024 | -0.066 | -0.048 | -0.005 | -0.097 |
| main_X2 | -0.155 | -0.030 | -0.092 | -0.027 | -0.050 | -0.051 | 0.023 | -0.093 |
| main_X3 | -0.142 | -0.056 | -0.122 | -0.044 | -0.052 | -0.045 | 0.034 | -0.095 |
| alt_X1 | 0.011 | -0.046 | -0.017 | -0.027 | -0.102 | -0.056 | -0.048 | -0.050 |
| alt_X2 | -0.013 | -0.037 | -0.046 | -0.042 | -0.074 | -0.041 | -0.042 | -0.032 |
| alt_X3 | -0.007 | -0.070 | -0.037 | -0.026 | -0.050 | -0.055 | -0.012 | -0.008 |
| EW_X1 | 0.012 | -0.072 | 0.002 | -0.008 | -0.020 | 0.003 | -0.040 | -0.009 |
| EW_X2 | -0.005 | -0.056 | 0.024 | -0.013 | -0.039 | -0.005 | -0.064 | -0.032 |
| EW_X3 | -0.014 | -0.064 | 0.043 | -0.002 | -0.058 | 0.005 | -0.053 | -0.061 |
| IV_X1 | 0.012 | -0.068 | -0.005 | -0.005 | -0.020 | -0.001 | -0.042 | -0.017 |
| IV_X2 | 0.000 | -0.054 | 0.009 | -0.011 | -0.043 | -0.012 | -0.063 | -0.033 |
| IV_X3 | 0.004 | -0.041 | 0.028 | -0.011 | -0.044 | 0.005 | -0.059 | -0.058 |
| mainG_X1 | -0.104 | -0.062 | -0.022 | -0.044 | -0.077 | -0.003 | -0.038 | -0.105 |
| mainG_X2 | -0.112 | -0.073 | -0.002 | -0.018 | -0.053 | -0.003 | -0.024 | -0.076 |
| mainG_X3 | -0.088 | -0.124 | 0.036 | -0.048 | -0.118 | -0.042 | -0.021 | -0.098 |

## 5. What the numbers say

- Gross of costs the best variants earn about +0.02 R per trade (EW X1 +0.021, IV X1 +0.020) against an average cost of 0.038 R, so net -0.017 and -0.019. The equal weight and inverse volatility books beat random sign in 88 to 97 percent of placebo draws, so there is a tiny directional signal. It is about half the cost of trading it. With 2 ticks per side the best net is -0.039.
- The fitted combinations do worse than the naive ones. Main X1 is -0.061 net (gross about -0.022) and its placebo percentile is 3.8, so it is slightly worse than random direction. Fitting weights on gross alpha returns (B series) does not rescue it (-0.044 to -0.062).
- Single alphas (summary): all 60 have a negative net daily mean (t from -0.2 to -10.6, almost all from cost). Gross, 36 of 60 are positive and 9 have |t| above 2 (about 3 expected by chance, two of the nine are negative). Seven of the nine are positive; five of those seven are NQ trend type signals (S1, S4, S6, S8, S11, which are largely one bet, not five), worth about +0.014 to +0.017 R per taken slot against 0.016 R round trip cost on NQ. The two negative ones are YM. Full table in `single_alphas.csv`. no alpha survives Holm over 75 tests (smallest raw gross p 0.011 gives an adjusted p of at least 0.8).
- No smooth decay and no stable year. EW X1 is marginally positive in 2019, 2021 and 2024 (under +0.012 R) and negative in the other years. The last 2 year average is negative for all 15 variants.

## 6. Walk forward weight stability

| Scheme | Share of weights positive | Same sign next month | Cosine of weights month to month | Rank correlation | Top 10 overlap |
|---|---|---|---|---|---|
| main (M40 d20) | 12 percent | 80 percent | 0.60 | 0.14 | 25 percent |
| mainG (gross) | 56 percent | 52 percent | 0.09 | 0.14 | 21 percent |
| alt (M60 d30) | 49 percent | 50 percent | -0.01 | -0.01 | 19 percent |
| IV | 100 percent | 100 percent | 0.99 | 0.46 | 44 percent |
| EW | 100 percent | 100 percent | 1.00 | n/a | 100 percent |

- Main puts 88 percent of its weights on the negative side. All 60 alphas lost money net of cost in nearly every window, that common negative level goes straight through the regression into the residual, and the combination ends up fading its own signals. It is a stable sign choice (80 percent unchanged), but which alphas carry weight changes a lot (rank correlation 0.14).
- Most weight (mean absolute): S12 Europe close alphas on GC, ES and RTY (about 2.2 to 2.3 percent each, negative in 89 to 94 percent of months), then ES S6, ES S3, RTY S3. Weight by instrument is even (18 to 22 percent each); by signal it is even too (7.5 to 8.5 percent) except S12 at 10 percent. No small group of alphas carries the book.
- The fitted weights track the last 20 day alpha return only weakly (Spearman 0.13): the residual step removes most of it.

## 7. Entry and exit findings (plain words)

- Exit: the plain 60 minute time exit (X1) is best for EW and IV (EW: X1 -0.017, X2 -0.024, X3 -0.024). X2 is marginally best for main and mainG and X3 for alt. Every gap is under 0.012 R. The gaps are far inside the standard error of about 0.014 R per variant, so exits do not matter much here. Reason: with no real edge in the entry, a stop or a target cannot create one. In X2, 15 percent of trades hit the stop and 15 percent the target; in X3 24 percent hit the stop and only 5 percent reach the 2R target, and each stop pays an extra tick. Stops only add cost.
- Entry timing: the 10:00 slot is where the combined score is largest, so it takes 42 percent of main trades (EW 44 percent), then 11:00 (25 percent). For EW X1 the 10:00 slot is the only one near zero (+0.006 R, 2,109 trades). Later slots are negative but thin (14:00 is -0.137 R on 260 trades, standard error 0.06, so that is a noisy outlier).
- Instrument: NQ is the only one with a positive net average for EW and IV X1 (+0.021 and +0.018 R), because it is cheapest in R terms. GC (-0.031) and YM (-0.042) are worst. This fits the desk's earlier result that NQ ORB was the only marginal rule.
- Score size does not help: for EW the top 5 percent of scores has gross -0.021 R while the 80 to 90 percent bucket has +0.027 R; for main the top bucket is +0.014 gross. Nothing is monotone, so a higher threshold would not give better entries.

## 8. Prop check (Topstep 50K, $3,000 target, $2,000 trailing end of day MLL, up to 3 trades a day)

The best variant by net average R is EW X1, which is DEAD (not honest to call it an edge). It is shown only to answer the question. main X1 is shown as the contrast. 5,000 block bootstrap paths of 250 days; micro contracts sized to the stated dollar risk per 1 ATR60; trades with one micro risking over 1.5 times the budget are skipped. Zero edge control subtracts the mean net R from every trade.

| Variant | Risk $ | Zero edge control | Trades used (skipped) | Avg micros | Pass chance in 250 days | Median days to pass | Blown combines | Fees | Payouts | Net per 250 days | Net per month | No payout chance | Net per month, real rolling windows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EW_X1 | 150 | no | 4444 (392) | 2.2 | 0.37 | 74 | 2.6 | $477 | $175 | $-302 | $-25 | 0.78 | $-36 |
| EW_X1 | 150 | yes | 4444 (392) | 2.2 | 0.53 | 80 | 1.9 | $446 | $363 | $-83 | $-7 | 0.64 | $-29 |
| EW_X1 | 300 | no | 4799 (37) | 4.2 | 0.92 | 23 | 7.3 | $1382 | $1206 | $-175 | $-15 | 0.33 | $-44 |
| EW_X1 | 300 | yes | 4799 (37) | 4.2 | 0.96 | 24 | 6.2 | $1326 | $1710 | $384 | $32 | 0.23 | $-2 |
| main_X1 | 150 | no | 4513 (383) | 2.2 | 0.13 | 72 | 3.8 | $558 | $25 | $-533 | $-45 | 0.95 | $-45 |
| main_X1 | 150 | yes | 4513 (383) | 2.2 | 0.53 | 83 | 1.9 | $441 | $347 | $-94 | $-8 | 0.64 | $-10 |
| main_X1 | 300 | no | 4868 (28) | 4.2 | 0.77 | 23 | 9.8 | $1484 | $427 | $-1058 | $-89 | 0.59 | $-104 |
| main_X1 | 300 | yes | 4868 (28) | 4.2 | 0.97 | 26 | 5.9 | $1305 | $1901 | $596 | $50 | 0.18 | $116 |

- With the real (slightly negative) edge, EW X1 loses about $25 a month at $150 risk and $15 a month at $300 after combine and activation fees. At $150 the chance of passing a combine within 250 days is only 37 percent (median 74 days).
- The zero edge control is within noise of the real result at $150 (-$7 versus -$25 a month). At $300 the zero edge control shows +$32 a month, which comes from the fee game (bigger size, more passes, payouts before blow up), not from any edge. That is why a positive prop result with no edge behind it should not be trusted.
- Plan on a small negative net per month, not a positive one.

## 9. Honest conclusion

- Combining 60 weak alphas did not create an edge. The equal weight and inverse volatility books keep a faint directional signal (about +0.02 R gross per trade, mostly on NQ), and costs of 0.038 R remove all of it. Every one of the 15 variants is negative net, 0 are even WATCH.
- The Kakushadze and Yu weighting made things worse (main: -0.06 R). Two reasons found: the net alpha returns are all negative so the regression residual flips most signals, and with only 60 alphas (M=40) or exactly determined regression (M=60) the weights are noisy or pure noise. The method is built for a very large alpha set; 60 alphas is not that.
- 2 to 3 trades a day was met (2.5 per day) but the trades carry no edge after costs. Intraday on these instruments looks dead again, consistent with the earlier desk work.
- What would change the answer: a cheaper cost base (real futures spreads under 1 tick, lower commission); a much larger and more varied alpha set (hundreds of alphas, different horizons) so the regression step has room; NQ only trend signals tested alone as one bet, which would need its own out of sample plan. None of these is shown here. Not tested: real futures data, order book data, news or event features.
- Caveats: CFD bid prices, gold as spot, one family of 12 signals chosen up front, same era as earlier desk tests, B series was added after seeing A results.

## 10. Files

`spec.json`, `spec.sha256`, `addendum.json`, `addendum.sha256`, `build_data.py`, `features.py` (signals, ATR60, trade simulator), `combine.py` (walk forward weights, threshold, selection), `stats.py`, `analysis.py`, `prop.py`, `propsim.py`, `results.csv`, `single_alphas.csv`, `prop_results.csv`, `trades_oos.csv` (all 15 variants, per trade OOS: date, slot, instrument, direction, score, R base, R stress, R +1 minute, R opposite direction, MAE points, ATR points).
