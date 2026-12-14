# Edge Desk research bundle (copied 13 Dec 2026)

Everything the Edge Desk has tested on NQ, ES and the wider book, in one place inside the hedge repo. Research and paper only. Nothing here places orders.

## What is in this folder

| Path | What it holds |
|---|---|
| `Edge_Discovery_Goal.md` | The full running log, rounds 1 to 34, exported from the Claude Docs doc "Edge Discovery Goal" |
| `kb/` | The research knowledge base from `/Users/brain/data/research/edge_desk_kb` (reports, specs with sha256, results CSVs, scripts). Large binaries (pkl, parquet, files over 5 MB) left out |
| `kb/KNOWLEDGE.md` | The desk knowledge file: methods, rules, what is proven and what is dead |
| `kb/r33_nq_style/` | Round 33: Asia, first 5 and 10 minutes, the close, lower highs, invalidation exits, breakeven, trailing stops, re entries (REPORT.md, STOPS.md, TRAIL5.md) |
| `r34_month_end/` | Round 34: month end pension rebalancing replication on SPY and IEF (run.py expects Yahoo daily data in `../yf.pkl`) |
| `replay/` | NQ trade replay page (open `nq_replay.html` through a local web server so it can load `data.json`) |
| `desk_snapshot/` | Read only copies of the desk docs (`desk/*.md`, prereg) and code (`algo`, `mf`, `live`) from the multi-market-program folder. The live desk still runs from its own folder; edit there, not here |

## Verdict in one screen

**Proven edge: N2, the NQ noise area breakout.** Band = 14 day average absolute move from the open by minute, anchored at max(open, prior close) and min(open, prior close). Checks every 30 minutes, 10:00 to 15:30 ET (15:00 to 20:30 UK). Exit at a check if back inside the band or across VWAP; stop at 0.5 band width on any 1 minute close; flat 15:55 ET. Re enter only at the next check. About +6.7 points a trade, Sharpe about 1.4, holdout positive, Holm p 0.0001. Its profit is a few big trend days.

**Keep N2 exactly as published.** Tested and rejected: breakeven stops, trailing stops (1R, swing, 5 minute candle), partials, pyramiding, stop after 2 losses, fast re entries. Every one cut the edge; the 5 minute candle trail cut it by more than 90%.

**Daily, for a broker account:** IBS on index futures (Sharpe about 0.57, replicated in 12 of 12 markets). Month end rebalancing front run: in sample t 2.7 to 3.2, out of sample since April 2023 same sign but t 0.7 to 1.2, so WATCH.

**Dead on NQ, price only:** Asia fade to the open (the Asia open is no more a magnet than a random level), Asia last 30 minutes, opening range breakouts and first pullbacks, last hour trend and pullback, lower highs with first pullback, VWAP and EMA crosses, Market Profile, gap fill, overnight drift 02:00 to 03:00 ET (gone since 2021 per NY Fed).

**Leads, not proven:** 5 minute opening range failed break fade (+1.1 points, t 1.4), last hour first pullback, NQ ORB15, volatility sizing.

**Useful habit:** leaving a trade as soon as its idea is invalid beat waiting for the stop in 9 of 13 tests (+0.4 to +2.3 points a trade). It trims losers; it does not create an edge.

## Who makes money, and what we copy (Round 34)

Retail day trading mostly fails: 97% of Brazilian index futures day traders who kept going 300+ days lost money (Chague, De Losso, Giovannetti). Consistent winners are paid for liquidity (not copyable), for bearing risk (equity and volatility premia), or for trading against forced flows. We copy the flows and the premia:

- Dealer hedging flow: rest of day return predicts the last 30 minutes, mostly on short gamma days (Baltussen, Da, Lammers, Martens, JFE 2021). N2 lives on this.
- Pension rebalancing at month end (Harvey, Mazzoleni, Melone). WATCH, see `r34_month_end/`.
- Overnight drift (Boyarchenko, Larsen, Whelan). Gone since 2021.

## Plan

1. Prop now: N2 only. With today's wide bands the stop is about 100 points, so 1 to 2 MNQ, not 3 to 5. Staggered accounts so one failure costs only its fee. Take payouts as soon as five $150+ days are in.
2. Broker account once paid: IBS, month end rebalancing, trend following across 20+ futures, later the volatility premium with a hedge.
3. Next tests on minute data: N2 on short gamma proxy days only; last 30 minutes with the same condition; month end direction as an N2 filter; FOMC eve drift on NQ and ES.

## Safety rules that still apply

Research and paper only. Never place, change or cancel orders. Never create `algo/ARMED`, never remove `algo/KILL`, never loosen `algo/guard.py`, never edit `algo/data/ladder_human.json`. Keys live in the environment only. Topstep forbids API orders from servers, VPS or VPN and ProjectX on live funded accounts: Topstep stays manual until Topstep confirms otherwise in writing.
