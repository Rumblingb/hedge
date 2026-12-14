"""r32 final: Holm, deflated Sharpe, PBO, verdicts, tables."""
import sys, json, math
OUT = "/Users/brain/data/research/edge_desk_kb/r32_futures"; sys.path.insert(0, OUT + "/code")
import numpy as np, pandas as pd
import r32_common as C
I = json.load(open(f"{OUT}/series/intraday_results.json")); D = json.load(open(f"{OUT}/series/daily_results.json"))
res = {**I["res"], **D["res"]}
INTRA = ["N1", "N2", "N3", "N4", "N5", "N6", "N7"]; DAILY = ["T1", "T1s", "T2", "T3", "T4"]; ALL = INTRA + DAILY
# Holm over 12
p = {k: res[k]["p1"] for k in ALL}; H = C.holm(p)
# deflated sharpe
dsr = {}
for fam in (INTRA, DAILY):
    sr_all = [res[k]["sharpe_ann"] / math.sqrt(252) for k in fam]
    for k in fam:
        dsr[k] = C.deflated_sharpe(res[k]["sharpe_ann"] / math.sqrt(252), res[k]["days"], res[k]["skew"], res[k]["kurt"], sr_all)
# PBO
def mat(names, col):
    dfs = [pd.read_csv(f"{OUT}/series/{n}.csv", parse_dates=["date"]).set_index("date")[col].rename(n) for n in names]
    return pd.concat(dfs, axis=1)
Mi = mat(INTRA, "pnl_points_per_unit"); Md = mat(DAILY, "pnl_pct_of_notional").dropna()
pbo_i = C.pbo_cscv(Mi.to_numpy()); pbo_d = C.pbo_cscv(Md.to_numpy())
# verdicts
def second(k): return res[k].get("mean_holdout", res[k].get("mean_h2"))
def verdict(k):
    r = res[k]; dbl = r.get("dbl_mean_day", float("nan"))
    if H[k] < 0.05 and second(k) > 0 and r["placebo_p"] < 0.05 and dbl > 0: return "EDGE CANDIDATE"
    if r["p1"] < 0.05 and second(k) > 0: return "WATCH"
    return "DEAD"
