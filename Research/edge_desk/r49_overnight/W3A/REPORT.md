# W3A: the whole book at its best honest Sharpe

Research only. Spec sha256 (printed before any result): 2fafefd84adffad9075de68ac7446abb396be470b3a7365b3d544f2a1a736b10
Files: spec_W3A.json, run.py, run.log, results.csv, plus rebuild helpers extract_events.py, extract_broker.py, extract_cost.py and their daily outputs.

## Method
- Calendar is components_daily (8 Jul 2016 to 11 Dec 2026). Design 2016 to 2021, holdout 2022 on, last 2 years from 18 Dec 2024.
- Legs: N2 and signal c (ex FOMC) both scaled by the W2A "5 vol target 20d (0.5 to 2x)" multiplier, rebuilt exactly. Event sleeve is NFP 15m fade, Monday after OPEX long and pre FOMC, rebuilt by running W2B's own rules, averaged at equal design risk. IBS basket, BTC 50, SPY 200 from L1. Risk parity and all weather rebuilt from L4b's code (their means match L4b exactly).
- Each leg is scaled to unit design volatility, then weighted by equal risk contribution (ERC) or shrunk max Sharpe (half shrink on means and covariance, no shorts, 40 percent cap). Both are fitted on 2016 to 2021 only. From 2022 they refit every 1 January on data before that date (walk forward, expanding).
- "Design" is the fixed design weights in sample. Holdout and last 2y are walk forward, so they are honest in the weights, not in the choice of legs (see caveats).
- Double cost means one more copy of the per trade cost (NQ trades, event trades) or per turnover cost (broker legs). Weights are not refitted.
- Drawdown is the arithmetic cumulative sum, with each book scaled to 15 percent annual volatility using its own full sample volatility. Positive days are out of days with a nonzero P and L.

## Results (ERC / shrunk max Sharpe)
| book | design | holdout | last 2y | holdout 2x cost | last 2y 2x cost |
|---|---|---|---|---|---|
| B1 NQ prop (N2 + c, vol targeted) | 1.28 / 1.28 | 1.87 / 1.87 | 1.67 / 1.67 | 1.70 / 1.70 | 1.55 / 1.55 |
| B2 + event sleeve | 1.53 / 1.54 | 2.15 / 2.12 | 1.69 / 1.69 | 2.00 / 1.97 | 1.58 / 1.58 |
| B3 + IBS basket, BTC 50, risk parity | 2.57 / 2.64 | 2.19 / 2.16 | 1.87 / 1.84 | 2.04 / 1.99 | 1.75 / 1.71 |
| B4 + SPY 200, all weather | 2.56 / 2.66 | 2.06 / 2.11 | 1.86 / 1.84 | 1.91 / 1.95 | 1.75 / 1.71 |

Shape of the book at 15 percent volatility (holdout, ERC unless said):
| book | max DD at 15 pct vol, holdout (full) | positive days | positive weeks | positive months | longest losing run |
|---|---|---|---|---|---|
| B1 | 10.0 pct (10.0) | 38 pct | 57 pct | 73 pct | 6 weeks |
| B2 | 8.7 pct (10.2) | 40 pct | 58 pct | 75 pct | 5 weeks |
| B3 | 10.9 pct (12.6) | 50 pct | 61 pct | 75 pct | 5 weeks |
| B4 | 12.5 pct (20.6) | 53 pct | 61 pct | 75 pct | 7 weeks |
Max Sharpe weighting gives the same picture (B4 drawdown 11.5 pct holdout, 18.4 pct full, longest run 5 weeks). B1 and B2 trade on 73 and 76 percent of days (positive days look low because the book wins big on few trend days). B3 and B4 are in the market every day.

## Which book first reaches Sharpe 2
- B2 is the first. The event sleeve takes the NQ book from 1.87 to 2.15 (ERC) and 2.12 (max Sharpe) in the holdout, and double cost still gives 2.00 and 1.97, just on the line. B1 does not get there (1.87).
- Adding broker sleeves lifts the holdout only by 0.04 (B3 2.19). They lift design much more (1.53 to 2.57), so most of that is in sample. B4 is slightly worse than B3 (2.06), because SPY 200 and all weather overlap with the other broker legs (risk parity and all weather correlate 0.92).
- The last 2 years do not reach 2 for any book. Best is B3 at 1.87 (ERC), B2 is 1.69.
- Distance to 3: holdout gap 0.85 for B2, 0.81 for B3, 0.94 for B4. Last 2y gap is 1.13 to 1.31. Each year Sharpe is 3 or more only in some good years (B4 2017, 2019, 2020, 2023 and 2024 near 3), never for a whole spell. I do not see a route to a stable 3 with these legs. Pairwise correlations are already near zero (0.0 to 0.1) except inside the broker group, so more diversification of the same kind adds little. A book Sharpe of 3 needs a leg with its own Sharpe above about 2, and none of the legs is there (design leg Sharpes 0.8 to 1.6, holdout lower).
- Weak spots: B2 in 2017 is -0.24 and 2026 is 1.2 (to 11 Dec). B4 in 2022 is only 0.77, so a bad year for the broker legs and NQ together would hurt.

