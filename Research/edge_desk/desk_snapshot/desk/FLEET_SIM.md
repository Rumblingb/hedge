# Fleet simulation, 24 months

Written 2026-10-27 12:29 UK by python3 -m algo.fleet simulate. Research only, shadow, nothing here sends an order. 300 bootstrap paths per case, seed 7.

## Headline

* backtest edge: accounts reached (most alive at once) median 5, best tenth 5; net cash at 24 months median $5,017 (10th to 90th percentile $457 to $36,257); chance net cash is above zero 94%.
* half edge: accounts reached (most alive at once) median 2, best tenth 5; net cash at 24 months median $999 (10th to 90th percentile -$400 to $10,373); chance net cash is above zero 70%.
* zero edge: accounts reached (most alive at once) median 1, best tenth 5; net cash at 24 months median -$400 (10th to 90th percentile -$400 to $2,320); chance net cash is above zero 35%.

## Assumptions, stated plainly

* Strategy: NOISE_NQ on MNQ. Source: NOISE_NQ daily series in book_true_series.parquet, 1143 sessions from 2022-01-03 to 2026-07-24 (the 2022 to 2026 window, as the earlier r20 payout studies used). Returns are on a 1x NQ notional per day, scaled to one MNQ at the latest NQ close 29,439.5 (MNQ is $2 a point): about $25.6 a day on average in the backtest case.
* Sizing from the fleet rules: risk per trade 15 percent of the $2,000 trailing drawdown ($300), a 118 point sizing stop (0.4 percent of price), so 1 MNQ at about $236 risk. Losing days are cut at the internal daily stop of $500 (half the $1,000 daily loss limit). That cut is optimistic: it assumes the stop fills exactly, and a daily series cannot show an intraday gap through it.
* Topstep 50K mechanics as in mf/topstep.py (help.topstep.com, 24 Sept 2026): combine target $3,000 with a $2,000 trailing drawdown and the 55 percent best day rule, Express standard path with 5 winning days of $150 or more, payout up to half the balance and $4,000, a buffer of $1,000, 90 percent to the trader, one payout then no trading until next week. No activation fee is charged for Express. Payout terms for this exact account are unconfirmed.
* Fee: $100 a combine (the placeholder in capital_policy.json). The earlier research range was $49 to $165.
* Fleet policy: start with 1 combine bought with own money on day 1. Each payout is split 40/20/25/15 (reserve to $3,000, fee fund, Alpaca core, Alpaca tilts). A new combine is bought only when the fee fund covers the fee plus one spare attempt, fewer than 5 Express accounts are active (a combine in progress counts) and expansion is not paused. Pause: 2 accounts fail within 30 days. The desk drawdown governor is held at 1.0 here.
* If every account has failed and the fee fund cannot pay, up to 3 combines are bought with own money (counted in fees), unless the pause rule is on.
* All accounts trade the same days with the same rule, so a bad run fails them together. The real fleet would be no better diversified.
* Net cash is payouts received minus every fee. The Alpaca core and tilts are money moved into the Alpaca account from payouts, not spent, and no return on them is counted. Taxes, data fees and the API fee are not counted.
* The edge is a backtest. About 30 forward trades exist. The half and zero edge cases are the ones to plan with until forward proof builds up.

## backtest edge

Medians across paths, each column on its own, so the columns need not add up. Accounts alive means combines plus Express accounts not failed.

| month | accounts alive | Express active | combines running | payouts so far | fees so far | net cash | reserve | fee fund |
|---|---|---|---|---|---|---|---|---|
| 3 | 1.0 | 0.0 | 1.0 | $0 | $100 | -$100 | $0 | $0 |
| 6 | 1.0 | 1.0 | 1.0 | $0 | $200 | -$100 | $0 | $0 |
| 9 | 1.0 | 1.0 | 1.0 | $520 | $200 | $326 | $208 | $103 |
| 12 | 1.0 | 1.0 | 1.0 | $1,348 | $300 | $1,071 | $539 | $134 |
| 15 | 2.0 | 1.0 | 1.0 | $2,455 | $500 | $1,877 | $982 | $168 |
| 18 | 3.0 | 1.0 | 1.0 | $3,636 | $600 | $2,891 | $1,454 | $193 |
| 21 | 4.0 | 1.0 | 1.0 | $4,490 | $600 | $3,707 | $1,796 | $234 |
| 24 | 5.0 | 1.0 | 1.0 | $6,117 | $700 | $5,017 | $2,447 | $475 |

