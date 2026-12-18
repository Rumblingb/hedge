# L4c: the rest of the awesome-chatgpt-trading guides, plus a static safety audit

Date 14 Dec 2026. Research and paper only. Nothing from either fork was installed, imported, executed or sent to a shell. Rules were read as text and rebuilt in our own script (run_L4c.py). The audit used grep and reading.
Spec sha256, printed before the run: c09661e9a0d831b554cb27f5d033f57936fec94a64b9e545ec0efde7f5191cb1
Files: spec_L4c.json, run_L4c.py, results.csv, tuner.csv, registry_additions.json, audit.sh, audit_quant.txt, audit_awesome.txt, run.log, yf_close.csv.

## 1. What was tested
Same protocol as L4b: weights at the close earn the next day, 2 bp a side (double cost 4 bp), cash 0, Holm across all 10, design 2005 to 2016 (first half if the series starts after 2012), holdout after, last 2 years from 2024-12-13, placebo on the 3 largest t, book is N2 plus signal c.
Ten ports from six guides: industry momentum (3 variants), commodity momentum, commodity skewness, currency momentum (2), VIX basis (2), 52 week high.
Honest limits: commodity and currency tests use ETFs, not roll adjusted futures. The VIX basis guide needs the futures curve, which we do not have, so it is a proxy built from VIX and VIX3M (rules in spec). The 52 week high test uses 65 of today's large caps, so it is survivor biased.
Not tested, with reasons (also in spec_L4c.json): currency value, FX carry, dollar carry and commodity term structure (need rates or futures curves); accrual, asset growth, Piotroski, quality, value, short interest, earnings drift and announcement guides (need fundamentals or filing dates); residual momentum (clean stock panel); crypto factors and funding basis (coin universe, perp history); dispersion (options); all microstructure and execution guides (order book data); prediction market guide; value and momentum everywhere (value leg). Overnight vs intraday on NQ and ES is not possible: our minute data is regular hours only.

## 2. Results
| id | start | Sharpe | t | Holm | design | holdout | last 2y | 2x cost | placebo p | corr book | corr SPY | bp on book worst 20% | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L_VIXBASIS_SIGN | 2011 | 0.76 | 3.05 | 0.02 | 0.90 | 0.69 | 0.13 | 0.75 | 0.01 | -0.14 | +0.59 | -0.7 | EDGE (short vol, see below) |
| L_INDMOM6 | 2005 | 0.55 | 2.67 | 0.07 | 0.39 | 0.72 | 0.48 | 0.54 | 0.24 | +0.01 | +0.81 | -1.0 | WATCH |
| L_INDMOM12_CASH | 2006 | 0.54 | 2.58 | 0.08 | 0.35 | 0.72 | 0.60 | 0.53 | 0.27 | -0.03 | +0.74 | +0.6 | WATCH |
| L_INDMOM12 | 2006 | 0.50 | 2.38 | 0.12 | 0.28 | 0.72 | 0.60 | 0.49 | | -0.03 | +0.82 | +0.6 | WATCH |
| L_COMMOM | 2007 | 0.38 | 1.71 | 0.44 | 0.47 | 0.31 | 0.44 | 0.38 | | +0.06 | -0.06 | -9.2 | WATCH (weak) |
| L_VIXBASIS (threshold proxy) | 2011 | 0.28 | 1.05 | 1.00 | -0.37 | 0.43 | -0.22 | 0.28 | | -0.35 | -0.36 | +2.6 | DEAD (41 active days) |
| L_COMSKEW | 2007 | 0.15 | 0.70 | 1.00 | 0.19 | 0.12 | -0.22 | 0.15 | | +0.01 | +0.02 | -5.2 | DEAD |
| L_CURMOM12 | 2007 | 0.02 | 0.10 | 1.00 | 0.06 | -0.03 | 0.24 | 0.00 | | -0.07 | -0.16 | -4.9 | DEAD |
| L_CURMOM3 | 2006 | -0.08 | -0.36 | 1.00 | 0.10 | -0.38 | 0.30 | -0.12 | | -0.07 | -0.17 | -3.5 | DEAD |
| L_HIGH52_SP65 | 2006 | -0.40 | -1.84 | 0.39 | -0.45 | -0.34 | -0.67 | -0.41 | | -0.06 | -0.51 | +2.3 | DEAD (biased) |

