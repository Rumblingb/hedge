# R15 COT and prime brokerage positioning research (run 2026-10-03)
Research only. Code: run.py, chk.py, get.py in this folder. Full table: all_results.csv (552 rules).

## Part 1 method
Data: CFTC public reporting API, futures only. TFF (ES, NQ, ZN, ZB, 6E, 6J, 6B, BTC), Disaggregated (GC, SI, CL, NG), Legacy for all 12 (noncommercial, commercial). Reports from 2006 (TFF/Disagg) and 1986 (Legacy); trading sample runs from about Oct 2000 (price start, legacy) or about 2009 (TFF and Disagg, after the 3 year window fills); BTC from Apr 2018. Last report used: 29 Sep 2026.
Signals: net (long minus short) as % of open interest, trailing 156 week z score and percentile (current week included, past only), 1 and 4 week change.
Timing: positions are as of Tuesday. Entry is the close on the first trading day on or after the release (Friday, or next business day if the Friday is a US federal holiday). Exit h weeks (7h calendar days) later, first close on or after. The 20 day average trigger uses the prior day close.
Rules: A contrarian at extremes (percentile >= 90 short, <= 10 long) for speculator groups (leveraged funds, asset managers, managed money, noncommercial). C follow hedgers at extremes (dealers, producers/merchants, swap dealers, commercials). B follow the sign of the 1 week or 4 week change of asset managers (TFF) or managed money (Disagg). D crowding plus price trigger (extreme net long and price below 20 day average, short; extreme net short and price above average, long). Holds 1, 4, 8, 12 weeks. 464 per market rules, 88 pooled rules.
Costs: one tick round trip per trade as a fraction of entry price. Pooled results scale each trade to a 10% annual vol target using trailing 52 week vol (per market results are raw % per trade).
Stats: t uses cluster robust errors, clusters are entry months (months grouped in blocks of ceil(hold/4) so overlapping holds share a cluster). P = Phi(0.5 x mean net / cluster se), the 50% haircut version of P(mean > 0). Gate 0.85 (about t > 2.07). Halves: split at the median trade date. Placebo: the rule's own signal series is circularly shifted by a random lag, 1000 times, keeping clustering and direction mix; placebo p is the share of shifts with a mean at least as good. Correlation: weekly strategy return series (position averaged over active holds) against QQQ weekly return over the same weeks. PASS needs n >= 40, P >= 0.85, both halves positive, placebo p <= 0.10, |corr| < 0.5.

## Part 1 results
Multiple testing is the story. Per market: 464 rules, only 5 clear the gate (P >= 0.85); noise alone at t > 2.07 would give about 9 (2% one sided). 211 of 464 have positive net mean, which is a coin flip. Pooled: 88 rules, 1 clears the gate; 25 positive. Average P across rules is 0.48 per market and 0.44 pooled, below 0.5. So there is no broad edge in COT positioning once costs and clustering are handled.
By rule family (per market, share of rules with positive net mean): A contrarian about 0.5, B trend in positioning about 0.4, D crowding plus trigger about 0.28 to 0.44 (worse than a coin flip), C hedger following about 0.5 to 0.6 (the only family tilted positive, driven by producers in natural gas).

Top per market rules (n >= 40, ranked by P). hold in weeks, net and halves in % per trade, pl is placebo p.
| scope | rule | hold | n | net | P | half1 | half2 | pl | corrQQQ | t | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NG | C_pm | 4 | 269 | 3.11 | 0.889 | 3.116 | 3.103 | 0.015 | -0.003 | 2.438 | PASS-GATE |
| 6B | B4_am | 4 | 1052 | 0.232 | 0.884 | 0.291 | 0.174 | 0.021 | -0.051 | 2.392 | PASS-GATE |
| BTC | D_am | 4 | 72 | 5.455 | 0.88 | 4.243 | 6.735 | 0.008 | -0.122 | 2.349 | PASS-GATE |
| NG | C_pm | 1 | 269 | 0.904 | 0.871 | 0.698 | 1.113 | 0.007 | 0.01 | 2.265 | PASS-GATE |
| NQ | A_lev | 8 | 225 | 1.57 | 0.866 | 1.089 | 2.055 | 0.036 | -0.017 | 2.212 | PASS-GATE |
| NQ | A_lev | 12 | 222 | 2.026 | 0.845 | 0.789 | 3.285 | 0.058 | 0.0 | 2.034 | near |
| NQ | D_lev | 12 | 124 | 2.477 | 0.839 | 3.003 | 1.935 | 0.273 | 0.107 | 1.979 | near |
| NQ | D_lev | 8 | 125 | 1.591 | 0.833 | 1.994 | 1.182 | 0.332 | 0.054 | 1.932 | near |
| CL | B4_mm | 4 | 1052 | 1.02 | 0.833 | 1.035 | 1.004 | 0.031 | -0.11 | 1.931 | near |
| CL | B4_mm | 8 | 1048 | 1.847 | 0.831 | 1.819 | 1.874 | 0.006 | -0.146 | 1.914 | near |
| NQ | A_lev | 4 | 227 | 0.884 | 0.831 | 0.677 | 1.093 | 0.062 | -0.02 | 1.913 | near |
| NQ | C_comm | 12 | 302 | 1.713 | 0.825 | 1.617 | 1.811 | 0.031 | 0.023 | 1.87 | near |

