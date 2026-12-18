# Onboarding checklist for Rajiv

Written 27 Oct 2026 UK. This is the plain list for taking the fleet from shadow to real money, one step at a time. Everything ships in SHADOW. The system plans, records and writes tickets. It sends nothing until you do the steps below yourself.

**Read this first.** The edges have about 30 forward trades. That is far too few to prove anything. So the default is shadow until the PROOF.md gates are met. Do not rush steps 6 to 9. The fleet will keep planning and writing tickets in shadow for as long as you like, and the paper record it builds is the evidence you need.

Look at desk/FLEET.md after every close (21:25 UK). Its section "What you must do" is the live version of this list. Desk/TICKETS.md holds the tickets.

## 1. Environment variable NAMES each adapter reads

These are the exact names used in the code today. Never paste a value into a file in the desk, a chat or an email.

| broker | names read | where in the code |
|---|---|---|
| Alpaca | `APCA_API_KEY_ID` or `ALPACA_API_KEY`, and `APCA_API_SECRET_KEY` or `ALPACA_SECRET_KEY` | algo/broker_alpaca.py |
| Topstep (ProjectX) | `PROJECTX_USERNAME`, `PROJECTX_API_KEY`, `PROJECTX_ACCOUNT_ID` | algo/brokers/topstepx.py |
| IBKR | `IBKR_HOST`, `IBKR_PORT`, `IBKR_CLIENT_ID`, `IBKR_ACCOUNT` (settings, not secrets) | algo/brokers/ibkr.py |
| Jev (optional) | `TYPESAFE_API_KEY` for algo/jev_battery.py, `JEV_API_KEY` and `JEV_ENDPOINT` for algo/exec_jev.py | those two files |

A note on `APCA_API_BASE_URL`: the code does not read it. The Alpaca adapter has the paper host fixed in the code (`https://paper-api.alpaca.markets`) and all its write calls are switched off. So there is no paper versus live setting you can flip by environment. A live Alpaca route would need a code change that a person approves. Until then an Alpaca live account gets manual tickets only.

Where to put them: `~/.zshenv`, one line each, for example `export APCA_API_KEY_ID=...` (type the value yourself). Then `chmod 600 ~/.zshenv`.

The scheduler must start through a login shell to see them. The staged plist (desk/ops/com.rajiv.blackbox.plist) currently starts `/opt/homebrew/bin/python3` directly, which does not read `~/.zshenv`. Nothing in the blackbox needs a key today, so this only matters once a step you run needs one. When it does, change ProgramArguments in the copy in `~/Library/LaunchAgents` to:

```
/bin/zsh
-lc
cd /Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program && python3 -m algo.blackbox run --phase auto
```

(one string each, in the same three array items the plist uses). The fleet planner and the ticket writer never read a key. Only `route()` in algo/fleet_tickets.py looks, and it checks that the names are set, never the values.

## 2. Fill in algo/data/accounts.json

Type it by hand from your own dashboards. Nothing is fetched. The file already holds example accounts with `enabled` false. For each real account set:

* `name`, `type` (`topstep_combine`, `topstep_xfa`, `alpaca_paper`, `alpaca_live`, `ibkr`), `balance`, `loss_room` (dollars left before the account fails)
* `status`: `planned` (not bought yet), `combine`, `active` (an Express or live account in use), `passed`, `failed`, `closed`
* Topstep: `size` ("50K"), optional `high_water`, `trailing_floor`, `daily_loss_limit`, `risk_per_trade` (it can only lower the default 15 percent of the trailing drawdown, $300 on a 50K)
* A Topstep Live Funded account: keep `type` as `topstep_xfa` and add `"fleet_type": "TOPSTEP_LIVE"`. Those are always manual tickets.
* optional `strategies`: a list of rule names to run on that account. Left out means the default routing.
* during a trading day you can type `day_pnl` and `day_losses` so the 50 percent daily stop and the two loss rule can be checked
* leave `enabled` false until step 6.

Start with exactly one Topstep 50K combine plus the Alpaca paper account. The plan will say "Buy combine 1 on Topstep" and give the fee. That first combine is your own money.

## 3. Record payouts, fees and failures

Only these commands write records. They touch no broker.

```
python3 -m algo.fleet record-payout ACCOUNT AMOUNT YYYY-MM-DD
python3 -m algo.fleet record-fee ACCOUNT AMOUNT YYYY-MM-DD          add --own when it came from your own money, not the fee fund
python3 -m algo.fleet record-fail ACCOUNT YYYY-MM-DD
python3 -m algo.fleet record-deposit ACCOUNT AMOUNT YYYY-MM-DD      money you moved into the Alpaca account
```

