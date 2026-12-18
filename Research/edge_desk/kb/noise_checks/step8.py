import pandas as pd, numpy as np
OUT = "/Users/brain/data/research/edge_desk_kb/noise_checks"
A = pd.read_pickle("/tmp/nc_stats2.pkl"); days_md = open("/tmp/nc_days.md").read()
V = ["C30", "H1", "H2"]
def g(v, p): return A[(A.variant == v) & (A.period == p)].iloc[0]
m = ["| Variant | trades/wk | win rate | gross/trade | net/trade | net/wk | PF | max DD pts | net/trade at double cost | chance score | Holm (7 tests) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for v in V:
    r = g(v, "holdout")
    m.append(f"| {v} (holdout) | {r.wk:.2f} | {r.win:.1f}% | {r.gross:+.2f} | {r.net:+.2f} | {r.perwk:+.1f} | {r.pf:.2f} | {r.dd:.0f} | {r.net2x:+.2f} | {r.p:.4f} | {r.holm7:.4f} |")
s = ["| Variant | period | trades | net/trade | total net | PF | long net/trade | short net/trade | net/trade without best 5% of days | chance score | Holm (7 tests) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for v in V:
    for p, lab in (("design", "design 2016 to 2021"), ("holdout", "holdout 2022 to Oct 2026"), ("last2y", "last 2 years"), ("full", "full sample")):
        r = g(v, p)
        if p == "full":
            s.append(f"| {v} | {lab} | {r.n:.0f} | {r.net:+.2f} | {r.tot:.0f} | {r.pf:.2f} | | | | | |")
        else:
            s.append(f"| {v} | {lab} | {r.n:.0f} | {r.net:+.2f} | {r.tot:.0f} | {r.pf:.2f} | {r.long:+.2f} | {r.short:+.2f} | {r.net_x5:+.2f} | {r.p:.4f} | {r.holm7:.4f} |")
txt = f"""
## Post hoc exit leads

POST HOC LEADS. Chosen after looking at the candle charts of the worst C30 days, so they count toward the Holm family (now 7 tests: C30, C30_off, C15, C10, C5, H1, H2) and are not a verdict. Same code path, data and costs (1.11 points per round turn). C30 is rebuilt through the new function and matches the earlier C30 trade for trade.

* **H1**: entries only at the C30 checks (:00 and :30). Exit rule unchanged (price back inside the band or across VWAP) but checked every 5 minutes. After an early exit there is no new entry until the next :00 or :30.
* **H2**: entries and exits exactly as C30, plus a protective stop tested on every 1 minute close: if the close is 0.5 band widths or more against the entry price, exit at the next minute's open. The 0.5 was fixed once and not tuned. Stop fills carry no extra tick of slippage beyond the usual costs, and a new entry is allowed at the next C30 check. {int(1010)} of the {int(g('H2','full').n)} H2 trades ended on the stop.

**Holdout row, same columns as step 1**

{chr(10).join(m)}

**Design, holdout, last 2 years, full sample, long and short, best 5% of days removed**

{chr(10).join(s)}

**Points on the 12 chart days** (C5 shown for reference)

{days_md}

Chart: H1_vs_C30_cumulative.png (C30, H1 and H2 cumulative net points). Trades: trades_H1.csv, trades_H2.csv.

### Plain reading

* H2 beats C30 on almost every line in the holdout: +8.90 against +8.12 per trade, 40.9 against 33.1 points a week, profit factor 1.37 against 1.28, drawdown -1,074 against -1,202, and +7.8 against +7.0 at double cost. Both sides improve (long +15.3, short +3.6). It also helps in the design years (+3.06 against +3.43 per trade but more total, 4,089 against 3,969, with a better profit factor) and over the last 2 years (+9.6 per trade, chance score 0.040, which does not survive Holm over 7 tests at 0.28).
* H1 does less. In the holdout it makes more total points (8,994 against 8,218) and has a smaller drawdown (-980), but each trade earns less (+6.96) and it was weaker than C30 in the design years (+2.38 per trade, 3,554 total against 3,969). Shorts are negative in the last 2 years (-1.3). So checking exits every 5 minutes helps a little in some periods and hurts in others.
* The stop idea fixes what the charts showed. On the four worst C30 days H2 loses 654 points against 1,269 for C30, and H1 loses 367. Neither helps on 2026-05-27, a typical day (C30 -36, H2 -90, H1 -104). On the best days both are close to C30 (H1 gave up some on 2026-06-05, +478 against +643).
* Both are still carried by a few big trend days. Without the best 5% of days H2 is -1.0 per trade and H1 -1.9, against -3.3 for C30, a smaller dependence but still negative.
* Honest limits: H2's stop and H1's 5 minute exit were chosen after seeing the C30 charts and the C5 result, the holdout is the same data that gave the idea, and only one stop size was tried. Treat H2 as the best lead so far and the next thing to pre register and test forward, not as proven.
"""
open(f"{OUT}/REPORT.md", "a").write(txt)
print(txt[:600])
