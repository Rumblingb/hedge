# Order tickets

Written 2026-12-09 21:25 UK by python3 -m algo.fleet_tickets for the trading day 2026-12-10. NOTHING HERE WAS SENT. These are tickets for you to place by hand, or previews. Every ticket is SHADOW until all the gates in algo/fleet_tickets.py hold (ARMED, no KILL, account enabled, rule set to SMALL_LIVE or FULL by you, keys in the environment, guard limits, and for Topstep local_only).

How to use a ticket by hand: place it only if its status line says LIVE ELIGIBLE and you have decided to trade that account. A line marked PREVIEW or SHADOW is a record of what the system would do, not an instruction.

## topstep_combine_1

| ticket | rule | symbol | side | size | entry rule | stop | exit rule | status |
|---|---|---|---|---|---|---|---|---|
| 8af22bbd774c | NOISE_NQ | MNQ | per rule signal in session (long above the upper band, short below the lower band) | 1 contract | NQ noise area breakout, checked every 30 minutes from 10:00 to 15:30 ET: long above the upper band, short below the lower band | 107.75 point protective stop placed when the rule fires, plus the rule exit | flat by 15:55 ET at the latest (the rule exit) | PREVIEW (account not started) |
| 700e416eef7e | NOISE_STOP05 | MNQ | per rule signal in session (long above the upper band, short below the lower band) | 1 contract | same as NOISE_NQ | 107.75 point protective stop placed when the rule fires, plus the rule exit | stop at 0.5 band width checked every minute, otherwise flat by 15:55 ET | PREVIEW (account not started) |

Why these tickets are not sent by the system (checked without the guard; the guard limits are checked at send time): algo/ARMED does not exist (only a person creates it); the account's enabled flag is false in accounts.json; the account has not started (status planned), so this is a preview; rule NOISE_NQ is shadow: not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); rule NOISE_NQ is shadow: ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed); keys missing from the environment: PROJECTX_USERNAME, PROJECTX_API_KEY, PROJECTX_ACCOUNT_ID; conditional intraday ticket (the side depends on the in session signal): manual only; Topstep local_only is false in fleet_policy.json: Topstep prohibits API orders from a VPS, VPN or remote server, so only manual tickets until Topstep confirms your setup in writing

## topstep_xfa_1

| ticket | rule | symbol | side | size | entry rule | stop | exit rule | status |
|---|---|---|---|---|---|---|---|---|
| 00848cff12f7 | NOISE_NQ | MNQ | per rule signal in session (long above the upper band, short below the lower band) | 1 contract | NQ noise area breakout, checked every 30 minutes from 10:00 to 15:30 ET: long above the upper band, short below the lower band | 107.75 point protective stop placed when the rule fires, plus the rule exit | flat by 15:55 ET at the latest (the rule exit) | PREVIEW (account not started) |
| 2c542ae77ce0 | NOISE_STOP05 | MNQ | per rule signal in session (long above the upper band, short below the lower band) | 1 contract | same as NOISE_NQ | 107.75 point protective stop placed when the rule fires, plus the rule exit | stop at 0.5 band width checked every minute, otherwise flat by 15:55 ET | PREVIEW (account not started) |

Why these tickets are not sent by the system (checked without the guard; the guard limits are checked at send time): algo/ARMED does not exist (only a person creates it); the account's enabled flag is false in accounts.json; the account has not started (status planned), so this is a preview; rule NOISE_NQ is shadow: not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that); rule NOISE_NQ is shadow: ladder stage is PAPER, not SMALL_LIVE or FULL (the forward proof gate has not passed); keys missing from the environment: PROJECTX_USERNAME, PROJECTX_API_KEY, PROJECTX_ACCOUNT_ID; conditional intraday ticket (the side depends on the in session signal): manual only; Topstep local_only is false in fleet_policy.json: Topstep prohibits API orders from a VPS, VPN or remote server, so only manual tickets until Topstep confirms your setup in writing

