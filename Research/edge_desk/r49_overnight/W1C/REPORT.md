# W1C structural flows and intraday calendar (research only, no orders)

Spec sha256 (spec_W1C.json, written and hashed before any run): fdacfb77f72bed7a7b05448c770e6ffdc4f30233ecde38d09f3d7b8a4eea75e1

Cells: 122 pre-registered in stages 1 (family 1: 56, family 2: 42, family 3: 64 hmm see below) plus 40 VIX split cells = 162 counted in Holm and deflation.
Cells: 122 pre-registered plus 40 VIX split cells = 162, all counted in Holm and deflation.

Design 2016 to 2021, holdout 2022 to data end (ES ends 9 Oct 2026), last 2 years also shown. Times UK (ET plus 5, DST gap weeks handled by clock conversion).
Sharpe is annualised sqrt(252) over ALL trading days (zeros on no trade days), after costs. Entry at bar open, exit at last held bar close, no stops.
Costs per side: NQ 0.25+0.305 pts, ES 0.25+0.122, GC 0.10+$2.50, 6E 1 tick+$2.50, RTY 1 tick+$2.50. "2x" column doubles all costs.

## Data and dates
* FOMC: exact scheduled dates (r38 file, 82 with price data), 19:00 UK.
* CPI, NFP and 10Y/30Y auctions: exact dates from the local econ_calendar_us.parquet (not the r38 proxy). CPI 121 days, NFP 119, auctions 244. Release assumed 08:30 ET (13:30 UK) and auctions 13:00 ET (18:00 UK). The calendar clock is a fixed UTC+1, so only the dates were used.
* Holidays derived from US federal list plus Good Friday where ES has no RTH data. Index rebalance covered by triple witching (S&P, Nasdaq) and Russell recon (last Friday of June, only 11 days).
* VIX, VIX3M, VIX9D and SPY via yfinance daily (vix_daily.csv). Splits use prior day close, cut at the design period median (VIX 15.85, VIX/VIX3M 0.861).

## Top 15 by design Sharpe (at least 15 design trades)

| id | inst | rule | des SR | hold SR | last2y SR | des n/yr | hold n/yr | hold mean net $ | DSR hold | placebo p des/hold | Holm des | hold SR 2x cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S001 | NQ | CPI_react5_rev_to10:30ET/VIXhi/V014 | 0.85 | 0.02 | 0.27 | 6.1 | 8.2 | 20 | 0.00 | 0.004/0.52 | 1.00 | -0.00 |
| S038 | NQ | FOMC_react15_rev_to16:00ET/VIXlo/V006 | 0.83 | -0.48 | na | 3.8 | 1.6 | -820 | 0.00 | 0.010/0.84 | 1.00 | -0.49 |
| S024 | NQ | CPI_react15_rev_to10:30ET/RATIOlo/V018 | 0.79 | -0.03 | -0.18 | 5.2 | 2.1 | -35 | 0.00 | 0.016/0.50 | 1.00 | -0.05 |
| S009 | ES | CPI_react5_rev_to10:30ET/VIXhi/V028 | 0.78 | 0.01 | 0.37 | 6.1 | 8.0 | 4 | 0.00 | 0.006/0.51 | 1.00 | -0.06 |
| V014 | NQ | CPI_react5_rev_to10:30ET | 0.73 | 0.13 | 0.43 | 11.2 | 11.5 | 96 | 0.00 | 0.028/0.44 | 1.00 | 0.10 |
| V046 | ES | Witch_last30_short | 0.72 | -0.14 | -1.06 | 4.0 | 3.7 | -34 | 0.00 | na/na | 1.00 | -0.29 |
| S032 | NQ | OPEXMon_day_long/RATIOlo/V041 | 0.72 | 0.62 | 0.71 | 6.1 | 3.7 | 1223 | 0.00 | na/na | 1.00 | 0.61 |
| V057 | NQ | PostHoliday_day_long | 0.69 | -0.68 | -0.96 | 2.8 | 2.7 | -1205 | 0.00 | na/na | 1.00 | -0.69 |
| S030 | NQ | OPEXMon_day_long/VIXlo/V041 | 0.67 | 0.58 | 0.62 | 5.4 | 2.9 | 1337 | 0.00 | na/na | 1.00 | 0.57 |
| V028 | ES | CPI_react5_rev_to10:30ET | 0.65 | -0.08 | 0.70 | 11.4 | 11.3 | -34 | 0.00 | na/na | 1.00 | -0.17 |
| S004 | NQ | CPI_react5_rev_to10:30ET/RATIOlo/V014 | 0.62 | -0.16 | -0.10 | 5.1 | 2.1 | -237 | 0.00 | na/na | 1.00 | -0.17 |
| S017 | NQ | NFP_react5_rev_to09:30ET/VIXhi/V021 | 0.59 | 0.71 | 0.87 | 5.6 | 7.6 | 424 | 0.00 | na/na | 1.00 | 0.67 |
| S035 | NQ | M1_firsthour_long/RATIOhi/V037 | 0.57 | 0.15 | 0.99 | 6.1 | 7.6 | 144 | 0.00 | na/na | 1.00 | 0.13 |
| S011 | ES | CPI_react5_rev_to10:30ET/RATIOhi/V028 | 0.56 | -0.16 | 0.62 | 6.1 | 9.2 | -78 | 0.00 | na/na | 1.00 | -0.24 |
| S040 | NQ | FOMC_react15_rev_to16:00ET/RATIOlo/V006 | 0.54 | -0.25 | -0.87 | 4.0 | 1.8 | -462 | 0.00 | na/na | 1.00 | -0.26 |

