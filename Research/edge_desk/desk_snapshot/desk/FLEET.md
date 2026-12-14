# Fleet

Written 2026-12-09 21:25 UK by python3 -m algo.fleet plan. Plan for the trading day 2026-12-10. SHADOW ONLY: this page plans and records, it never sends anything, never touches a broker and never reads a key.

Switches now: NOT ARMED; no KILL file; Topstep local_only is false. Rules that may trade real money: none.

The edges have about 30 forward trades, so shadow is the default. A rule goes live only when Rajiv sets it in ladder_human.json and the forward proof gate in PROOF.md agrees.

## What you must do

1. Buy combine 1 (50K) on Topstep: $100. This one is your own money, the fee fund starts empty. Then set its status to combine in algo/data/accounts.json and run: python3 -m algo.fleet record-fee topstep_combine_1 100 2026-12-09 --own
2. Nothing can go live yet: no rule is set to SMALL_LIVE or FULL in algo/data/ladder_human.json and proven by the ladder. Everything stays shadow. This is correct while the edges have about 30 forward trades.

## Next expansion step

Action: START. Buy combine 1 (50K) on Topstep: $100. This one is your own money, the fee fund starts empty.

* active Express accounts 0, combines in progress 0, cap 5, free slots 5
* fee fund $0, a purchase needs $200 (one $100 fee plus the spare attempt)
* recent failures none
* desk drawdown governor x1.00

## Accounts

| account | type | size | status | enabled | balance | loss room | floor | payouts | fees paid |
|---|---|---|---|---|---|---|---|---|---|
| topstep_combine_1 | TOPSTEP_COMBINE | 50K | planned | no | $50,000 | $2,000 | n/a | $0 | $0 |
| topstep_xfa_1 | TOPSTEP_XFA | 50K | planned | no | $50,000 | $2,000 | n/a | $0 | $0 |
| alpaca_paper_1 | ALPACA (paper) |  | planned | no | $100,000 | $25,000 | n/a | $0 | $0 |
| alpaca_live_1 | ALPACA (live) |  | planned | no | $0 | $0 | n/a | $0 | $0 |
| ibkr_1 | IBKR |  | planned | no | $0 | $0 | n/a | $0 | $0 |

## Money buckets

Payouts recorded $0. Split from capital_policy.json (reserve, combine fees, Alpaca core, Alpaca tilts).

| bucket | balance | note |
|---|---|---|
| reserve | $0 | target $3,000, kept as cash |
| combine fee fund | $0 | in $0, spent $0; fees from your own money $0 |
| Alpaca core | $0 | runs the risk parity daily book |
| Alpaca tilts | $0 | tracked apart, but in this version funds the same book |
| still to deposit into Alpaca | $0 | allocated $0, deposits recorded $0 |
| net cash so far | $0 | payouts minus every fee recorded |

## Live eligibility gate, per rule

| rule | ladder stage | forward evidence | live? | why not |
|---|---|---|---|---|
| NOISE_NQ | PAPER | 0 forward trades, about 548 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| NOISE_STOP05 | WATCH | 42 forward trades, about 816 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is WATCH, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| IBS_MULTI | PAPER | 20 forward trades, about 74 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| IBS_QQQ | PAPER | 6 forward trades, about 276 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| TURN_OF_MONTH | PAPER | 2 forward trades, about 75 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| BTC_TREND | PAPER | 26 forward trades, about 91 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| SPY_NEG_GAMMA_5D | TESTED | no forward trades on record | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is TESTED, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| SPY_OVERNIGHT_DIP | PAPER | 0 forward trades, about 434 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| IWM_OVERNIGHT_DIP | PAPER | 0 forward trades, about 502 needed for t = 2 | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| monday_rebound_qqq | TESTED | no forward trades on record | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is TESTED, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| GLD_DONCHIAN55 | TESTED | no forward trades on record | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is TESTED, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| OVERNIGHT_QQQ | TESTED | no forward trades on record | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is TESTED, not SMALL_LIVE or FULL (the forward proof gate has not passed) |
| tlt_monthend_lastday | TESTED | no forward trades on record | SHADOW | not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is TESTED, not SMALL_LIVE or FULL (the forward proof gate has not passed) |

## Alpaca risk parity book, 2026-12

Source: recomputed from book_true_series.parquet: 756 days, shrink 0.4. As of 2026-12-01.

| rule | weight |
|---|---|
| tlt_monthend_lastday | 24.5% |
| monday_rebound_qqq | 18.4% |
| TURN_OF_MONTH | 11.5% |
| SPY_OVERNIGHT_DIP | 11.1% |
| IBS_MULTI | 9.4% |
| IWM_OVERNIGHT_DIP | 6.9% |
| GLD_DONCHIAN55 | 5.3% |
| IBS_QQQ | 4.0% |
| SPY_NEG_GAMMA_5D | 3.8% |
| OVERNIGHT_QQQ | 3.4% |
| BTC_TREND | 1.8% |

## What each account would do on 2026-12-10

### topstep_combine_1 (TOPSTEP_COMBINE, planned, shadow)

* [shadow] NOISE_NQ: 1 MNQ, per rule signal in session (long above the upper band, short below the lower band). Stop 107.75 point protective stop placed when the rule fires, plus the rule exit. Exit: flat by 15:55 ET at the latest (the rule exit).
* [SHADOW ONLY RULE] NOISE_STOP05: 1 MNQ, per rule signal in session (long above the upper band, short below the lower band). Stop 107.75 point protective stop placed when the rule fires, plus the rule exit. Exit: stop at 0.5 band width checked every minute, otherwise flat by 15:55 ET.