Each payout is split by algo/data/capital_policy.json: 40 percent reserve (to $3,000), 20 percent combine fee fund, 25 percent Alpaca core, 15 percent Alpaca tilts. The next combine is bought only when the fee fund covers the fee plus one spare attempt, fewer than 5 Express accounts are active, the desk drawdown governor is at 1.0, and fewer than 2 accounts failed in the last 30 days. Set the real combine fee in capital_policy.json (`combine_fee_unit_usd`, now a $100 placeholder) or in algo/data/fleet_policy.json (`expansion.combine_fee_usd`).

Rule of thumb: record the fee the day you pay it and the payout the day it lands. FLEET.md then shows the fee fund, the reserve and the deposit still owed to Alpaca.

## 4. What the fleet does on its own

* Topstep accounts run only rules that are PAPER or better and Topstep legal (intraday, flat by 15:55 ET). Today that is NOISE_NQ. NOISE_STOP05 is shadow only until it reaches PAPER.
* Size is in MNQ: risk per trade 15 percent of the trailing drawdown, capped at 2 contracts, with an internal daily stop at half the daily loss limit and no more trading that day after 2 losses.
* The Alpaca account runs the risk parity daily book (r27 method P2), weights recomputed each month from algo/data/book_true_series.parquet.
* Alpaca symbols outside algo/guard.py's allow list (for example IWM and TLT) can only ever be manual tickets. The guard is yours to change, not the fleet's.

## 5. The tickets

Each close writes algo/data/tickets/YYYY-MM-DD.jsonl and desk/TICKETS.md with symbol, side, size, entry rule, stop, exit rule and account. Place a ticket by hand only if it says LIVE ELIGIBLE and you have decided to trade that account. Lines marked PREVIEW or SHADOW are records, not instructions. Topstep tickets for NOISE_NQ are conditional: the side depends on the signal during the session.

## 6. Going live: only you do these, in this order

1. Topstep: send the questions in desk/TOPSTEP-QUESTIONS-20261002.md and get the answer in writing. Topstep prohibits API orders from a VPS, VPN or remote server, and ProjectX cannot trade Live Funded accounts. Your Mac mini is reached by Chrome Remote Desktop, so the answer matters. Until then, Topstep stays manual tickets. Setting `topstep.local_only` to true in algo/data/fleet_policy.json says the software runs on your own personal device, so do that only when it is true and confirmed.
2. Put the keys in `~/.zshenv` (step 1).
3. Rule gate: when PROOF.md shows enough forward trades and the ladder reaches SMALL_LIVE eligibility, add the rule name to `small_live` in algo/data/ladder_human.json. `full` comes later. Without this entry a rule is shadow for every account. The ladder must agree too, and a PROOF.md kill flag blocks it.
4. Set `"enabled": true` on the one account you choose, in accounts.json. Do one account first.
5. Create the file algo/ARMED yourself (for example `touch algo/ARMED`). Only a person does this.

Even with all five done, the adapters in this repository are stubs that refuse every real transport, and guard.py limits still apply. Going live will also need a reviewed change that implements the send code. That is not part of this build.

## 7. The kill switch

Create the file `algo/KILL` (`touch algo/KILL`). While it exists nothing is ever sent, whatever else is set. Remove it yourself when you are ready. The fleet code never creates or removes ARMED, KILL or ladder_human.json.

## 8. Load the scheduler so it survives a restart

HANDOFF records the blackbox scheduler as loaded since 11 Oct 2026. Check first with `launchctl print gui/$(id -u)/com.rajiv.blackbox`. If it is not loaded, three lines:

```
cp /Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/desk/ops/com.rajiv.blackbox.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.rajiv.blackbox.plist
launchctl enable gui/$(id -u)/com.rajiv.blackbox
```

To unload: `launchctl bootout gui/$(id -u)/com.rajiv.blackbox`.

## 9. Every day

* Read desk/FLEET.md and desk/TICKETS.md after the 21:25 close.
* Run `python3 -m algo.fleet status` for the one screen version.
* If desk/HEALTH.md says a fleet or ticket run failed, the pages may be stale. Planning and risk are not affected.
* Look at desk/FLEET_SIM.md (`python3 -m algo.fleet simulate`) for what the structure costs when the edge is half or zero. Plan with those cases.
