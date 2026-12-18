# Pre registration: "heat" from weekly then daily candles. Written 12 Oct 2026 before any result.
Research only. No orders. Rajiv's idea: read the weekly candle, then the daily candle, to see what is gaining heat.

## Universe (fixed, 34 liquid assets, Yahoo daily adjusted closes)
Shares: SPY QQQ IWM DIA EFA EEM. Sectors: XLK XLF XLE XLV XLI XLY XLP XLU XLB. Bonds: TLT IEF LQD HYG TIP.
Commodities: GLD SLV USO UNG DBA DBC. Currencies: UUP FXE FXY. Property: VNQ. Crypto: BTC-USD ETH-USD.
Miners and themes: GDX SMH XBI. From 2007 (each asset from its first full year).

## Heat score (fixed, 0 to 4, known at each day's close)
Weekly: close above its 30 week average (1), 26 week return above zero (1).
Daily: close above its 50 day average (1), 20 day return above zero (1). HOT = 4. COLD = 0.

## Tests
T1 Timing, not drift. At each month end, each asset's return over the next 21, 126 and 756 trading days, minus that
   asset's own average return for that horizon. Compare HOT against the rest. Samples that do not overlap: monthly for 21
   days, every 6 months for 126, every 3 years for 756. t clustered by date.
T2 A portfolio a person could run. Month end: hold every HOT asset in equal weight, cash for the rest of the slots
   (each asset gets 1/34). Trade next day's close. Cost 5 basis points a side. Compare with holding all 34 in equal
   weight, and with SPY. Report yearly return, Sharpe, worst drawdown, both halves, last 2 years.
T3 Hold length. Same as T2 but rebalance every 6 months and every 3 years.

## Pass bar
An EDGE only if: T1 at 21 days is positive with t of 2 or more, AND T2 beats the equal weight hold on Sharpe in both
halves, AND its worst drawdown is smaller. If only the drawdown is smaller it is a RISK TOOL. Otherwise it is a MAP:
useful for seeing where heat is, not for making money on its own. No other score, average length or universe is tried.
