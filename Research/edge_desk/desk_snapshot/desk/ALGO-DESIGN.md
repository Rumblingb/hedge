# The living algo: design

Written 27 Sep 2026. This is the build spec for the Edge Desk's trading system. It starts at the
top (what are we trying to do, and is it possible) and goes down to the hard constraints.
Code lives in `algo/`. Every claim here that has a number must come from a script we ran.

## 1. The target, stated honestly

Medallion made about 66% a year before fees and about 39% after, 1988 to 2018. It did that with
thousands of small edges, a win rate barely over 50%, leverage of roughly 12 to 20 times, and a
huge data and execution machine. We cannot copy its breadth. We can copy its maths.

The maths of compounding is simple. If a portfolio has a real Sharpe ratio S and you size it with
the Kelly rule, the long run growth rate is about S squared over 2 (full Kelly) or 3/8 of S squared
(half Kelly). So:

| Real portfolio Sharpe | Growth at half Kelly | Growth at full Kelly |
|---|---|---|
| 0.5 | 9% | 13% |
| 1.0 | 38% | 50% |
| 1.5 | 84% | 113% |
| 2.0 | 150% | 200% |

A half Kelly portfolio with a real Sharpe of 1.0 compounds at Medallion's net rate. That turns
"beat Medallion" into an engineering target we can measure:

**Build a portfolio with an out of sample Sharpe of at least 1.5 from at least 5 edges that do not
move together, run it at half Kelly or less, and keep the Sharpe honest with live tracking.**

Four things break this in practice, and the design exists to handle them:
1. Estimation error. A backtest Sharpe is always too high. We shrink every estimate and use a
   fraction of Kelly. Full Kelly on a wrong estimate is how people blow up.
2. Fat tails and gaps. Kelly assumes smooth moves. 0DTE options and overnight gaps are not smooth.
   Tail edges get sized from their worst case, not their average.
3. Leverage limits and cost. Prop accounts, futures margin and options give leverage cheaply;
   ETFs and shares do not.
4. Capacity. Our edges are small. That is fine at our size and is our advantage: big funds cannot
   bother with a $50k edge.

## 2. What the system is

A loop that runs every day and gets a little smarter every day:

    data  ->  market state  ->  edge signals  ->  weights  ->  sizes  ->  risk checks  ->  orders
      ^                                                                                     |
      |__________________ results, fills, slippage, latency logs <__________________________|

"Living" means three concrete things, not vague adaptation:
- Each edge's expected return is a Bayesian estimate: prior from the backtest, updated by every
  paper or live trade, with old evidence slowly discounted.
- Weights and sizes are recomputed daily from those estimates (fractional Kelly on the covariance
  of edges), capped by a drawdown governor.
- Kill and revive rules are automatic: an edge is switched off when the chance its true mean is
  below zero passes a threshold, and switched back on only by new evidence.

## 3. The layers

### 3a. Data (free first)
| Need | Source | Status |
|---|---|---|
| Futures 1m and daily | LSE vault (budgeted) | working, history to 24 Jul 2026 |
| Daily prices, all markets | Yahoo (yfinance) | working |
| Real time US shares and ETFs | Alpaca IEX feed (free with paper keys) | needs keys in env |
| Real time crypto | Coinbase and Binance public APIs | reachable |
| Macro series | FRED | reachable |
| Economic calendar | ForexFactory weekly JSON | reachable, used by desk |
| Company filings and quarterly results | SEC EDGAR (companyfacts, 8K feed) | reachable |
| Earnings surprises | yfinance earnings dates (estimate vs actual) | working |
| News tone | GDELT, RSS; scored by local Ollama gemma3:12b | GDELT slow, Ollama ready |
| Prediction markets | Kalshi and Polymarket public APIs | reachable |
| Options | LSE vault daily and 1m prints | working, no bid and ask |

### 3b. Market state (the "physical state" of the market)
A daily vector, each item a number and a bucket:
- Volatility: VIX level, VIX versus its 1 year range, 20 day realised vol, VIX term (VIX vs VIX3M).
- Trend: index versus 50 and 200 day lines, distance from the high.
- Rates: 30Y and 10Y yield, 20 day change, 1 year high flag.
- Oil and dollar: 20 day change.
- Calendar: days to FOMC, CPI, payrolls, mega cap earnings, OPEX, month end.
- Crowd: COT positioning, put call ratio, prediction market odds, news tone.
Rule: state only changes weights if a test shows it helps out of sample. Most filters we tried
did not (VIX regime, ES agreement). The default is no conditioning.

