# W1D: can many weak uncorrelated intraday signals reach Sharpe 3?

Spec sha256 (pre-registered, spec_W1D.json, written before any result):
bb28e65cc41f0c8b4aecc0afe9495cb4a8e2325eddb80a0b58301bba76676ee1

## Verdict
No. Out of sample the best portfolio is 1.7 (the four existing desk streams alone). The 54 new
intraday streams add nothing: they have no gross edge, and after costs nearly all are negative.
Adding them to the desk book lowers the Sharpe (1.67 to 1.4 to 1.6 depending on method).

## Setup
- 9 futures had usable 1 minute data (NQ, ES, RTY, YM, GC, SI, CL, ZN, 6E), not 10.
- 6 signals x 9 markets = 54 streams, same rules everywhere, no tuning: ORB15, ORB30,
  TSMOM1H (first hour, held to close), LAST30 (first part of day sign, last 30 min),
  GAP (overnight gap continuation), HANDOFF (03:00 NY to open move continues; 6E uses 19:00).
- Session hours (NY time): equity indices 09:30 to 16:00, GC and SI 08:20 to 13:30,
  CL 09:00 to 14:30, ZN 08:20 to 15:00, 6E 03:00 to 11:00.
- Plus desk streams N2, SIGC_exFOMC, IBS_basket, BTC50 (58 in total).
- Costs per side as briefed (1 tick plus commission for non NQ/ES), plus 1 tick on stops.
- Design 2016-07 to 2021 (2018 to 2021 for RTY, YM, CL, ZN, 6E). Holdout 2022 to 2026-07-24.
- Sharpe = mean/std x sqrt(252) over all weekdays, zero on no trade days, no risk free.
- Each stream scaled to equal vol using design std only. Holdout Sharpe standard error is
  about 0.56, so differences under about 1 are noise.

