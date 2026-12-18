# The program: compound from small capital with real edges. Goal set by Rajiv, 12 Oct 2026

## The goal in plain words
1. **Prop firm money first, intraday.** Use as many funded accounts as allowed to run a variety of rules. Prop capital tops
   out near $100k an account, so it is the income engine, not the end.
2. **Move profits to a real brokerage** for bets with a fixed loss and a large payoff: futures, then options.
3. **Then a buy and hold book** run the Buffett way, for steady compounding.
4. **Outside the prop firm, trade only when there is an edge.** Never force a trade.
5. **A brain** on the Mac mini and the cloud that reads the market top down (weekly candle, then daily), tracks what is
   gaining heat, reads news, and replaces any rule whose edge decays. Self evolving, but simple.
6. Be aggressive while the capital is small, and cut risk as it compounds.

## Where each wish stands (from the register)
| Wish | State today | Evidence |
|---|---|---|
| Intraday prop edge | ONE: NQ noise breakout, New York session only | 5 years +8,033 points a contract; weak in 2026; Asia and London lose |
| Max accounts for variety | Size answer known: about 5 micros an account, add accounts not micros. Variety is blocked: there is only one passing intraday rule, so more accounts today are copies of one bet | noise_exits/REPORT.md |
| Weekly then daily momentum, what is gaining heat | Built today (brain v0). A map and risk tool, not an edge | brain/REPORT.md |
| Mean reversion | The desk's strongest edge: buy short term dips (IBS and RSI2), 12 of 12 markets positive. On paper, zero forward trades yet | KNOWLEDGE.md |
| News red folder days | As a trade: dead, 0 of 332. As a filter: CPI and payroll days are the noise rule's best days; Fed days add nothing | events, noise_checks |
| Option selling | 0DTE condors and premium selling: costs and tails eat it. Earnings straddle selling loses. Condor stays at weight zero until real quotes exist | 0DTE study, DEAD-ENDS |
| Option buying, OTM at the right time | 100x wings: 0 of 264 rules pass. A 100x happens 1 to 2 times a year and nothing seen beforehand predicts it. Only as a small hedge budget | r14 |
| Deep ITM options with a direction bias | Studied Jul 2026 as a vehicle: a 0.90 delta option is an almost free wrapper with a built in stop, but it is illiquid (4 to 5 contracts) and all the profit must come from a 2 to 3 day direction signal we do not have. Selling deep ITM puts is NOT yet tested | memory note 0DTE premium |
| Calendars and spreads | NOT tested | |
| Hold 1 month, 6 months, 3 years | Tested today inside the heat test only. Not yet tested for single edges | brain/REPORT.md |
| Weather, commodities, satellite data | NOT tested. No data source held | |
| News sentiment history | NOT built. The local model for news scoring does not load (memory); Jev failed as a direction judge | jev/REPORT.md |
| Mispriced names that can rocket | Crypto 10x study: a regime event, not a pattern, picker fails out of sample. Small cap value screen blocked on data that includes delisted firms | memory note scaling |
| Buffett style buy and hold book | NOT built. No test needed to start; needs a written rule set | |
| Self evolving system | Half built: ladder, proof tracker and kill flags exist and run daily. Missing: automatic queueing of new ideas and one stable id per rule | PROOF.md |
| Jev for setups | Battery v1 dead. Free local version (jevos) or a trained classifier are the routes for a v2 | jev/ALTERNATIVES.md |

## The brain, kept simple (four loops)
1. **Map (daily, built):** `brain/heat.py scan`. Weekly then daily heat for 35 assets. Tells us where to look.
2. **Edges (daily, running):** the blackbox on the Mac. Paper trades every rule on the ladder and scores it against its backtest.
3. **Judge (weekly, running):** proof tracker and kill flags. A rule below its floor goes back to WATCH; a decayed rule is replaced from the queue.
4. **Discover (weekly, cloud):** one pre registered test at a time from the queue below. Every verdict goes into the register.
Money decisions (arming, live size, new accounts) stay with Rajiv.

## Test order from here (one at a time, each pre registered)
1. Selling deep ITM puts against a direction bias, with real option prints (data on hand: lse-edge/options cache).
2. Calendars and vertical spreads on QQQ and SPY around CPI and payroll days (needs option quotes; start with prints).
3. OTM buying with an exit when gamma is high: only as a fixed yearly loss budget, tested as a hedge of the book.
4. IBS dip buying at 1 month, 6 month and 3 year holds against plain holding (data on hand).
5. Heat with a six month rebalance, on a fresh universe, as its own pre registered test.
6. A second and third intraday prop rule, so extra accounts are different bets: candidates on WATCH are NQ_PDH_PDL_BREAK, ES_QUIET_ORB and NQ_ORB15_2R. All are weak today.
7. Weather and commodities: find a free data source first (NOAA degree days against natural gas is the standard start).
8. Buffett book: write the rules (quality, price, hold), then paper it.

## What needs Rajiv
* Topstep login for reconciliation, and how many accounts to run.
* The five orphaned Alpaca paper positions from 28 Sep.
* A data source for delisted stocks and for option quotes.
* Disk: 11 GB free and falling (14 GB two hours earlier).
