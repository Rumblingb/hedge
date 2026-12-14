# L1 Portfolio mixtures: how to combine the sleeves and when to change them

Pre-registered rules: spec_L1.json, sha256 a6bb92fe4557ed490c02256ab5dea72db569d196b44455e4bf1af14c9deb5e2a (written before any allocation or governor ran).
Research and paper only. No orders, no credentials read. Data to 2026-12-11 (ET close), run on 2026-12-13.

## 1. Components, 2016-07-08 to 2026-12-11, 2,623 SPY trading days
| sleeve | source | active days | Sharpe (unit, full) |
|---|---|---|---|
| N2 (NQ, $ per MNQ) | r38 n2_trades, r40 cost formula | 1,339 | 1.33 |
| SIGC ex FOMC (NQ, $ per MNQ) | r38 sigc_trades, FOMC days skipped | 1,188 | 1.01 |
| IBS equity basket | r40 F1_equity rebuilt | 2,051 | 1.09 |
| IBS SPY | r40 F1_SPY rebuilt | 1,166 | 0.82 |
| BTC above 50 day MA | r40 F7 rebuilt | 1,541 | 1.22 |
| SPY above 200 day MA | r40 F3 rebuilt | 2,234 | 0.92 |
| SVXY when VIX below VIX3M | r40 F6 rebuilt | 2,470 | 0.78 |
| Month end drift fade (SPY/IEF, r34 V1) | r34 rebuilt, 2bp cost | 630 | 0.25 |
| SPY buy and hold (reference) | | 2,618 | 0.83 |
Each sleeve is scaled by its fit window daily standard deviation, so a weight is a risk weight. The futures sleeves are zero on days with no trade.
The month end sleeve is weak on its own (Sharpe 0.25). It stays in only because it is uncorrelated; treat it as the first to cut.
All sleeves were picked by earlier rounds on much of this same history, so every Sharpe here is flattered. See section 7.

## 2. Correlations (daily, zeros included)
| | full | SPY below 200d MA (413 days) | book worst 20% days (375 active days) |
|---|---|---|---|
| average pair, 8 sleeves | 0.15 | 0.16 | 0.13 |
| N2 vs SIGC | 0.47 | 0.61 | -0.36 |
| IBS basket vs IBS SPY | 0.84 | 0.87 | 0.82 |
| SPY MA200 vs SVXY | 0.65 | 0.26 | 0.64 |
| IBS basket vs SPY MA200 | 0.47 | 0.19 | 0.55 |
| BTC vs everything | within +/-0.14 | within +/-0.16 | within +/-0.13 |
| Month end vs everything | within +/-0.12 | up to 0.22 | within +/-0.09 |
* Three blocks. Futures (N2, SIGC), equity beta (IBS x2, MA200, SVXY, all 0.3 to 0.8 with each other and with SPY), and two loners (BTC, month end).
* The futures block is near zero against the equity block in every state tested. That is the real diversifier.
* Down markets raise N2 vs SIGC correlation to 0.61. They stack on the same days, so the two are really one risk.
* On the book's own worst days the equity and BTC sleeves are flat (about 0 sigma), not rescuing and not adding to losses. N2 and SIGC average -0.75 and -0.54 sigma.
* Unit return files: corr_full.csv, corr_below_ma200.csv, corr_bookworst20.csv, corr_spy_down_half_pct.csv.

