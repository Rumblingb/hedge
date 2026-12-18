# Integration plan: brokers, data and live intelligence

## Verified correction, 2 October 2026

The new adapters are guarded scaffolds, not working connections. Every real transport remains unimplemented. The old Alpaca adapter was a separate write path; all of its writes are now disabled during Phase 1. ARMED cannot override that prohibition. Default run_daily planning does not read a broker account; --broker-read is an explicit read-only option. Paper fills and account reconciliation have not been demonstrated.

Topstep's [official API page](https://help.topstep.com/en/articles/11187768-topstepx-api-access) prohibits VPS, VPN and remote-server order transmission. Private servers may support read-only analytics. ProjectX is unavailable for Live Funded trading. API access is $29 monthly, or $14.50 with its Topstep code. The [official Live Funded parameters](https://help.topstep.com/en/articles/10657969-live-funded-account-parameters) confirm the automation limitation. Actual remotely controlled Mac location and identity eligibility still need a written answer. No question was sent.

[IBKR UK](https://www.interactivebrokers.co.uk/en/trading/products-stocks.php) lists no inactivity fee for general investment accounts, correcting the old video claim. Paper and actual account product permissions must be checked separately; a UK resident must not assume every US ETF in a backtest is purchasable in the account.

[Databento pricing](https://databento.com/pricing) confirms CME Standard at $199 monthly with live data. That describes a particular plan and included history, not every dataset or enterprise licence. No subscription or account action was taken.

The original plan below is retained as dated research. Its Phase 0 completion proves scaffold tests only. Its proposed later execution phases remain unapproved. The current priority queue and CODEX-REPAIRS-20261002.md supersede unsafe readiness claims.


Written 2 Oct 2026. Research and paper only. Nothing here opens an account, logs in, uses a key or sends an order.

How sure am I: Topstep, Tradovate, Alpaca UK and price facts below come from third party pages, forums and
vendor blogs, not from the brokers' own rules pages (Topstep's help page returned an error when fetched).
Treat every rule as "reported" until Rajiv has it in writing from the broker. Items marked CHECK need that.

## 1. What the research found

### Brokers and execution (UK resident)

1. Interactive Brokers UK (TWS or IB Gateway, ib_async)
   * UK access: yes, IBKR UK offers stocks, options, futures, FX, bonds and funds from one account. Crypto is offered but unregulated in the UK.
   * API: free. Python through ib_async (the maintained fork of ib_insync). Talks to a local Gateway over a socket, so it runs on the Mac mini. Paper account available. Reported message limit about 50 per second.
   * Cost: commissions per trade, market data subscriptions extra (one video says about 15 dollars a month for basic real time, CME futures data costs more). CHECK current inactivity fee rules, the video claims 20 dollars a month.
   * Fit: futures yes, options yes, crypto limited. Best all round real broker for a UK person.
   * Automation rules: bots are allowed, it is his own account.
2. TopstepX with the ProjectX Gateway API
   * UK access: reported open to international traders. CHECK.
   * API: REST plus websocket (SignalR) streaming, token login (about 24 hour life). Reported price 29 dollars a month, 14.50 with a Topstep code. Reported: no sandbox, no technical support, orders are final.
   * What Topstep reportedly allows: automation through the API on Trading Combine and Express Funded accounts. Not allowed: high frequency trading, sim fill gaming, tick scalping for one or two ticks, latency arbitrage, hedging the same market in opposite directions across your own accounts. Copy trading across your OWN accounts is allowed (native copier or API). Copying other people's accounts is not. Reported: when you request a payout the follower accounts unlink and you must reconnect them by hand. Reported: all positions flat by 3:10 pm Central (21:10 UK time most of the year, 20:10 in the one or two weeks when US and UK clocks differ).
   * Two warnings that matter for this desk. First, sources say trading must come from your personal device and VPS, VPN and remote servers are prohibited. The Mac mini in India reached over Chrome Remote Desktop may or may not count as a personal device. Ask Topstep support in writing before any automation. Second, one source says automation is not allowed on the Live Funded Account, only on Combine and Express Funded. CHECK both.
   * Fit: futures only. No options, no crypto.
3. Alpaca
   * Paper: already in use and fine.
   * Live from the UK: Alpaca's own guide says non US residents, including UK residents with a UTR or National Insurance number, can open live accounts and fund from 1 dollar. A 2020 forum post said UK live was beta with a 30,000 pound minimum. The two do not agree, so CHECK with Alpaca support. Options for non US accounts: not confirmed.
   * API: REST and websocket, good Python SDK, free market data tier (IEX only), news API (Benzinga source).
   * Fit: US stocks and ETFs, crypto. No futures.
4. Tradovate: reported to need a live account holding about 1,000 dollars plus a 25 dollar a month API plan, prop firm and sim balances do not qualify, and real time data through the API needs a CME licence (reported 290 to 500 a month). Poor fit for small capital. Lowest priority.
5. Rithmic (R|Protocol): fast, but you get it through a broker or prop firm, needs a development agreement, C++ or Python wrappers, more setup. Overkill now. Not researched in depth.
6. NinjaTrader: C# platform, no native Python. Skip for this stack.
7. Tastytrade: a Python SDK exists (OAuth, websocket quotes, options chains, paper API). I could not confirm UK residents can open accounts. Assume not available until tastytrade says yes.
8. Schwab API: US residents only. Skip.

### Market data

1. Free now (Yahoo, OKX and Coinbase public, the paid LSE source at 8 GB a week): keep as the research base.
2. Alpaca data and news: free tier is enough for paper work. News is Benzinga content with a websocket, 200 calls a minute on the free plan.
3. IBKR data: cheap and already attached to the account once opened. Good enough for execution quality checks and delayed quotes are free.
4. Databento: best for futures minute and tick history and for live CME later. Pay as you go historical. Live CME Globex subscription rises to 199 dollars a month from 22 June 2026 (existing subscribers keep 179 for 12 months). One comparison blog quotes 1,399 a month annual for the full real time tier, so CHECK which plan you actually need. Official Python client. Ships nanosecond timestamps. Options data (OPRA) is a separate larger cost.
5. Polygon, now Massive: a comparison blog quotes about 199 a month for real time on one asset class. Useful for US options. Futures coverage CHECK. Skip for now.
6. Cboe: not researched in depth. The desk already audits a Cboe sample. Skip.

### Real time intelligence

* News: Alpaca news websocket (free, Benzinga source) first. RSS from central banks and exchanges is free. Benzinga direct is paid and priced on request.
* Economic calendar: the desk already has its own CPI calendar. For a feed, check FRED release calendar, BLS and BEA schedules (free), and Finnhub or Trading Economics (free tier or paid, CHECK).
* Websocket market data: IBKR (through Gateway), ProjectX SignalR, Alpaca stream, OKX and Coinbase public sockets.

### What creators and podcasts say (sources I could verify)

* Hacking the Markets, "Interactive Brokers API Tutorial (Beginners)": recommends IBKR for serious algo work (many order types, global markets, paper API) with ib_insync, warns the learning curve is steep. Summary page: https://videohighlight.com/v/Dx-HKnpW0bI
* Ryan O'Connell, "Build a Python Trading Bot for Algorithmic Trading Using AI | Full Tutorial": IBKR with ib_insync for orders and Polygon websocket for data, paper trading first. https://ryanoconnellfinance.com/video/build-a-python-trading-bot-for-algorithmic-trading-using-ai-full-tutorial/
* Chat With Traders, "The Art and Science of Algorithmic Futures Trading" with Kyle Schultz (a registered CTA): diversify by market, strategy and timeframe, walk forward testing, risk first. https://chatwithtraders.com/video/the-art-and-science-of-algorithmic-futures-trading-kyle-schultz
* Also worth a listen from Alpaca's podcast list: Better System Trader (http://bettersystemtrader.com/category/podcast/) and Top Traders Unplugged (https://www.toptradersunplugged.com/category/podcast-episodes/).
* Honest gap: I found few big creators who compare brokers head to head. The common advice is IBKR for flexibility, paper first, keep the system simple.

## 2. Ranked recommendation (UK)

Brokers and execution
1. Interactive Brokers UK, paper first. The best real broker for futures, options and ETFs from the UK, free API, strong Python support.
2. TopstepX through ProjectX, shadow only until Topstep confirms in writing that the setup is allowed (personal device rule, funded account rule).
3. Alpaca paper stays as the test rail. Alpaca live only if support confirms UK live and options.
4. Tradovate, then Rithmic. Only if IBKR and Topstep both fail.
5. Skip: NinjaTrader, Schwab. Tastytrade until UK access is confirmed.

Data
1. Keep the free sources and the LSE source (call mf.lse_budget.check before every pull).
2. Alpaca free data and news for the intelligence feed.
3. IBKR data once the paper account exists.
4. Databento pay as you go for futures minute and tick history. Live CME only at Phase 3 and only if it earns its cost.
5. Polygon or Massive, Cboe: not now.

## 3. Target architecture

```
 signals (genie, ladder, Jev in shadow)
            |
            v
   order intent  ---->  algo/brokers/<adapter>.place_order()   (the only send path)
                                  |
              1. mode is not shadow
              2. algo/ARMED exists, algo/KILL does not
              3. per broker limits (qty, symbols)
              4. algo/guard.check_order()  (the single gate)
                                  |
                       pass ------+------ refuse
                        |                    |
                  adapter._send()      OrderRefused + log
                  (stubs: NotImplemented)
```

* One adapter interface: algo/brokers/base.py. Methods: account, positions, quotes, place_order. Adapters cannot override place_order (the class refuses to load if they try) and _send fails unless called from inside place_order.
* guard.py stays the single order gate. Do not copy its rules into adapters. Today its allow list is QQQ, SPY, GLD, SLV and BTC, so futures orders are refused by design. Futures need a guard change (see Phase 2). That is an edit to an existing file, so Rajiv approves it first.
* ARMED and KILL: both live in algo/. KILL always wins. Suggestion for Phase 2: ARMED holds today's date and guard treats an old date as not armed, so arming lasts one day and cannot be left on by accident.
* Shadow first: every adapter starts in shadow. algo/brokers/shadow.py writes each intended order to algo/data/shadow_orders.jsonl with every check result. Jev stays an execution layer in shadow, logging through the same file.
* Per broker risk limits (set in the adapter, checked before guard):
  * topstepx: at most 1 micro contract on the 1,000 dollar room accounts, micros only (MES, MNQ, MGC, MCL, M2K, MYM), a stop attached to every order, risk per trade no more than a quarter of the room left, flat before 3:10 pm Central, no hedging the same market across accounts. Never automate a Live Funded Account unless Topstep says yes in writing.
  * ibkr: starts at 1 contract or 1 share lot, defined risk options only, no margin use above the guard 2x gross cap.
  * tradovate: same as topstepx, and only if it is ever used.
  * alpaca: paper only until live is confirmed. Existing broker_alpaca.py stays as is.
* Keys: environment variables only, added by Rajiv to ~/.zshenv. Code never reads .env files, never prints or logs a key. Note that launchd jobs may not read ~/.zshenv, so Hermes jobs need the variables set another way that Rajiv chooses.

## 4. Phases and exit criteria

Phase 0, scaffold (done 2 Oct 2026). algo/brokers has base, shadow and three stubs. tests/test_brokers.py passes.
Exit: tests green, no ARMED file, run_daily.py untouched.

Phase 1, read only plus shadow (about 4 weeks).
* Rajiv opens IBKR UK with a paper account and, separately, asks Topstep the two written questions. Adapters get read methods only (account, positions, quotes). No _send.
* Shadow log runs every trading day from the genie and ladder signals.
Exit: 20 trading days of shadow orders. Zero orders sent. Every shadow order compared to the next real price to estimate slippage. Latency of each API call logged. Positions from the broker match the desk's own books every day.

Phase 2, paper execution (about 4 to 6 weeks).
* Rajiv approves a guard.py change: per broker allow lists, contract multipliers, session close times, and the one day ARMED. Adapters get _send for paper hosts only (IBKR paper port, Alpaca paper).
Exit: 30 trading days of paper orders, all passing through place_order. Kill switch drill passes (create KILL, confirm nothing sends within seconds, remove it). 100 percent reconciliation of orders to fills. No unexplained order.

Phase 3, Topstep micro (only with Topstep's written yes).
* One micro, Combine or Express Funded only, Rajiv arms each morning by hand and watches the first week.
Exit to scale: 40 trading days, no rule breach, loss never beyond the room plan, shadow and real fills agree within the slippage estimate.

Phase 4, small own money at IBKR UK.
* Tiny size, ETFs and defined risk options first. Rajiv approves each size step.

A failed exit criterion means stay in the phase, never skip ahead.

## 5. What Rajiv must do himself

* Open an IBKR UK account and a paper account. Complete identity checks himself.
* Email Topstep support and keep the reply: (1) is a self hosted bot on a Mac mini that I control by remote desktop from the UK a "personal device"? (2) is API automation allowed on my account type? Also ask whether the ProjectX API add on is needed.
* Buy the ProjectX API add on only after that answer. Create the API key in the ProjectX dashboard.
* Ask Alpaca support whether UK live accounts and options are open to him now.
* Put keys in ~/.zshenv himself, for example lines such as export PROJECTX_API_KEY=... (the variable names are listed at the top of each adapter file). Never paste a key into chat, a file in the repo or a screenshot.
* Choose the alert channel and add its token the same way.
* Decide when each phase starts. Only Rajiv creates algo/ARMED.

## 6. Monitoring and alerting

* Logs: algo/logs (one JSON line per step, UK time), algo/data/shadow_orders.jsonl, and every broker call with its latency.
* Daily report at the close, UK time: orders planned, orders blocked and why, shadow orders, positions per broker against the books, slippage, API errors, data age.
* Alerts, sent at once: any guard block in an armed session, KILL created, login or token failure, data older than its limit, API latency above a set threshold, broker position different from the desk's books, day loss at half of the Topstep room, any send attempted outside place_order.
* A heartbeat file that the desk updates each minute. If it goes stale for five minutes, alert.
* Weekly: review blocked orders, slippage, and the LSE data budget.
* Alert channel is Rajiv's choice (phone push, Telegram or email). Not assumed here.
