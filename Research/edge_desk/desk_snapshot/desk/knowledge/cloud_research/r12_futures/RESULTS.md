# R12 Futures and Cross Asset Edge Sweep (research only, 29 Sep 2026)

Files: dl.py (data), lib.py (stats), cal.py, ovn.py, ovn2.py, eia.py, tsmom.py, cond.py, final_chk.py, res_*.csv.
No orders, no accounts, no Reddit. Data: yfinance daily, futures continuous (unadjusted splice) and ETFs (adjusted).

## PART 1. Catalogue of documented systematic edges

Evidence: A strong (multi decade, multi market, replicated), B good, C weak or mixed. "Fetched" means I read the page or summary this session. "Recalled" means from literature knowledge, not fetched.

| # | Edge | Source | Ev | Decay after publication | Horizon |
|---|------|--------|----|------|---------|
| 1 | Time series trend across futures, positive in all 67 markets, Sharpe about 0.4 to 0.76, 1880 to 2016 | AQR Century of Evidence, Hurst Ooi Pedersen (fetched via Alpha Architect and AQR) | A | Weak 2009 to 2013 (SG CTA Trend -0.8% a year vs +8% before), bad 2025 (SG Trend about -9% to April, -18% over 12m per TTU and Man). Man says long term trend is resilient, short term trend systems have decayed | 1 to 12 months |
| 2 | Best lookbacks: blend of 1, 3, 12 month is the standard equal weight combo. Faster models have better crisis alpha and skew, slower ones higher Sharpe, low correlation between speeds (0.17) | Alpha Architect, Man "Need for Speed" (fetched) | A | Fast end decays most, costs bite | 1 to 12 months |
| 3 | Carry across FX, bonds, commodities, equities, diversified carry beats currency only carry | Koijen Moskowitz Pedersen Vrugt (fetched via Return Stacked summary) | A | FX carry has crash risk in vol spikes, weaker post 2008 (recalled) | Weeks to months |
| 4 | 200 year FX evidence: carry robust, currency momentum weak, cross currency yield curve flattening trade has about twice the carry Sharpe | Joseph Chen via Quantpedia (fetched) | B | Not a decay question, long history | Months |
| 5 | Turn of the month: nearly all equity return comes in the 4 days around month end, 1.04 Sharpe 1926 to 2005 | McConnell and Xu via Quantpedia (fetched) | A | Persists in 30+ countries, size shrinking. My test below: SPY still positive after 2013 | 4 days |
| 6 | Month end and quarter end pension rebalancing is predictable and costs funds billions | Harvey et al Unintended Consequences of Rebalancing, CFA blog (search result only) | B | Unknown, being front run | Days |
| 7 | Overnight vs intraday: overnight winners keep winning overnight (3.47% a month long short alpha, t 16.8), intraday reverses, momentum earns only overnight | Lou Polk Skouras (fetched) | A for the pattern, cross section stocks | Persisting to 2013 in paper. My test: index level overnight drift alive, strongest after down days | Overnight |
| 8 | Treasury auction cycle: prices fall before auctions as dealer hedging unwinds (Italy 2.4bp, 77% of pre auction move), dealers earn an underpricing premium (46bn 2000 to 2016 in US) | Sigaux ECB, Treasury auction risk premium (fetched) | B in academic terms, thin for a retail bot | Unknown, dealer driven | 1 to 6 days |
| 9 | Auction week long TLT returns 0.06% a day vs 0.02% random | Trademachine substack (fetched, low quality) | C | Not tested by them out of sample | Days |
| 10 | Pre holiday effect: pre holiday day return about 10x a normal day, 6.39% a year 1896 to 2002 | Quantpedia (fetched) | B | Diminished since late 1980s except small caps | 1 day |
| 11 | Option expiration week: S&P 100 stocks 9.3% a year, Sharpe 0.61, 1988 to 2010 | Stivers and Sun via Quantpedia (fetched) | B | Not discussed, likely eroded | 1 week |
| 12 | Sell in May: works in 36 of 37 markets in sample | Quantpedia (fetched) | C | Out of sample results "significantly negative", looks like data mining | 6 months |
| 13 | Seasonality everywhere: long term trend signals partly capture seasonality, trend does best in inflation regimes | Otto van Hemert, Man AHL on Flirting with Models S7E6 (episode page only) | B | Not stated | Months |
| 14 | Commodity curve carry, term structure, seasonality as under appreciated premia, driven by hedger flows | Faheem Osman on Flirting with Models S7E29 (episode page only) | B | Not stated | Weeks to months |
| 15 | Stock bond correlation flips positive when inflation above about 3% or real rates high: 1 point higher inflation and real rates adds 0.17 to correlation | Robeco 2024 (fetched), AQR | A | Regime not decay | Regime |
| 16 | CTA positioning and trigger levels (Goldman, BofA) claimed to move equity indices, about 100bn equity selling Oct to Nov 2025 | Kasm Capital substack (fetched, sell side claims) | C | Crowded, no independent test found | Days |
| 17 | Faster trend was better in crises 1995 to 2022 but costs bite | Man (fetched) | B | See 2 | Weeks |
| 18 | Pre FOMC drift 24 hours before announcements | Lucca and Moench (recalled) | A on paper | Decayed after 2015, already tested dead by us | 1 day |
| 19 | Crude oil EIA inventory day: news moves oil intraday | Scilit intraday shock paper (title only), practitioners | C for daily drift | n/a | Intraday |
| 20 | FX session effects: WM Reuters 4pm fix flows (recalled) | ResearchGate microstructure paper (title only) | B, intraday, needs tick data | Fix reforms in 2015 reduced it | Intraday |

