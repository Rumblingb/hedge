# R12 Options, 0DTE and Volatility: Research Results

Research only. No orders, no accounts, no scraping of Reddit. Date 2026-09-29.
Code and data: /home/claude/research/r12_options/ (lib.py, prep.py, a.py, b.py, b2.py, c.py, d.py, e.py, q.py, close.pkl).

## Data limits, said up front
- yfinance has ^PUT (1996 on), ^VIX, ^VIX3M (2006 on), ^VIX9D (2011 on), ^VVIX, ^SKEW, ^VXN, SPY, QQQ, SVXY, VIXY. It does NOT have ^BXM or ^WPUT history (one row each). So BXM and weekly put write are untested here; only the monthly PUT is tested.
- No intraday data and no option chains. The QQQ 0DTE part uses a close to close proxy (Black Scholes strangle priced at VXN). It is a regime filter test, not a P&L estimate.
- FOMC and CPI dates were not available offline, so they were not tested. NFP (first Friday), monthly OPEX and quad witching were.
- Short vol series used: SV1x = real SVXY return (a true minus 1x product) to 2018-02-06, then SVXY times 2 afterwards (SVXY was cut to minus 0.5x in Feb 2018). SV05 = SVXY as it actually traded. Fees are inside the price.
- Podcasts: I could read episode pages and summaries only, not full transcripts. Podcast items below are marked "page only".

## Protocol used
- Signal known at close t, trade close t to close t+1. Weekly clustered t. Two halves by time (both must be positive). Circular shift placebo (400 draws) for timing rules. Costs: short vol 3% a year while in market plus 5bp per switch; put write 0.4% a year plus 3bp per switch; SPY/QQQ 2.5bp per one day round trip.
- P(haircut) = block bootstrap by week, probability that the true mean is above half of the observed mean. Gate is 0.85. This equals roughly the normal cdf of 0.5 times t, so it needs t of about 2.1 or more.

## PART 1: documented edges (claim, evidence strength, decay, tail risk)