Mean net per trade in points is in results.csv (d_mean_pts, h_mean_pts). DSR uses N=162 and the cross cell variance of daily Sharpe.

## Out of sample above 2 or 3

None. Best holdout Sharpe among all 162 cells is 1.01 (NFP_react15_rev_to10:30ET|RATIOhi|V026), highest design Sharpe is 0.85. No cell reaches 2, none reaches 3, in design or holdout.

Best holdout cells (all fail the design gate of Sharpe above 1, so these are not promoted):

* S027 NQ NFP_react15_rev_to10:30ET|RATIOhi|V026: design 0.40, holdout 1.01, last2y 0.97, holdout 8 trades a year, mean net $910, holdout one sided p 0.013
* V026 NQ NFP_react15_rev_to10:30ET: design 0.39, holdout 0.94, last2y 0.71, holdout 11 trades a year, mean net $737, holdout one sided p 0.019
* V042 ES OPEXMon_day_long: design 0.00, holdout 0.88, last2y 0.73, holdout 10 trades a year, mean net $494, holdout one sided p 0.026
* V021 NQ NFP_react5_rev_to09:30ET: design 0.44, holdout 0.87, last2y 0.94, holdout 11 trades a year, mean net $384, holdout one sided p 0.028
* S026 NQ NFP_react15_rev_to10:30ET|VIXlo|V026: design -0.10, holdout 0.77, last2y 0.73, holdout 3 trades a year, mean net $994, holdout one sided p 0.045
* V022 NQ NFP_react5_rev_to10:30ET: design 0.25, holdout 0.76, last2y -0.04, holdout 11 trades a year, mean net $626, holdout one sided p 0.047

## Multiple testing
* Design p below 0.05: 10 of 162 cells, chance alone gives about 8. Holm adjusted design p: smallest 1.00, so nothing survives.
* Gate (design Sharpe above 1 and 15 or more trades): 0 cells passed, so no cell reached the holdout Holm step.
* Deflated Sharpe probability is 0.00 for every top cell, in design and holdout.
* Placebo (500 random non event days, same clock): the top 5 by design beat placebo in design (p 0.004 to 0.03) but not in holdout (p 0.44 to 0.84). Note the stage 2 placebo pool is all non event days, so it is not a VIX matched pool.
* Double costs: every top cell is lower; CPI and NFP reaction cells lose little because they hold 1 hour in NQ, scalp cells lose everything.

## Family findings
1. Events. CPI first 5 or 15 minute reversal to 10:30 ET (15:30 UK) is the best design cell (NQ SR 0.73, 64 trades) but holdout is 0.13 and last 2 years 0.43, and ES version is negative in holdout. FOMC reaction and the 19:00 UK pre drift are weak (design FOMC reversal SR below 1 on 22 to 80 trades, holdout negative). The Treasury auction reaction has no edge. NFP reversal (fade the first 5 or 15 minutes, exit 09:30 or 10:30 ET) is the only family that improved out of sample: design 0.25 to 0.44, holdout 0.76 to 0.94, last 2y up to 0.94, about 8 to 11 trades a year, mean net $380 to $740 on NQ. It is still under 1 and the holdout p is 0.02 to 0.05 before any correction across 162 cells. Treat as a lead, not a result.
2. Calendar flows. Month end, quarter end, first hour of month, OPEX Friday, triple witching long and short, Russell recon, Christmas, Thanksgiving, holiday eves all fail (design below 1, mostly near zero). Monday after OPEX long is positive in both samples on ES (holdout 0.88) and NQ (0.72) with 48 trades, design near 0 for ES, so unstable.
3. Handoffs. 64 cells over London fix, European close, CME reopen and Tokyo open as momentum and reversal at 1, 5, 15 minutes. All negative after costs (family mean Sharpe about -3.8 design). Gross only: the best is 6E fade into the London fix with gross Sharpe about 1.1, but gross edge is 0.00003 to 0.00006 against 0.00014 round trip costs, so it is dead after costs. NQ European close fade has gross 0.73 pts a trade against 1.11 cost.
4. VIX regime. 40 split cells from the top 10. Splitting raised design Sharpe slightly (best 0.85, CPI reversal in high VIX) but the holdout is 0.02. No split cell passed the gate.

## Correlation with desk book (daily $, N2 and signal c BASE trades, r38_news)
Every top cell has correlation below 0.1 in absolute value with N2, signal c and the combined book (CPI reversal about -0.03, PostHoliday long -0.08). Uncorrelated, but also without edge, so it adds nothing yet. NFP fade leads were not in the design top 15 so their correlation is in results.csv only for holdout above 2 cells (none).

## Verdict
No rule in this lane gets near an annualised Sharpe of 3, or even 2, in design or holdout, after costs. Rare event rules have 5 to 65 trades a year, so a daily Sharpe above 3 would need a per trade t stat above about 3 over the year, which none of these show. Handoff scalps are killed by costs. The only thing worth a second look is the NFP first 5 to 15 minute fade on NQ (holdout 0.8 to 0.9 with positive design), plus the Monday after OPEX long. Both would need fresh data (2026 NFP prints from here on) before any sizing. Not for the prop accounts yet.

Files: spec_W1C.json, spec_W1C_stage2.json, results.csv, w1c.py, run.py, run.log, vix_daily.csv, all in /Users/brain/data/research/edge_desk_kb/r49_overnight/W1C/.