Not reached: transcripts from Odd Lots, Chat With Traders, Capital Allocators, Excess Returns (search only returned episode titles, mostly Asness on markets, nothing testable). Podcast content in the table comes only from episode pages and TTU written reports, not full audio. Treat item 13, 14 as pointers, not evidence.

## PART 2. Tests (6 families, none previously tested)

Protocol: t clustered by week (CR1). Costs: 1bp per side ETF, 0.5bp per side futures, entry and exit both charged. Placebo: the active day mask circularly shifted at random (500 to 1000 draws), p is share of placebos with mean at least as large (for trend, shifted signal Sharpe). Edge confidence = Phi(0.5 x mean / clustered SE), i.e. P(mean>0) after a 50% haircut. Gate 0.85 in BOTH halves (split at mid sample) plus placebo p at or under 0.10. Correlation is daily PnL vs QQQ daily return. About 40 variants were run in total, so treat single winners with care. Sample: SPY from 1993, QQQ 1999, futures 2000, ETF panel 2006.

### Summary table (net of costs)

| Test | Instrument | Mean net bp per active day | t (ALL) | Conf ALL / H1 / H2 | Placebo p | Corr QQQ | Verdict |
|---|---|---|---|---|---|---|---|
| Trend 12-1, 8 futures, vol scaled, long short | ES NQ ZN ZB CL GC 6E 6J | Sharpe 0.60, 3.4%/yr at 10% asset vol | 3.25 | 0.95 / 0.86 / 0.89 | 0.00 | +0.06 | SURVIVES (marginal H1) |
| Trend 126d same panel | same | Sharpe 0.57 | 3.19 | 0.94 / 0.84 / 0.90 | 0.00 | -0.05 | Near miss (H1 0.84) |
| Trend 252d | same | Sharpe 0.54 | 3.00 | 0.93 / 0.85 / 0.87 | 0.00 | 0.00 | Marginal |
| Trend blend 21/63/252 | same | Sharpe 0.45 | 2.65 | 0.91 / 0.79 / 0.86 | 0.02 | -0.10 | Fails H1 |
| Trend 21d (fast) | same | Sharpe 0.17 | 1.0 | 0.69 / 0.67 / 0.60 | 0.38 | -0.16 | Dead |
| Trend long only, hold if up 126d else cash | SPY QQQ EFA EEM TLT IEF GLD DBC | Sharpe 0.99 | 4.50 | 0.99 / 0.94 / 0.95 | 0.01 | +0.42 | SURVIVES (2006 on only, carries beta) |
| Trend long only 63d | same | Sharpe 0.94 | 4.35 | 0.99 / 0.89 / 0.96 | 0.01 | +0.39 | SURVIVES |
| Trend long short ETFs 126d | same, no borrow cost | Sharpe 0.68 | 3.20 | 0.95 / 0.84 / 0.90 | 0.18 | -0.02 | Near miss, placebo weak |
| Turn of month +1..+3 (buy last day close, sell day 3 close) | SPY | 11.6 | 3.75 | 0.97 / 0.90 / 0.91 | 0.00 | +0.35 | SURVIVES |
| same | QQQ | 13.4 | 2.41 | 0.89 / 0.82 / 0.80 | 0.01 | +0.41 | Fails H1 H2 |
| same | ES=F | 7.7 | 2.16 | 0.86 / 0.81 / 0.74 | 0.06 | +0.35 | Fails |
| Published TOM (-1..+3) | SPY | 7.6 | 2.91 | 0.93 / 0.85 / 0.84 | 0.13 | +0.37 | Near miss |
| same | QQQ, ES, NQ | 10.4, 4.9, 6.9 | 2.3, 1.6, 1.6 | 0.87, 0.79, 0.79 (ALL) | 0.05, 0.28, 0.24 | | Dead or fails |
| Bond TOM (TLT IEF ZN ZB, both windows) | bonds | about 0 to 7 | <2.1 | fails H2 everywhere | | -0.1 | Dead (last day of month long bonds ZN 0.84 / 0.81 / 0.68 fails) |
| Overnight long every night (close to open) | SPY | 2.0 at 1bp/side | 3.04 | 0.94 / 0.91 / 0.80 | n/a | +0.47 | Fails H2, dies at 2bp per side |
| Overnight long after a down close day | SPY | 4.0 | 4.02 | 0.98 / 0.96 / 0.87 | 0.00 | +0.34 | SURVIVES at 1bp, fails at 2bp |
| same and SPY above 200d SMA | SPY | 4.6 | 4.98 | 0.99 / 0.99 / 0.88 | 0.01 | +0.21 | SURVIVES (2bp: 0.92 / 0.96 / 0.65 fails H2) |
| same but day down more than 0.5% and above 200d | SPY | 6.9 | 4.67 | 0.99 / 0.97 / 0.93 | 0.01 | +0.16 | SURVIVES, holds at 2bp (0.95 / 0.92 / 0.84) |
| same family | IWM (above 200d) | 6.0 | 4.22 | 0.98 / 0.97 / 0.89 | 0.05 | +0.16 | SURVIVES at 1bp |
| same family | QQQ | 5.3 (A), 5.1 (B) | 3.3 | 0.95 / 0.90 / 0.86 (A), 0.95 / 0.94 / 0.80 (B) | 0.09, 0.19 | +0.24 to 0.37 | Fails |
| Control: overnight after UP day in uptrend | SPY | 1.9 | 2.7 | 0.91 / 0.92 / 0.73 | 0.54 | | Nothing special, so edge is the down day |
| Intraday (open to close) long | SPY QQQ IWM | -1 to -3 | | fails | | +0.7 | Dead (all drift is overnight, matches Lou Polk Skouras) |
| Pre holiday day | SPY | 8.7 | 1.60 | 0.79 / 0.66 / 0.78 | 0.22 | +0.14 | Dead |
| same | QQQ, ES, NQ | 12.2, 6.7, 4.8 | 1.3, 1.0, 0.5 | 0.75, 0.69, 0.60 | 0.2 to 0.5 | | Dead |
| Option expiry week long (Mon to third Fri) | SPY QQQ ES NQ | 4.3, 3.4, 3.6, 4.7 | 1.75, 0.89, 1.27, 1.23 | 0.81, 0.67, 0.74, 0.73 (ALL) | 0.4 to 0.7 | +0.41 | Dead, same as random weeks |
| Oil EIA day: long Wednesday | CL=F, USO, DBC | 8.3, 3.6, 3.2 | 1.0, 0.5, 0.8 | 0.69, 0.59, 0.66 | 0.2 to 0.3 | +0.06 | Dead |
| Wed follow or fade Tuesday's move | CL=F, USO, DBC | -11 to +9 | <1.4 | fails | | | Dead |
| Oil Monday short (side finding) | USO | +17 short | 2.1 | 0.85 / 0.94 / 0.54 | | | Dead in H2 (already covered by our Monday work) |
| Oil Friday long | CL=F only | 18.5 | 2.50 | 0.89 / 0.85 / 0.78 | 0.03 | +0.05 | Dead: absent in USO, likely roll splice artifact |