## 3. Reading the results
* L_VIXBASIS_SIGN passes the EDGE rule, but I would not trust it as written. It is long SVXY (short volatility) on about 95 percent of days, whenever VIX3M is above VIX. That is a steady carry with a crash tail: on the aligned data its worst single day is about -26 percent (24 Jun 2016) and the signal drawdown is about -49 percent. The last 2 years Sharpe is only 0.13 and SPY correlation is 0.59. Placebo p 0.01 and Holm 0.02 say the signal is not random, not that it is safe. SVXY also changed from 1x to 0.5x short in 2018, so the history mixes two products. Registered as WATCH_PAPER only, with the tail risk written into the rules text.
* The guide's own rule (roll above 0.10 a day) fires on only 41 days with our proxy and is dead. The guide needs real futures to be tested properly.
* Industry momentum is real but it is equity beta: SPY correlation 0.74 to 0.82, Holm 0.07 to 0.12, placebo 0.24 to 0.27. The 6 month version and the cash filter both help a little. Overlaps in spirit with SPY200 and the IBS basket. Last 2 years Sharpe 0.48 to 0.60 is in line with SPY (0.59).
* Commodity momentum on ETFs has near zero SPY correlation (-0.06) and is positive in every split (0.31 to 0.47) but Holm 0.44. It loses 9.2 bp a day (scaled to 10 percent vol) on the book's worst 20 percent days, so it is no hedge. Weak WATCH.
* Currency momentum, commodity skewness and 52 week high are dead. The 52 week high loses even on a survivor biased list, which is a strong negative.
* The guides' headline ideas (carry, value, quality) could not be tested here. That is a data gap, not a result.

## 4. Tuner (choose on first 70 percent, score once on last 30 percent)
| family | chosen | Sharpe first 70% | last 30%, chosen | last 30%, default |
|---|---|---|---|---|
| INDMOM | 126 day, top 4 | 0.56 | 0.89 | 0.83 |
| COMMOM | 252 day (default) | 0.44 | 0.27 | 0.27 |
| CURMOM | 21 day | -0.00 | -0.52 | 0.32 |
Industry momentum holds up out of sample with either setting. Currency momentum has nothing: the tuned choice loses on the locked window, and the default's 0.32 is noise on a series with Sharpe near zero.

## 5. Registry additions
registry_additions.json has 5 entries, all WATCH_PAPER, account BROKER: L_INDMOM12, L_INDMOM6, L_INDMOM12_CASH, L_COMMOM, L_VIXBASIS_SIGN. My ranking: L_COMMOM is the only one with a low SPY link, but it is weak. The three industry momentum entries are one idea, so register at most one (L_INDMOM6). L_VIXBASIS_SIGN should stay at the smallest paper size, since a single bad week can wipe it. Nothing is ACTIVE.

## 6. Static safety audit (grep and reading only)
### quant-strategies (Carm1ne6, MIT): risk LOW, MEDIUM only if the OpenAI agent is used
* Size: 33 Python files, 3 sh, 3 ps1.
* Hosts in code: www.sec.gov, data.sec.gov, fred.stlouisfed.org, cdn.finra.org, cdn.cboe.com, publicreporting.cftc.gov, www.aqr.com, mba.tuck.dartmouth.edu. Libraries add Yahoo (yfinance) and, for one bot, public crypto exchange endpoints through ccxt (Binance, Bybit, OKX, public data only, "no API key" in its header).
* Orders: none. No order, broker or exchange trading calls found. "Paper only, never place a live order" is written in AGENTS.md and nothing in the code contradicts it.
* Environment: SEC_USER_AGENT (a contact string for SEC), and OPENAI_API_KEY only in astra/agent.py (needed for its API mode, which exits if unset; there is a --dry-run). No credential files read.
* Subprocess: one place. astra/agent.py runs bots and strategies by path with the same Python, arguments limited by a regex and no "..", output saved under out/astra, 900 second timeout. It is an LLM driven tool loop: the model chooses which of the repo's own scripts to run.
* Dynamic code: eval() in strategies/worldquant-101-alphas/alphas.py runs formulas from the repo's own _formulas.py with a restricted namespace. pickle.loads reads a cache file under strategies/.cache that the same code wrote (a local file, but anything able to write that folder could plant a payload).
* Writes: inside the repo only (bots/.cache, bots/out, strategies/.cache, strategies/out, out/astra). astra/setup.sh makes symlinks in .agents/skills and does one pip install of requirements. No curl pipe sh, no git URL installs, no base64 or encoded blobs found. The installer also mentions npm install -g @openai/codex as an optional step it only prints.
* Safe sandbox entry points without keys (network to the listed public hosts only): python strategies/<name>/strategy.py and python bots/<name>/bot.py, one at a time, after a normal pip install of requirements in a throwaway virtualenv. Skip astra/agent.py unless you accept that an LLM chooses what to run; if used, run with --dry-run and no key.

