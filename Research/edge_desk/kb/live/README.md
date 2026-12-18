# Live book (paper). Started 15 Oct 2026

Stage 1 is running: DIPDAY on Alpaca PAPER (rules and kill checks in RULES.md, written before the first order).
* Code: dipday.py. Scheduler: com.rajiv.edgedesk.dipday (every 10 minutes 13:00 to 23:50 UK on weekdays).
  Stop it: launchctl bootout gui/$(id -u)/com.rajiv.edgedesk.dipday
* Records: ledger.csv (one row per trade: signal, size, fills, official open and close, slippage, P&L), runner.log,
  state.json (pause flag). Daily signal sheets for Rajiv: vault Shared-Brain/Agent-Claude/live/signal-sheet-YYYY-MM-DD.md.
* Status any time: python3 dipday.py status (read only).
* First orders: 15 Oct 2026, from the 14 Oct close: buy 27 QQQ and 73 IWM at the open, sell at the close (paper).
* The five positions from 28 Sep are not touched by this runner.

Stage 2 (Topstep practice, NQ noise rule) waits on working Topstep credentials. Stage 3 (real money) is Rajiv's own
orders from the signal sheet, only after paper fills have matched the model for a few weeks.