Not tested (no free clean data): FX carry, bond carry, commodity term structure (yfinance gives front continuous only), Treasury auction cycle (no auction calendar in the free feed), CTA flow levels, FX session effects.

### Survivors, exact rules (daily bot)

R1. Overnight dip in an uptrend (SPY, optional IWM)
- Entry: at the close of day T (MOC order, decide about 15:50 New York time from the live price), buy SPY if (a) T's close is down more than 0.5% vs T-1 close and (b) SPY close is above its own 200 day SMA. Looser version: any down day (a) alone, or (a) with 200d filter only.
- Exit: sell at the open of T+1 (MOO). Never hold intraday.
- Note: the filter uses the close of the same day it trades, so a bot needs a near close price, not only yesterday's close. It cannot be run from yesterday's close alone.
- Size: full sleeve notional, about 36 trades a year (variant D), 3 to 4 times as many for the looser version. About 7bp net per trade at 1bp per side, still 4.9bp at 2bp per side. Roughly 2.5% a year at 100% notional with about 0.7 Sharpe standalone. Stop paying more than 2bp per side.
- Condition: best when SPY above 200d SMA (4.6bp, t 5.0 vs 2.7bp, t 1.0 below), VIX above 22 (7.4bp vs 1.6bp under 15), 10y yield rising over 1y (6.0bp vs 2.5bp), 10y above 3.5% (4.7bp vs 3.1bp). Stock bond correlation sign made no difference. Recent years positive: 2023 to 2026 Sharpe 0.9 in SPY D variant.