* payouts per path: median 7, 90th percentile 32; paths with no payout at all 3%
* combines bought: median 7; accounts failed: median 4; expansion paused at least once in 60% of paths
* first payout: median day 149 of trading; fees paid median $700; payouts received median $6,117
* at the end: reserve median $2,447, moved to Alpaca (core plus tilts) median $2,447

## half edge

Medians across paths, each column on its own, so the columns need not add up. Accounts alive means combines plus Express accounts not failed.

| month | accounts alive | Express active | combines running | payouts so far | fees so far | net cash | reserve | fee fund |
|---|---|---|---|---|---|---|---|---|
| 3 | 1.0 | 0.0 | 1.0 | $0 | $100 | -$100 | $0 | $0 |
| 6 | 1.0 | 0.0 | 1.0 | $0 | $200 | -$100 | $0 | $0 |
| 9 | 1.0 | 0.0 | 1.0 | $0 | $200 | -$172 | $0 | $0 |
| 12 | 1.0 | 0.0 | 1.0 | $208 | $300 | -$98 | $83 | $42 |
| 15 | 1.0 | 0.0 | 1.0 | $742 | $400 | $413 | $297 | $107 |
| 18 | 1.0 | 0.0 | 1.0 | $1,041 | $400 | $656 | $416 | $117 |
| 21 | 1.0 | 0.0 | 1.0 | $1,290 | $400 | $885 | $516 | $134 |
| 24 | 1.0 | 0.0 | 0.0 | $1,538 | $500 | $999 | $615 | $136 |

* payouts per path: median 3, 90th percentile 13; paths with no payout at all 23%
* combines bought: median 5; accounts failed: median 4; expansion paused at least once in 43% of paths
* first payout: median day 182 of trading; fees paid median $500; payouts received median $1,538
* at the end: reserve median $615, moved to Alpaca (core plus tilts) median $615

## zero edge

Medians across paths, each column on its own, so the columns need not add up. Accounts alive means combines plus Express accounts not failed.

| month | accounts alive | Express active | combines running | payouts so far | fees so far | net cash | reserve | fee fund |
|---|---|---|---|---|---|---|---|---|
| 3 | 1.0 | 0.0 | 1.0 | $0 | $100 | -$100 | $0 | $0 |
| 6 | 1.0 | 0.0 | 1.0 | $0 | $200 | -$200 | $0 | $0 |
| 9 | 1.0 | 0.0 | 1.0 | $0 | $300 | -$300 | $0 | $0 |
| 12 | 1.0 | 0.0 | 1.0 | $0 | $400 | -$300 | $0 | $0 |
| 15 | 1.0 | 0.0 | 1.0 | $0 | $400 | -$300 | $0 | $0 |
| 18 | 1.0 | 0.0 | 0.0 | $0 | $400 | -$300 | $0 | $0 |
| 21 | 0.0 | 0.0 | 0.0 | $0 | $400 | -$350 | $0 | $0 |
| 24 | 0.0 | 0.0 | 0.0 | $0 | $400 | -$400 | $0 | $0 |

* payouts per path: median 0, 90th percentile 4; paths with no payout at all 57%
* combines bought: median 4; accounts failed: median 4; expansion paused at least once in 28% of paths
* first payout: median day 196 of trading; fees paid median $400; payouts received median $0
* at the end: reserve median $0, moved to Alpaca (core plus tilts) median $0

## Honest reading

Read the half edge and zero edge cases first. Zero edge shows what the structure costs when the strategy has nothing: the fleet pays fees and rarely gets a payout. The backtest case is an upper bound because the edge was found on the same history and the daily stop is assumed to fill perfectly. Nothing here is a forecast.

