# Edge Desk knowledge base

Last full update: 9 Oct 2026 (UK). Built from the cloud research sessions (rounds 10 to 21), the desk files, and the Claude Docs doc "Edge Discovery Goal" (https://claude.ai/artifact/aa0b01ba-7d95-4095-a21e-3987fcf69f08).

**How to use this file.** Read it before starting any new research. Do not retest an idea that is listed as dead unless you have a new reason, and write that reason down first. The source report for every result is listed in section 10 and sits under `desk/knowledge/cloud_research/`. Live numbers always come from `desk/SCOREBOARD.md`, `desk/PROOF.md` and `desk/EVIDENCE.md`. This file is a map, not the live state.

---

## 1. The goal in one paragraph

Rajiv wants a self running blackbox on this Mac mini. It should find edges with research, test them honestly, paper trade them with forward evidence, manage total risk across Topstep 50K prop accounts (one combine, one XFA, each with about $1,000 of loss room), Alpaca and IBKR, grow equity with every payout, and use AI only where it helps. Research and paper only. Rajiv alone promotes anything to real money.

## 2. Bottom line so far (9 Oct 2026)

- **IBS is the desk's strongest edge.** The rule is RSI2 below 10 and IBS below 0.25, exiting when RSI2 rises above 50. It was applied frozen to 12 markets it was never tuned on, and all 12 were positive: pooled +0.45% a trade, t 8.3, or 3.8 when clustered by month. The last 2 years were positive in 11 of 12. On the desk it runs as IBS_QQQ and IBS_MULTI (paper).
  - Check on 9 Oct (run_ibs_cluster.py, Yahoo daily 2006 on, nine ETFs, next open fill, 2bp a side): 1,576 trades, +43bp a trade against +6bp for random entries with the same holds (placebo p 0 of 500), both halves positive, t 3.3 clustered by month. The nine ETFs dip together, so the trades behave like about 370 independent ones (design effect 4.3). Forward proof to t 2 at the last ten years' mean (+34bp) needs about 800 trades, about 11 years, not the 117 trades PROOF.md shows. More equity ETFs will not speed this up. Treat forward rows for IBS as a kill check, not as the proof.
- **Turn of month is real but soft.** It was positive in 8 of 8 other markets, but t falls to 1.7 once month ends are clustered. TOM_HOLD5_v1 passed preregistered stage 1 on SPY 1993 to 2026: +41bp a month end, Holm p 0.0016. It needs 24 forward month ends, starting 30 Oct 2026.
- **SPY_NEG_GAMMA_5D** is making money over the last 2 years, but its alpha against SPY has t 0.9 only.
- **Every intraday futures rule is marginal at best.**
  - The NQ noise band breakout earns $14.7 a trade at an instant fill, $7.4 at +30s and about $0 at +60s.
  - NQ ORB15 (stop at the far side, 2R target) makes +0.047R. It fails Holm and failed cross market replication (0 of 7 markets after spread).
- **Opening formations, waves and flags (11 Oct 2026, run_wave_open.py).** The first 5 minutes to 4 hours, read with where the open sits in the last 2 to 21 days, give nothing that holds out of sample (480 cells, 0 confirmed). Targets from 1R to 10R all average the same, so the target does not make an edge. "Big move, consolidation, move again" is no better than random, intraday or daily. One weak lead: open in the low third of the last few days plus a first 15 minutes that closes up, held long to 15:55 with no tight stop, +15 to +18bp on NQ (t about 2.3, both halves) and +6 to +11bp on ES. It is the IBS dip effect seen intraday, it fails the family bar, and a stop at the 15 minute low kills it.
  - The vault has true ticks only for ETFs from 27 Apr to 24 Jul 2026 (trades only). Futures "ticks" in the catalogue are the 1m bars. Files: Seagate lse-options/etf_ticks.
- **Prop accounts only beat simply investing the money with an edge of about 0.07R a trade or more.** Under zero edge, fees eat about 74% of what goes in.
- **Most ideas are dead.** Section 5 lists them. "No edge" is a valid and common result here.

## 3. Testing method (the standard every result must meet)

Full version: `desk/PROTOCOL.md`. What the cloud rounds actually used:

1. **Freeze the rule before running.** Put the spec in a dict and print the sha256 of `json.dumps(spec, sort_keys=True)`. Declare at most about 3 variants per idea up front.
2. **No lookahead.** Signal at the close, act at the next open or close. Use point in time universes; the "ever a member" S&P list caused a leak once.
3. **Realistic costs:**
   - ETFs 1 to 2bp a side.
   - MNQ/MES $0.61 a side plus 1 tick; NQ $1.89 a side plus 1 tick. Topstep round trip is $1.22 MNQ and $3.78 NQ.
   - One extra tick on stop exits.
   - Crypto perps 0.05% fee plus 0.01% slippage a side.
   - Index CFDs one measured spread a side.
4. **Subsamples:** report the full sample, both halves and the last 2 years separately.
5. **Clustered t stats** (by week for intraday, by month for daily).
6. **Placebo:** random entries with the same count and hold, 500 draws, reported as a percentile. Where volatility matters, use a VIX matched placebo too, because plain placebos flatter rules that trade in volatile times.
7. **Multiple testing:** Holm adjusted p across the family, counted in `algo/data/tests_ledger.csv`, plus the deflated Sharpe. The "haircut score" (P(mean>0) after a 50% haircut, gate 0.85) is a heuristic, not a probability.
8. **Execution checks:** latency at +30s, +60s or +1 bar, stop slippage, and removing the best 5% of trades.
9. **Drift:** compare against buy and hold, or beta adjust.
10. **Out of market replication** is the fastest honest proof. Apply the frozen rule to markets never used to find it, then do a sign test and a pooled inverse variance mean.
11. **Forward evidence** is written as intents before entry, with a timestamp. Replay, reconstructed rows, forward intents, verified capture and broker fills are kept strictly separate.

**Trades needed to prove an edge:** n = (2 × sd / mean)². For a 2R target the sd is about 1.43R, so a 0.07R edge needs about 1,700 trades and a 0.15R edge about 360. One trade a day is far too slow; many independent edges and many markets are the way to speed proof up.

## 4. Evidence ladder and safety

- **Ladder:** IDEA, then TESTED, WATCH, PAPER, SMALL_LIVE (Rajiv only, via `algo/data/ladder_human.json`), FULL.
- **Evidence labels** come from receipts in `algo/data/evidence`: NO_EVIDENCE, REPLAY_ONLY, FORWARD_EARLY and so on. See `desk/EVIDENCE.md`.
- **Sizing:**
  - The book scale of 0.29 of half Kelly is a ceiling.
  - Worst day cap of 6% per edge.
  - Drawdown governor: cutting starts at a 10% drawdown, down to a 0.25 floor at 25%.
  - Topstep max 1 to 2 MNQ per signal; XFA 2 MNQ, up to 3.
- **Never:**
  - create `algo/ARMED`;
  - loosen `algo/guard.py`;
  - edit `algo/data/ladder_human.json`;
  - edit `live/desk_daemon.py` or `live/odte_desk.py`;
  - read `.env` files or `/Users/brain/hedge`;
  - print secrets;
  - delete files (rename with a suffix instead).
- **Topstep's official rules** prohibit API orders from a VPS, VPN or remote server, and ProjectX on live funded accounts.
- **Codex (OpenAI) works on this desk too.** Log every change in `desk/HANDOFF.md`, append only, with before and after sha256 values. Do not revert Codex repairs and keep its safety tests passing.

## 5. What has been tested (by family)

### Working or on paper

| Edge | Status | Key numbers | Source |
|---|---|---|---|
| IBS_QQQ / IBS_MULTI | PAPER | 2 year Sharpe 0.92, alpha t 3.2; replicates in 12 of 12 markets | SCOREBOARD.md, r21_replicate |
| TURN_OF_MONTH / TOM_HOLD5_v1 | WATCH / prereg pass | +41bp, both halves about +40bp, last 2 years +12bp | prereg/TOM_HOLD5_v1_result.md, r21_replicate |
| SPY_NEG_GAMMA_5D | WATCH | 2 year Sharpe 0.88, alpha t 0.9 | SCOREBOARD.md |
| NOISE_NQ (noise band) | PAPER | Full Sharpe 1.09, 2 year 0.72, fading, latency sensitive | SCOREBOARD.md, nq_tradability.md |
| NQ_PDH_PDL_BREAK | prop journal | Replay only | nq_pdh.py |
| BTC_TREND | PAPER | Sharpe 1.24, 61% drawdown, fading | SCOREBOARD.md |
| GLD_DONCHIAN55, overnight dips, Monday rebound | WATCH | Gates pass, 2 year t 0.8 to 1.2 | SCOREBOARD.md |
| INSIDER_BUY_100K | PAPER, REPLAY_WEAK | 4,941 trades from 2010: gross +31.8bp; net +11.8bp at 10bp a side (t 0.9); about zero since 2020; 39% of filings missing prices | r21_insider |
| NQ_ORB15_2R | WATCH | +0.047R, fails Holm and replication | r19_orb, r21_replicate |
| BTC_SHOCK_FOLLOW_24H | WATCH, post hoc lead | +0.25% a trade, sign picked after looking | r19_perp |
| Treasury month end (TLT, last 5 days) | candidate, decaying | Holm p 0.02 to 0.03, but negative in 2026; the desk's TLT last day rule has disintegrated | r18_fx_bonds |
| Vol timing: VVIX and VIX9D/VIX top 20% | WATCH | +1.27% a trade, about 4 trades a year | r18_vol |

### Dead (do not retest without a new reason)

- **Intraday futures:**
  - VWAP setups (165 variants).
  - Opening range 1R and 2R; ORB15 mean reversion; ES ORB.
  - Other Topstep futures.
  - Red folder event trades: 0 of 332 pass.
  - Pre FOMC drift; ES/NQ lead lag, which is under 0.035.
  - Order flow imbalance proxies (works over seconds only).
  - Intraday momentum.
- **Equities daily:**
  - Connors RSI2, cumRSI and double7, which failed causal replay.
  - Long/short momentum (32 variants, best t 0.92).
  - Fundamentals on a point in time universe (nothing beats SPY).
  - S&P 500 insiders; 13F; dark pools / ATS; COT (552 rules).
  - Big single stock day spillovers; company change events; earnings as a multi day trade (the earnings gap is off by Codex control).
  - Overnight SPY, NQ and ES.
- **Options and volatility:**
  - 100x wings (0 of 264).
  - Buying VIX spikes (no better than a random day at the same VIX).
  - SVXY term structure filter (worked only before 2018).
  - Buying after a −3% day.
- **FX and rates:**
  - G10 carry (accrual eaten by spot losses); FX trend; dollar trend.
  - Month end USD flows; JPY/CHF after shocks.
  - TLT trend; TLT only when correlation is negative.
  - 30 year yield 52 week high event study.
- **Crypto:**
  - HFT and microstructure (effects of 0.1 to 4bp against 10bp costs).
  - Polymarket up/down; memecoins.
  - Perp funding fades and carry (worked 2021 to 2023, negative since).
  - BTC opening ranges; shock fades; NQ leading BTC; Monday CME gap.
- **AI and meta:** an AI meta model over the signals added nothing.

## 6. Prop firm knowledge

- **Topstep 50K Combine** (assumptions used in the simulations):
  - $3,000 target and a $2,000 trailing end of day MLL, locking at the start balance.
  - About $109 per attempt plus $149 activation.
  - XFA: about 5 winning days of $150 or more per payout, 90% split, and a payout cap of about 50% of the balance above start.
  - Up to 5 Express accounts. Copy trading is allowed; opposite hedges are banned.
- **Topstep's 2025 disclosure:** 16.8% of Combines passed, 33.3% of funded traders got a payout, and 0.71% reached live capital.
- **MFFU** bans hedging of any kind and does not publish an account cap. Confirm any multi account plan in writing.
- **MyFundedPerpetuals:**
  - Claims to be built by the MFFU team; not independently confirmed.
  - Fully simulated: 9% target, 3% static drawdown and 3% daily limit.
  - An hourly swap fee replaces funding, and there is a $100k lifetime payout cap.
  - Its pages contradict each other on payout timing, and it can void gains.
- **Account policy simulation** (NQ ORB15 2R, $300 risk, 250 days):

  | Policy | Net a month |
  |---|---|
  | One account | +$38 |
  | Switch after 2 wins or 1 loss | −$11 |
  | Copy to 3 accounts | +$114 |

  With zero edge, one account is −$16 a month. The switching rule changes only which account takes the losses, not the edge. One full NQ with the ORB stop is unusable, because the median stop is $1,400.
- **Earlier recommendations:**
  - Noise band signals only.
  - Fresh combine: 1 NQ with a 60 point stop and 90 point target passes about 32% of the time; 1 MNQ with a $150 stop passes 73%, but slowly.
  - $1k room account: 1 MNQ with a $100 to $150 stop.
  - XFA: 2 MNQ, no MES.

## 7. Compounding plan (round 20)

The test: $300 a month, starting from $0, over 24 months. Putting it all into SPY gives a median of $8,096.

| Edge | Prop plan median |
|---|---|
| +0.04R | $10,494 |
| 0R | $6,113 |
| −0.03R | $4,560 |

The best risk per trade is $300 to $500. $750 never wins. Stay cheap until a rule passes the forward gate, which is 150 or more forward trades at 0.07R or better after real fills, positive in both halves. Then scale wide (5 copied XFAs at $300 to $500 risk each), not with bigger risk per trade. Payout routing (draft, `desk/CAPITAL_PLAN.md`): 40% reserve, 20% combine fees, 25% Alpaca core, 15% tilts.

## 8. Infrastructure map

- **Daily engine:** `algo/living.py`, with steps such as preopen, fwdrules, s_evidence and close. `algo/blackbox.py` runs phases preopen, dip, close, weekly, monthly and auto, with locks and markers. A session counts as finished from 16:20 ET.
- **Scheduler:** `com.rajiv.blackbox`, installed as `~/Library/LaunchAgents/com.rajiv.blackbox.plist` (a copy of `desk/ops/com.rajiv.blackbox.plist`) and loaded 1 Dec 2026 10:10 UK on Rajiv's instruction. The 11 Oct load came straight from desk/ops and was lost at a reboot around 19 Oct; nothing ran under launchd from then to 1 Dec (only the cloud preopen and close backups ran; dip, weekly and monthly did not). Logs: `algo/logs/blackbox_launchd.out` and `.err`. Check with `launchctl print gui/$(id -u)/com.rajiv.blackbox`.
- **Forward rules:**
  - `nq_pdh.py`, `nq_orb15.py`, `btc_shock.py`, `ibs_multi.py`, `insider_feed.py` (EDGAR; run before the 14:30 UK open), `tom_hold5.py`;
  - intents via `intents.py` and `path_intents.py`.
- **Truth and review:** `book_true.py` (true daily marks), `shadow_book.py`, `scoreboard.py` (desk/SCOREBOARD.md), `proof.py` (desk/PROOF.md: forward n, trades needed, kill flags), `evidence.py`, `health.py` (fails loudly), `timing_review.py`.
- **Testing:** `harness.py` (cards in `algo/cards/`), `replay.py`, `bt_stats.py`, `multitest.py`, `prereg.py`, `intraday_lab.py`.
- **Money:** `accounts.py` (`algo/data/accounts.json`, filled in by Rajiv) and `capital.py` (payouts.csv, filled in by Rajiv).
- **Brokers:** `algo/brokers/`. These are stubs that refuse to send unless guard, ARMED and non shadow mode all line up. Alpaca paper orders go only through `algo/run_daily.py` and `guard.py`.
- **Options gamma:** `gamma.py` reads a cache; an LSEG pull runs only if `LSEG_AUTOMATED_OK=1`, which stays off.

## 9. Data sources and traps

- **Good:**
  - LSE vault cache in `cache/lse/` (NQ, ES, GC and SI 1m, 2016 to Jul 2026; check `mf.lse_budget` first).
  - yfinance daily.
  - Dukascopy free 1m index CFDs (2018 on; correlation 0.97 to 0.98 with futures on 5m returns).
  - Binance bulk data (data.binance.vision).
  - SEC EDGAR and the Insider Transactions Data Sets (send a User-Agent).
  - FRED; CFTC; FINRA ATS.
  - LSE vault is LIVE (checked 11 Oct 2026): candles to the last close, BTC 1s bars 12 seconds behind; /catalog is stale at 24 Jul 2026, so probe /candles, not the catalog. 1s candles for NQ.F, ES.F, GC.F from about Oct 2025 and QQQ from Apr 2026. Websocket (wss://data-ws.londonstrategicedge.com) streams live ticks with bid and ask for ETFs, stocks, FX, crypto and index CFDs, not futures, with a 24 hour replay. True tick history only through /export. Extension files: cache/lse/*_1m_ext.parquet; 1s bars and ETF ticks on the Seagate drive under lse-options.
- **Traps:**
  - Yahoo intraday is about 10 minutes delayed, volume is zero on 67% of NQ bars, and the cached file was stamped 1 minute late.
  - Yahoo 1m covers only 30 days and 5m/15m only 60 days.
  - Dukascopy CFDs trade on US holidays, so remove them; spreads were measured only for 2024 to 2026.
  - yfinance has survivorship gaps: 39% of insider filings had no prices.
  - Price only indices are missing dividends.
  - VIXY and SVXY changed leverage in 2018.
  - Since 11 Oct 2026 the intraday paper rules read data version lse_vault_v1 (algo/lse_feed.py: vault first, Yahoo fills holes). Rows before that are yahoo_delayed; keep them apart.
  - Late fills (run_latency_1s.py, 257 sessions of 1s bars): 5 to 30 seconds late costs about nothing on average for breakout entries; a 2 point jump in the first 1 to 2 seconds at 10:00 and 10:30 New York is gone by 10 seconds; one fill in ten is 15 points worse.
  - Vault NQ.F and ES.F 1m bars have holes on about half of the sessions since late Jul 2026 (5 Oct: 103 minutes missing). QQQ and SPY are complete. Drop sessions under 370 bars. No QQQ ticks for 14 to 15 May and 12 to 16 Jun 2026.
  - Reddit is blocked.

## 10. Index of cloud research (in `desk/knowledge/cloud_research/`)

| Folder | Topic | Verdict |
|---|---|---|
| changes | company change events | dead |
| cryptoHF | crypto 1m/5m microstructure | dead after costs |
| earnings | earnings multi day trades | dead / survivor biased |
| events | red folder events vs NQ/ES | 0 of 332 |
| papers_test | noise breakout on crypto, weekday momentum, Polymarket rule | dead |
| r12_equity, r12_futures, r12_options | broad sweeps, literature catalogue | few survivors (IBS, TOM) |
| r13_cmebtc | CME BTC for Topstep | Sunday reopen candidate, weak |
| r13_macro | Treasury, FX, energy intraday | 0 Topstep legal survivors |
| r14_movers | 5 to 20% single stock days | dead |
| r15_cot, r15_inst | COT, 13F, dark pools | dead |
| r16_lsmom | long/short momentum | dead |
| r17_fund, r17_insider | fundamentals, insider | dead in S&P 500; small cap buys have a thin edge |
| r18_fx_bonds, r18_vol | FX, rates, bond market state, volatility | only weak candidates |
| r19_orb, r19_perp, r19_prop | ORB15 and account policies, perps, prop firm research | ORB15 WATCH; rest dead |
| r20_compound | compounding from nothing | edge must be 0.07R or more |
| r21_insider, r21_replicate | insider replay; cross market replication | insider weak; IBS replicates |
| updown, xasset | Polymarket up/down; cross asset | dead |
| home/claude/desk_cloud.py | cloud fallback of the noise band desk | reference |

## 11. Open items (Rajiv's decisions)

1. DONE 11 Oct 2026 20:17 UK: the blackbox scheduler (com.rajiv.blackbox) is loaded, on Rajiv's instruction. First run under launchd was the overdue weekly phase, all steps ok. Unload: `launchctl bootout gui/$(id -u)/com.rajiv.blackbox`. CORRECTION 1 Dec 2026: that load did NOT survive a restart (it came from desk/ops, not ~/Library/LaunchAgents) and was lost around 19 Oct. Reinstalled 1 Dec 2026 from ~/Library/LaunchAgents, which reloads at every login; checked with a launchd run (monthly phase, exit 0).
2. Add the Alpaca paper keys to `~/.zshenv` for real paper fills.
3. Fill in `accounts.json` and `payouts.csv`, and review `CAPITAL_PLAN.md`.
4. Send the Topstep questions in `desk/TOPSTEP-QUESTIONS-20261002.md`.
5. Real time data: the LSE vault is live and free (see section 9), so no purchase is needed yet. Open decision: move the frozen intraday forward rules from Yahoo to the vault (the futures bars have holes; QQQ and SPY do not).
6. Review the six rules multitest flagged, and the earnings gap, which is off by Codex control.