R2. Turn of month first three days (SPY)
- Entry: buy SPY at the close of the last trading day of the month. Exit: sell at the close of the 3rd trading day of the new month. 12 trades a year, 3 return days each, about 35bp per trade.
- Size: 100% of sleeve while in, about 14% time in market. Correlation to QQQ 0.35, since it is beta.
- Condition: SPY above 200d SMA (12.2bp per day, t 4.1) vs below (9.7bp, t 1.0), so skip below 200d if you want a filter. VIX above 22 gives the largest per day mean (19.6bp) but all VIX buckets are positive. 10y under 3.5%: 14.5bp vs 9.6bp above. Positive stock bond correlation (inflation regime) was weak (5.9bp, t 0.6, only 126 days).
- Caveats: the published window (-1..+3) misses the gate in H2 (0.84). The +1..+3 window is the best of three windows I tried, so expect some shrinkage. Works in SPY only, not QQQ or ES.

R3. Futures trend 12-1 (diversifier)
- Markets: ES NQ ZN ZB CL GC 6E 6J. Signal at each close: sign of (Close t-21 / Close t-252 - 1). Weight = signal x (10% / EWMA60 annualised vol) / 8, cap 3x per market, applied next day. Rebalance daily in the test (18 units of turnover a year), weekly rebalance is a fine practical version. Long 6 to 12 month lookbacks (126 to 252d) all work, fast 21d is dead.
- Size: portfolio vol is about 6%, scale to taste. Net Sharpe 0.6, correlation to QQQ 0.06, correlation to ETF long trend 0.42.
- Condition: best when SPY above 200d SMA (Sharpe 0.79 vs 0.30 below), VIX under 15 (0.86 vs 0.45 above 22). The 126d version is weak when stock bond correlation is positive (0.29 vs 0.60) and when the 10y is above 3.5% (0.35 vs 0.82). H1 (2000 to 2013) was the weaker half. Futures are unadjusted splices, so CL and GC carry some roll noise, and real roll costs are not in the 0.5bp.

R4. ETF long only trend (SPY QQQ EFA EEM TLT IEF GLD DBC)
- Rule: hold an ETF this week if Close > Close 126 trading days ago (63d also works, 252d marginal), otherwise cash. Weight = (10% / EWMA60 vol) / 8, cap 3. Sharpe about 1.0 net at 1bp per side, 8 units of turnover a year.
- Condition: works in all regimes tested, best when VIX above 22 (Sharpe 1.65) and 10y above 3.5% (1.12). Weakest at VIX under 15 (0.58). Correlation to QQQ 0.42, so it is not a QQQ hedge. Sample starts 2006, so it does not include a bond bear market before 2022 and reflects two bull runs in TLT and GLD. Placebo p 0.01 shows the timing adds value beyond the vol scaled long basket.

Combined R1 (D), R2, R3 equal risk: Sharpe about 0.85, pairwise daily PnL correlations 0.06 to 0.11.

### Dead, plainly
Pre holiday, option expiry week, oil EIA Wednesday, bond turn of month, fast (21 day) trend, QQQ overnight dip, always on overnight after costs above 1bp per side, oil Friday and Monday, intraday long.

### Honest caveats
- 40 plus variants run, gate applied per variant, no family wise correction. R2 (window pick) and R1 (filter pick after regime split) carry the most snooping risk, R3 and R4 the least.
- Overnight tests use SPY open and close from Yahoo (official auction prints are not guaranteed to be what you get). Slippage of even 2bp per side removes the loose version.
- Confidence uses a 50% haircut as asked. Several survivors sit only just over 0.85 in one half.
