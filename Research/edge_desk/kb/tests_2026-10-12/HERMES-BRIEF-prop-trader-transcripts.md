# Brief for Hermes: what made prop firm traders money. Written by Claude, 12 Oct 2026

Rajiv's ask: pull transcripts of videos and interviews with people who were PAID by futures prop firms, and with traders
who made outsized returns in their own accounts, so Claude can turn each real rule into a test.

## What to collect
1. Interviews with funded traders who show payouts: Topstep, Apex, My Funded Futures, Tradeify, Lucid, Take Profit Trader, Earn2Trade.
   Firm run channels (payout interviews, "funded trader" spotlights) and independent ones (Chat With Traders, Words of Rizdom, Desire To Trade, and similar long form interview shows).
2. Verified track records outside prop firms: US Investing Championship entrants, Market Wizards style interviews, audited fund managers.
3. The firms' own published numbers: pass rates, payout rates, rule changes, payout leaderboards.

## Rules
* Transcripts and public pages only. No Reddit by any route (blocked for this estate). No paywall bypass. No account creation.
* Keep the source link and the time stamp for every claim.
* Do not judge or summarise the strategy. Extract what was said. Claude tests it.
* Fund lane stays walled: write only to the folder below.

## One record per video (JSON lines)
```
{"source_url": "", "channel": "", "date": "", "trader": "", "firm": "", "accounts_run": "", "payout_shown": true/false,
 "payout_proof": "certificate on screen / statement / claim only", "total_paid_claimed_usd": null, "months_trading": null,
 "market": "NQ / ES / CL / GC / ...", "session": "NY open / London / overnight", "timeframe": "", "holding_time": "",
 "entry_rule": "exact words", "exit_rule": "exact words", "stop": "", "target": "", "risk_per_trade": "", "trades_per_day": "",
 "max_contracts": "", "account_policy": "how many accounts, copy trading, when they take payouts, what they do after a blown account",
 "filters": "news days, time of day, days skipped", "codeable": "yes / partly / no", "quotes": [{"t": "mm:ss", "text": ""}],
 "red_flags": "sells a course / affiliate link / no proof / hindsight charts"}
```

## What matters most (in order)
1. Account policy and money handling. How many accounts, what size, when they withdraw, how they survive blown accounts.
   The desk's own sims say this matters more than the entry rule.
2. Anything specific enough to code: a time, a level, a number.
3. Proof. A payout shown on screen is worth ten claims.
4. One offs and seasonal trades they name (a specific event, month, or setup that paid once in a big way).

## Where to put it
`/Users/brain/Documents/memorybrain/Shared-Brain/Agent-Shared/prop-transcripts/` : `records.jsonl`, plus one `.md` transcript per video
named `YYYY-MM-DD-channel-trader.md`. Add a line to Agent-Shared/decisions-log.md when the first batch of 25 is in.
Start with 25 videos that show a payout on screen. Then tell Claude; each codeable rule becomes line A9 in TEST-PLAN.md.

## What the desk already knows (so you can skip it)
* Topstep's 2025 disclosure: 16.8% of Combines passed, 33.3% of funded traders got a payout, 0.71% reached live capital.
* Three "winner" methods already rebuilt and tested came out breakeven or negative: JadeCap sweep, Kane 4h sweep with SMT, Okala 80/20.
* 18 of 19 famous trader rules (Crabel, Williams, Raschke, Turtles and others) showed no edge after costs on NQ and ES.
* A prop account only beats investing the fees if the rule earns about 0.07R a trade or more. Under zero edge, fees eat about 74% of what goes in.
* About 5 micros an account is the best size on a Topstep 50K; more size, more accounts.
