# Blackbox status, Wed 09 Dec 2026 21:25 UK

Last phase run: close. NOT ARMED. Paper and shadow only: nothing here sends an order.

ALERT: 4 open. close 2026-12-08 failed health; preopen 2026-12-09 failed health; preopen 2026-12-09 failed health (see desk/BLACKBOX_ALERT.md)

## Phases this period

| phase | scheduled (UK) | this period | status | attempts | finished |
|---|---|---|---|---|---|
| preopen | 14:05 Mon to Fri | 2026-12-09 | failed | 2 | 2026-12-09T14:22 |
| dip | 20:50 Mon to Fri | 2026-12-09 | ok | 1 | 2026-12-09T20:50 |
| close | 21:25 daily | 2026-12-09 | failed | 1 | 2026-12-09T21:26 |
| weekly | 09:00 Saturday | 2026W50 | not yet | 0 |  |
| monthly | 10:00 day 1 | 2026-12 | ok | 2 | 2026-12-01T10:17 |

## Steps of this run

* ok       state: state as of 2026-09-28 (state_20260928.json); ladder seeded with 0 new edges
* ok       gamma: rows added {'SPY': 0, 'QQQ': 0}, last dates {'SPY': '2026-10-02', 'QQQ': '2026-10-02'}, 0.0000 GB pulled; QQQ: no usable gamma row (missing, invalid or stale; the automated LSEG pull needs LSEG_AUTOMATED_OK=1); SPY: no usable gamm
* ok       book_true: 20 sources through 2026-12-09, book scale 0.29, demoted now none (7 in all)
* ok       accounts: all hard limits hold; shadow open risk 0.11% of equity, governor x1.00; 0 account(s) enabled
* ok       genie: 2 fire (FUT_TREND, SHORT_VOL_GATE), 0 paper orders planned, 1 would trades journalled, 1 data warnings; full text living_genie_20261209.txt
* ok       fwdrules: registered: NQ_PDH_PDL_BREAK already on the ladder, GLD_DONCHIAN55 already on the ladder | GLD_DONCHIAN55: no signal at the 2026-12-09 close (flat); wrote 0; settled {'entries_filled': 0, 'round_trips': 0, 'waiting': 0, 'not_count
* ok       settle: imported 0 dip and 0 NQ rows; 0 after the fact rows relabelled reconstructed; settled 1, still open 21; intents priced 4, waiting 23
* ok       intraday: 3 new intraday paper rows, sessions 2026-12-07, 2026-12-08, 2026-12-09
* ok       btc_sunday: 0 new BTC_SUNDAY_REOPEN rows (weekends with a trade: 2026-11-29, 2026-12-06)
* ok       shadow: Shadow book Wed 09 Dec 2026: equity $101,225, today +$13 (+0.01%), month to date +$545 (+0.54%), since start +$1,225 (+1.22%), drawdown 0.00%, 0 open positions, gross 0% of equity; Alpaca not connected (no keys); flags: 0; report 
* ok       portfolio2: AI_CORE_TILTS: equity $92,342 (-7.66% since 2026-10-06), drawdown 7.66%, 12 forward sessions, 33 late; processed 2026-12-09; target written 1; ledger 13 lines
* ok       evidence: 44 rules (1 ALARM, 6 DEMOTED, 4 FORWARD_BUILDING, 10 FORWARD_EARLY, 1 FORWARD_UNCONFIRMED, 1 OFF, 20 REPLAY_ONLY, 1 UNVERIFIED); forward settled 326, reconstructed 356, replay rows 1161, open rows 23 (2 overdue); missing sessions 
* ok       ladder: 11 PAPER, 1 OFF, 14 WATCH, 18 TESTED; no stage changes; alarms: MOM_12_1
* ok       prereg: NFP events logged now 0, earnings events logged now 0, pending earnings reports 56; totals NFP_OPTION_ENTRY_v1 2 of 24, EARNINGS_WING_CHEAP_IV_v1 0 of 40
* ok       fleet: fleet plan written: START: Buy combine 1 (50K) on Topstep: $100. This one is your own money, the fee fund starts empty. Live rules: 0. 15 blocked reasons.
* ok       tickets: tickets written: 4 ticket(s) for 2026-12-10, 0 live eligible, all SHADOW
* FAILED   health: RuntimeError: HEALTH FAILED: 4 problems over 8 trading days. insider feed run of 2026-12-09T21:26 did not complete: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261208.idx; blackbox alert ope
* ok       status: wrote BLACKBOX_STATUS.md

## Health

HEALTH FAILED: 1 problems over 8 trading days. insider feed run of 2026-12-09T21:26 did not complete: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261208.idx
* insider feed run of 2026-12-09T21:26 did not complete: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261208.idx

## Total risk across accounts (hard limits)

* Shadow book 2026-12-09: equity $101,225, drawdown 0.00%, governor x1.00, scale 0.29, 0 open lots, gross 0.00x, open risk $0 (0.00% of equity, each lot at its rule's worst backtest day).
* Prop intents waiting (journal only, one micro each, risk is an estimate of one ATR): NOISE_STOP05 2026-12-10 about $0; NQ_ORB15_2R 2026-12-10 about $0
* No account is enabled in algo/data/accounts.json yet (a template Rajiv fills by hand). Only the shadow book and the prop intents are counted.

Hard limits: ALL HOLD.

## Shadow book next to the second shadow portfolio

* Current shadow book: equity $101,225 as of 2026-12-09, drawdown 0.00%, 0 open lots, 48 sessions
* AI_CORE_TILTS: equity $92,342 (-7.66% since 2026-10-06), drawdown 7.66%, 12 forward sessions, 33 late
* Both are simulations and both started within days of each other: no skill claim is possible yet. Details: desk/shadow, desk/PORTFOLIO2.md.

## Capital

* size dial x1, growth blocked (3 gates closed); 0 payouts recorded ($0)
* Plan and payout split: desk/CAPITAL_PLAN.md. Payouts are typed by Rajiv in algo/data/payouts.csv, never inferred.

## Evidence and intents

* Genie intents 218 (195 priced, 23 waiting); path intents waiting 4: BTC_SHOCK_FOLLOW_24H for 2026-12-08, BTC_SHOCK_FOLLOW_24H for 2026-12-09, NOISE_STOP05 for 2026-12-10, NQ_ORB15_2R for 2026-12-10
* Evidence receipt 2026-12-09: forward settled 326, reconstructed 356, replay rows 1161, open 23; flagged for review 11

How this runs: desk/BLACKBOX.md. Paper and shadow only. Nothing here sends an order.
