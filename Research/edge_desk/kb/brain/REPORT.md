# Brain v0: heat from weekly then daily candles. 12 Oct 2026

Research only. Pre registered in PREREG.md. 35 assets (the pre registration says 34; I miscounted the list, the list itself
was not changed), Yahoo daily, 2007 to 12 Oct 2026. One bug was fixed before any result was used: US holidays left gaps
that blanked the averages. The rule did not change.

## Verdict: a MAP and a RISK TOOL, not an edge
* Timing test: assets at full heat (4 of 4) beat the rest by +0.24% over the next month (t 0.86) and +2.0% over six
  months (t 1.2). Over three years they did worse (5 samples only). None reaches the bar of t 2.
* Portfolio, monthly, 5bp a side: 3.0% a year, Sharpe 0.62, worst drawdown -10%. Holding all 35 in equal weight: 9.2% a
  year, Sharpe 0.71, worst drawdown -38%. It loses on Sharpe in both halves (0.25 against 0.42, then 0.97 against 1.03).
* It is only 37% invested on average, which is why both the return and the drawdown are small.
* Rebalancing every six months looked best (Sharpe 0.98) but that was one of three hold lengths, not the pass variant.
  It is a lead for a later test, not a result.
* So: heat tells you where the money is going. It does not, on its own, tell you when to buy.

## Today's map (data to 12 Oct 2026): run `python3 heat.py scan`
* Full heat: BTC, ETH, XLK, QQQ, SMH, XLV, XLE, SPY, DBC, UUP (the dollar).
* Gaining heat in 4 weeks: QQQ, SMH. Losing heat: gold miners, euro, yen, materials, high yield bonds, farm goods.
* Cold: every bond fund, gold, silver. By group: crypto 4.0, shares 2.7, sectors 2.2, commodities 1.8, bonds 0.0.

Files: heat.py, PREREG.md, heat_today.csv, heat_test.csv, prices.parquet.
