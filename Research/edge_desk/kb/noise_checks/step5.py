import sys, pickle
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
import numpy as np, pandas as pd
OUT = "/Users/brain/data/research/edge_desk_kb/noise_checks"
R = pd.read_pickle("/tmp/nc_stats.pkl"); S1 = pickle.load(open("/tmp/nc_step1.pkl", "rb")); rp = S1["repro"]
files = open(f"{OUT}/chart_files.txt").read().split("\n")
V = ["C30", "C30_off", "C15", "C10", "C5"]
def g(v, p): return R[(R.variant == v) & (R.period == p)].iloc[0]
def main_tab(p):
    L = ["| Variant | trades | per week | win rate | gross pts/trade | net pts/trade | total net pts | net pts/week | profit factor | max drawdown pts |", "|---|---|---|---|---|---|---|---|---|---|"]
    for v in V:
        r = g(v, p)
        L.append(f"| {v} | {r.n:.0f} | {r.wk:.2f} | {r.win:.1f}% | {r.gross:+.2f} | {r.net:+.2f} | {r.tot:.0f} | {r.perwk:+.1f} | {r.pf:.2f} | {r.dd:.0f} |")
    return "\n".join(L)
def rob_tab(p):
    L = ["| Variant | net/trade, double costs | long net/trade (n) | short net/trade | chance score (2,000 flips) | Holm adjusted | net/trade without best 5% of days | days removed |", "|---|---|---|---|---|---|---|---|"]
    for v in V:
        r = g(v, p)
        L.append(f"| {v} | {r.net2x:+.2f} | {r.long:+.2f} ({r.nlong:.0f}) | {r.short:+.2f} | {r.p:.4f} | {r.holm:.4f} | {r.net_x5:+.2f} | {r.k5:.0f} |")
    return "\n".join(L)
def per_tab():
    L = ["| Variant | design 2016 to 2021: n / net per trade / chance score | holdout 2022 to Oct 2026 | last 2 years (Oct 2024 to Oct 2026) |", "|---|---|---|---|"]
    for v in V:
        c = []
        for p in ("design", "holdout", "last2y"):
            r = g(v, p); c.append(f"{r.n:.0f} / {r.net:+.2f} / {r.p:.4f}")
        L.append(f"| {v} | " + " | ".join(c) + " |")
    return "\n".join(L)
