# Evidence protocol

Every test follows this. The skeptic agent checks every item before a verdict.

## Before running
1. Pre register in the journal: hypothesis, who is on the other side and why they pay us,
   exact entry and exit rule, data and dates, costs, the pass bar. Do not change these after
   seeing results. If you must, say so and treat the result as exploratory.
2. Decide the split now: design half and holdout half (or 2 time halves). Tune only on design.

## Costs (defaults, use worse if in doubt)
- NQ: 1.11 points and $1.22 per side per contract, plus test at +2 and +4 ticks.
- ES: 1 tick plus commission per side. Metals and oil: 1 to 2 ticks per side.
- Options: 2% of premium slippage per side plus $0.65 per contract, and a harsher 5% test.
- Crypto: 0.1% per side taker, test 0.2%.
- Late fills: rerun with entry 1 and 2 minutes late for any intraday rule.

## What to report
Trades, mean per trade (R, points, dollars), t stat, win rate, median, worst trade, max
drawdown, share of profit from the best 5% of trades, results by year and by half.

## Tests a result must pass
- Positive after costs in both halves.
- Beats a null: random entries with the same count and holding time, or a sign flip, or a
  zero edge control (for prop and sizing studies).
- Not just beta: compare to buy and hold over the same days, or demean.
- Robust to small parameter changes (neighbouring lookbacks, thresholds, check times).
- Multiple testing: note how many variants were tried; use a deflated Sharpe if more than 10.
- Survives removing the best 5% of trades, or the tail dependence is understood and accepted.
- Has an economic reason.

## Data traps we have already hit (check every time)
- Duplicate rows or sessions from overlapping chunk files: `drop_duplicates` on date or (ts, symbol).
- LSE exports truncated at 2.5M rows: check min and max dates, pull tails.
- Wrong symbol inside a file: the PLTR file held MSTR data. Check the symbol column and md5 of files.
- Clocks: LSE timestamps are UTC bar open. CPI clocks in some local files are 60 minutes late.
  Always convert to New York time for US session logic, then show UK time to Rajiv.
- Look ahead: never use the volume, high, low or close of the bar you enter on.
- Option trade prints near the close are not fair value (15:55 prints about 4x fair).
- American, physically settled options (QQQ, SPY, IWM) carry an after hours exercise option.
- Strikes in LSE option data are not split adjusted.
- Futures rolls: check for price jumps at roll dates; do not compound through negative prices.
- Weekend or holiday rows can corrupt Monday returns.
- Yahoo data has occasional bad candles; sanity check big moves.
- Sample is mostly a bull market for equities and metals: always look at down years.

## Verdict words
- PROMOTE: passed everything; write a paper spec in BOOK.md.
- KEEP TESTING: promising but a named check is missing.
- KILL: failed; record the reason in DEAD-ENDS.md.