| Edge | Claim | Evidence | Decay | Tail risk |
|---|---|---|---|---|
| Variance risk premium (VRP) | Implied vol beats realised vol on average. Bondarenko (Cboe 2019): VIX averaged 19.3 vs realised 15.1 from 1990 to 2018, a 4.2 point gap. AQR (Israelov and Nielsen): the short vol leg of covered calls had a Sharpe near 1.0, but added only about 1.9% a year. | Strong, many papers | Premium shrinks in calm regimes; costs eat retail versions | Pays about 84% of the time, then loses big in crashes. My data: VIX beat next 21d realised on 83.5% of days, mean +3.7 pts, worst about minus 65 pts |
| Put writing (PUT, BXM, WPUT) | Bondarenko: PUT 9.54% a year, vol 9.95%, Sharpe 0.65 vs S&P 9.80%, 14.93%, 0.49 (1986 to 2018). Beta 0.56. Max drawdown minus 32.7% vs minus 50.9%. Weekly WPUT 2006 to 2018: 4.51% vs monthly 5.97%, drawdown minus 24.2%. | Medium. Index has no costs; sample ends before 2020 to 2026 | My 1996 to 2026 test: PUT 8.4% a year vs SPY 10.4%. The Sharpe edge is gone | Drawdown minus 37% in my data, worst day minus 28% (Mar 2020) |
| 0DTE volume and intraday moves | 0DTE is about 35% of SPX volume in one Cboe study and over 60% in 2025 (Cboe pages). Retail is 50 to 60% of 0DTE flow, over 95% is defined risk. Cboe "gamma squeezes" paper: dealer gamma is on average positive and dampens daily vol by about 0.19 pts; it goes negative on at least 25% of days; worst case adds 3.3 pts of annualised daily vol. Dim, Eraker, Vilkov (SSRN 4692190): positive dealer gamma strengthens intraday reversals, negative gamma strengthens momentum. | Medium. Cboe is not neutral; Dim et al is academic | 0DTE is new, the regime is still moving | Negative gamma days amplify moves; shorts get hurt late in the day on trend days |
| Dealer gamma (GEX) and pinning | Long gamma dealers sell rallies and buy dips, so the index pins. Short gamma reverses that. SpotGamma and Cem Karsan (page only) push this hard. | Medium for the sign effect on vol (Cboe, Dim et al); weak for exact pin levels. I could not test GEX with free data | Crowded, vendors publish levels so effects may fade | Sign flips can be fast |
| Vanna and charm into OPEX | SpotGamma "OPEX drift" (page only): market tends to rise into expiry as dealers cover hedges through theta decay; the author says it is not purely options. Karsan on Top Traders Unplugged (page only): vanna and charm are push and pull flows, vol compresses after a gamma event, quarterly expiries are the biggest risk. | Weak. Stories, no p values on the pages I read. My test in part d | Mixed, see d | Karsan stresses sticky steep skew and forced dealer selling |
| Earnings implied vs realised move | Stocks with big, hard to price moves (small and mid caps, later reporters) tend to beat the implied move, favouring straddle buyers. Big predictable names report early with smaller surprises. ORATS Feb 2026: 12 quarter average straddle return about minus 2%, but a recent season about plus 45% for buyers, a regime shift. | Weak to medium, vendor blogs, no peer reviewed source fetched | Flips by season | Sellers get gapped |
| VIX futures roll yield, short vol ETPs | Futures sit above spot in most days so short VIX collects roll. Simon and Campasano (Journal of Derivatives 2014, abstract only, full text blocked): the basis has predictive power for futures returns. Volmageddon (FAJ 2021 summary): on 5 Feb 2018 XIV and SVXY lost over 90% in a day via a rebalancing feedback loop. | Strong for carry, strong for the tail | Crowded since 2016 | Total loss possible. My data: SVXY minus 32% on 5 Feb 2018 then minus 83% on 6 Feb |
| VIX term structure carry | Contango (VIX below VIX3M) marks the safe zone for short vol; backwardation marks stress. | My test b is strong for this | Tested 2011 to 2026 only | Still had a minus 34% worst day and minus 64% drawdown at 1x |
| Skew | Cboe SKEW predicts little for returns. Karsan warns skew is steep and dealers are short back end skew (page only). | Weak | n/a | n/a |
| Practitioner colour | Odd Lots with Kris Sidial (Ambrus, page only): short vol, especially 0 and 1 day options, is more popular than ever while risks are high; the worry is crowding. | Anecdote | n/a | Crowding |

Sources fetched: Cboe/Bondarenko PUT paper, SSRN 4692190 (Dim, Eraker, Vilkov), Cboe gammasqueezes.pdf, AQR Covered Calls Uncovered, CFA Volmageddon summary, Cboe "0DTEs decoded", Top Traders Unplugged Karsan page, SpotGamma OPEX drift page, ORATS earnings straddles post, Odd Lots Sidial page. Simon paper PDF was blocked (robots).

## PART 2: tests

### a. VRP as a signal (VIX minus trailing 21d SPY realised vol)
- Trailing VRP does not predict the forward premium. Correlation of trailing VRP with VIX minus next 21d realised is 0.05. Forward premium by VIX level: VIX under 13 gives +2.2, 13 to 17 +2.8, 17 to 22 +3.9, 22 to 30 +5.4, over 30 +4.5 points. Premium is negative on 15 to 19% of days in every bucket. Backwardation days: +2.5 and negative 22% of days, vs contango +3.8 and 16%.
- SPY next day, top VRP quintile (VRP above 6.8) vs the rest: +7.7bp, t 2.14. Bottom quintile: minus 3.3bp, t minus 0.87. High VRP means VIX is high relative to a stale realised number, which is the rebound after a shock. It is a long SPY hint, not a short vol signal.
- Short vol (SV1x) next day and next 20d by VRP quintile: no reliable pattern. Top vs rest 1 day: minus 0.9bp, t minus 0.04. 20d means are high at both ends (Q1 5.4%, Q5 6.1%) and low in the middle (Q4 0.5%). Verdict: VRP threshold is DEAD as a timing filter for short vol.
- VRP below 0 (VIX under realised, 15% of days) has a next day SPY sd of 1.59% vs 0.94% for VRP 0 to 4. Volatile, not directional.

