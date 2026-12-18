# Swarm goals

Each goal has checkpoints you can measure and kill criteria. Numbers come from the L1 starting portfolio (`Research/edge_desk/r41_swarm/L1_portfolio/STARTING_PORTFOLIO.md`). Topstep rules must be checked with Topstep before relying on them.

## G1. Pass the prop combine with N2 plus signal c

Size: 1 MNQ each, manual execution, flat by 15:55 ET (20:55 UK).

Checkpoints
* Day 10: at least 8 of 10 sessions with the rules followed exactly (journal has an intent and an outcome for each).
* Day 20: net P&L positive and the trailing loss line never closer than $750.
* Pass: profit target reached with no breach. Median expectation about 30 to 49 days.

Kill criteria
* Trailing loss line within $750 at any time: flat for the day.
* Second combine reset inside 12 months: stop and review sizing and entry filters.
* N2 or signal c 60 trade mean below its alert line twice in 90 days: stop that sleeve on the prop account until reviewed.

## G2. First payouts

Checkpoints
* Five winning days of $200 or more (assumed rule, verify), then request the first payout.
* First payout inside 60 days of the funded start. Take profit out; do not grow size.

Kill criteria
* No payout after 90 days funded and the account is below its starting balance: pause and review.
* Scale rule: no increase above 1 MNQ until the p95 three month drawdown per MNQ at the 250 day vol is under $1,500. The runner prints the current estimate.

## G3. Fund the broker book

Start with shadow records, then paper, then small real money.

Checkpoints
* Weeks 1 to 4: shadow targets logged every day, no gaps.
* Month 3: IBS basket and BTC 50 forward P&L within 2 standard errors of the research expectation.
* 13 June 2027: first formal go or no go. Needs 6 months of shadow or paper with whole book Sharpe above 0.5 and no sleeve past its kill line.
* Then start at one quarter size and move to full size after a second clean quarter.

Kill criteria
* Book drawdown 10%: review. 15%: halve all sleeves (a manual instruction, never automatic). 25%: all flat and a full review.
* BTC trend loses 15% of its own notional in a quarter: stop and review.
* Any sleeve with a rolling 12 month loss and a health alert: half size, drop it if still negative at the next quarter.

## G4. Promote WATCH sleeves after forward evidence

Sleeves: SPY 200, GTAA10, PEAD gap long 20 day, 0DTE condor, month end.

Promotion criteria, all required
* At least 6 months of forward paper (12 months for GTAA10 and month end, which trade rarely), logged in the journal.
* Forward mean P&L positive and within 2 standard errors of expectation.
* Correlation with the existing book below 0.5 over the forward period.
* Costs measured on real quotes (condor needs real bid and ask snapshots first; PEAD needs a working earnings feed).
* Adds Sharpe to the book in a walk forward test, not only on its own.

Demotion: forward mean below expectation minus 2 standard errors, or Sharpe below 0 after 12 months, goes to DEAD.

## G5. Compound

Checkpoints
* Quarterly: correlation matrix (full sample and SPY below its 200 day). If the average pair is above 0.3, or N2 against signal c above 0.7, treat the futures block as one risk and cut both by a third.
* 1 January each year: refit ERC risk shares. Move weights at most one third of the gap.
* Monthly: resize broker notional to the 13.5% vol target.
* Reinvest payouts and broker gains by rule, not by feel: add size only when the drawdown is under 5% and the scale rule allows it.

Kill criteria
* Realised correlation between the equity block and N2 or signal c above 0.5 for a quarter: the diversification claim has failed, review the mix.
* Whole book Sharpe below 0 after 12 months of forward evidence: stop and rebuild from the research.

## Round 49 notes

* No Sharpe 3 was found. Across nine research lanes no leg or sizing idea reached a stable 3, and none reached 2 after costs on its own.
* The best honest book is about 2.1 in the holdout (W3A, vol targeted NQ legs plus the event sleeve) and about 1.7 after a 30 percent haircut on every leg. Plan for 1.3 to 1.7 live.
* New in the package: a 20 day vol target multiplier (0.5x to 2x, lagged one day) on N2 and signal c, shown in the daily brief with the resulting MNQ size, floored at 1 and capped by the registry. It mainly cuts drawdown and the worst day. It does not add a significant Sharpe gain.
* New in `signals/events.py`, all WATCH_PAPER at minimum size: NFP_FADE15, OPEX_MONDAY_LONG and PRE_FOMC_DRIFT. Dates come from `ref/nfp_dates.csv` (ends 2026-07-02, so refresh it), `ref/fomc_dates.csv`, and the third Friday rule.
* Copies of the round 49 reports and specs are in `Research/edge_desk/r49_overnight/<lane>/`.
