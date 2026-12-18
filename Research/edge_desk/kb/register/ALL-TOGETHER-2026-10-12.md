# Everything together, and what has to be done. 12 Oct 2026, 19:25 UK

Written by Claude from four sources read today: Cursor's two canvases in the hedge project (`bill-research-audit`,
17:51, and `bill-system-simplification`, 19:19), the vault note `Agent-Hermes/research/2026-10-12-claude-chatgpt-research-join`,
the Codex desk scoreboard (11 Oct), and my own test plan and register. Research and paper only. I changed nothing in the hedge lane.

## One picture
Three desks have been working the same fund without reading each other. They agree on almost everything.

| Desk | Where it lives | State today |
|---|---|---|
| Bill / hedge (Hermes, Codex sync, Cursor audit) | `/Users/brain/hedge`, vault `Agent-Hermes/` | Execution locked. Goal audit 22 of 28. 0 promotable strategies. One survivor: news reversion `pre_vwap`, profit factor 1.84 on 37 trades, still 1.57 at triple costs. Practice 50K account blocked. Futures bars stale since 17 Jul. |
| Edge Desk (Codex and Claude) | `~/Documents/Codex/2026-09-17/.../multi-market-program` | 39 rules on the ladder, 8 on paper, none live. 21 forward trades in all. Scheduler has run daily since 11 Oct. |
| Claude tests, 12 Oct | `/Users/brain/data/research/edge_desk_kb/` | 70 plan lines, 52 with a verdict. Everything testable with data on hand is done. |

Cursor's audit read my plan at 40 done. Since then: the dip day passed on QQQ, SPY, IWM and DIA; put selling on dip days
repeated on SPY; covered calls failed to repeat (my earlier narrow pass is withdrawn); far option buying, event
straddles, weather, pairs, calendar effects and a trained classifier all failed; prop firms were compared with real fees.

## What all three agree survived
| Rule | Found by | Evidence | Home |
|---|---|---|---|
| NQ noise breakout, New York only, every signal | Edge Desk, Claude | 5 years +8,033 points a contract; weak in 2026 | Prop account |
| The same rule on payroll Fridays | Claude | +0.49R a day vs +0.05R, both periods | Prop; size tilt forward only from 6 Nov |
| Dip buying (IBS / RSI2), a few days | Codex desk, Claude | 12 of 12 markets; 2 year Sharpe 0.9 to 1.3 | Brokerage, on paper |
| Dip day, open to close after a weak close | Claude | NQ +42 points; QQQ +32bp, SPY +21bp, IWM +25bp, DIA +12bp | Brokerage (funds); 1 micro add on in prop |
| Put selling on dip days | Claude | SPY +0.70% vs +0.42% of strike; QQQ same sign | Brokerage, needs real quotes first |
| Turn of month | Codex desk | +41bp a month end; first forward event 30 Oct | Brokerage, on paper |
| News reversion pre_vwap | Hedge | PF 1.84, n 37, survives 3x costs | Hedge lane, research only |
| Heat, six month rebalance | Claude | Drawdown -11% vs -59%, half the return | Risk switch for a hold book |

They are few and related: one intraday breakout, one dip buying edge in several wrappers, one event rule, one calendar
rule, one risk tool. None has meaningful forward evidence.

## What all three agree is dead (stop rerunning)
Opening range rules, volatility regime models, Heikin-Ashi gates, ICT and liquidity reversion, session momentum, stops
and faster checks on the noise rule, Asia and London sessions, key levels and waves, skipping after losses, 0DTE condors,
deep ITM put selling, far option buying, event straddles, covered calls and collars, seasons and calendar effects, pairs,
weather, COT, the Connors rules (failed causal replay), Jev and a trained classifier on price state, crypto pickers.

## Where the desks disagree, and my read
* **More tests or stop?** Cursor says stop growing the register and keep one forward book. Rajiv asked me to test
  everything. Both are now satisfied: the testable list is exhausted, so the next product is forward marks, not backtests.
* **Hermes.** Cursor's note retires Hermes as the judge of trades. My brief asks Hermes only to gather prop trader
  transcripts. Those do not conflict, but Rajiv should say whether Hermes still runs gathering jobs.