Top pooled rules (vol scaled, % per trade at 10% vol target).
| scope | rule | hold | n | net | P | half1 | half2 | pl | corrQQQ | t | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POOL | C_pm | 1 | 1290 | 0.088 | 0.852 | 0.061 | 0.114 | 0.036 | 0.066 | 2.093 | PASS-GATE |
| POOL | C_pm | 4 | 1289 | 0.208 | 0.783 | 0.11 | 0.306 | 0.143 | 0.056 | 1.567 | fail |
| POOL | A_ALL_eq | 1 | 1621 | 0.065 | 0.757 | 0.079 | 0.051 | 0.004 | 0.007 | 1.396 | fail |
| POOL | A_ALL_eq | 4 | 1619 | 0.146 | 0.708 | 0.151 | 0.142 | 0.025 | -0.03 | 1.093 | fail |
| POOL | C_pm | 8 | 1286 | 0.289 | 0.702 | 0.029 | 0.55 | 0.271 | 0.051 | 1.058 | fail |
| POOL | C_pm | 12 | 1276 | 0.385 | 0.686 | 0.055 | 0.715 | 0.311 | 0.048 | 0.968 | fail |
| POOL | B1_mm | 8 | 4204 | 0.076 | 0.677 | 0.125 | 0.028 | 0.12 | -0.078 | 0.921 | fail |
| POOL | B4_mm | 8 | 4192 | 0.102 | 0.675 | 0.182 | 0.022 | 0.104 | -0.065 | 0.907 | fail |

Notes on the five that pass the gate:
- NG, producers/merchants, follow at extremes, 4w (also 1w): long when producers are at an extreme high net, short when extreme low. Longs gross +5.1% per 4 weeks vs +1.0% unconditional; shorts -1.4% (gain 1.4%). Strongest in 2021 to 2026 (+6.9% era mean) after +1.2 to +1.7 in earlier eras. Caveat: yfinance continuous contracts are spliced, not roll adjusted, and NG has seasonal contango, so roll gaps contaminate returns. The placebo shift and the long/short split help but do not remove this. Needs a roll adjusted series before trusting.
- 6B, asset managers, follow 4 week change, 4w: tiny, +0.23% per trade net, n 1052, both halves and all eras positive, hit rate 52%. This is the most statistically stable result but about 0.23% a month on one currency, before slippage beyond one tick. Pooled B rules do not confirm it (other markets are flat or negative).
- BTC, asset managers, crowding plus price trigger, 4w: n only 72 over 8 years, BTC drifted up strongly (unconditional +3.8% per 4 weeks), longs do the work. Too few independent events.
- NQ, leveraged funds, contrarian, 8w (12w and 4w near gate): leveraged funds extreme net short in NQ preceded gains (+3.8% gross over 8w vs +1.8% base); era split 2008 to 2016 +1.1, 2016 to 2021 +3.8, 2021 to 2026 -0.2, so it faded recently. Lev fund NQ shorts are largely basis and hedging structure, not a view.
- Pooled producers/merchants 1w: +0.088% per trade at vol target, P 0.852, barely over the gate and entirely the commodity complex (NG, CL, GC, SI).
Overall verdict: no rule is deployable. Best of the 552 look like the expected top tail of a null search (5 of 464 vs about 9 expected). Candidates worth a second look with proper roll adjusted data and fresh out of sample: producers/merchants in NG and CL, and leveraged fund extremes in NQ. Tick cost is small relative to these means, so costs are not the problem; breadth, drift and data quality are.
Other limits: continuous futures from yfinance are not back adjusted; ES, NQ, 6x, ZN/ZB roll effects are small but real; Friday entry assumes you can trade the close after the 15:30 ET release (tight, and Monday open entry was not separately run); one tick round trip ignores slippage; z score and percentile use 3 years so early samples are shorter; the random placebo shifts the signal in time so it preserves drift but not cross market correlation in the pooled version.

