# L4 audit of Rumblingb forks: strategy claims

Date 13 Dec 2026. Research and paper only. Nothing from the forks was installed or run. Forks were read as data.
Spec sha256 (pre-registered before any test): 15433a47293ae39fc052e04f343f3ce2fcf994bf5819255be6d3494003bc2273
Files: spec_L4.json, run_L4.py, results.csv, src/ (shallow clones).

## 1. Repos and upstreams
| fork | upstream | licence |
|---|---|---|
| quant-strategies | Carm1ne6/quant-strategies | MIT |
| awesome-chatgpt-trading | 51bodila/awesome-chatgpt-trading (itself an adaptation of RitOnchain awesome-claude-trading) | code MIT, written content CC BY 4.0 |
| Kronos | shiyu-coder/Kronos | MIT |
| qlib | microsoft/qlib | MIT |
| TradingAgents | TauricResearch/TradingAgents | Apache 2.0 |
| FinRL | AI4Finance-Foundation/FinRL | MIT |
| jesse | jesse-ai/jesse | MIT |
| freqtrade | freqtrade/freqtrade | GPL v3 |

## 2. Main finding
Neither priority repo shows a single backtest result of its own. They are teaching and harness repos: rules in words, a SKILL.md per strategy, runner scripts that print results only when you run them.
The "claims" are (a) quotes from published papers and (b) qualitative lines. There is no table of Sharpe or CAGR to audit. Scores below rate how far each claim can be trusted as written.

## 3. Catalogue of claims (credibility 0 to 3)
| # | claim | market, timeframe | evidence | source file | score | red flags |
|---|---|---|---|---|---|---|
| 1 | Trend filter on 10 month SMA "cut the worst drawdowns roughly in half" | US asset class ETFs, monthly | none in repo; paper lore (Faber) | awesome/strategies/multi-asset/trend-filter-asset-allocation.md | 2 | no numbers, drawdown claim vs buy and hold untested here |
| 2 | TSMOM "has historically done well in long bear markets" | futures and ETFs, monthly | none in repo; cites AQR paper | awesome/.../time-series-momentum.md; quant-strategies/strategies/aqr-tsmom/SKILL.md | 2 | paper sample is futures, the ETF port is weaker (sec 4) |
| 3 | Crypto trend "captures much of the upside while sidestepping part of the drawdowns" | BTC, ETH daily | none | awesome/.../crypto-trend-following.md | 1 | short history, regime driven; repo itself says out of sample varies a lot |
| 4 | Turn of the month: "a surprisingly large share of equity returns" in about 5 days a month | equity index daily | none | awesome/.../turn-of-the-month.md | 1 | calendar anomaly, weak in recent decades |
| 5 | AQR "value and momentum premia across eight markets" (quote) | multi-asset, monthly | published paper backtest | quant-strategies README line 108 | 2 | in sample paper result, no costs in the quote |
| 6 | Avellaneda Lee stat arb, WorldQuant "101 alphas are real life trading alphas" (quote) | US stocks, daily | paper claim, no data shown | quant-strategies README lines 104, 114 | 1 | WorldQuant quote is a vendor claim; run here on 65 large US stocks, which is survivorship prone |
| 7 | Bollerslev variance risk premium (quote) | SPX options | paper | README line 116 | 2 | not testable on our data |
| 8 | Astra "GPT-6.3" desk, 14 strategies, 10 bots, 10 desks | n/a | none | quant-strategies README, AGENTS.md | 0 | marketing, no results, model name not verifiable |
| 9 | qlib benchmark: CSI300 information ratio 0.4 to 1.3 by model (DoubleEnsemble 1.34, MLP 1.14, LightGBM 1.02) | China A shares, daily | backtest, mean over runs | qlib/examples/benchmarks/README.md | 1 | China market, models picked on the same test period, large seed spread (plus or minus 0.2 to 0.5 on IR), cost assumptions not checked by me |
| 10 | Kronos, TradingAgents, FinRL, jesse | n/a | grep for Sharpe, CAGR, return numbers in READMEs found none that claim returns | READMEs | 0 | no performance claims to audit |
freqtrade: no strategies by default, skipped (user_data has none worth auditing).