* **A judge model.** The hedge lane now uses SubQ Snap; I tested Jev and a trained classifier on price state and both
  showed no skill. Any judge fed only price features should be assumed useless until it shows a calibrated score.
* **Prop account dollars.** My first account sims left out monthly fees. With them, a Topstep 50K on the noise rule has
  a median year of +$833, and a losing median year if the real edge is half the backtest.

## What has to be done, in order
### Today or tomorrow (safety and plumbing)
1. **Keep every execution lock closed.** Nothing below needs an order.
2. **Rotate the keys pasted into chat today** (the Jev key and the Alpaca paper secret). They sit in plain text in
   `~/.claude/history.jsonl`. Cursor's note flags the same thing.
3. **Free disk.** 6.3 GB free; the hedge recorder wants 20 GB. Biggest movable items: inactive Hermes profiles (9.9 GB)
   to the Seagate, `~/Library/Caches` (2.9 GB). The Docker disk is 18 GB and growing. Leave `state.db`, cron and bin on the SSD.
4. **Fix the stale bars in the hedge lane.** Its Yahoo NQ/ES bars stop on 17 Jul. The Edge Desk already reads live bars
   from the LSE vault (`algo/lse_feed.py`); the same feed would unblock the open-session proof, whose window still points at 19 Jul.
5. **Practice account.** The simulated 50K (23536817, $47,482.94) needs a practice or reset decision, and the October
   operating log is missing. Until then reconciliation is unknown and the account stays shut.

### This week (one forward book)
6. **One forward ledger, fixed rules, fixed start dates, one row a week.** Rules: NQ noise breakout; payroll Friday size
   tilt (from 6 Nov); NQ dip day; dip day on QQQ and SPY; dip buying held a few days; turn of month (from 30 Oct); put
   selling on dip days (with real quotes); hedge news reversion pre_vwap. No new parameters on any of them.
7. **Repair the Edge Desk's evidence gate** (Codex's 9 Oct finding: it trusts the caller's clock), give each rule one
   id across ledger, ladder and register (15 conflicts open), and correct old scripts to Topstep's $1.22 cost. These are
   desk code changes; I cannot edit that folder in this permission mode.
8. **Demote on the ladder what the register shows as dead but still listed:** the three Connors rules, overnight SPY and
   QQQ, the TLT month end rule, the 1R opening range, and NQ_ORB15_2R (failed on real futures today).
9. **Hedge lane's own next single steps** (from Cursor's audit, unchanged): same-weekday filter on pre_vwap as the one
   next variable; repair the 20 ambiguous Fed mappings and take one forward capture with real token ids; rewrite the hub
   snapshot (it still says 9 Jul and 24 of 28); write "No new Bill/Hermes orders approved" into the human plan.

### Decisions only Rajiv can make
10. Whether Hermes still gathers (prop trader transcripts) now that it is retired as judge.
11. Data to buy or not: delisted stocks, option quotes, US futures beyond ES/NQ/gold/silver, index options. Ten test lines wait on these.
12. Current Topstep prices (monthly, activation) and how many accounts to run. The sims say 5 micros an account, add accounts not micros, standard payout path, withdraw early.
13. The five orphaned Alpaca paper positions from 28 Sep (long SPY, XLI, XME; short XLF, XLK).
14. Written rules for the buy and hold book.

### In a month, "better" looks like
A forward ledger with four or more weekly rows per rule, bars that include this week, a green October operating log or
a shut practice account, one Fed token recording to the Seagate, and a register that has stopped growing.

## Where to read more
Register: `RESEARCH-REGISTER.md`. Survivors: `WHAT-WORKS.md`. Plan: `TEST-PLAN.md`. Results: `2026-10-12-test-plan-results.md`
(all in vault `Shared-Brain/Agent-Claude/research/`). Cursor's audits: `~/.cursor/projects/Users-brain-hedge/canvases/`.
Hedge join note: `Agent-Hermes/research/2026-10-12-claude-chatgpt-research-join.md`.
