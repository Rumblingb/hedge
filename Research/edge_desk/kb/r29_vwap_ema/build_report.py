import json, hashlib
OUT = "/Users/brain/data/research/edge_desk_kb/r29_vwap_ema/"
N = json.load(open(OUT + "results_NQ.json")); E = json.load(open(OUT + "results_ES.json"))
V = ["X1", "X2", "X3", "X4", "V1", "V2", "V3", "V4", "M1"]
def verdict(v):
    n, e = N[v], E[v]
    if n["full"]["npt"] > 0 and n["design"]["npt"] > 0 and n["holdout"]["npt"] > 0 and n["holm"] < 0.10 and n["placebo"] < 0.05 and n["dbl"]["npt"] > 0 and e["full"]["npt"] > 0 and e["holdout"]["npt"] > 0: return "EDGE CANDIDATE"
    if n["full"]["npt"] > 0 and n["holdout"]["npt"] > 0 and (n["full"]["p"] < 0.05 or n["placebo"] < 0.05): return "WATCH"
    return "DEAD"
f = lambda x, k=2: f"{x:.{k}f}"
L = []
L.append("# r29 VWAP and EMA crosses, NQ and ES\n")
L.append("Research only. No orders, no broker calls. Spec frozen before the run: spec.json sha256 76ecfa721bebb111b7b3e86cecd23babe8895087f9925f73dfd5ada0f6b0a13a. Code: run_r29.py (sha256 359acba4fadb97d7c8f62c9e62a39018f910be8d2c85a0246b5acaab33f1c62f). Data: NQ.F and ES.F 1 minute bars, NQ %s to %s (%d valid sessions), ES %s to %s (%d). Holm count: 9 variants per market.\n" % (N["meta"]["first"], N["meta"]["last"], N["meta"]["days"], E["meta"]["first"], E["meta"]["last"], E["meta"]["days"]))
L.append("## Verdict table (NQ, ES in brackets)\n")
L.append("| Variant | Trades a day | Win rate | Net per trade | Net per day | t (week) | Chance score | Holdout net per trade | Holm adj p | Verdict |\n|---|---|---|---|---|---|---|---|---|---|")
for v in V:
    n, e = N[v], E[v]; g = lambda k, s=2: f"{f(n['full'][k] if k in n['full'] else 0, s)} ({f(e['full'][k], s)})"
    L.append(f"| {v} | {g('tpd')} | {f(n['full']['win']*100,0)}% ({f(e['full']['win']*100,0)}%) | {g('npt')} | {g('npd')} | {g('t')} | {f(n['placebo'],3)} ({f(e['placebo'],3)}) | {f(n['holdout']['npt'])} ({f(e['holdout']['npt'])}) | {f(n['holm'],3)} ({f(e['holm'],3)}) | {verdict(v)} |")
L.append("\nNet points are after costs, one contract, in index points (NQ 1 point is 20 dollars, 2 dollars for MNQ). Chance score is the share of 1,000 random per trade direction placebos that did at least as well as the real result (low is good).\n")
for name, R in (("NQ (main)", N), ("ES (replication)", E)):
    L.append(f"## Full detail, {name}\n")
    L.append("| Var | Trades | Win | Avg win | Avg loss | Net/trade | Net/day | Total | PF | Max DD | t |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for v in V + ["C30"]:
        x = R[v]["full"]; L.append(f"| {v} | {x['n']} | {f(x['win']*100,0)}% | {f(x['avgw'],1)} | {f(x['avgl'],1)} | {f(x['npt'])} | {f(x['npd'])} | {f(x['tot'],0)} | {f(x['pf'])} | {f(x['mdd'],0)} | {f(x['t'])} |")
    L.append("\n| Var | Design 16 to 21 net/trade (t) | Holdout 22 to 26 net/trade (t) | Last 2y net/day | Long net/trade | Short net/trade | +1 min latency net/trade | Double cost net/trade |\n|---|---|---|---|---|---|---|---|")
    for v in V + ["C30"]:
        x = R[v]; lt = f(x["lat1"]["npt"]) if x["lat1"] else "n/a"
        L.append(f"| {v} | {f(x['design']['npt'])} ({f(x['design']['t'])}) | {f(x['holdout']['npt'])} ({f(x['holdout']['t'])}) | {f(x['last2y']['npd'])} | {f(x['long']['npt'])} | {f(x['short']['npt'])} | {lt} | {f(x['dbl']['npt'])} |")
    L.append("")
L.append("## M1 against unfiltered C30, paired on the same days\n")
L.append("| Market | C30 net/day | M1 net/day | Paired diff per day | t (week) | Diff design | Diff holdout (t) | Trades kept / removed | Kept net/trade | Removed net/trade |\n|---|---|---|---|---|---|---|---|---|---|")
for nm, R in (("NQ", N), ("ES", E)):
    p = R["M1_paired"]; L.append(f"| {nm} | {f(p['c30_per_day'])} | {f(p['m1_per_day'])} | {f(p['diff_per_day'])} | {f(p['t'])} | {f(p['diff_design'])} | {f(p['diff_holdout'])} ({f(p['t_holdout'])}) | {p['kept']} / {p['removed']} | {f(p['kept_npt'])} | {f(p['removed_npt'])} |")
L.append("\n(NQ C30 net per trade 5.62 full and 8.12 in the holdout reproduces the desk figure of 8.12 for 2022 onward.)\n")
L.append(open(OUT + "prose.md").read())
open(OUT + "REPORT.md", "w").write("\n".join(L))
print("\n".join(L[:20])); print({v: verdict(v) for v in V}, {v: verdict(v) for v in V})