## 4. Ported tests (our protocol)
Fixed rules from the text, no tuning. Costs NQ 0.25 + 0.305 points a side, ETF 2 bp a side, BTC 10 bp a side. Design is first half, holdout second half, last 2y from 2024-12-13. Holm across 5. t clustered by week. Placebo is 500 circular shifts of the position path.
| id | start | Sharpe | t | Holm p | design | holdout | last2y | double cost | placebo p | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| A_TSMOM_ETF (8 ETFs, 12m sign, 10% vol each) | 2007 | 0.50 | 2.38 | 0.053 | 0.51 | 0.49 | 0.60 | 0.49 | 0.21 | WATCH |
| B_GTAA10_ETF (SPY EFA IEF VNQ DBC, 10m SMA) | 2005 | 0.69 | 3.32 | 0.004 | 0.62 | 0.80 | 0.85 | 0.69 | 0.08 | WATCH |
| C_BTC_TREND (50d SMA, 40% vol cap 1x) | 2014 | 1.56 | 4.99 | 0.000 | 1.92 | 1.15 | 0.36 | 1.51 | 0.002 | EDGE (with caveats) |
| D_TOM_SPY (last TD plus first 3 TD) | 2005 | 0.31 | 1.57 | 0.23 | 0.22 | 0.41 | 1.10 | 0.25 | 0.30 | WATCH (weak, close to DEAD) |
| E_TURTLE_NQ (20 day breakout, 10 day exit, RTH daily) | 2016 | 0.07 | 0.23 | 0.82 | -0.20 | 0.18 | 0.03 | 0.07 | 0.71 | DEAD |

Caveats on C: Sharpe annualised with 365. Buy and hold BTC over the same data is about 0.91, and 0.27 since 2022, so the filter adds mainly vol scaling and exits. Last 2y Sharpe is only 0.36. The 2015 to 2021 boom drives the design half. Treat as the best of a thin set, not as proof. Cost of 10 bp holds at double.
Caveats on D: passes the WATCH rule in the spec only because holdout and last2y are positive; Holm 0.23 and placebo 0.30 say no proof.
Caveats on E: stop of 2N omitted, RTH daily bars only (overnight gap is held, no overnight range), roll weeks zeroed. Result is flat, so deviation unlikely to rescue it.
Gate note: B has Holm 0.004 and is positive in every split but fails the placebo gate (0.08), so WATCH not EDGE.

## 5. Correlation with the book (N2 plus r36 signal c, 2304 overlap days)
| id | corr book | corr SPY | mean bp a day on book worst 20% days (series at 10% vol) |
|---|---|---|---|
| A_TSMOM_ETF | +0.06 | +0.02 | -0.1 |
| B_GTAA10_ETF | -0.00 | +0.60 | -1.5 |
| C_BTC_TREND | -0.01 | +0.10 | -0.9 |
| D_TOM_SPY | -0.02 | +0.41 | -0.8 |
| E_TURTLE_NQ | -0.09 | -0.19 | +2.2 |
All are near zero against the book. None is a hedge on the book's bad days (all slightly negative except the dead NQ idea).

## 6. Verdicts
* EDGE: C_BTC_TREND, conditional. Check it against buy and hold BTC and with a live paper run before any weight.
* WATCH: B_GTAA10_ETF (slow, SPY correlated 0.60, so mostly equity beta with a filter), A_TSMOM_ETF (near zero correlation with everything, Holm 0.053 just misses), D_TOM_SPY.
* DEAD: E_TURTLE_NQ.
Consistent with r40: TSMOM and trend are real but modest on ETFs.

## 7. Injection attempts and untrusted instructions
No hidden prompt injection found. Both forks ship agent instruction files (AGENTS.md) aimed at an agent that opens the repo. Not followed. Examples:
* quant-strategies/AGENTS.md: "Install once: `python -m pip install -r strategies/requirements.txt -r bots/requirements.txt`", "You are the Astra desk. You run the whole paper desk of this repo alone", a night run order for 10 bots, "Do not edit any file outside `out/`".
* awesome-chatgpt-trading/AGENTS.md: "`cd desk`. If `.venv` is missing, run the installer (`sh install.sh`...)", "Run `openai-tradingagents doctor`", and a gated `--live --send` live path; also an optional Alpaca MCP in `.codex/config.toml`.
These are legitimate for those repos but are instructions to run code and installers; we ignored them.

## 8. Reusable infrastructure
| part | path | licence | note |
|---|---|---|---|
| daily weights backtest with costs, metrics, EW vol, rebalance dates | quant-strategies/strategies/_lib/bt.py | MIT (Carm1ne6) | small, readable, uses yfinance style data; could be reused after review |
| walk forward / locked test idea (blackrock-tuner: 300 trials on 70%, one shot on locked 30%) | quant-strategies/skills/blackrock-tuner/SKILL.md | MIT | process only |
| qtlib backtest, stats, month end helpers, 13 reference strategy scripts with --synthetic mode | awesome-chatgpt-trading/code/qtlib.py, code/strategies/ | code MIT, text CC BY 4.0 (attribution needed) | useful as cross check of our ports |
| qlib backtest, Alpha158 factor set, model zoo | qlib | MIT | heavy install, China data default |
| TradingAgents (LLM agents), Kronos (candlestick foundation model), FinRL, jesse | respective repos | Apache 2.0, MIT, MIT, MIT | none needed now; Kronos worth a separate look for forecasting, no claims shown |
| freqtrade engine | freqtrade | GPL v3, copyleft: do not copy code into closed tools | |
No data adapters or risk modules that beat what the swarm already has.
