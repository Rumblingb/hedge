# Live paper book, stage 1: Alpaca PAPER. Rules fixed 15 Oct 2026 before the first order.
Approved by Rajiv on 15 Oct 2026 ("all three, staged": Alpaca paper now; Topstep practice when credentials work; a
real money signal sheet for him to act on himself once paper matches the model). Paper only. No real money order is
ever sent by this code; it refuses any host other than paper-api.alpaca.markets.

## Rule DIPDAY (from tests_2026-10-12/REPORT.md, A6c)
* Funds: QQQ, SPY, IWM, DIA.
* Signal at the official close: RSI2 below 10 and IBS below 0.25 (RSI2 is Wilder smoothing over 2 days; IBS = (close - low) / (high - low)).
* Entry: buy at the next open with a market on open order. Exit: sell the same shares at that day's close with a market
  on close order. No overnight hold, no stop (the tested rule had none).
* Size: 20% of paper equity per fund signalled, whole shares, at most 80% of equity in total.
* Expected from the backtest: QQQ +32bp, SPY +21bp, IWM +25bp, DIA +12bp a trade after 2bp cost; about 16 days a year.

## Kill and check rules (written before the first mark)
* Fill check: an entry more than 0.5% from the official open, or an exit more than 0.5% from the official close, is a
  fill defect; the rule pauses until a person reads it.
* Sleeve loss: a day where the sleeve loses more than 4% of equity pauses the rule for review (the worst tested day was -9% on one fund at 20% size, about -1.8% of equity).
* Edge check, after 30 trades: if the mean is below zero by more than one standard error, the rule is flagged for review.
  Nothing switches off on its own except the two pauses above.
* Positions the runner did not open (the five from 28 Sep) are never traded by it.

## Stage 2 and 3 (not built yet)
* Topstep practice for the NQ noise rule: waits on working Topstep credentials (login error code 3 since 10 Jul).
* Real money: the runner writes a daily signal sheet; Rajiv places any real order himself, and only after paper fills
  have matched the model for a few weeks.

## Amendment, 16 Oct 2026 (order type only; the rule is unchanged)
Alpaca's paper account let both market on open orders of 15 Oct expire unfilled at 09:32 New York: paper does not
simulate the opening and closing auctions. From 16 Oct: entry is a plain market order sent after the signal close, which
queues for the next open; exit is a plain market order sent at about 15:50 New York. Fills are still measured against the
official open and close, and the 0.5% fill check still applies. The 15 Oct trades are recorded as not filled.
