# W3B: new independent edges in untested windows

Spec: spec_W3B.json, sha256 a0c14258d6b2266ce87d2ee358ea27f015130cbf40bdc849981ef0061e1b0e31 (frozen before any run, 52 variants, no variant added after). Code: make_spec.py, sim.py, run.py, stats.py. Output: results.csv (all 52 rows, all columns).

## Verdict
**No edge. Nothing clears the gates and no variant has holdout Sharpe above 1.** The best holdout Sharpe in the whole set is 0.33 (EIA crude continuation), with Holm p of 1.0 and deflated Sharpe of 0.00. The five best by holdout Sharpe all failed the placebo (p from 0.10 to 0.35). Correlation with the book is near zero for everything, which is only useful if something earns, and nothing does.

## Method
* Data: NQ, ES, GC, SI 1 minute 2016 to 2026 (ES, GC, SI end 24 Jul 2026, NQ 10 Dec 2026); CL, ZN, 6E 2018 to 14 Dec 2026. 6E is the EURUSD.F file. RTY and YM not needed for these families.
* Costs per side in price units: NQ 0.25 + 0.305, ES 0.25 + 0.122, GC 0.1 + 0.025, SI 0.005 + 0.0005, 6E 0.00005 + 0.00002, CL 0.01 + 0.0025, ZN (not traded). Plus 1 tick on stop exits. Commission for non desk markets is my assumption ($2.50 a side). Double cost test doubles all of it.
* Splits: design to 31 Dec 2021, holdout 2022 on, last 2y = last 730 days of each series. CL, 6E start in 2018 so their design is 4 years.
* Sharpe is from daily dollar P&L for one contract with zero days included, times sqrt 252. t is clustered by week on per trade net. Holm over all 52. Deflated Sharpe uses N = 52 and the spread of Sharpes across the 52 (SR0 = 0.170 daily-unit trial benchmark).
* Placebo: random direction per trade, 500 draws (N2 style: 200 full re simulations), same entries and exits. Run on the top 5 by holdout Sharpe with at least 30 holdout trades.
* Engine check: my noise band code was run on the 14:30 UK (NQ open) window with the desk's previous close anchor. It gave 2,742 trades, +4.9 a trade (design +2.4, holdout +7.7), against the desk's 2,392 trades at +6.65 (design +3.0). Close, not identical (UK clock, no roll week drop, 5 minute close mismatch). The London version uses the plain 08:00 price anchor as asked.

## Top 15 by holdout Sharpe (net points per trade except where noted; Sh = Sharpe)
| Variant | N | Mean | t | Holm p | Mean design | Mean hold | Sh full | Sh hold | Sh last 2y | Sh hold 2x cost | DSR hold | Corr N2 | Corr SIGC | Placebo p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EIA cont 5m to 19:30 | 260 | 0.043 | 0.61 | 1.0 | -0.009 | 0.085 | 0.20 | 0.33 | -0.37 | 0.24 | 0.00 | 0.14 | 0.12 | 0.15 |
| EIA cont 15m to 16:30 | 256 | 0.009 | 0.30 | 1.0 | -0.021 | 0.032 | 0.10 | 0.31 | -1.04 | 0.07 | 0.00 | 0.04 | -0.03 | 0.13 |
| EIA cont 15m to 19:30 | 256 | 0.049 | 0.76 | 1.0 | 0.024 | 0.069 | 0.25 | 0.30 | -0.08 | 0.19 | 0.00 | 0.03 | -0.02 | 0.10 |
| Overnight short after trend up day | 265 | 1.60 | 0.22 | 1.0 | -4.92 | 8.27 | 0.07 | 0.28 | 0.47 | 0.24 | 0.00 | -0.03 | -0.05 | 0.35 |
| Overnight long, trend down and close low | 184 | 3.84 | 0.42 | 1.0 | -1.51 | 8.33 | 0.12 | 0.22 | -0.09 | 0.19 | 0.00 | -0.03 | -0.01 | 0.32 |
| Overnight long, close in bottom third | 468 | 6.46 | 1.16 | 1.0 | 7.64 | 5.28 | 0.31 | 0.20 | -0.14 | 0.16 | 0.00 | -0.04 | -0.05 | n/a |
| Overnight short, close in top third | 770 | -3.12 | -0.76 | 1.0 | -8.23 | 2.88 | -0.23 | 0.16 | -0.04 | 0.10 | 0.00 | 0.01 | -0.05 | n/a |
| ZN lead NQ same sign, 5m hold | 2810 | -0.44 | -0.74 | 1.0 | -0.94 | 0.24 | -0.26 | 0.09 | -0.03 | -0.34 | 0.00 | -0.17 | -0.16 | n/a |
| ZN lead NQ same sign, 1m hold | 3033 | -0.62 | -2.31 | 0.66 | -1.16 | 0.12 | -0.70 | 0.08 | -0.07 | -0.71 | 0.00 | -0.01 | -0.01 | n/a |
| London signal c 12:00 flat, GC | 1097 | -0.12 | -0.54 | 1.0 | -0.31 | 0.08 | -0.17 | 0.08 | 0.66 | -0.26 | 0.00 | 0.00 | -0.03 | n/a |
| EIA cont 5m to 16:30 | 260 | -0.00 | -0.07 | 1.0 | -0.02 | 0.01 | -0.02 | 0.08 | -1.33 | -0.12 | 0.00 | 0.03 | -0.02 | n/a |
| London signal c 14:25 flat, GC | 1097 | -0.14 | -0.44 | 1.0 | -0.38 | 0.11 | -0.13 | 0.08 | 0.50 | -0.16 | 0.00 | 0.01 | 0.02 | n/a |
| Overnight long after trend down day | 191 | 0.94 | 0.10 | 1.0 | -0.64 | 2.24 | 0.03 | 0.06 | -0.38 | 0.03 | 0.00 | -0.03 | -0.01 | n/a |
| Overnight long always | 1718 | 3.81 | 1.31 | 1.0 | 6.52 | 0.79 | 0.38 | 0.06 | -0.31 | -0.02 | 0.00 | -0.02 | 0.01 | n/a |
| EIA fade 1m to 19:30 | 249 | 0.018 | 0.23 | 1.0 | 0.039 | 0.002 | 0.08 | 0.01 | 0.06 | -0.08 | 0.00 | -0.10 | -0.12 | n/a |