### b. Short vol timing (2011-10 to 2026-09, 3,763 days, SV1x, net of costs)
| Rule (signal at prior close) | in mkt | ann | Sharpe | t wk | P haircut | half1 / half2 bp/day | worst day | worst month | max DD | placebo pct (mean / Sharpe) |
|---|---|---|---|---|---|---|---|---|---|---|
| Always short (B&H) | 100% | 5% | 0.52 | 2.04 | 0.84 | 16.5 / 13.9 | minus 83% | minus 91% | minus 98% | n/a |
| VIX < VIX3M | 93% | 28% | 0.72 | 2.91 | 0.92 | 19.2 / 15.3 | minus 34% | minus 36% | minus 64% | 96 / 99 |
| VIX < VIX3M and VRP > 0 | 80% | 24% | 0.67 | 2.70 | 0.91 | 17.0 / 12.9 | minus 34% | minus 37% | minus 69% | 90 / 96 |
| VIX < VIX3M and VRP > 3 | 57% | 5% | 0.36 | 1.43 | 0.75 | 7.0 / 7.0 | minus 34% | minus 37% | minus 72% | 39 / 51 |
| VIX < VIX3M and VRP > 3 and VIX < 25 | 52% | minus 6% | 0.10 | 0.40 | 0.58 | 5.1 / minus 1.5 | minus 27% | minus 37% | minus 85% | 7 / 8 |

- Threshold check: VIX/VIX3M below 0.92, 0.95, 0.98, 1.00, 1.02, 1.05 gives P of 0.83, 0.84, 0.86, 0.92, 0.92, 0.95. Only 1.00 and above pass the gate. Excluding Feb to Mar 2018 or Feb to Apr 2020 leaves the mean at 17.7bp/day, so it is not a two event result.
- Adding the VRP filter destroys it (placebo rank falls to 39 and below). VRP is DEAD as a filter here. The term structure alone is the edge.
- Episodes with VIX < VIX3M rule: it was already out before 5 Feb 2018 (the Friday 2 Feb close had VIX/VIX3M at 1.02), before Aug 2015, Aug 2024 (on the 5 Aug spike day the prior close ratio was above 1), and 9 to 16 Mar 2020. It still took minus 19% on 24 Feb 2020 (the first Covid gap). Window drawdowns at 1x for the VIX<VIX3M rule: Feb 2018 minus 31%, Mar 2020 minus 27%, Aug 2024 minus 40%, Apr 2025 minus 13%. Buy and hold short vol: minus 95%, minus 87%, minus 65%, minus 54%.
- Calendar years (rule at 1x): 2018 minus 47%, 2022 minus 27%, 2014 minus 10%, 2024 minus 14%.
- Real product check (SV05, SVXY as traded): same result. P 0.92, worst day minus 27%, max drawdown minus 50%.

### c. Put write (^PUT) vs SPY by vol regime (1996-09 to 2026-09)
- Full sample: PUT 8.4% a year, Sharpe 0.46; SPY 10.4%, 0.50. Put write did NOT beat SPY. ^BXM and ^WPUT not testable.
- PUT minus SPY next day, weekly clustered: VIX 13 to 17 minus 2.0bp/day (t minus 2.1); VIX under 13 minus 0.8; VIX 17 to 30 slightly positive, not significant; VIX over 30 minus 5.6bp (t minus 1.0). PUT beats SPY only in flat or falling markets and never significantly by regime. Verdict: put write as a return enhancer is DEAD in this window.
- Risk use: hold PUT only when VIX < VIX3M, else T bills (2006 to 2026, after 0.4% fee): excess return Sharpe 0.58 vs 0.38 always in; worst day minus 4% vs minus 28%; max DD minus 22% vs minus 38%. But holding SPY with the same filter gets Sharpe 0.59, so this is the term structure filter doing the work, not put writing.

