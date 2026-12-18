# Starting portfolio (paper, from lane L1, 13 Dec 2026)
Pre-registered spec sha256 a6bb92fe4557ed490c02256ab5dea72db569d196b44455e4bf1af14c9deb5e2a. Machine readable copy: portfolio_spec.json.
Nothing here places orders. Start on paper and move to real money only after the review dates below.

## 1. Allocation method
Equal risk contribution (ERC), refit once a year on 1 January. Chosen over max Sharpe because the gap is 0.04 Sharpe, turnover is 2% a year, and it has no optimiser to overfit. Do not run Kelly.
Risk share of the whole book (fitted on 2016-07 to 2026-12):
| sleeve | account | risk share |
|---|---|---|
| N2 (NQ) | Prop | 13.7% |
| Signal c ex FOMC (NQ) | Prop | 13.6% |
| IBS equity basket | Broker | 9.6% |
| IBS SPY | Broker | 9.9% |
| BTC above 50 day MA | Broker | 14.6% |
| SPY above 200 day MA | Broker | 11.3% |
| SVXY when VIX below VIX3M | Broker | 12.1% |
| Month end drift fade | Broker | 15.2% |
IBS basket and IBS SPY correlate at 0.84. Treat them as one 19.5% equity IBS risk bucket. The equity block (IBS x2, MA200, SVXY) carries 43% of risk and is one factor in a crash. If you want to cut, cut IBS SPY and month end (Sharpe 0.25) first, not N2.

## 2. Prop account (Topstep 100K, futures, intraday only)
* Sleeves: N2 and signal c, FOMC days skipped for signal c (r38 news_days.csv), entry and exit rules as r36 and r38.
* Size: 1 MNQ per signal. This is the minimum, not the answer to the sizing question.
  * Pre-registered rule (last 60 day vol, capped at 2x history): p95 three month drawdown is $3,677 per MNQ, so zero MNQ fits inside $3,000.
  * On the last 250 day vol (1.59x history): $2,920, so 1 MNQ sits on the line. At history average vol: $1,821.
  * One year chance of hitting the $3,000 trailing loss: 19% at history vol, 59% at 250 day vol, 78% at the 60 day vol.
* Plan for at least one reset a year and budget the fee. Do not go above 1 MNQ for either sleeve until the p95 drawdown per MNQ at the current 250 day vol is under $1,500.
* Payout path at 1 MNQ (assumed rules, verify with Topstep before relying): median 30 to 49 days to first payout, mean net payout about $3,900 to $5,300 in year one, but only on the paths that survive. Payout assumption: 5 winning days of $200 or more, 50% of profit up to $5,000, 90% split.
* Prop daily rules: flat by 15:55 ET (20:55 UK), stop at the other side of the F5 range, no entries within $750 of the trailing loss line.

## 3. Broker account (Alpaca or IBKR, ETFs and BTC)
Per GBP 10,000 at a 13.5% vol target (band 12% to 15%). USD notionals use 1.27.
| sleeve | rule | risk weight | notional when on | GBP per 10k |
|---|---|---|---|---|
| IBS basket | long SPY QQQ IWM EFA EEM, equal weight, when IBS below 0.2 at close, exit above prior high or after 5 days | 13.8% | 0.29x | 2,950 |
| IBS SPY | same on SPY only | 14.3% | 0.27x | 2,730 |
| BTC 50 | long BTC when close above 50 day MA | 20.1% | 0.10x | 960 |
| SPY 200 | long SPY when close above 200 day MA | 14.9% | 0.29x | 2,910 |
| SVXY VIX | long SVXY when VIX below VIX3M | 15.6% | 0.11x | 1,050 |
| Month end | SPY, last 5 trading days of month, against the 60/40 SPY/IEF drift (r34 V1) | 21.3% | 0.63x | 6,250 |
* Peak gross about 1.7x capital. Needs a margin account (IBKR). On Alpaca cash this will not fit.
* These weights are the broker-only ERC refit. The combined book weights in section 1 are the target mix if both accounts were one pot.
* Expect: broker half Sharpe 0.9 to 1.3 walk forward (not 2.0), CAGR 11% to 19% at 13.5% vol, max drawdown 14% to 21%.
* The vol scale in this file comes from 2016 to 2026 fits. Re-measure realised vol monthly and resize to keep 13.5%.