### awesome-chatgpt-trading (51bodila from RitOnchain, code MIT, text CC BY 4.0): risk MEDIUM
* Size: 43 Python files, 1 sh, 1 ps1, 3 toml, 1 yaml, 1 yml.
* Hosts in code: api.openai.com (model calls), api.alpaca.markets, paper-api.alpaca.markets, data.alpaca.markets (orders and data), query1.finance.yahoo.com, data-api.binance.vision, www.sec.gov and data.sec.gov. Others in the text are links (hft.md, x.com, github.com, chatgpt.com). evil.example appears only in a test of the host allow list.
* Orders: yes, in desk/. paper.py posts to paper-api.alpaca.markets only. live.py can post REAL MONEY orders to api.alpaca.markets and is gated by ten checks: --live and --send together, OTA_ENABLE_LIVE=yes, separate live keys that must differ from the paper keys, fresh GO or GO SMALLER verdict, buy side only, a per order notional cap (default 1000 USD), a daily order cap, a kill switch file, market clock and daily loss checks, a typed confirmation at a terminal (refused with no TTY), and a hard allow list of two hosts. The gating is in code, not in prompts, which is good. AGENTS.md says an agent must never run live unless the user typed that exact request.
* Environment: OPENAI_API_KEY, ALPACA_KEY and ALPACA_SECRET (paper), ALPACA_LIVE_KEY and ALPACA_LIVE_SECRET, OTA_* settings, FINANCIAL_DATASETS_API_KEY, SEC_USER_AGENT. cli.py loads a .env file from the working folder and the desk folder into the environment. It also calls the codex CLI (codex login status) and a vibe login helper, which means it touches the user's existing Codex login.
* Subprocess: cli.py, llm.py and stages.py run external tools (codex, the Vibe Trading and ai-hedge-fund and TradingAgents installs). One python -c call runs a fixed constant string (TRACE_READER), not built from input.
* Installer (desk/install.sh and install.ps1): creates a venv and does pip install of the desk (with openai-agents pinned at 0.27.0), pip install -U vibe-trading-ai (unpinned, latest at install time), pip install aihf==2.7.2, and npm install @tauric/tradingagents@1.0.2. No curl pipe sh and no git URLs, but it pulls three third party packages, one unpinned, each with its own install hooks. That is the main supply chain exposure.
* Writes: reports/, .ota_cache and out folders in the working directory, plus the Vibe Trading home at ~/.vibe-trading (outside the repo) unless VIBE_TRADING_HOME is set. It also copies .env.example to .env at install.
* Obfuscation: none found (no base64, marshal, pickle, exec). eval and exec: none in desk code.
* Optional Alpaca MCP server configured in .codex/config.toml (described in AGENTS.md as off by default and paper). I did not open that config file; its contents are unchecked.
* Safe sandbox entry points: code/strategies/<name>.py --synthetic (offline, random data, no network, no keys), and scripts/check_repo.py (a local repo check). With real data they call Yahoo only. For desk/, only the dry run path (openai-tradingagents <SYMBOL> --dry-run) after an install in an isolated machine with no keys, and never with OTA_ENABLE_LIVE or Alpaca keys set. Do not run the installer on a machine that holds a Codex or OpenAI login you care about.

## 7. Caveats on my own audit
Grep and reading only, so it can miss things built at runtime or in the installed third party packages (vibe-trading-ai, aihf, @tauric/tradingagents, openai-agents), which I did not inspect. I read desk/.env.example as a template and redacted every value in the output; I did not open any real .env, key, auth or config file. One command that would have printed .codex/config.toml was blocked and I did not retry it.
