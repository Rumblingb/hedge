# R18 Volatility opportunities: what worked, and what would work going forward

Run date 8 Oct 2026 (UK). Research only, no orders. Data to 7 Oct 2026 close. All numbers come from the scripts in this folder (specs.py, bt.py, analysis.py, verdict.py, gen_report.py).

## Data and download status

All downloads succeeded: yfinance for ^VIX, ^VIX9D, ^VIX3M, ^VVIX, ^SKEW, ^MOVE, SPY, QQQ, IWM, VIXY, SVXY, GLD, TLT and the 11 sector SPDRs; FRED VIXCLS (backup, not needed) and DTB3 (for financing cost in idea 4). ^SKEW, ^MOVE, IWM were downloaded but no frozen rule uses them. The ^VIX row for 8 Oct 2026 is a partial day, so every test ends at the 7 Oct close. Start dates: VIX 2004, VIX3M 2006-07, VVIX 2007 (percentile rules start 2008 after a 252 day warm up), SVXY Oct 2011, VIXY Jan 2011, XLC Jun 2018 (so idea 7 starts mid 2019 after warm up).

## Protocol (frozen before any result was seen)

- 29 specs in `specs_frozen.json` (sha256 of `json.dumps(spec, sort_keys=True)` per rule; file hash 6bd927a4db0d8c0539defac8f7c15bdf4ff62f84fa1e723b1c301726f8b49878). Max 3 variants per idea (idea 1 is run on SPY and QQQ as two ideas, 1a and 1b). 27 testable variants plus 2 descriptive hedge rows (idea 6).
- Timing: signal at the close of day t, enter at the NEXT OPEN (t+1). Event trades exit at the close of day t+h (h sessions held), non overlapping (a new signal inside a trade is skipped). Position rules (SVXY regime, vol targeting) earn open(t+1) to open(t+2). Costs 2bp per side on every entry, exit and weight change. Cash earns 0 for every strategy including buy and hold comparisons (conservative for the flat rules, since cash paid about 4 to 5 percent in 2023 to 2026). Vol targeting pays financing (DTB3 + 0.5%) on leverage above 1.
- Windows: full sample; first half and second half (calendar midpoint of each rule's own sample); last 2 years (8 Oct 2024 to 7 Oct 2026). Trades are assigned by entry date.
- t = Newey West (lag max(10, hold)) t of the intercept when the daily strategy return series (flat days = 0) is regressed on buy and hold of the same asset. Holm adjusts the two sided p across all 27 variants. Supplementary trade level t (mean trade minus unconditional mean h day return) is in results.json as t_trade.
- Placebo, 500 draws, seed 18: (a) plain: random non overlapping entries from all days, same count and hold; (b) vol matched: each real trade replaced by a random day whose VIX is within 10 percent of the signal day VIX (this matters because plain placebo flatters any rule that trades in volatile times, as high variance days inflate the real sample spread). For idea 7 the plain pool is days with VIX at least 20. For the SVXY regime and vol targeting the placebo is a circular time shift of the position or leverage series (500 draws, Sharpe). Table shows plain/vol matched; the verdict uses the lower.
- Verdict rules (frozen): EDGE CANDIDATE needs Holm p <= 0.10, placebo >= 95, >= 15 trades, positive alpha t, positive net mean per trade in both halves and the last 2 years (vol targeting: Sharpe at least buy and hold in both halves and last 2 years). WATCH: full sample positive and (raw p < 0.05 with positive t, or placebo >= 90). Otherwise DEAD.
- Caveats: SVXY changed from minus 1x to minus 0.5x on 28 Feb 2018 (and fell 83 percent on 6 Feb 2018). yfinance back adjusts split prices but not leverage, so SVXY before Mar 2018 is a different instrument; the post 2018 window is reported. VIXY has always been 1x VIX short term futures but is split adjusted by yfinance, so levels are meaningless, only returns count. UVXY/VXX were not tested. Survivorship: all ETFs still trade; dead volatility ETNs (XIV) are not in the sample, which flatters short vol histories. Few independent vol events (2008, 2011, 2015, 2018, 2020, 2022, 2025, 2026), so every t is optimistic about independence. Annual return is CAGR of the daily series including flat days, so low exposure rules show small numbers.

## Verdict table

Columns: trades (episodes for SVXY regime), net mean per trade after 4bp round trip cost, CAGR, Sharpe (rf 0), max drawdown, exposure (share of days in market), NW alpha t, Holm p, placebo percentile (plain/vol matched), last 2 years, B&H = buy and hold of the same asset in the same window (CAGR/Sharpe/maxDD).

| Rule | Hash (12) | Trades | Net mean/trade | CAGR | Sharpe | MaxDD | Expo | t | Holm p | Placebo pct | Last 2 yrs | B&H full | Verdict | Reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1a_SPY_h5 | 9cb3991afa12 | 180 | +0.1% | +0.2% | 0.08 | -52% | 16% | -2.50 | 0.33 | 36/22 | 12 tr, +1.1% | +10.9%/0.65/-55% | **DEAD** | Buying VIX spikes for 5 days does no better than buying random days at the same VIX level; max drawdown 52% because it keeps buying into bear markets. |
| 1a_SPY_h10 | 5959dc4b3e52 | 122 | +0.6% | +2.4% | 0.24 | -51% | 21% | -1.79 | 1.00 | 80/44 | 10 tr, +2.0% | +10.9%/0.65/-55% | **DEAD** | Positive after costs but no better than any entry on a day with similar VIX (vol matched placebo 44th). |
| 1a_SPY_h20 | 338ba0dd3f0c | 87 | +1.3% | +4.4% | 0.36 | -46% | 30% | -1.29 | 1.00 | 90/47 | 7 tr, +1.5% | +10.9%/0.65/-55% | **DEAD** | Same: the rebound is the market drift, not a spike signal. Only 87 non overlapping trades. |
| 1b_QQQ_h5 | 5f1ee593f0c5 | 180 | +0.2% | +1.0% | 0.14 | -45% | 16% | -2.17 | 0.69 | 47/15 | 12 tr, +1.5% | +15.2%/0.77/-53% | **DEAD** | As SPY: no edge over random entries at the same VIX. |
| 1b_QQQ_h10 | 90b553d9a6ee | 122 | +0.8% | +3.7% | 0.32 | -45% | 21% | -1.39 | 1.00 | 85/42 | 10 tr, +2.6% | +15.2%/0.77/-53% | **DEAD** | As SPY: positive but not distinguishable from random. |
| 1b_QQQ_h20 | addf0374c05b | 87 | +1.5% | +5.1% | 0.39 | -42% | 30% | -1.30 | 1.00 | 79/33 | 7 tr, +1.1% | +15.2%/0.77/-53% | **DEAD** | As SPY: positive but not distinguishable from random. |
| 2a_SVXY_r0.85 | a0a05779b842 | 234 | +0.3% | +1.5% | 0.18 | -56% | 31% | -0.24 | 1.00 | 30 (shift) | CAGR -4.8%, Sh -0.39 | +13.4%/0.61/-95% | **DEAD** | Flat or losing since 2018; the filter sits out the rebounds. |
| 2a_SVXY_r0.9 | 960699bb3f19 | 208 | +1.7% | +18.4% | 0.70 | -39% | 60% | 1.54 | 1.00 | 89 (shift) | CAGR -3.6%, Sh -0.11 | +13.4%/0.61/-95% | **DEAD** | Great pre 2018 (when SVXY was minus 1x), but since Mar 2018 Sharpe 0.20 vs 0.49 for just holding SVXY, and last 2 years negative. |
| 2a_SVXY_r0.95 | 04d60329d117 | 156 | +2.9% | +22.4% | 0.71 | -52% | 82% | 1.36 | 1.00 | 88 (shift) | CAGR +5.8%, Sh 0.36 | +13.4%/0.61/-95% | **DEAD** | Same pattern: looks good only before the 2018 leverage cut; 52 percent drawdown and no help in 2025 to 2026. |
| 2b_SPY_h5 | 5cf7e5452ecb | 113 | +0.6% | +3.2% | 0.47 | -21% | 11% | 1.13 | 1.00 | 99/93 | 13 tr, +0.1% | +11.6%/0.66/-55% | **WATCH** | Placebo 93rd but alpha t 1.1 and Holm 1.0; too weak to trade, last 2y only +0.14% per trade. |
| 2b_SPY_h10 | edc8144acc2f | 91 | +0.8% | +3.5% | 0.42 | -28% | 18% | 0.58 | 1.00 | 91/83 | 11 tr, +0.8% | +11.6%/0.66/-55% | **DEAD** | Ratio crossing back below 1 is no better than random entries. |
| 2b_SPY_h20 | ddef9237bd73 | 73 | +1.2% | +4.1% | 0.43 | -35% | 29% | 0.34 | 1.00 | 80/63 | 10 tr, +1.4% | +11.6%/0.66/-55% | **DEAD** | No better than random entries. |
| 3a_SPY_vvix90_h10 | e2df165b0efa | 85 | +0.4% | +1.5% | 0.19 | -36% | 18% | -0.86 | 1.00 | 46/35 | 13 tr, +0.8% | +11.3%/0.64/-52% | **DEAD** | High VVIX alone carries no timing information. |
| 3b_SPY_r9d_90_h10 | 43779b5671f5 | 97 | +0.2% | +0.4% | 0.09 | -34% | 21% | -1.19 | 1.00 | 22/21 | 10 tr, -0.4% | +11.3%/0.64/-52% | **DEAD** | High VIX9D over VIX alone carries no timing information; last 2y negative. |
| 3c_SPY_both80_h10 | 600aa40e5948 | 68 | +1.3% | +4.5% | 0.66 | -12% | 14% | 2.25 | 0.58 | 99/99 | 15 tr, +1.4% | +11.3%/0.64/-52% | **WATCH** | Best signal found: VVIX and VIX9D/VIX both in their top 20 percent of the year. Placebo 99th, positive in both halves and last 2y, neighbouring thresholds all positive. Fails only Holm (0.58) across 27 tests. |
| 4_SPY_vt15_cap1.0 | 2c82ea9390ef | n/a | n/a | +10.0% | 0.81 | -34% | 100% | 2.30 | 0.53 | 99 (shift) | Sh 1.01 vs BH 1.07 | +10.9%/0.66/-55% | **WATCH** | Sharpe 0.81 vs 0.66 and drawdown 34 vs 55 percent over 22 years, but 2025 return 10.5 vs 17.7 percent and last 2y Sharpe 1.01 vs 1.07. Risk control, not alpha. |
| 4_SPY_vt15_cap1.5 | 0b29d72e332a | n/a | n/a | +11.2% | 0.78 | -36% | 100% | 1.91 | 1.00 | 98 (shift) | Sh 0.93 vs BH 1.07 | +10.9%/0.66/-55% | **WATCH** | Leverage adds return but not Sharpe; last 2y worse than buy and hold; needs margin or MES. |
| 4_SPY_vt15_cap2.0 | 6bebb133ec7e | n/a | n/a | +11.2% | 0.74 | -36% | 100% | 1.61 | 1.00 | 96 (shift) | Sh 0.81 vs BH 1.07 | +10.9%/0.66/-55% | **WATCH** | Same, with more financing cost and no Sharpe gain in last 2y. |
| 5a_SPY_drop3_h1 | fdafccc64e47 | 78 | +0.3% | +0.8% | 0.21 | -9% | 1% | 0.22 | 1.00 | 100/64 | 3 tr, +0.5% | +10.9%/0.65/-55% | **DEAD** | Next day bounce after a 3 percent drop is not significant (trade level t 1.1; 78 trades). |
| 5a_SPY_drop3_h5 | 939655b75530 | 52 | +0.3% | +0.4% | 0.09 | -29% | 5% | -1.51 | 1.00 | 68/43 | 2 tr, +0.4% | +10.9%/0.65/-55% | **DEAD** | No edge. |
| 5a_SPY_drop3_h20 | 124efbbf0532 | 29 | -0.5% | -1.2% | -0.04 | -46% | 10% | -2.66 | 0.21 | 4/7 | 1 tr, +8.2% | +10.9%/0.65/-55% | **DEAD** | Buying the first 3 percent drop and holding 20 days loses on average (placebo 4th percentile); the worst falls keep falling. |
| 5b_SPY_3dn_vixup_h1 | fe56910d96d7 | 451 | +0.1% | +1.1% | 0.21 | -16% | 8% | 0.02 | 1.00 | 99/98 | 40 tr, +0.2% | +10.9%/0.65/-55% | **WATCH** | Beats an average open to close day but only +0.07% per trade after 4bp costs; alpha t 0.02. |
| 5b_SPY_3dn_vixup_h5 | 50f15cfd5f59 | 268 | +0.2% | +2.6% | 0.29 | -28% | 23% | -0.44 | 1.00 | 78/67 | 26 tr, +0.1% | +10.9%/0.65/-55% | **DEAD** | No edge. |
| 5b_SPY_3dn_vixup_h20 | 731916d07d94 | 160 | +0.7% | +3.9% | 0.32 | -40% | 56% | -1.84 | 1.00 | 21/21 | 14 tr, +1.1% | +10.9%/0.65/-55% | **DEAD** | Worse than random entries (placebo 21st). |
| 7a_SPY_vix20_corrp33_h10 | 80faee342285 | 36 | +1.3% | +6.7% | 1.02 | -11% | 20% | 2.14 | 0.70 | 74/87 | 10 tr, +1.5% | +15.9%/0.85/-34% | **WATCH** | Raw p 0.03, but against random days with VIX over 20 the placebo is only 74th: low correlation adds nothing beyond high VIX. 36 trades, 2019 onward. |
| 7b_SPY_vix20_corrp33_h20 | 4e27a35ad0f2 | 28 | +2.0% | +7.6% | 0.95 | -20% | 31% | 1.64 | 1.00 | 37/82 | 8 tr, +1.9% | +15.9%/0.85/-34% | **DEAD** | No edge over random high VIX days. |
| 7c_SPY_vix20_corrp50_h10 | 514ac547a01e | 52 | +1.0% | +7.3% | 0.87 | -15% | 29% | 1.44 | 1.00 | 55/67 | 11 tr, +0.8% | +15.9%/0.85/-34% | **DEAD** | No edge over random high VIX days. |
| 6a_GLD_hedge_worst20 | df1ff815ea30 | 20 days | GLD same day -0.10% | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 2025 to 2026 days with SPY at or below -1.5%: GLD mean +0.00%, hit 50% | n/a | **WATCH** | GLD fell on 13 of the 20 worst SPY days (hit rate 35%); it protects over weeks (Feb to Apr 2025 +1.6% vs SPY -18.8%, +10.8% in the rebound) but lost 8.2% in the Mar 2026 episode. Not a day of hedge. |
| 6b_TLT_hedge_worst20 | 9cbcdcf22f4a | 20 days | TLT same day +0.17% | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 2025 to 2026 days with SPY at or below -1.5%: TLT mean -0.19%, hit 42% | n/a | **DEAD** | The old stock bond hedge (2010 to 2023: TLT up on 80% of -1.5% days) has stopped: since 2025 it is below a coin flip and TLT then lost 5.9% and 6.4% over the next 5 days after the 3 and 4 Apr 2025 crash days. |

Rows 6a and 6b are descriptive and not in the Holm family.

## Window detail (trades / net mean per trade / Sharpe)

| Rule | Full | First half | Second half | Last 2 yrs |
|---|---|---|---|---|
| 1a_SPY_h5 | 180 / +0.1% / 0.08 | 94 / -0.0% / 0.01 | 86 / +0.2% / 0.17 | 12 / +1.1% / 0.69 |
| 1a_SPY_h10 | 122 / +0.6% / 0.24 | 61 / +0.3% / 0.12 | 61 / +0.9% / 0.38 | 10 / +2.0% / 0.94 |
| 1a_SPY_h20 | 87 / +1.3% / 0.36 | 41 / +1.4% / 0.32 | 46 / +1.3% / 0.40 | 7 / +1.5% / 0.48 |
| 1b_QQQ_h5 | 180 / +0.2% / 0.14 | 94 / +0.0% / 0.02 | 86 / +0.4% / 0.27 | 12 / +1.5% / 0.79 |
| 1b_QQQ_h10 | 122 / +0.8% / 0.32 | 61 / +0.5% / 0.18 | 61 / +1.2% / 0.46 | 10 / +2.6% / 1.01 |
| 1b_QQQ_h20 | 87 / +1.5% / 0.39 | 41 / +1.5% / 0.35 | 46 / +1.5% / 0.41 | 7 / +1.1% / 0.32 |
| 2a_SVXY_r0.85 | 234 / +0.3% / 0.18 | 112 / +0.9% / 0.46 | 122 / -0.3% / -0.38 | 45 / -0.2% / -0.39 |
| 2a_SVXY_r0.9 | 208 / +1.7% / 0.70 | 104 / +3.1% / 0.99 | 104 / +0.3% / 0.24 | 26 / -0.2% / -0.11 |
| 2a_SVXY_r0.95 | 156 / +2.9% / 0.71 | 76 / +4.7% / 0.91 | 80 / +1.2% / 0.43 | 18 / +0.9% / 0.36 |
| 2b_SPY_h5 | 113 / +0.6% / 0.47 | 70 / +0.5% / 0.44 | 43 / +0.8% / 0.53 | 13 / +0.1% / 0.10 |
| 2b_SPY_h10 | 91 / +0.8% / 0.42 | 54 / +0.8% / 0.43 | 37 / +0.9% / 0.42 | 11 / +0.8% / 0.40 |
| 2b_SPY_h20 | 73 / +1.2% / 0.43 | 43 / +0.9% / 0.34 | 30 / +1.7% / 0.55 | 10 / +1.4% / 0.59 |
| 3a_SPY_vvix90_h10 | 85 / +0.4% / 0.19 | 43 / -0.1% / -0.01 | 42 / +0.9% / 0.57 | 13 / +0.8% / 0.54 |
| 3b_SPY_r9d_90_h10 | 97 / +0.2% / 0.09 | 41 / +0.4% / 0.28 | 56 / +0.0% / 0.01 | 10 / -0.4% / -0.14 |
| 3c_SPY_both80_h10 | 68 / +1.3% / 0.66 | 30 / +1.2% / 0.60 | 38 / +1.3% / 0.72 | 15 / +1.4% / 0.98 |
| 4_SPY_vt15_cap1.0 | CAGR +10.0%, Sh 0.81 (BH 0.66), DD -34% (BH -55%) | CAGR +8.3%, Sh 0.69 (BH 0.48), DD -34% (BH -55%) | CAGR +11.9%, Sh 0.93 (BH 0.86), DD -20% (BH -32%) | CAGR +13.3%, Sh 1.01 (BH 1.07), DD -16% (BH -20%) |
| 4_SPY_vt15_cap1.5 | CAGR +11.2%, Sh 0.78 (BH 0.66), DD -36% (BH -55%) | CAGR +8.9%, Sh 0.65 (BH 0.48), DD -36% (BH -55%) | CAGR +13.5%, Sh 0.90 (BH 0.86), DD -20% (BH -32%) | CAGR +14.2%, Sh 0.93 (BH 1.07), DD -18% (BH -20%) |
| 4_SPY_vt15_cap2.0 | CAGR +11.2%, Sh 0.74 (BH 0.66), DD -36% (BH -55%) | CAGR +8.7%, Sh 0.61 (BH 0.48), DD -36% (BH -55%) | CAGR +13.7%, Sh 0.87 (BH 0.86), DD -21% (BH -32%) | CAGR +12.7%, Sh 0.81 (BH 1.07), DD -19% (BH -20%) |
| 5a_SPY_drop3_h1 | 78 / +0.3% / 0.21 | 43 / +0.4% / 0.29 | 35 / +0.1% / 0.09 | 3 / +0.5% / 0.22 |
| 5a_SPY_drop3_h5 | 52 / +0.3% / 0.09 | 28 / +0.2% / 0.07 | 24 / +0.5% / 0.12 | 2 / +0.4% / 0.08 |
| 5a_SPY_drop3_h20 | 29 / -0.5% / -0.04 | 14 / -2.1% / -0.15 | 15 / +1.0% / 0.10 | 1 / +8.2% / 0.47 |
| 5b_SPY_3dn_vixup_h1 | 451 / +0.1% / 0.21 | 221 / +0.1% / 0.19 | 230 / +0.1% / 0.24 | 40 / +0.2% / 0.49 |
| 5b_SPY_3dn_vixup_h5 | 268 / +0.2% / 0.29 | 131 / +0.3% / 0.37 | 137 / +0.2% / 0.22 | 26 / +0.1% / 0.12 |
| 5b_SPY_3dn_vixup_h20 | 160 / +0.7% / 0.32 | 78 / +0.5% / 0.25 | 82 / +0.8% / 0.41 | 14 / +1.1% / 0.58 |
| 7a_SPY_vix20_corrp33_h10 | 36 / +1.3% / 1.02 | 20 / +1.0% / 0.80 | 16 / +1.7% / 1.30 | 10 / +1.5% / 1.46 |
| 7b_SPY_vix20_corrp33_h20 | 28 / +2.0% / 0.95 | 15 / +1.1% / 0.57 | 13 / +3.1% / 1.46 | 8 / +1.9% / 1.08 |
| 7c_SPY_vix20_corrp50_h10 | 52 / +1.0% / 0.87 | 33 / +0.7% / 0.68 | 19 / +1.5% / 1.19 | 11 / +0.8% / 0.82 |

SVXY regime rules since 1 Mar 2018 only (after the leverage cut): 2a_SVXY_r0.85: CAGR -5.8%, Sharpe -0.42, maxDD -45%, vs holding SVXY CAGR +11.9%, Sharpe 0.49, DD -63%; 2a_SVXY_r0.9: CAGR +2.0%, Sharpe 0.20, maxDD -39%, vs holding SVXY CAGR +11.9%, Sharpe 0.49, DD -63%; 2a_SVXY_r0.95: CAGR +6.8%, Sharpe 0.38, maxDD -33%, vs holding SVXY CAGR +11.9%, Sharpe 0.49, DD -63%.

## Event timeline, VIX close at or above 25 (episodes within 10 sessions merged)

SPY drawdown is from the highest close in the 120 sessions before the VIX peak to the lowest close before 25 sessions after it. Recovery counts sessions from the trough close to a close at or above the prior high. The 10 Mar 2025 and Apr 2025 rows are one drawdown (same SPY high and trough).

| First day VIX>=25 | Last day | Sessions | VIX peak close | Peak date | SPY high | SPY trough | SPY drawdown | Sessions trough to recover | Recovered on |
|---|---|---|---|---|---|---|---|---|---|
| 2024-08-05 | 2024-08-07 | 3 | 38.6 | 2024-08-05 | 2024-07-16 | 2024-08-05 | -8.4% | 32 | 2024-09-19 |
| 2024-12-18 | 2024-12-18 | 1 | 27.6 | 2024-12-18 | 2024-12-06 | 2025-01-10 | -4.2% | 7 | 2025-01-22 |
| 2025-03-10 | 2025-03-11 | 2 | 27.9 | 2025-03-10 | 2025-02-19 | 2025-04-08 | -18.8% | 54 | 2025-06-26 |
| 2025-04-03 | 2025-04-28 | 16 | 52.3 | 2025-04-08 | 2025-02-19 | 2025-04-08 | -18.8% | 54 | 2025-06-26 |
| 2025-10-16 | 2025-10-16 | 1 | 25.3 | 2025-10-16 | 2025-10-08 | 2025-11-20 | -3.1% | 3 | 2025-11-25 |
| 2025-11-20 | 2025-11-20 | 1 | 26.4 | 2025-11-20 | 2025-10-29 | 2025-11-20 | -5.1% | 13 | 2025-12-10 |
| 2026-03-06 | 2026-04-07 | 14 | 31.0 | 2026-03-27 | 2026-01-27 | 2026-03-30 | -8.9% | 10 | 2026-04-14 |

The Aug 2024 yen carry shock is shown for context. Two 2026 episodes are in the data: a 14 session stretch at or above 25 from 6 Mar to 7 Apr 2026 (peak close 31.0 on 27 Mar, SPY -8.9% from the 27 Jan high, trough 30 Mar, back to the high 14 Apr) and brief spikes in Oct and Nov 2025 (25.3 and 26.4).

## What the 2025 to 2026 events did to the rules

- VIX spike rule (1a, 10 day hold) in 2025 to 2026: 9 trades, mean +2.19%. Entries: 4 Mar 2025 -2.2%, 4 Apr +0.5%, 22 Apr +8.3%, Oct 2025 +2.5%, Nov 2025 +3.5%, Jan and Feb 2026 +1.4% and +1.1%, 9 Mar 2026 -2.4%, 30 Mar 2026 +7.1%. The rule did not catch the 8 Apr 2025 low; the first entries were early. Its payoff came from the second leg entries.
- 3c (VVIX and VIX9D/VIX both stretched), 13 trades since Jan 2025, mean +1.35%: +8.3% on 22 Apr 2025, +4.1% on 8 Apr 2026, but -3.6% on 3 Apr 2025 and -3.1% on 10 Mar 2026.
- 3 percent down days: only 3 signals in 2025 (4, 7, 11 Apr) and none in 2026; the 20 day long loses on the full sample.
- SVXY regime (ratio under 0.9) in 2025 to 2026: 23 episodes, mean +0.18%, many -4% to -6% losers in Jan, Feb, Oct, Nov 2025 and Jan, Feb 2026 when the ratio was under 0.9 and vol popped.
- Vol targeting: cut exposure in April 2025 (2025 drawdown 15.9% vs 19.8%) but missed the rebound (2025 return 10.5% vs 17.7%).

## Idea 6 detail, 20 worst SPY days since 1 Jan 2024 (returns in percent)

| Date | SPY | GLD | TLT | GLD next 5d | TLT next 5d | SPY next 5d |
|---|---|---|---|---|---|---|
| 2024-07-24 | -2.27 | -0.35 | -1.08 | 2.14 | 3.59 | 1.77 |
| 2024-08-02 | -1.86 | -0.19 | 3.12 | -0.35 | -2.06 | 0.02 |
| 2024-08-05 | -2.91 | -1.27 | 0.53 | 2.67 | -2.22 | 3.07 |
| 2024-09-03 | -2.06 | -0.43 | 1.64 | 1.01 | 3.01 | -0.60 |
| 2024-10-31 | -1.96 | -1.55 | 0.16 | -1.52 | -0.88 | 4.74 |
| 2024-12-18 | -2.98 | -1.92 | -1.25 | 1.59 | -1.50 | 2.91 |
| 2025-02-21 | -1.71 | -0.09 | 1.21 | -2.76 | 3.15 | -0.96 |
| 2025-03-03 | -1.75 | 1.32 | 0.47 | -0.26 | -1.64 | -3.97 |
| 2025-03-06 | -1.78 | -0.51 | -0.33 | 2.56 | 0.28 | -3.72 |
| 2025-03-10 | -2.66 | -0.88 | 1.04 | 4.02 | -0.47 | 1.17 |
| 2025-03-28 | -2.01 | 0.74 | 1.38 | -1.53 | 3.38 | -9.07 |
| 2025-04-03 | -4.93 | -0.60 | 0.46 | 2.07 | -5.91 | -2.26 |
| 2025-04-04 | -5.85 | -2.34 | 1.09 | 6.51 | -6.42 | 5.67 |
| 2025-04-10 | -4.38 | 2.44 | -2.76 | 4.71 | 1.28 | 0.35 |
| 2025-04-16 | -2.22 | 3.25 | 0.56 | 0.20 | -0.08 | 4.00 |
| 2025-04-21 | -2.38 | 3.09 | -1.75 | -2.07 | 4.01 | 7.19 |
| 2025-10-10 | -2.70 | 1.01 | 1.61 | 5.38 | 0.64 | 1.74 |
| 2026-01-20 | -2.04 | 3.78 | -1.31 | 8.89 | 1.33 | 2.64 |
| 2026-03-26 | -1.79 | -3.76 | -0.84 | 7.18 | 1.19 | 1.66 |
| 2026-06-05 | -2.58 | -3.65 | -0.51 | -2.45 | 0.83 | 0.57 |

Means: SPY -2.64, GLD -0.10, TLT +0.17 on the day; next 5 days SPY +0.85, GLD +1.90, TLT +0.08. GLD up on 7 of 20 days, TLT up on 12 of 20. Of the 20 days, 6 fell in 2024, 11 in 2025 and 3 in 2026.

## Going forward for a small account

- Nothing here clears Holm. The one signal with a clean record is 3c, about 4 trades a year (7 a year in the last 2 years), 10 day hold, long SPY at the next open. Mean 1.27% per trade vs 0.42% for an average 10 day hold, CAGR 4.5%, Sharpe 0.66, max drawdown 12%, in the market 14% of days. It is a minor overlay, not a strategy. Treat as WATCH and forward test with paper trades (it is 15 trades in the last 2 years, which is thin).
- Vol targeting is the only thing that robustly changes the risk profile (drawdown 34% vs 55% over 22 years), but it did not improve 2025 or the last 2 years. If used, cap at 1.0 (cash in an ETF account; leverage needs MES and adds nothing to Sharpe).
- SVXY: buy and hold earned 12.5% a year since Mar 2018 with a 62% drawdown; the term structure filter did not beat holding it after 2018. VIXY lost 43% in 2025 and 37% so far in 2026; it is a hedge you pay for, not a trade to hold. Both are single instrument tail risk; position size must assume a one day gap of 30% or more on SVXY.
- Hedges: GLD helps over weeks, not on the day, and failed in Mar 2026. TLT no longer hedges equity selloffs in this sample. Neither is a reliable replacement for cash or put spreads.
- Costs: 2bp per side is fair for SPY, QQQ, IWM at Alpaca; for VIXY and SVXY spreads are wider and the figures above overstate net results slightly. MES/MNQ would have lower cost per notional but overnight gap and margin risk differ.

## Appendix: full spec hashes

- 1a_SPY_h5: 9cb3991afa129890781f07539ee7226d325772894a944f97c3be64afc86495d4
- 1a_SPY_h10: 5959dc4b3e5212189d468e0310984caa9f92665b59c08748686b793f907a834a
- 1a_SPY_h20: 338ba0dd3f0c6bede65173da69bc523b68a393ed4b75c9ec10e1d3264d47e0c5
- 1b_QQQ_h5: 5f1ee593f0c54aff641254cb0150d0568c8f62f4b04016152fac5425c205a383
- 1b_QQQ_h10: 90b553d9a6ee8dad21eb4740a8293f4e2eea02956108e374a866625561081d48
- 1b_QQQ_h20: addf0374c05b6f3875bfd30e5414e37229b413db34ed44bb47322d526cd98a62
- 2a_SVXY_r0.85: a0a05779b842d42b0d9fd867e441006a6f1a473dd97fdedcb020f8d5a9ed7fbb
- 2a_SVXY_r0.9: 960699bb3f1907360a8d3d9bdad3ffab9bf98841bcbecb9f329135aa22aa796a
- 2a_SVXY_r0.95: 04d60329d117f44b24851c45cbbd5a13b828bc7265011992d4ae55c4dc591f41
- 2b_SPY_h5: 5cf7e5452ecb53499b32882f58523d96ebc252c748ab1e983ef0895f6e502001
- 2b_SPY_h10: edc8144acc2f6221c7f812777f5a7a969984706510ce4c755dcb472738d2d121
- 2b_SPY_h20: ddef9237bd73aea0c28722571a4a6413fbe9136dac52005b6d2687970a6f4f05
- 3a_SPY_vvix90_h10: e2df165b0efa6b9105d62067786af22137a56ced6a51b3d3c4d911a08ae70f33
- 3b_SPY_r9d_90_h10: 43779b5671f51c703259785ce347c52f7d6ee70cde69e5012d5280d43c9f0691
- 3c_SPY_both80_h10: 600aa40e5948179f37780f6fda07afd7c7111bc5c3383c9b21ba4c15ba0d95ea
- 4_SPY_vt15_cap1.0: 2c82ea9390ef9a098c67a8ec63cfeebba2b2c63e3ed127b9b3c79f477c6a24c6
- 4_SPY_vt15_cap1.5: 0b29d72e332a1053e266ea92b0531e2ffc9d4b0ce9c713ee0c02e4a940b8208c
- 4_SPY_vt15_cap2.0: 6bebb133ec7e4b4bc1efbdf071b47840f9507bd476a486e060d0e466720cd3d7
- 5a_SPY_drop3_h1: fdafccc64e47a62a2441cdf02790d92ea644690416a1648147de9690a0391295
- 5a_SPY_drop3_h5: 939655b75530962633c44e6ed125182f5fc2c1c6e55ca87b9d055a4034ebe5f5
- 5a_SPY_drop3_h20: 124efbbf053261c61c44f9966b99acc781c49b5893bf21d87e8b546a1fd91e2b
- 5b_SPY_3dn_vixup_h1: fe56910d96d73c10a413b5686f946272184321a6cd543014f500c993e9336385
- 5b_SPY_3dn_vixup_h5: 50f15cfd5f5907bc2c24af946c519b911c09a56eada3b3777d5aa74ce507e27b
- 5b_SPY_3dn_vixup_h20: 731916d07d946211da8d28c3e368b452a61f87d2acaf03bdc3450143f6319c29
- 7a_SPY_vix20_corrp33_h10: 80faee342285091ca97926e3b06cd6dd3e23bac3ac0982404c3f39ba52d4aea1
- 7b_SPY_vix20_corrp33_h20: 4e27a35ad0f2aa3335cae3bc5e96b179372cc3ecc63f1e3ea6460cfecc93052f
- 7c_SPY_vix20_corrp50_h10: 514ac547a01edced9d95c21b8cd02f868bf14d0c61ff4458eb4e624b1d4512ae
- 6a_GLD_hedge_worst20: df1ff815ea301debb5dfbf18c8d9719ebb622bcf67ba09ff7cf92bd608544c2a
- 6b_TLT_hedge_worst20: 9cbcdcf22f4ae7a64f4a84c1c1cea1c17e719e8916065e55e504447a179b174a