## 4. Governor (changes to strategies), decided from the tests
Tested walk forward, none passed the "helps" rule on both slices. Therefore nothing here is automatic.
| rule | status | how used |
|---|---|---|
| (a) health: 60 trade P&L below expectation minus 2 SE | alert only | A trip means review within 5 trading days, not switch off. Thresholds per active day, 60 day mean: N2 below -$28.6, signal c below -$38.9, IBS basket below -0.14%, IBS SPY -0.21%, BTC -0.63%, SPY200 -0.16%, SVXY -0.47%, month end -0.23%. Back to normal when the 60 day mean is at or above the expectation (N2 $23.8, signal c $22.6, IBS basket 0.061%, IBS SPY 0.090%, BTC 0.404%, SPY200 0.052%, SVXY 0.115%, month end 0.034%). BTC and SPY200 tripped about 25% of days in the test, so expect false alarms there. |
| (b) drawdown scaling 10% half, 15% quarter, restore at new high | manual backstop for the broker book only | Cut at 15% book drawdown (halve). It cut max drawdown 21% to 16% but cost 21% of CAGR, so only use at 15%, not 10%. |
| (c) vol target on the book | off | Lost Sharpe on both slices. |
| (d) regime tilt halve IBS and SVXY below SPY 200 day MA | off | Neutral. It already lives inside the SPY 200 sleeve. |
| Prop | kill line | See section 6. |
Do not stack rules. All four together dropped Sharpe from 1.99 to 1.43.

## 5. Review schedule
* Weekly (Friday): sleeve P&L, health alerts, gross exposure, realised vol against target.
* Monthly: resize broker notional to the 13.5% target on the latest 60 day vol. Check prop 250 day vol and p95 drawdown per MNQ.
* Quarterly (end Mar, Jun, Sep, Dec): correlation matrix (full and SPY below 200 day). If the average pair above 0.3 or N2 vs signal c above 0.7, treat the futures block as one risk and cut both by a third.
* 1 January: refit ERC weights and expectations on all data. Weights may move at most one third of the gap, to limit turnover.
* 13 June 2027 (6 months): first formal go or no go on real money. Need 6 months paper with Sharpe above 0.5 on the whole book and no sleeve breaking its kill line.

## 6. Kill criteria
Prop:
* Trailing loss line within $750 at any time: flat for the day.
* Second combine reset inside 12 months: stop trading the prop account and review sizing and entry filters.
* N2 or signal c 60 trade mean below the alert line twice in 90 days: stop that sleeve on the prop account until reviewed.
* NQ 250 day daily sd of the book above 2x its 2016 to 2026 average ($524): size stays 1 MNQ and no adds.
Broker:
* Book drawdown 15%: halve all sleeves. 25%: all flat and a full review.
* Any sleeve with a rolling 12 month loss and a health alert: reduce to half size, drop it if the 12 month figure is still negative at the next quarter.
* Month end: drop after the first 12 months of live P&L unless the Sharpe is above 0.3.
* BTC and SVXY: hard stop if SVXY falls 25% in a month or BTC trend sleeve loses 15% of its own notional in a quarter, then review before restarting.
Whole book:
* Realised correlation between the equity block and N2 or signal c above 0.5 for a quarter: the main diversification claim has failed. Review the mix.

## 7. Expected range (honest)
Sharpe 1.0 to 1.6 (tests show 1.8 to 2.0, haircut about 40% for selection on the same history). CAGR at 15% vol 12% to 22%. Max drawdown 15% to 25% at 15% vol. Broker half on its own runs lower: Sharpe 0.9 to 1.3, drawdown 14% to 21%.
Biggest risks: NQ volatility regime for the prop half, a 2022 to 2026 equity bull market behind the equity block, and the prop trailing loss rule, which is tight against today's daily moves.