### d. OPEX week and the day after monthly OPEX (SPY 1993 on, QQQ 1999 on, 404 and 331 months)
- The "drift into OPEX" is DEAD as a whole. OPEX week Monday to Friday average is 4.4bp/day vs 4.9 for other days (SPY, t minus 0.2).
- The "release the day after" is DEAD. t+1: SPY minus 2bp vs rest (t minus 0.3), QQQ minus 4.5 (t minus 0.5).
- Wednesday of OPEX week (t minus 3, two days before the third Friday): SPY +18.8bp net of cost (t 3.5), QQQ +31.6bp (t 3.4). Positive in 8 of 8 five year blocks for SPY and 6 of 7 for QQQ. Halves: SPY 17.3 / 20.4, QQQ 30.6 / 32.6. P haircut 0.96 and 0.96. Placebo Wednesdays before the 1st, 2nd, 4th Fridays: diffs from minus 18 to +2bp, all t under 1.6 in magnitude. Caveat: this was one of 12 day and asset cells I looked at, so I discount it; the Bonferroni cut for 12 tests is t about 2.9, so it barely survives. No clean mechanism.
- OPEX Friday itself (t0) is negative: SPY minus 5.5bp (t minus 2.2), QQQ minus 17bp (t minus 3.1); QQQ blocks are negative in 5 of 7. As a short: QQQ net 14.6bp/day, P 0.84, half1 18.7 / half2 10.6, one sample short of the gate. SPY short: P 0.62, dead.

### e. VIX9D vs VIX inversion (2011 on, 929 inverted days of 3,763)
- Direction: DEAD. Next day SPY after inversion +3.5bp vs other days (t 0.67), QQQ +6.9bp (t 1.17), SV1x +3.4bp (t 0.14).
- Size: strong. Next day absolute SPY move is 1.07% after inversion vs 0.58% otherwise; the coefficient of next day |SPY| on VIX9D/VIX has t 7.95. Deep contango (VIX9D/VIX below 0.85, 609 days) gives 0.43% vs 0.75%. Short vol worst day after inversion is minus 83%. It is a "big move tomorrow" flag, not a direction call.

### f. SKEW and VVIX (extra)
- SKEW terciles: forward SPY means not different (5d: low 0.27%, mid 0.14%, high 0.29%). SKEW is DEAD as a return signal. Higher VVIX brings higher forward volatility (5d sd 3.0% vs 1.9%) and higher forward return (rebound), same as high VRP.

## What the QQQ 0DTE strangle should skip (proxy test, 3,951 days from 2011)
Proxy: sell a 0.75 sigma strangle priced at VXN, hold close to close, unhedged. Mean +9.4bp of spot per day baseline, worst day minus 946bp, worst month minus 28% of spot. The real product is late day so the absolute numbers are overstated. The ranking of regimes is the useful part.