## Stream results (net of costs; full table in results.csv, gross columns included)
Average Sharpe by signal family, design / holdout, net:
ORB15 -1.25 / -0.78, ORB30 -1.18 / -0.66, TSMOM1H -0.75 / -0.14, LAST30 -2.02 / -1.75,
GAP -0.66 / -0.54, HANDOFF -0.62 / -0.36, desk streams +1.24 / +1.01.
Same families gross (zero cost): -0.05 to 0.11 design, between -0.20 and 0.31 holdout.
So gross edge is roughly zero; costs and the stop tick are what turn it negative.
By market (net, design / holdout): NQ -0.30 / 0.32, ES -0.74 / -0.36, RTY -0.18 / -0.47,
YM -0.36 / -0.34, GC -0.83 / -0.23, SI -1.17 / -0.46, CL -0.46 / -0.68, 6E -1.70 / -1.06,
ZN -3.96 / -3.06 (tick cost is huge against ZN's small intraday range).
Only 2 of 54 intraday streams had a positive design Sharpe (RTY_ORB15 0.16, YM_HANDOFF 0.15),
and both are about zero out of sample. Best holdout intraday streams: NQ_TSMOM1H 1.03,
NQ_ORB30 0.72, SI_GAP 0.60 (gross positive only, and each was negative in design, so not
usable without hindsight).
Desk streams, design / holdout: N2 1.12 / 1.59, SIGC 0.90 / 1.10, IBS 1.35 / 0.85,
BTC50 1.59 / 0.52.

## Portfolios (Sharpe, net; static design weights; walk forward in last column)
| set | method | n | design | holdout | holdout maxDD % | pos days | pos months | WF holdout |
|---|---|---|---|---|---|---|---|---|
| all 58 | a equal | 58 | -2.85 | -1.49 | -120 | 0.37 | 0.29 | -1.45 |
| all 58 | b design>0 | 6 | 2.03 | 1.43 | -9.6 | 0.46 | 0.73 | 1.15 |
| all 58 | c shrunk MV | 12 | 1.99 | 1.60 | -7.2 | 0.45 | 0.78 | 1.23 |
| intraday 54 | a equal | 54 | -3.37 | -1.85 | -144 | 0.36 | 0.24 | -1.83 |
| intraday 54 | b design>0 | 2 | 0.19 | -0.11 | -32 | 0.44 | 0.45 | 0.19 |
| intraday 54 | c shrunk MV | 8 | -1.28 | -0.34 | -32 | 0.43 | 0.36 | -0.61 |
| desk 4 | a equal (same as b) | 4 | 2.39 | 1.67 | -6.1 | 0.44 | 0.82 | 1.72 |
| desk 4 | c shrunk MV | 4 | 2.47 | 1.69 | -6.9 | 0.44 | 0.80 | 1.78 |

Max drawdown is in percent of the vol scaled book at 1% daily vol (so 120 means a
destroyed book, not a real loss figure). Positive day share counts only days with a position.
Gross (no costs) check, all 58: a 0.36 / 0.38, b 1.30 / 0.55, c 2.66 / 1.41. Design to holdout
decay of 2.66 to 1.41 on zero cost streams is the selection overfit showing up.

## Diversification
- Mean pairwise correlation of the streams is 0.05 (mean absolute 0.08). Effective independent
  bets (eigenvalue participation ratio): 24.2 design, 24.1 holdout, out of 58.
- On the worst 5% SPY days (127 days) mean correlation is 0.06 and effective bets 16.8, so
  diversification shrinks somewhat in stress but does not collapse.
- Correlation is not the problem. Low correlation of zero Sharpe streams gives a zero Sharpe
  portfolio. Fundamental law needs positive individual Sharpe.

## What carries the result
Holdout Sharpe contribution in the best mixes comes almost entirely from the desk streams.
Method b: N2 0.70, SIGC 0.54, IBS 0.18, BTC50 0.05, every intraday stream about 0.
Method c: N2 1.20, SIGC 0.25, IBS 0.17, BTC50 0.06, SI_HANDOFF and GC_TSMOM1H 0.03 or less.
Best mix: desk book only, shrunk MV 1.69 (equal risk 1.67). Design rank correlation of stream
Sharpe with holdout is 0.72, but that is driven by the desk and the cost drag on ZN and 6E
(market structure), not by selectable alpha.

## What it would take to reach 3 (fundamental law)
Portfolio Sharpe is about stream Sharpe x sqrt(N independent).
- At 0.5 each: N = (3/0.5)^2 = 36 truly independent streams (4 gives 1.0, 16 gives 2.0, 36
  gives 3.0, 100 gives 5.0).
- At 0.3 each: 100 streams. At 0.8 each: 14.
- We have about 24 effective bets but their mean net Sharpe is below zero; only the 4 desk
  streams (mean about 1.0) are positive, and they are about 3 to 4 independent bets, giving
  about 2 in theory and 1.7 realised.
- So a Sharpe 3 book needs roughly 30 to 40 additional independent streams each with a
  durable net Sharpe near 0.5 after costs. None of the six simple signals qualifies on any
  market at one tick plus commission costs. Candidates must come from different sources
  (conditioned or event signals like the desk's N2 and SIGC), not from generic ORB or
  momentum on more instruments.

## Practicality (check current firm rules before sizing)
- Topstep and Tradeify both list CME futures: ES NQ RTY YM CL GC SI ZN 6E and the micros
  MES MNQ M2K MYM MCL MGC SIL M6E. ZN has no micro.
- Micro sizes: MNQ $2 per point, MES $5, M2K $5, MYM $0.50, MCL $100 per $1 (100 bbl),
  MGC $10 per $1 (10 oz), SIL $5 per $0.005 tick (1000 oz), M6E 12,500 EUR.
- Position caps on 50k accounts (about 5 minis or 50 micros on Topstep, fewer on Tradeify)
  bind long before 58 streams could be run. Micro commissions are a larger share of the
  tick, so the cost drag found here is understated for micro sizing on metals and 6E.
- Consistency and trailing drawdown rules favour the low drawdown desk book (holdout max DD
  about 6 to 7 percent at 1% daily vol).

## Caveats
Continuous series roll handling is as supplied; all trades are intraday so rolls matter only
for the GAP filter (extreme gaps skipped). One path of history; ORB entries use next bar open.
Files here: streams.py, analyse.py, streams_daily(.csv, _gross.csv), results.csv,
portfolios.csv, corr_full.csv, corr_stress.csv.