## 3. Allocation methods (8 sleeves, 15% vol target)
Walk forward: expanding window, yearly refit, evaluate 2019 to now. Fixed: fit 2016-07 to 2021, evaluate 2022 onward.
Scale = 0.15 over fit window vol, so no hindsight. Realised vol came out higher than 15% (see note). cagr15 and mdd15 rescale the result ex post to exactly 15% vol, to compare like with like.
| method | WF Sharpe | WF cagr15 | WF mdd15 | 2022+ Sharpe (WF) | 2022+ Sharpe (fixed) | fixed worst month | turnover per yr |
|---|---|---|---|---|---|---|---|
| EW | 1.96 | 32.6% | -16.4% | 1.77 | 1.77 | -7.4% | 0.00 |
| IV | 1.86 | 30.8% | -17.4% | 1.61 | 1.67 | -7.4% | 0.32 |
| ERC | 1.99 | 33% | -15.6% | 1.82 | 1.79 | -7.6% | 0.02 |
| HRP | 1.96 | 32.7% | -15.8% | 1.83 | 1.78 | -7.7% | 0.09 |
| MINVAR | 1.99 | 33.3% | -15.2% | 1.84 | 1.79 | -7.7% | 0.05 |
| MAXSHARPE | 2.01 | 33.6% | -14.4% | 1.86 | 1.83 | -7.5% | 0.12 |
| KELLY 0.25 | 2.02 | raw vol 91%, raw mdd -66% | scaled -14.7% | 1.85 | 1.83 | raw -31% | 0.12 |
| KELLY 0.5 | 2.02 | raw vol 183%, raw mdd -92% | scaled -14.7% | 1.85 | 1.83 | raw -54% | 0.12 |
Full table with CAGR, vol, drawdown, time under water: results_alloc.csv and results.csv.
* The differences are noise. Sharpe spans 1.6 to 2.0 and the top five sit within 0.05 of each other. The ranking of methods is not statistically meaningful on 10 years and 8 sleeves.
* Best out of sample by number: max Sharpe (shrunk) 1.86 on 2022+. Best by sense: ERC. It is within 0.04 of the top, turns over 2% a year, and has no optimiser to overfit.
* Inverse vol is the worst because it favours the sleeves that were quiet in the fit window, and the futures sleeves have grown noisier since.
* Kelly at 0.25 and 0.5 means 12x to 25x the risk units. That is 91% to 183% annual vol and a 66% to 92% drawdown. Do not run it. Sized to 15% vol it is just the max Sharpe portfolio.
* Equal weight is as good as anything after 2022. The gain from mixing is the mixing, not the method.
* Note on vol: realised vol was 19% to 21% against a 15% target for most methods. Futures P&L in dollars has risen about 5x since 2016 (daily sd $42 in 2016, $539 in 2025). Fit window vol under-states today. The runner must re-measure vol, not use the fit scale.

## 4. Drawdown governor (base ERC pre-registered, EW as check)
Walk forward 2019 onward, and the 2022 onward slice. Cost 5bp of equity per unit of multiplier change.
| rule (ERC) | Sharpe 2019+ | mdd 2019+ | Sharpe 2022+ | mdd 2022+ | cagr15 2019+ | verdict |
|---|---|---|---|---|---|---|
| none | 1.99 | -21.1% | 1.82 | -12.7% | 33.3% | base |
| (a) health switch | 1.91 | -22.1% | 1.87 | -12.7% | 31.7% | hurts 2019+, flat 2022+ |
| (b) drawdown scaling | 1.85 | -16.0% | 1.77 | -12.0% | 30.6% | cuts drawdown a quarter in 2019+, costs 21% of CAGR |
| (c) vol target | 1.85 | -19.4% | 1.74 | -11.5% | 30.6% | hurts |
| (d) regime tilt | 1.97 | -21.6% | 1.84 | -12.5% | 32.8% | neutral, worst month -7.6% to -6.0% in 2022+ |
| all four | 1.43 | -16.6% | 1.64 | -11.0% | 22.6% | clearly hurts |
Verdict rule (pre-registered): helps only if Sharpe holds and drawdown falls by 10% or more on both slices. None passes. EW base gives the same picture (all four: Sharpe 1.30).
* Drawdown controls cut return more than risk, as expected. Only (b) lowers the 2019+ drawdown meaningfully (21% to 16%), by cutting CAGR from 47.6% to 37.4% at the same unit size. Drawdown per unit of return gets no better (Calmar 2.26 to 2.34 in 2019+, 3.36 to 3.27 in 2022+).
* (b) restores only at a new high, so after a 15% fall it can sit at quarter size for a year. In the 2019+ run it spent 185 days under water against 78 for the plain book.
* (a) is not a rule you can leave on automatic. BTC and SPY MA200 were switched off a quarter of the time. Their 60 day windows are noisy against a fit window mean that is high. N2 never tripped it, SIGC 1% of days. It is a review alert, not a switch.
* (d) helps in 2022+ (trend sleeves worked) and loses in 2019+ (cut IBS and SVXY before the 2020 rebound). Regime is already inside the MA200 sleeve. It is a coin flip.
* Stacking all four multiplies the lags and costs. Do not stack.
* So "add-ons for when strategies need changing" are review triggers with human decision, not automatic scaling. See STARTING_PORTFOLIO.md.