| Condition (known at signal time) | days | mean bp/day | t wk | realised / implied move | worst bp |
|---|---|---|---|---|---|
| All days | 3,951 | 9.4 | 8.7 | 0.65 | minus 946 |
| VIX/VIX3M >= 1 (backwardation) | 301 | minus 24.6 | minus 2.5 | 0.93 | minus 946 |
| VIX9D/VIX > 1 (inverted) | 1,040 | minus 3.2 | minus 1.0 | 0.79 | minus 946 |
| VIX9D/VIX <= 0.95 | 2,131 | 16.4 | 19.3 | 0.56 | minus 333 |
| VIX >= 25 | 492 | minus 4.0 | minus 0.6 | 0.80 | minus 946 |
| VVIX >= 110 | 697 | 2.3 | 0.5 | 0.73 | minus 946 |
| VRP (VXN minus QQQ RV21) below 0 | 875 | 7.3 | 2.6 | 0.67 | minus 870 |
| VRP 6 or more | 1,057 | 11.1 | 5.7 | 0.65 | minus 409 |
| NFP day | 176 | minus 0.1 | 0.0 | 0.78 | minus 427 |
| Monthly OPEX day | 189 | 15.3 | 4.7 | 0.60 | minus 300 |
| Quad witching day | 63 | 19.7 | 4.9 | 0.57 | minus 113 |
| Day after OPEX | 189 | 10.7 | 3.0 | 0.67 | minus 243 |

Skip rule ranking (mean per traded day, worst day, worst month as % of spot):
- Baseline: 9.4bp, minus 9.5%, minus 28%.
- Skip if VIX9D/VIX > 1: 13.9bp, minus 4.3%, minus 3.1%.
- Skip if VIX/VIX3M >= 1: 12.2bp, minus 5.3%, minus 6.0%.
- Skip if any of (VIX9D/VIX > 1, VIX/VIX3M >= 1, VRP < 0): 14.7bp, minus 3.3%, minus 3.0%; trades 57% of days; halves 12.2 / 17.1. VRP below 0 alone is not a bad regime (mean still +7.3bp), so VRP is the weakest of the three; keep it out unless you want fewer trades.
- Do NOT skip OPEX or quad witching days: they were the best days (pinning, realised about 0.6 of implied). Skip or halve size on NFP days (zero edge). FOMC and CPI not tested; treat as skip until tested.

## SURVIVORS (exact daily rule and favourable condition)

1. Short vol term structure gate (passes: P 0.92, both halves positive, placebo 96th percentile). Rule: at each close, compute VIX (^VIX) divided by VIX3M (^VIX3M). If below 1.00, hold SVXY (or a small short VIX position) through the next close; else hold cash. Favourable condition: contango, VIX below VIX3M, which is 93% of days. Threshold sensitive: only 1.00 to 1.05 pass. Still has minus 34% worst day and minus 64% max drawdown at 1x; size at 0.25 to 0.5x and do not read the 28% ann figure as forward. Caveat: passes partly because it dodged 2018 and 2020 by the close; a gap from a calm close (24 Feb 2020, minus 19%) is not avoidable.
2. QQQ 0DTE strangle skip rule (proxy only, not gate tested on real fills). Rule: do not open if at the signal time VIX9D/VIX > 1.00 or VIX/VIX3M >= 1.00 or it is an NFP day. Favourable condition: VIX9D/VIX at or under 0.95 and VIX below VIX3M. Strongest single variable: VIX9D/VIX above 1 doubles the next day absolute move.
3. Wednesday of monthly OPEX week, long SPY or QQQ from Tuesday close to Wednesday close (the Wednesday two days before the third Friday). Passes the gate (P 0.96) and split halves and placebo Wednesdays, but was found by scanning 12 cells, no mechanism, one day a month. Treat as a watch item, not a strategy. Favourable condition: none identified.

## DEAD (plain)
- VRP threshold as a short vol filter: dead.
- Put write (^PUT) as return enhancer vs SPY, 1996 to 2026: dead. BXM and WPUT untested (no data).
- OPEX week drift and the day after "release": dead.
- VIX9D above VIX as a direction call for SPY, QQQ or short vol: dead (works only as a size of move flag).
- SKEW as a return signal: dead.
- Short OPEX Friday: SPY dead, QQQ borderline (P 0.84, under gate).

## Not done
- No GEX or vanna and charm data, so those are unverified claims from vendors and podcast pages.
- No earnings data pull, so the earnings straddle part is from vendor commentary only.
- 0DTE tests need intraday data and a chain; the proxy above is close to close only.