### 3c. Edges (signals)
Each edge is a function that returns, per instrument per day: direction, expected return per unit
of risk, and its uncertainty. Starting set from `desk/BOOK.md`: noise area (NQ and QQQ), IBS and
RSI(2) dip buy, gold and silver overnight, BTC trend, VIX above 40 panic buy, 0DTE strangle (watch),
earnings far strangles (lottery sleeve).

### 3d. Weights and sizing
- Expected returns and covariances from edge return series, shrunk toward zero and toward a
  diagonal covariance.
- Portfolio Kelly: weights proportional to inverse covariance times expected return, then scaled
  down to a Kelly fraction (default 0.25 to 0.5).
- Binary bets (prediction markets, lottery sleeve): Kelly for a binary, f = (p b minus q) / b,
  with p shrunk toward the market price.
- Drawdown governor: size scales down as drawdown grows (for example half size past 10%).
- Prop accounts are a separate sizing problem: the goal is survival of a fixed dollar trailing
  drawdown, not growth. Sized by simulation of ruin probability.

### 3e. Risk checks (hard, before any order)
Max loss per trade, per day, per edge; max gross exposure; no new risk into a scheduled tail event
unless the edge is built for it; kill switches from BOOK.md; paper only unless Rajiv says otherwise.

### 3f. Execution
One adapter interface, many venues: Alpaca paper (shares, ETFs, crypto), Topstep (manual by Rajiv
for now), Jev (TypeSafe decision layer, needs key), prediction markets (paper log). Every order is
logged with signal time, send time, fill time, expected price, fill price.

### 3g. Logs and latency
Every process writes one JSON line per step to `algo/logs/YYYYMMDD.jsonl`: step, start, end,
duration in ms, inputs hash, outputs summary, errors. A daily report reads the logs. If a step is
slow or fails, the report says so first.

## 4. Where we can win (the small capital map)

| Arena | Why we can win | Evidence so far |
|---|---|---|
| Intraday index momentum (noise area) | Forced hedging flows; small size fills easily | 0.09 to 0.2R per trade, both halves |
| Dip buying after panic (IBS, RSI(2), VIX > 40) | Forced sellers and fear; pays for liquidity | t 3.3, beats random |
| Prop firm leverage | Firms rent us leverage for a fee; losses capped | Structure is the edge, needs a real signal |
| Prediction markets | New, thin, fragmented across venues | Taking loses; making and cross venue gaps untested |
| Small crypto momentum | Too small for funds | Cloud study positive, needs rebuild |
| Event convexity (lottery sleeve) | Markets underprice rare jumps in some names and regimes | 1 in 40 pays 10x, negative on average |

## 5. The constraints (where plans die)

- Data speed: the paper NQ desk uses Yahoo, about 10 minutes late. Late fills cost 35 to 50% of the
  noise edge. Fix: QQQ and SPY versions on Alpaca's real time feed, or a real time futures feed.
- Keys: Alpaca keys not yet in the environment; Jev, Polygon, Databento empty.
- Mac disk: only about 6 GB free of 228 GB. Big option pulls must stop until space is freed.
- Prop rules: Rajiv's two Topstep 50K accounts have about $1,000 of drawdown room each. At that room,
  one bad day can end an account, so risk per trade must be small and sized by simulation.
- Execution: Rajiv trades Topstep by hand. The system suggests; he decides.
- Honesty: most of what the crowd, forums and course sellers claim does not survive testing.
  Our dead ends list is longer than our book, and that is normal.

## 6. Build order
1. Edge return matrix and a compounding simulator (Kelly fractions, leverage, ruin, prop drawdown).
2. Market state engine and feeds (news tone, filings, earnings surprise), each tested for value.
3. Logging, Alpaca paper adapter, daily orchestrator in dry run.
4. Prediction market layer (cross venue gaps, maker paper log).
5. Bayesian live updating and kill switches wired to paper results.