## Part 2 prime brokerage: what is public
Sources checked: Hedgeweek, HedgeFundAlpha, Bloomberg (2022), Tickmill 'Institutional Insights' (Goldman and BofA note summaries), Evidence Investor, FINRA short interest page, BIS Quarterly Review (Mar 2024), Rubner's Substack on Goldman flows. Several fetches were summarised by a small model, so exact numbers below are indicative only.
- Goldman Sachs Prime Services: weekly Prime Book commentary; headlines are net leverage and gross leverage (with a percentile of the 1 year range), long to short sales ratio, net buying and selling by sector and region, with z scores (for example 'largest net selling in 3 months, minus 2.9 sd; US tech largest selling in 10+ years'; an Aug 2026 item gave net leverage 76.8%, 27th percentile). Another item gave gross 313.5% (87th percentile), net 80.1%, fundamental L/S gross 199.2%. Press (Bloomberg, Reuters, Hedgeweek, HedgeFundAlpha, ZeroHedge, Tickmill) repeats it roughly weekly, Fridays to Mondays, usually a handful of numbers per note.
- Morgan Stanley PB: much less regular public disclosure; occasional Bloomberg or Reuters pieces (for example US long short leverage 41% in Oct 2022, tech overweight Apr 2018) and net and gross exposure items. No fixed weekly public series.
- JPMorgan PB, BofA (systematic flows monitor, CTA and positioning), Deutsche Bank and Nomura (CTA flow models) publish to clients; only snippets reach the press.
- Can we assemble a history systematically? Only the full Goldman PB time series exists behind Goldman Marquee and Bloomberg. Free: a hand built, irregular press archive since roughly 2018 to 2020 with 1 to 3 numbers per week, not point in time clean, wording and metrics change, no sector tables. Scraping this is a project with low reliability and a clear risk of look ahead through revisions to wording. Not suitable for a tested rule. Verdict: cannot get a usable, systematic PB history for free; can get an anecdotal sentiment feed.
- Crowding studies: Goldman VIP basket (the 50 most popular hedge fund longs from 13F): beat the S&P 500 in about 59% of quarters since 2001, +43 bp average quarterly excess, big drawdowns in stress months (reported 2022: VIP -31.9% vs S&P -18.1%; July 2026 worst relative month in 20+ years, per Evidence Investor). Academic: Sias, Turtle and Zykaj (2016) find hedge fund common demand is positively related to later returns with no evidence of reversal even in stress, contrary to the crowding story; Cohen, Polk and Silli (best ideas) find concentrated positions earn alpha; a crowdedness factor paper (position level data) finds the factor carries sizeable average returns but fat tail risk in stress. Net: crowding earns a premium in normal times and unwinds in sharp drawdowns; it is a tail risk indicator, not a timing signal.

## Free proxies (what we can and cannot get)
- CFTC COT (this study), weekly, free, point in time, no revisions. Covers futures only, not stocks.
- 13F (SEC EDGAR, free, quarterly, 45 day lag): can build a VIP style crowding basket and overlap measures (number of funds holding, ownership concentration). Too slow for weekly timing, fine for factor tilts. Data is long only US equity, no shorts, no leverage.
- Short interest: FINRA equity short interest, twice a month, free download (rolling year online, archive via download); NYSE and Nasdaq via exchange data; settlement date vs publication lag of about 8 business days. ETF short interest: same FINRA files cover ETFs (SPY, QQQ, IWM); days to cover derived. Daily short sale volume (FINRA RegSHO) is free and daily but is volume not position.
- CTA positioning estimates: Goldman, Nomura, Deutsche, SG (SG CTA and Trend indices, free daily index levels, not positions), BofA. Positions are model estimates behind client paywalls; free proxy is to build your own trend model replication from ES, ZN, 6E, GC, CL prices (a 50/100/200 day crossover vol scaled signal) and the SG Trend Index for returns.
- Cannot get free: Goldman, Morgan Stanley and JPMorgan PB history, sector level gross and net, hedge fund leverage series, dealer gamma estimates, vendor CTA position estimates.
