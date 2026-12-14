# Cursor's work on the hedge lane, absorbed. 16 Oct 2026

Read: Cursor's hedge session (12 to 15 Oct, 43 requests), its three canvases (`bill-research-audit`,
`bill-system-simplification`, `what-real-desks-require`) and the notes it wrote in vault `Agent-Hermes/research/`.
Nothing in the hedge lane was changed by me.

## What Cursor built or decided
| Item | What it is | State |
|---|---|---|
| News reversion `pre_vwap` cost stress (12 Oct) | NQ 15 minute rule, cost the only variable | PF 1.84 / 1.70 / 1.57 at 1x / 2x / 3x costs, 37 out of sample trades, all walk forward folds positive. Research only |
| Forward marks of that rule (13 Oct) | Frozen rule marked forward | 32 of the 30 marks it wanted. Research marks, not cash |
| Bold compound ladder (13 Oct) | $1,000 seed at 8% risk a trade, one micro; 4% above $100k; 2% above $1M | 0 contracts authorized. At about 12 trades a year the median path takes 26 years to reach $100k (47 if the edge is half). Full Kelly (23%) ruins 36% to 72% of paths |
| Topstep login hold (15 Oct) | Every script stops before logging in while the credentials file is the 10 Jul copy (error 3, invalid credentials) | Holding. Needs new credentials from Rajiv |
| Fed prediction market mapping (12 Oct) | One headline to one open meeting to one token; October no change Yes selected | One token capture to the Seagate |
| Hermes retired as the trade judge (12 Oct) | SubQ Snap (`npm run bill:subq-snap`) suggests, never sizes; `executionAllowed` hard false | In place |
| Paper triage (12 Oct) | 51 PDFs to about 30 documents: 4 use next, 6 answered, 7 wait for data, 6+ drop | Four to card: order flow filtration, FOMC price pressure, limit order fill drift, same weekday momentum |

## What Cursor concluded (and I agree)
* The system is a gate, not a fund. Three desks found the same small edges and wrote them in different places.
* Copy what real desks do, not their scale: a reason before each test, one code path for research and live, point in
  time bars, costs at 1x to 3x, risk checks outside the strategy, a broker reconciliation every session, a forward record.
* The reachable business is a slow futures and ETF book inside an evaluation's rules, not market making.
* Stop growing the register. One forward ledger with a weekly row per rule. No order while the broker diff is missing.

## The one number that matters from the compound ladder
With 12 trades a year, even a real 0.22R edge at 8% risk needs decades to turn $1,000 into $100,000. Bigger bets do not
fix that; they raise the chance of ruin. What would shorten it: more independent trades a year (the noise rule trades
about 200 times a year, the dip day about 16 per fund), outside capital (prop accounts), and adding cash. This matches
my own sizing study of 27 Sep (Kelly on account plus a refill reserve; 2x Kelly is ruin; 100x needs convexity, not leverage).

## How Cursor's work and mine fit together
* Same survivors, different lanes: news reversion (hedge), noise breakout and payroll Friday (desk and me), the dip edge
  in several wrappers (desk and me), put selling on dips (my C10, and the hedge's July note that put writing is the durable options class).
* Same dead list: opening ranges, volatility regime models, Heikin-Ashi, skip after loss, deep puts, calendar effects.
* Where Cursor's gate is stricter than mine: it allows no order anywhere until the broker log is green. I started Alpaca
  PAPER on 15 Oct with your approval; that is a separate paper account and does not touch the hedge lane's routes.

## Open items Cursor left (owner in brackets)
1. New Topstep credentials (Rajiv). 2. October broker operating log and a fresh monitor file (Rajiv, then hedge). 3. Futures
bars newer than 9 Jul for the hedge lane (hedge; the desk's LSE feed is live and could be reused). 4. Card the four use next
papers (hedge). 5. Rewrite the hub snapshot (hedge). 6. A one page human view: lock state, broker log, bar date, forward rules.