## 5. Account split
### Prop: Topstep 100K, MLL $3,000, N2 + SIGC only
* Book P&L per MNQ: mean $22 a day, but daily sd has risen from $42 (2016) to $539 (2025) and $423 (2026). Last 60 days sd $695 (a single +$3,432 day), last 250 days $419, full period $262.
* Stationary block bootstrap, 3,000 paths, 63 day windows, P&L scaled to today's vol.
| vol scale vs history | p95 3 month max drawdown per MNQ | MNQ that fit inside $3,000 | 1 year MLL breach, 1 MNQ | median days to first payout | mean net payout in 1 year, 1 MNQ |
|---|---|---|---|---|---|
| 1.0 (history average) | $1,821 | 1 | 19% | 49 | $3,911 |
| 1.59 (last 250 days) | $2,920 | 1 | 59% | 35 | $5,162 |
| 2.0 (last 60 days, pre-registered, capped) | $3,677 | 0 | 78% | 30 | $5,343 |
* The pre-registered rule (last 60 days) says zero MNQ fit. One MNQ already has a p95 3 month drawdown above the $3,000 limit. This is the honest result, not a bug.
* On the more stable 250 day scale one MNQ is right on the line (p95 $2,920).
* Payout path assumption (not verified against current Topstep rules, check before relying): payout after 5 winning days of $200 or more, 50% of profit up to $5,000, 90% split, trailing end of day MLL that locks at the start balance once profit reaches $3,000.
* Payouts look large because bigger volatility also raises the mean in this scaling. The 78% breach rate is what matters: expect to reset the combine about once a year, and budget the fee.
* Cannot size below 1 MNQ. The only risk reducers are fewer trades (skip entries whose stop distance is wide) or a smaller account rule. Not tested here, flagged for a later round.

### Broker (Alpaca or IBKR): six sleeves, ERC, 13.5% vol target, per GBP 10,000
| sleeve | risk weight | notional when on | GBP per 10k | days on |
|---|---|---|---|---|
| IBS basket | 13.8% | 0.29x | 2,950 | 78% |
| IBS SPY | 14.3% | 0.27x | 2,730 | 44% |
| BTC above 50d MA | 20.1% | 0.10x | 960 | 59% |
| SPY above 200d MA | 14.9% | 0.29x | 2,910 | 85% |
| SVXY when VIX < VIX3M | 15.6% | 0.11x | 1,050 | 94% |
| Month end fade | 21.3% | 0.63x | 6,250 | 24% |
* Peak gross is roughly 1.7x if every sleeve is on together, mostly SPY (about 1.2x SPY long plus month end up to 0.6x either way). Use IBKR or a margin account. A cash account cannot run it.
* Walk forward broker book at 13.5% vol: 2019+ Sharpe 1.30, CAGR 19%, max drawdown 21%, worst month -12%. 2022+: Sharpe 0.90, CAGR 11%, max drawdown 14%. The broker half is much weaker than the futures half.

## 6. Starting portfolio
ERC weights fitted on the full period (risk share of the combined book): N2 13.7%, SIGC 13.6%, IBS basket 9.6%, IBS SPY 9.9%, BTC 14.6%, SPY MA200 11.3%, SVXY 12.1%, month end 15.2%.
Prop sleeve share 27%, broker sleeves 73%. Governors: none automatic. Full spec in STARTING_PORTFOLIO.md and portfolio_spec.json.

## 7. Honest range
| | walk forward 2019+ | 2022+ | planning range |
|---|---|---|---|
| Sharpe (8 sleeves, ERC) | 1.99 | 1.82 | 1.0 to 1.6 |
| CAGR at 15% vol | 33% | 30% | 12% to 22% |
| Max drawdown at 15% vol | -15.6% | -9.4% | -15% to -25% |
| Worst month at 15% vol | -5.7% | -5.6% | -6% to -10% |
* Why haircut about 40%: sleeves were chosen on this history (r33 to r40 gates used most of it), costs for ETFs are 2bp (low), N2 and SIGC dollars scale with a volatility regime that may not last, and the sleeves share one equity beta factor in a real crash.
* Single points of failure: NQ vol regime for the prop half, and a 2022 to 2026 bull market for the equity block.
* Not tested: tax, FX (GBP account), borrow, margin interest, ETF liquidity on stress days, Topstep rule changes.
Files: components_daily.csv, corr_*.csv, results.csv, results_alloc.csv, results_gov.csv, portfolio_spec.json, prop_summary.json, prop_sens.json, scripts build.py lib.py run_alloc.py run_gov.py run_final.py prop_sens.py.
