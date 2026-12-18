# Regime selector: run a few strategies chosen for the market of the time (10 Dec 2026, Claude, research only)

Rajiv's question: can a system that runs only a few strategies, picked from many to suit the market conditions of the time, beat the market baseline?
Short answer: **not as built.** It earns far less than SPY because it sits in cash most of the time, and its risk adjusted return is about the same as SPY's (monthly Sharpe 0.76 against 0.73). Picking by regime does beat picking by recent record alone, but not by enough to rule out luck (random picks match it 14% of the time). The edge sits in 2007 to 2016; since 2017 it is gone.

Script: `run_regime_selector.py` (build, then eval). Spec frozen before the first eval, sha256 d515abc49f3ed97401f5aee4efd26f43c3fcc41d15fc4f4010af90aca7da6327. Outputs in `outputs/regime_selector/`. Prior desk work: the aggression dial (2 Oct) sized edges by regime and lost to fixed sizing; this study tests choosing, not sizing.

## How it works

- Candidates: 75 sleeves. Every card in algo/cards (the five survivor biased stock list cards left out) plus buy and hold SPY, QQQ, IWM, TLT, IEF, GLD. All cards, not only gate passes, so hindsight does not pick the menu.
- Each card's trades become a daily sleeve that never uses more than 100% of its capital. Card costs are charged; 2 bp on every unit of weight changed at a rebalance.
- Regime, read at the last close before each month: SPY above or below its 200 day average, and VIX below 20 or 20 and up. Four regimes.
- First session of each month, from earlier data only: score each sleeve by its Sharpe on past days in the same regime, run the top 3 (or top 5) with a score above 0 at 1/3 (1/5) of the book each, empty slots in cash.
- Compared with: SPY buy and hold; the same top 3 picked on the last 3 years' Sharpe with no regime ("blind"); all sleeves together; 500 runs picking 3 sleeves at random.
- Test period Feb 2007 to 9 Dec 2026 (3 years of warm up first). Halves split at Jan 2017.

## Results (monthly returns; see the warning below on daily Sharpe)

| system | CAGR % | monthly Sharpe | vol % (monthly) | max drawdown % | alpha % a year vs SPY (t) |
|---|---|---|---|---|---|
| SPY buy and hold | 10.5 | 0.73 | 15.3 | 55.2 | baseline |
| Regime top 3 | 3.8 | 0.76 | 5.0 | 10.0 | +1.6 (1.8) |
| Regime top 5 | 3.6 | 0.90 | 4.0 | 7.0 | +2.0 (2.6) |
| Blind top 3 | 2.5 | 0.56 | 4.6 | 10.1 | +0.9 (1.0) |
| Blind top 5 | 2.5 | 0.65 | 3.9 | 8.5 | +0.9 (1.3) |
| All sleeves, inverse vol | 1.4 | 1.15 | 1.2 | 1.6 | +1.0 (4.0) |
| Regime top 3, scaled to SPY risk (gross cap 2) | 7.6 | 0.79 | 9.9 | 19.0 | +3.5 (1.9) |

Monthly Sharpe by period:

| system | 2007 to 2016 | 2017 to 2026 | last 2 years |
|---|---|---|---|
| SPY | 0.51 | 0.95 | 0.83 |
| Regime top 3 | 0.86 | 0.67 | 0.77 |
| Regime top 5 | 0.92 | 0.88 | 1.28 |
| Blind top 3 | 0.61 | 0.51 | 1.00 |

Regime top 3 alpha: +3.1% a year (t 2.2) in the first half, −0.2% (t −0.2) in the second.

Checks:
- Regime top 3 minus blind top 3: +1.2% a year, t 1.3. Top 5: +1.1% a year, t 1.65. Better, not proven.
- Against 500 random picks of 3 (monthly Sharpe): regime 0.74, random median 0.52, random 95th percentile 0.85, placebo p 0.14. Not proven.
- Regime top 3 minus SPY: −7.4% a year (t −2.5). Scaled to SPY's risk: −3.3% a year (t −1.2). It does not beat the market on return.
- By regime (annualised mean daily return): in bull calm markets (62% of days) SPY +7.2%, regime top 3 +5.4%. In bull stressed SPY +25%, top 3 +4.1%. In bear stressed (19% of days) SPY +15%, top 3 −1.0%, blind −4.1%. The selector helps least in the bad regime, which is where the story says it should help most.
- Most picked: w46_vol_managed_spy (186 months), w41_vrp_spy (172), w46_sector_breadth_thrust (77), w41_xasset_bond_equity_mom (65), gold_rates_shock (51), bk_chan_pairs_ewa_ewc (43). In calm bull markets it mostly picks SPY timing sleeves, so much of its return is SPY beta (beta 0.20 to 0.39).

## Warning: daily Sharpe is overstated here

The eval log shows daily Sharpe near 3 for the selector arms. That is wrong as a measure of risk. Each card trade's return is spread evenly over its holding days, which removes most of the day to day swing, so daily vol is 1% to 2% when monthly vol is 4% to 5%. The tables above use monthly returns, which the spreading cannot distort. The same flaw sits inside the frozen ranking rule (it scores sleeves on daily Sharpe), which favours long holding sleeves. A v2 should score on monthly returns; that would be a new preregistered test, not a fix to this one.

## Other caveats

- The cards themselves were chosen from published papers and the desk's own rounds, many after seeing the data, so the menu is not clean out of sample even though the selection is.
- The scaled version hits its gross cap of 2 most months (sleeves are mostly in cash), so it never reaches SPY's risk. Matching SPY's return this way would need leverage the paper accounts do not have.
- Cash earns 0 in the test. Idle cash in T bills would add to the selector and not to SPY; not measured here.

## What it would pick now (research only, not a plan)

At the 9 Dec close SPY was 724.75, below its 200 day average of 733.06, 7.0% off its high, with VIX 21.5: the **bear stressed** regime. The regime rule's top scores are overnight_dip_spy (4.1), bk_chan_pairs_ewa_ewc (4.1), gold_rates_shock (4.0), then w45_cmdty_skew_xs and w47_treasury_auction_ief. These scores are on the overstated daily Sharpe, and the selector lost money in this regime historically, so they carry no weight.

## Verdict

No edge over the market baseline. Regime selection is a modest, unproven improvement over picking on recent record. Recorded here, not in DEAD-ENDS, because a v2 (monthly scoring, SPY as the core with the picks as an overlay) is a different test.