### topstep_xfa_1 (TOPSTEP_XFA, planned, shadow)

* [shadow] NOISE_NQ: 1 MNQ, per rule signal in session (long above the upper band, short below the lower band). Stop 107.75 point protective stop placed when the rule fires, plus the rule exit. Exit: flat by 15:55 ET at the latest (the rule exit).
* [SHADOW ONLY RULE] NOISE_STOP05: 1 MNQ, per rule signal in session (long above the upper band, short below the lower band). Stop 107.75 point protective stop placed when the rule fires, plus the rule exit. Exit: stop at 0.5 band width checked every minute, otherwise flat by 15:55 ET.

### alpaca_paper_1 (ALPACA, planned, shadow)

* no trade planned: account not started yet (status planned): the trades below are a preview of what it would do
* IBS_MULTI (PAPER, TRADE): weight 9.4%, up to $9,407 when on; no signal for the next session
* IBS_QQQ (PAPER, TRADE): weight 4.0%, up to $4,020 when on; no signal for the next session
* TURN_OF_MONTH (PAPER, TRADE): weight 11.5%, up to $11,460 when on; no signal for the next session
* BTC_TREND (PAPER, TRADE): weight 1.8%, up to $1,825 when on; no signal for the next session
* SPY_NEG_GAMMA_5D (TESTED, SHADOW_ONLY): weight 3.8%, up to $3,769 when on; no signal for the next session
* SPY_OVERNIGHT_DIP (PAPER, TRADE): weight 11.1%, up to $11,085 when on; no signal for the next session
* IWM_OVERNIGHT_DIP (PAPER, TRADE): weight 6.9%, up to $6,851 when on; no signal for the next session
* monday_rebound_qqq (TESTED, SHADOW_ONLY): weight 18.4%, up to $18,410 when on; no signal feed for this rule yet, so no trade can be planned
* GLD_DONCHIAN55 (TESTED, SHADOW_ONLY): weight 5.3%, up to $5,335 when on; no signal feed for this rule yet, so no trade can be planned
* OVERNIGHT_QQQ (TESTED, SHADOW_ONLY): weight 3.4%, up to $3,361 when on; no signal feed for this rule yet, so no trade can be planned
* tlt_monthend_lastday (TESTED, SHADOW_ONLY): weight 24.5%, up to $24,476 when on; no signal feed for this rule yet, so no trade can be planned

### alpaca_live_1 (ALPACA, planned, shadow)

* note: Alpaca live: no live adapter exists, so this account is manual tickets only
* no trade planned: account not started yet (status planned): the trades below are a preview of what it would do
* IBS_MULTI (PAPER, TRADE): no balance typed, so nothing is sized
* IBS_QQQ (PAPER, TRADE): no balance typed, so nothing is sized
* TURN_OF_MONTH (PAPER, TRADE): no balance typed, so nothing is sized
* BTC_TREND (PAPER, TRADE): no balance typed, so nothing is sized
* SPY_NEG_GAMMA_5D (TESTED, SHADOW_ONLY): no balance typed, so nothing is sized
* SPY_OVERNIGHT_DIP (PAPER, TRADE): no balance typed, so nothing is sized
* IWM_OVERNIGHT_DIP (PAPER, TRADE): no balance typed, so nothing is sized
* monday_rebound_qqq (TESTED, SHADOW_ONLY): no balance typed, so nothing is sized
* GLD_DONCHIAN55 (TESTED, SHADOW_ONLY): no balance typed, so nothing is sized
* OVERNIGHT_QQQ (TESTED, SHADOW_ONLY): no balance typed, so nothing is sized
* tlt_monthend_lastday (TESTED, SHADOW_ONLY): no balance typed, so nothing is sized

### ibkr_1 (IBKR, planned, shadow)

* no trade planned: account not started yet (status planned): the trades below are a preview of what it would do

## Every blocked reason

* topstep_combine_1: account not started yet (status planned): the trades below are a preview of what it would do
* topstep_combine_1: enabled is false: shadow only for this account
* topstep_xfa_1: account not started yet (status planned): the trades below are a preview of what it would do
* topstep_xfa_1: enabled is false: shadow only for this account
* alpaca_paper_1: account not started yet (status planned): the trades below are a preview of what it would do
* alpaca_paper_1: enabled is false: shadow only for this account
* alpaca_live_1: account not started yet (status planned): the trades below are a preview of what it would do
* alpaca_live_1: enabled is false: shadow only for this account
* alpaca_live_1: balance is 0 in accounts.json: type the account equity so positions can be sized
* ibkr_1: account not started yet (status planned): the trades below are a preview of what it would do
* ibkr_1: enabled is false: shadow only for this account
* ibkr_1: IBKR has no default routing: type strategies in accounts.json to assign rules
* shadow for every account, NOISE_NQ, IBS_MULTI, IBS_QQQ, TURN_OF_MONTH, BTC_TREND, SPY_OVERNIGHT_DIP, IWM_OVERNIGHT_DIP: not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed)
* shadow for every account, NOISE_STOP05: not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is WATCH, not SMALL_LIVE or FULL (the forward proof gate has not passed)
* shadow for every account, SPY_NEG_GAMMA_5D, monday_rebound_qqq, GLD_DONCHIAN55, OVERNIGHT_QQQ, tlt_monthend_lastday: not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); ladder stage is TESTED, not SMALL_LIVE or FULL (the forward proof gate has not passed)