where = open(f"{OUT}/where_tables.md").read()
rep = f"""# Noise area breakout on NQ: does the check interval matter, and where does it work

Research only, paper only, no orders. Written 12 Oct 2026. Rule: Zarattini, Aziz and Barbon noise area (code reused from mf/legends.py, copied line for line, only the list of check times changed). Costs: {1.11} points per round turn (micro cost plus a tick each side), sized in NQ points. Times are New York time (UK is 5 hours ahead, so 10:00 is 15:00 UK and 15:30 is 20:30 UK; for about three weeks in March and October it is 4 hours).

Data: London Strategic Edge NQ.F one minute bars, 2016 to 9 Oct 2026 (main file plus the desktop extension), raw front month, quarterly roll windows skipped as in the published run. Design 2016 to 2021, holdout 2022 to Oct 2026. Variants: C30 (published baseline, checks 10:00 to 15:30 every 30 minutes), C30_off (same grid shifted to 10:15, 10:45 up to 15:45, the control), C15, C10, C5 (checks every 15, 10, 5 minutes from 10:00 to 15:30). Everything else is identical: band, entries, exit when price is back inside the band or crosses VWAP, flat at 15:55.

## Reproduction check

On the same data the published run used (main file only), C30 gives {rp['n_mine']} trades against {rp['n_pub']} published, holdout {rp['hold_n_mine']} trades against {rp['hold_n_pub']}, holdout mean {rp['hold_mean_mine']:.2f} against {rp['hold_mean_pub']:.2f} points, and the total points differ by {rp['pnl_diff']:.1f}. It reproduces exactly. The tables below use the data extended to Oct 2026, so the C30 holdout is slightly bigger (1,012 trades, +8.12 per trade).

## Step 1: check interval study

**Holdout 2022 to Oct 2026, after costs**

{main_tab('holdout')}

**Holdout robustness**

{rob_tab('holdout')}

Chance score is the share of 2,000 random direction flips (each trade keeps its entry and exit, direction flipped at random) that did as well as the real result. Holm adjustment is across the 5 variants (floored at 1 in 2,001). Net means after costs, gross before.

**Design, holdout and last 2 years side by side** (trades / net points per trade / chance score)

{per_tab()}

**Full sample 2016 to Oct 2026**

{main_tab('full')}

**Design 2016 to 2021**

{main_tab('design')}

### What step 1 says in plain words

1. Faster checks do not help. Net points per trade in the holdout fall as the checks speed up: C30 +8.1, C15 +4.8, C10 +3.9, C5 +2.8. Trades a week rise from 4.1 to 5.4, 6.6 and 9.5, but the total does not rise: C30 earns about 33 net points a week, the faster ones about 25 to 26.
2. The loss is mostly not cost. Gross points per trade drop from +9.2 (C30) to +3.9 (C5), while costs are a flat 1.1. Win rate falls from 42% to 32%. Quicker checks pull the exit on small flickers back inside the band, which cuts the trades that later turn into the big winners.
3. Cost sensitivity: at double costs the holdout still positive for all variants (C30 +7.0, C15 +3.7, C10 +2.8, C5 +1.7), but in the design years C10 is flat (+0.01) and C5 is negative (-0.86) at double costs. C5 also needs about 10 trades a week.
4. The :15/:45 control (C30_off) is weaker, +5.0 against +8.1 in the holdout (chance score 0.046 against 0.002), as published. It was positive in both periods, so the rule is not destroyed by shifting the grid. Part of the C30 holdout number is still the luck of its exact clock times.
5. All five variants pass Holm in the holdout and the design years (adjusted p between 0.01 and 0.05; C30 and C5 clearest). In the last 2 years none of them passes: chance scores are 0.11 (C30), 0.27 (C30_off), 0.27 (C15), 0.25 (C10), 0.20 (C5). C30 still made +7.8 per trade on 415 trades there, but the evidence over two years alone is thin.
6. Every variant turns negative when the best 5% of days are removed (C30 -3.3 per trade, C15 -4.3, C10 -4.0, C5 -2.7). That is how a breakout rule on trend days looks, and it means the whole result sits on a few days. One day, 9 April 2025 (+1,568 points on C30), is 19% of the C30 holdout total. Without that single day C30 holdout is about +6.6 per trade.
7. Shorts carry little. C30 holdout long +12.9, short +4.1. For C15, C10 and C5 the short side is about +0.4 to +0.9. In the last 2 years shorts lose for C30_off, C15, C10 and C5.
8. Verdict: C30 stays the best version. Nothing here justifies moving to faster checks. C15 is the best of the faster ones (best per trade, best profit factor, best at double costs), so it was used as the comparison in step 2.

## Step 2: where and how it works

Sets shown: C30 and C15, holdout (2022 to Oct 2026) and full sample. Each cell is: trades / net points per trade / win rate / share of that set's total net points (shares can pass 100% or go negative because some groups lose). None of these cuts is corrected for multiple testing. Conditions that were not known at the entry (day type, holding time, whether the day closed with the trade) describe how the profit arrives, they are not filters.

{where}

### Which conditions carry the profit, in plain words

1. **Trend days, and nothing else.** About 24% of days end more than 1.5 band widths from the open. On those days C30 made +67.6 points per trade in the holdout (win rate 66%). Quiet days (32% of days) lost -45 per trade and normal days (45%) lost -16. The trend days made 286% of the total, the rest gave a lot of it back. The best 5% of traded days equal 139% of the C30 holdout total. This is hindsight, but it is the clearest finding: the rule pays for many small losses with a few very large winners.
2. **The long winners.** Trades held over 2 hours: +55 (2 to 4 hours) and +141 (over 4 hours) points per trade, winning 70% and 95% of the time, together about 360% of the total. Trades closed within an hour lose 21 to 44 points on average. Winners reach a median 1.4 band widths in favour and only 0.18 against; losers reach 0.28 in favour and 0.68 against. A third of winners run past 2 band widths.
3. **Long side.** Longs make 72% of C30 holdout profit (+12.9 per trade) and 90% for C15, shorts +4.1 and +0.8. NQ rose strongly over this time, so this may be market drift, not skill on the short side.
4. **Big gaps and high volatility.** Entries on days with a large gap (over 0.86 band widths) made +12.1 per trade (holdout) and +8.7 (full), with 42% to 47% of profit for 28% of trades. Gaps in the trade's direction carry 72% (holdout) to 85% (full) of C30 profit. Top tercile of 14 day band width gave 48% (holdout) and 55% (full) of profit, +9.5 and +9.9 per trade against +3.4 for the middle tercile in the full sample. VIX tells the same story in the full sample (low +2.3, mid +6.6, high +7.8) but is flat in the holdout (+8.4, +7.5, +8.6). The middle gap tercile is weak, so the gap pattern is not smooth and should be treated with care.
5. **Release days.** Non farm payroll days: +45 per trade in the holdout (48 trades) and +26 in the full sample (108 trades), win rate about 50%. CPI days: +30 holdout, +11 full. FOMC days: no edge (+10 holdout, -4 full, and C15 negative). Payroll, CPI and FOMC days together are about 11% of trades and 28% of full sample net points. The calendar ends 31 Jul 2026, so the last 21 trades are left as a separate row. Source: the desk calendar cache/lse/econ_calendar_us.parquet (event names for payrolls, core CPI m/m and Fed rate decision).
6. **When and which day.** Entries at 10:00 carry 27% (holdout) to 33% (full) of profit at +7.8 and +6.6 per trade, and 15:00 entries are good (+18.8 holdout, +13.3 full, win rate 55% to 59%). The other time slots flip sign between C30 and C15 (for example 12:30 is +35.7 for C30 and +0.2 for C15), so they look like noise from a few big days, not structure. Fridays are the best day (C30 +12.9 holdout, +7.7 full; C15 +11.3 and +6.7), Mondays the worst (-3.1 holdout). April is strong (+34 holdout, +19.5 full) and December is weak (-15.7, -4.7). By year the rule was close to zero in 2016, 2017 and 2019, strongest in 2022 and 2025, and weak in 2026 so far (+2.2).
7. **Re-entries.** Second and later entries in a day earn as much as first entries (holdout +11.0 against +6.5, full +6.1 against +5.3). Distance from VWAP at entry shows no stable pattern.

### MFE, MAE and exit ideas

Winners (about 40% of trades) usually run a long way with little pain: median MFE 1.4 band widths, median MAE 0.18. Losers go median 0.68 band widths against and only 0.28 in favour, so most losers never show a profit. The two POST HOC exit ideas, a trailing stop at 1 band width from the best price and a fixed target at 2 band widths, are leads only, chosen after looking at these numbers and not tested out of sample. Neither helped. The trailing stop cuts C30 holdout from +8.1 to +5.3 per trade. The 2 band width target gives +7.0 for C30 and the same +4.84 for C15, so it only matches the baseline in one case. Capping or trailing the winners removes the long runs that pay for the whole book. No exit change is worth pursuing from this evidence.

## Honest limits

* Many cuts, no multiple testing correction. Only patterns seen in C30 and C15, and in holdout and full sample together, are worth a follow up: long side, large gap, high volatility, payroll and CPI days, Friday.
* Day type, holding time and trade direction versus the close are known only after the fact. They show where the profit comes from, not what to filter on.
* Everything rests on a few big trend days (best 5% of days exceed 100% of net profit). One day, 9 April 2025, is a fifth of the C30 holdout.
* Roll windows are skipped as in the published run. VIX uses the previous close from yfinance.
* The last 2 years alone do not pass the chance test for any variant.

## Files

Folder: /Users/brain/data/research/edge_desk_kb/noise_checks/

* REPORT.md (this file), where_tables.md (step 2 tables)
* trades_C30.csv, trades_C30_off.csv, trades_C15.csv, trades_C10.csv, trades_C5.csv (every trade: date, side, entry and exit price, check minutes, band width, net and gross points, MFE and MAE in points)
* vix_daily.csv (VIX close used for the terciles)
* Scripts: core.py, step1.py, step1b.py, step2.py, step3.py, step4.py, step5.py
* Charts (holdout days, C30 and C5 on the same chart): {', '.join(f for f in files if f != 'summary_cumulative_points.png')}
* summary_cumulative_points.png (cumulative net points by variant)
"""
open(f"{OUT}/REPORT.md", "w").write(rep)
print(len(rep))
