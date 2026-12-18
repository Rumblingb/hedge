# Capital and payout plan (DRAFT for Rajiv to review)

Written Tue 01 Dec 2026 10:17 UK by python3 -m algo.capital write. Nothing here moves money or changes a size by itself. Every number comes from algo/data/capital_policy.json, so changing that file changes this page on the next monthly run.

## What this plan is for

The only purpose is to grow the strategies over time and take profit. That means three things: bank part of every payout so a bad stretch cannot force us out, keep paying for new combine attempts so the prop sleeve keeps getting chances, and put the rest into the Alpaca account in two parts, a core and tilts. Sizes grow slowly, one step at a time, only on proof, and shrink fast when things go wrong.

## The rules

1. Payouts are typed by Rajiv into algo/data/payouts.csv, one line each (date, account, kind, amount, currency, note). The system never works out a payout from a balance, a journal or a broker, and ignores any line it cannot read.
2. A recorded payout is split: reserve 40%, new combine fees 20%, Alpaca core 25%, Alpaca tilts 15%. A recorded equity milestone (kind milestone) uses its own split: reserve 25%, new combine fees 0%, Alpaca core 50%, Alpaca tilts 25%.
3. The reserve fills first, up to $3,000. Once it is full, the reserve share goes to the Alpaca core. The core means always long equal risk QQQ, SPY, GLD and BTC. The tilts are the rule sleeves (BTC trend, Monday QQQ, IBS QQQ, GLD Donchian) at half size.
4. Combine fees are counted in units of $100 (placeholder, set it from your Topstep invoices). The fee share of each payout says how many new attempts it pays for.
5. A size step is +0.25 of the base size, never more than one step in 1 month, never above x2. A step needs every gate open: the evidence ladder (an edge at SMALL_LIVE or FULL with forward status FORWARD_SUPPORTED), at least 30 forward settled trades, at least 60 forward sessions, drawdown no more than 5%, the drawdown governor at 1.0, no hard risk limit breached, and no loss streak.
6. Never increase risk after a loss streak. A streak is 5 losing sessions in a row or 4 forward trades in a row. After a streak ends, no growth for 20 sessions.
7. Cuts are quick. The drawdown governor already scales exposure down from a 10% drawdown. If the shadow drawdown reaches 15% the size dial goes straight back to base size x1.
8. A person decides everything that touches live money: arming, promotion to small live, moving payouts between accounts. This page is advice and a record, not an instruction to any program.

## Payouts recorded

No payout or milestone has been recorded yet. Nothing is allocated. Rajiv adds a line to algo/data/payouts.csv when one happens.

## Size dial

Size multiplier now x1 (base x1, maximum x2). Growth is NOT allowed.
* only 41 shadow sessions of forward data, 60 needed
* only 5 sessions since the last loss streak, 20 needed
* no edge is at SMALL_LIVE/FULL with evidence FORWARD_SUPPORTED (growth in live size needs Rajiv's promotion and forward proof)

## Projected path, with honest ranges

Start: $100,680 (shadow book equity (no Alpaca balance entered)). No payouts are assumed unless assumed_monthly_add_usd is set in the policy (now $0 a month). Numbers are the equity multiple of the start, from a block bootstrap of daily returns, 4000 paths.
Replay is in sample and a bull run, so it is the optimistic end. The haircut line cuts the average daily return in half. Forward appears only when there are enough forward sessions. Replay and forward are never mixed.

### shadow_book

* replay window 2743 sessions, mean 5.4 bp a day
* replay, 1 year: middle 1.14x, 25 to 75 percent 1.08x to 1.20x, 5 to 95 percent 0.99x to 1.31x, chance of ending below start 6%, chance of a 20% drawdown on the way 0%
* replay, 3 years: middle 1.48x, 25 to 75 percent 1.34x to 1.63x, 5 to 95 percent 1.17x to 1.87x, chance of ending below start 0%, chance of a 20% drawdown on the way 0%
* replay with the average return halved, 1 year: middle 1.07x, 25 to 75 percent 1.01x to 1.13x, 5 to 95 percent 0.93x to 1.22x, chance of ending below start 22%, chance of a 20% drawdown on the way 0%
* replay with the average return halved, 3 years: middle 1.21x, 25 to 75 percent 1.10x to 1.33x, 5 to 95 percent 0.96x to 1.53x, chance of ending below start 9%, chance of a 20% drawdown on the way 4%
* forward: 41 sessions of forward data, 60 needed before a range is shown, so no forward range yet

### ai_core_tilts

* replay window 1500 sessions, mean 4.7 bp a day
* replay, 1 year: middle 1.13x, 25 to 75 percent 1.07x to 1.19x, 5 to 95 percent 0.98x to 1.28x, chance of ending below start 7%, chance of a 20% drawdown on the way 0%
* replay, 3 years: middle 1.43x, 25 to 75 percent 1.29x to 1.57x, 5 to 95 percent 1.12x to 1.79x, chance of ending below start 1%, chance of a 20% drawdown on the way 0%
* replay with the average return halved, 1 year: middle 1.06x, 25 to 75 percent 1.01x to 1.12x, 5 to 95 percent 0.92x to 1.21x, chance of ending below start 23%, chance of a 20% drawdown on the way 0%
* replay with the average return halved, 3 years: middle 1.19x, 25 to 75 percent 1.08x to 1.31x, 5 to 95 percent 0.94x to 1.50x, chance of ending below start 11%, chance of a 20% drawdown on the way 4%
* forward: 0 sessions of forward data, 60 needed before a range is shown, so no forward range yet

The prop sleeve is not projected here: its path depends on passing combines, and we have no forward combine results yet.

Paper and shadow only. Nothing here sends an order.