V = {k: verdict(k) for k in ALL}
f = lambda x, d=2: "n/a" if x is None or x != x else f"{x:.{d}f}"
L = []
L.append("## Verdict table\n")
L.append("Intraday: points per 1 unit (1 MNQ is $2 a point). Daily: percent. Net per trade is per position; Holm over 12 tests (count printed), deflated Sharpe within each family (7 intraday, 5 daily).\n")
L.append("| Strategy | Type | Trades | Net per trade | Net per day | Sharpe | Max DD | Holdout or 2nd half per day | t (clustered) | p (1 sided) | Holm p | Deflated Sharpe | Verdict |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for k in ALL:
    r = res[k]; intra = k in INTRA
    ntr = r["n_trades"] if intra else r["trades"]["n"] if "trades" in r else "n/a"
    npt = f(r["net_per_trade"], 2) + " pts" if intra else (f(100 * r["trades"]["mean"], 3) + "%" if "trades" in r else "n/a")
    nd = f(r["mean_day"], 2) + " pts" if intra else f(100 * r["mean_day"], 4) + "%"
    dd = f(r["max_dd_pts"], 0) + " pts" if intra else f(100 * r["max_dd_pct"], 1) + "%"
    ho = f(second(k), 2) + " pts" if intra else f(100 * second(k), 4) + "%"
    L.append(f"| {k} | {r['type']} | {ntr} | {npt} | {nd} | {f(r['sharpe_ann'])} | {dd} | {ho} | {f(r['t'])} | {f(r['p1'], 4)} | {f(H[k], 4)} | {f(dsr[k][0], 3)} | {V[k]} |")
L.append(f"\nHolm test count: {len(ALL)}. Intraday sessions {I['sessions']} ({I['first']} to {I['last']}). Daily calendar {D['calendar'][0]} to {D['calendar'][1]} ({D['calendar'][2]} days).\n")
L.append("## Robustness (placebo, latency, double costs, bootstrap)\n")
L.append("| Strategy | Placebo p | Placebo 95th pct of mean | +1 bar latency per day | latency t | Double costs per day | double cost t | Bootstrap 95% CI of mean per day |")
L.append("|---|---|---|---|---|---|---|---|")
for k in ALL:
    r = res[k]; intra = k in INTRA; sc = 1 if intra else 100
    L.append(f"| {k} | {f(r['placebo_p'], 3)} | {f(r['placebo_95'] * (1 if intra else 100), 3)} | {f(sc * r['lat_mean_day'], 3)} | {f(r['lat_t'])} | {f(sc * r['dbl_mean_day'], 3)} | {f(r['dbl_t'])} | [{f(sc * r['boot_ci'][0], 3)}, {f(sc * r['boot_ci'][1], 3)}] |")
L.append("\nIntraday numbers in points per day, daily numbers in percent per day. The placebo for intraday flips each trade's direction at random (1,000 draws, mean per trade). For daily it draws random entry dates with the same count and hold (T4: random sign per market per month).\n")
L.append("## Shape and risk\n")
L.append("| Strategy | Skew (daily) | Top 5% of days share of profit | Worst day | Best day | Max DD | MAR | Design or 1st half per day | Last 2 years per day |")
L.append("|---|---|---|---|---|---|---|---|---|")
for k in ALL:
    r = res[k]; intra = k in INTRA; sc = 1 if intra else 100; u = " pts" if intra else "%"
    first = r.get("mean_design", r.get("mean_h1")); l2 = r.get("mean_last2y")
    L.append(f"| {k} | {f(r['skew'])} | {f(100 * r['top5_share'], 0)}% | {f(sc * r['worst_day'], 2)}{u} | {f(sc * r['best_day'], 2)}{u} | {f(r['max_dd_pts'], 0) + ' pts' if intra else f(100 * r['max_dd_pct'], 1) + '%'} | {f(r['mar'])} | {f(sc * first, 3)} | {f(sc * l2, 3)} |")
L.append("\nMAR is CAGR over the worst peak to trough fall. Intraday: $50,000 notional, 1 unit = 1 MNQ ($2 a point), so the equity line is $50,000 plus $2 times the cumulative points. Daily: the equal weight portfolio, capital split across available markets, each market at 1 unit of notional when in a trade (so exposure is low most days and MAR is for that diluted book).\n")
L.append("## Intraday: sized variants per unit of average exposure, and per $300 risk\n")
L.append("| Strategy | Avg units per trade | Net per trade raw | Net per trade per unit | Net per day raw | Net per day per unit | $ per trade at $300 risk | $ total at $300 risk |")
L.append("|---|---|---|---|---|---|---|---|")
for k in INTRA:
    r = res[k]
    L.append(f"| {k} | {f(r['avg_units_per_trade'], 3)} | {f(r['net_per_trade'])} | {f(r['net_per_trade_per_unit'])} | {f(r['mean_day'], 3)} | {f(r['mean_day_per_unit'], 3)} | {f(r['usd_per_300_risk_per_trade'], 1)} | {f(r['usd_per_300_risk_total'], 0)} |")
L.append("\n$ at $300 risk: contracts sized so that 0.5 band widths of stop distance on the first unit equals $300 (MNQ, fractional contracts allowed), applied to every variant for comparison including those with no stop. Sized variants include their size multiplier.\n")
L.append("## Design vs holdout (intraday)\n")
L.append("| Strategy | Trades design | Net per trade design | t design | Trades holdout | Net per trade holdout | t holdout |")
L.append("|---|---|---|---|---|---|---|")
for k in INTRA:
    r = res[k]; L.append(f"| {k} | {r['n_design']} | {f(r['net_per_trade_design'])} | {f(r.get('t_design'))} | {r['n_holdout']} | {f(r['net_per_trade_holdout'])} | {f(r.get('t_holdout'))} |")
L.append("\n## Paired comparison against N2 (daily P&L difference, clustered by week)\n")
L.append("| Pair | Mean per day | t | p (1 sided) | Design per day | Holdout per day | Holdout t | 95% CI per day | Max DD variant | Max DD reference |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for k, v in I["pair"].items():
    L.append(f"| {k} | {f(v['mean_day'], 3)} | {f(v['t'])} | {f(v['p1'], 3)} | {f(v['mean_day_design'], 3)} | {f(v['mean_day_holdout'], 3)} | {f(v['t_holdout'])} | [{f(v['ci'][0], 2)}, {f(v['ci'][1], 2)}] | {f(v['dd_variant'], 0)} | {f(v['dd_ref'], 0)} |")
L.append("\nThe N3 minus N1 line is extra context (the pyramid on the unstopped base). It is not one of the 12 tests.\n")
L.append("## PBO (combinatorially symmetric cross validation, 10 blocks, Sharpe score)\n")
L.append(f"- Intraday family of 7 variants: PBO {pbo_i[0]:.2f} over {pbo_i[1]} splits (days used {len(Mi)}).")
L.append(f"- Daily family of 5 variants: PBO {pbo_d[0]:.2f} over {pbo_d[1]} splits (days used {len(Md)}).")
L.append("- A PBO above 0.5 means the variant that wins in sample tends to rank below the middle out of sample. With only 5 or 7 variants that are all close cousins, the intraday figure mostly measures whether the ranking among near copies is stable. Treat both as rough.\n")
t1 = res["T1"]["trades"]
L.append("## T1 out of market replication of D3a20 (17 markets not in the original 10)\n")
L.append(f"- T1 long: {t1['n']} trades, mean {100*t1['mean']:.3f}% net per trade, win rate {100*t1['win']:.0f}%, median {100*t1['median']:.3f}%, trade t (month clusters) {t1['t']:.2f}, markets with positive mean {t1['markets_positive']} of {t1['markets_traded']}, average hold {t1['avg_hold']:.0f} days.")
L.append(f"- Reference, ES and NQ (inside the original 10, same rule, same data): {res['T1']['reference_ES_NQ']['n']} trades, mean {100*res['T1']['reference_ES_NQ']['mean']:.3f}% per trade.")
L.append("\n| Market | Trades | Mean net per trade (T1) |")
L.append("|---|---|---|")
for m, v in sorted(t1["per_market"].items()): L.append(f"| {m} | {v['n']} | {100*v['mean']:.2f}% |")
json.dump(dict(holm=H, dsr={k: v[0] for k, v in dsr.items()}, dsr_sr0={k: v[1] for k, v in dsr.items()}, pbo=dict(intraday=pbo_i, daily=pbo_d), verdict=V), open(f"{OUT}/series/final.json", "w"), indent=1)
open(f"{OUT}/REPORT_tables.md", "w").write("\n".join(L))
print("\n".join(L))