## Selection bias haircut (30 percent off every leg's mean)
| book | holdout ERC / max SR | last 2y ERC / max SR |
|---|---|---|
| B1 | 1.47 / 1.47 | 1.35 / 1.35 |
| B2 | 1.70 / 1.68 | 1.31 / 1.32 |
| B3 | 1.61 / 1.55 | 1.35 / 1.30 |
| B4 | 1.48 / 1.49 | 1.32 / 1.28 |
After the haircut no book reaches 2 and the honest planning number is about 1.3 to 1.7. B2 is the best on the haircut basis for the holdout (1.70), B3 and B2 tie in the last 2 years (about 1.3). My central view: expect Sharpe 1.3 to 1.7 live from B2 or B3, with a lower bound near 1.0.

## Account split
Prop account (Topstep or Tradify, 2026 ERC weights, holdout stats in dollars). Base 1 MNQ means N2 at 1 MNQ before the vol target multiplier (0.5 to 2x, so size moves between half and double):
| base | N2 | signal c | each of 3 event legs | mean per day | sd per day | worst day | max DD (holdout) | mean per year |
|---|---|---|---|---|---|---|---|---|
| 1 MNQ | 1.0 | 0.91 | 1.5 | $38 | $278 | -$895 | -$2.1k | $9.5k |
| 2 MNQ | 2.0 | 1.8 | 3.0 | $76 | $556 | -$1.79k | -$4.2k | $19.1k |
Max Sharpe weights are close (1.0, 0.77, 1.28 at base 1; $34 per day, worst day -$774, max DD -$1.7k). The 3 event legs trade about 28 days a year, so the event sleeve is sparse; each leg is one trade of 1.5 MNQ on its day. At 2 MNQ base the worst holdout day (-$1.8k) and drawdown (-$4.2k) are large for a 50k account, so 1 MNQ base is the sane starting size for Tradify with about $1.4k of drawdown room. Holdout dollars are walk forward but the legs are still selected.

Broker account, per £10k (USD returns, FX ignored, unlevered legs scaled up to the vol target, so check leverage with the broker):
| sleeve | holdout Sharpe (2x cost) | at 10 pct vol: mean per year / worst day / max DD | at 15 pct vol: mean per year / worst day / max DD |
|---|---|---|---|
| IBS + BTC 50 + risk parity (B3 broker, ERC) | 0.87 (0.80) | £900 / -£370 / -£2.1k | £1,350 / -£560 / -£3.2k |
| plus SPY 200 + all weather (B4 broker, ERC) | 0.73 (0.69) | £770 / -£320 / -£2.5k | £1,150 / -£480 / -£3.7k |
Broker sleeves alone are weak (Sharpe 0.7 to 0.9). Their value is diversification against the NQ legs. Worst calendar year per £10k at 10 pct vol: -£830 (B3) and -£1.7k (B4). Use B3 broker legs, drop SPY 200 and all weather. At 10 percent vol, not 15: drawdowns at 15 percent are over 30 percent of capital. BTC 50 gets 40 percent of the risk (2026 weights IBS 0.30, BTC 0.43, risk parity 0.27), so it is a crypto trend bet in practice.

## Caveats
- Legs were chosen after many tests, partly on the holdout (W2B says so for the event sleeve; N2, signal c and the broker legs came from r38 to r41 selection on full history). The walk forward weights are honest, the leg list is not. Use the haircut table for planning.
- Event legs: c is negative last 2y and b negative in 2026, so the sleeve carries on a15 (11 trades a year).
- Vol target multiplier (W2A) was already picked as one of 40 variants. Double cost uses assumed unit costs: N2 and signal c 1.11 points plus 0.25 per extra slip, events 1.11 points per trade, broker legs the build costs again.
- Combined book PnL adds dollars and returns on unit vol scale. No margin, prop trailing drawdown rule or broker financing is modelled. Prop and broker are separate accounts, so the combined Sharpe applies only if both are run at matched risk.
- Longest losing run is on weekly sums (nonzero weeks) in the holdout only.