Means for GC are in dollars per ounce, EIA in dollars per barrel. Everything in the table is flat to the eye: the 15th best variant has a holdout Sharpe of 0.01, so the whole field is noise around zero.

## Family results
**1. London open (12 variants, NQ, ES, GC, 6E).** All twelve are negative on the full sample. Signal c moved to 08:00 UK: NQ gross +0.76 a trade (t 0.6), cost 1.11, net -0.56. ES -1.32 net (t -4.6). GC and 6E about flat after costs. The N2 noise band at 08:00 loses on every asset: NQ -1.9 a trade (t -3.9), ES -1.1 (t -8.9), GC t -2.3, 6E t -9.4. Gross N2 on NQ is -0.66 before costs, so the desk's NQ rules do not transfer to London. They need the US cash open. Signal c to 12:00 is worse than 14:25 on NQ and ES.

**2. EIA crude (12 variants, about 250 events each).** Dates are the exact calendar dates of EIA Crude Oil Stocks Change, times as listed (15:30 UK, or 14:30 in the DST mismatch weeks; delayed releases after holidays dropped). Continuation earns a tiny gross (5 minute move to 19:30 is 6.8 ticks gross against 2.5 ticks cost) but t is under 1.2 and the last 2 years are negative for 7 of the 12. Fade is flat. The best (cont 5m to 19:30) has holdout Sharpe 0.33, and the placebo p is 0.15. Only about 140 holdout events, so even a real 0.5 Sharpe could not be separated from zero here.

**3. Cross asset lead lag (18 variants).** There is a small real gross lead from the 10 year note and the euro, same sign (ZN up, NQ up): 1 minute hold gross +0.49 NQ points (1.9 ticks, t 1.8); 6E +0.19 (t 1.1). The opposite sign is about equally negative, so the direction is consistent. But the round trip costs 1.11 NQ points (4.4 ticks), so net is -0.62 (ZN) and -0.92 (6E), t of -2.3 and -5.5. ES leading NQ is negative even gross (-0.23, t -1.3), which fits NQ having already moved by the next open. GC leading SI is nothing: gross 0.03 ticks over 10,772 trades. To use the ZN effect you would need maker fills or a cost under about 0.2 points a side, which a market order on a prop account does not give.

**4. Overnight NQ, 21:00 to 14:25 UK next day (10 variants, BROKER ONLY, Topstep must be flat by 21:10 UK).** Always long made +3.8 a trade (t 1.3), but all of that is the design period (+6.5, Sharpe 1.29); holdout +0.8, Sharpe 0.06, last 2 years -5.5. Close in the bottom third then long is the only one with positive design and holdout means (+7.6, +5.3) and fails the last 2 years (-5.7) and Holm (1.0). Trend day label conditions flip sign between design and holdout in every case, the pattern of a chance result. Roll weeks were dropped. Overnight gaps and the 2x cost run also leave nothing.

## Anything with holdout Sharpe above 1
None. Highest is 0.33. Deflated Sharpe on the holdout is 0.00 for all 52 (maximum 2e-8). Holm p is 1.0 for every variant with a positive mean; the only ones below 1 are significant losers.

## Correlation with the book (daily dollars vs N2 and SIGC_exFOMC)
Range for all variants is about -0.26 to +0.21 (including noise from short samples). The largest are ZN lead NQ 5m (-0.17 against N2, -0.16 against SIGC) and EIA continuation 5m (+0.14, +0.12). These are genuinely independent of the book, but also have no return to diversify with.

## Honest verdict and what to do
1. Do not trade any of the 52. There is no variant to forward test.
2. The London open fails because the desk edge is a US cash open effect, not a first candle momentum effect everywhere. Not worth more variants.
3. The ZN to NQ lead is the only structure with a gross signal (t 1.8). It cannot pay NQ costs at market. Only worth revisiting with a sub 0.3 point round trip, which means resting orders and a different test.
4. EIA is too few events to prove or kill a small effect. At 6.8 ticks gross and 2.5 cost a 2 year forward watch on 5 minute continuation is cheap if wanted, but expect a Sharpe near 0.3.
5. Overnight NQ drift decayed to zero after 2021. Unconditional long overnight is the market beta, not an edge.
6. Caveats: 52 tests with best Sharpe near 0.3 is what noise gives. Commissions for GC, SI, 6E, CL are my assumption. No order book, so market fill slippage of one tick may flatter CL at the EIA print (real slippage there is often several ticks, which would make F2 worse). ES, GC, SI data end 24 Jul 2026.
