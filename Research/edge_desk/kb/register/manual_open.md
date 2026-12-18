
## Not yet tested, or blocked

| Item | State | What unblocks it |
|---|---|---|
| Forward proof for every PAPER edge | 21 forward trades in all; 7 of 8 PAPER edges have none | Time. The scheduler has run daily since 11 Oct |
| Earnings gap retest | OFF | A stock universe that includes delisted names |
| QQQ 0DTE condor with real quotes | weight 0 | Option bid and ask with sizes (ask LSEG), or cash settled XSP/SPX data |
| Small cap value screen | blocked | Survivorship free stock data |
| Kalshi and Polymarket market making | not started; Hermes capture has zero token ids mapped | Manual event to token mapping |
| Cross asset trend, carry, relative value (queue item 7) | not started | Nothing. Daily data is on hand; `bt` fits this |
| Oil, bonds, FX, Russell, Dow intraday on real futures bars | ETF stand ins tested 12 Oct on Alpaca data: 0 of 12 pass. Real futures bars still untested, but two proxy studies now agree | Low priority |
| Intraday crypto on Alpaca | not tested | Intraday crypto bars |
| TOM_HOLD5_v1 forward | first event 30 Oct 2026 | Time (24 month ends needed) |
| Jev with a new question set | battery v1 dead | A new pre registered battery; local jevos or a trained classifier are the free routes |
| Topstep reconciliation | both 9 Oct broker checks say login failed | Rajiv's login |
| Six rules flagged by the multiple testing review | waiting | Rajiv's call on demotion |

## Connections

| Thing | State on 12 Oct 2026 |
|---|---|
| LSE vault data | working, live; 0.95 GB used this week of an 8 GB cap |
| Jev (TypeSafe) | key in `~/.zshenv`, SDK installed, working. The desk's own `jev_battery.py` needs the staged fix |
| Alpaca paper | CONNECTED 12 Oct evening (Rajiv regenerated; both values in `~/.zshenv`). Read only calls work: account ACTIVE, equity about $100,105. Stock bars (SIP history) and crypto bars answer. The desk adapter loads the keys but refuses all writes (Phase 1) |
| Alpaca MCP server | not set up. It adds order tools, which the desk rules forbid for agents; Rajiv's call |
| Alpaca paper positions | five positions from an API script on 28 Sep (long SPY, XLI, XME 10 each; short XLF, XLK 10 each). No order since. Nothing on the desk manages them |
| TradingView | logged in; noise strategy on an MNQ1! chart, unsaved; about 5,000 bars only |
| Topstep / ProjectX | not connected from the desk; login failures reported by Codex |
| Polygon, Databento, IBKR | no keys |
| Blackbox scheduler | loaded and running daily; does not read `~/.zshenv`, so it sees no keys |
| backtesting.py and bt | in a temporary environment only |
