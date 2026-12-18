import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/r30_newfamilies")
import numpy as np, pandas as pd
import run_r30 as R30
OUT = R30.OUT; VARS = R30.VARS
NQ = json.load(open(OUT + "results_NQ.json")); ES = json.load(open(OUT + "results_ES.json"))
SPEC_SHA = "32a775fb4bf4ce47a26e24bde9e222652960eab7dda45be0bb2f1c0c7ab828dd"

def verdict(v):
    x, e = NQ[v], ES[v]; f = x["full"]
    pos = f["npd"] > 0 and x["design"]["npd"] > 0 and x["holdout"]["npd"] > 0 and x["last2y"]["npd"] > 0
    if pos and f["t"] >= 2.0 and x["holm"] < 0.10 and x["dbl"]["npd"] > 0 and x["placebo"] <= 0.05 and e["holdout"]["npd"] > 0: return "EDGE CANDIDATE"
    if x["design"]["npd"] > 0 and x["holdout"]["npd"] > 0 and f["t"] >= 1.65: return "WATCH"
    return "DEAD"
V = {v: verdict(v) for v in VARS}
daily = pd.read_csv(OUT + "daily_NQ.csv", index_col=0); daily.index = pd.to_datetime(daily.index)
best = max(VARS, key=lambda v: NQ[v]["full"]["npd"])

# charts
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
cum = pd.read_csv(OUT + "cum_NQ.csv", index_col=0); cum.index = pd.to_datetime(cum.index)
fig, ax = plt.subplots(figsize=(9, 5), dpi=90)
for c in VARS: ax.plot(cum.index, cum[c], lw=1.0, label=c)
ax.plot(cum.index, cum["C30"], color="k", lw=2, label="C30 noise breakout"); ax.plot(cum.index, cum["F10_plain"], color="#c0392b", lw=2, ls="--", label="F10 portfolio plain")
ax.set_yscale("symlog", linthresh=1000); ax.axhline(0, color="#666", lw=0.5); ax.axvline(pd.Timestamp("2022-01-01"), color="#999", ls="--", lw=0.8)
ax.set_title("NQ cumulative net points, one contract, costs in (symlog axis, dashed = holdout start)", fontsize=9); ax.set_ylabel("net points"); ax.legend(fontsize=6, ncol=4); fig.tight_layout(); fig.savefig(OUT + "cum_net_NQ.png"); plt.close(fig)
fig, ax = plt.subplots(figsize=(9, 4.5), dpi=90); bins = np.arange(-200, 301, 10)
for nm, col in ((best, "#1b7"), ("C30", "#36c")):
    s = daily[nm]; s = s[s != 0].clip(-200, 300); ax.hist(s, bins=bins, alpha=0.55, color=col, label=f"{nm}: {len(s)} trading days of {len(daily)}, mean {daily[nm].mean():+.2f} a day over all days")
ax.axvline(40, color="k", ls="--", lw=0.8); ax.axvline(-40, color="k", ls="--", lw=0.8); ax.set_title(f"NQ daily net points on days with a trade: best variant {best} vs noise breakout C30 (dashed = +40 and -40)", fontsize=9)
ax.set_xlabel("net points in a day (clipped at -200 and 300)"); ax.set_ylabel("days"); ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(OUT + "daily_dist_best_vs_C30.png"); plt.close(fig)

# sizing extras on NQ
Rn = R30.run_market("NQ"); sess, U, d_hol = Rn["sess"], Rn["U"], Rn["d"][1]
risk_all, risk_h = [], []; ntr = 0
for D in U:
    for t in sess[D]["c30"]:
        r = (0.5 * t["band_width"] + 0.25) * 2.0; risk_all.append(r)
        if D.year >= 2022: risk_h.append(r)
rm_h = float(np.median(risk_h)); rm_a = float(np.median(risk_all)); c30h = daily["C30"][daily.index.year >= 2022]
sz = NQ["sizing"]["C30"]; h2 = NQ["sizing"]["H2"]
pnq_h = float(c30h.mean()); need_lo, need_hi = 40 / pnq_h, 50 / pnq_h
dd_one = NQ["C30"]["full"]["mdd"]; worst = float(daily["C30"].min()); worst_h = float(c30h.min())

def f(x, p=2): return f"{x:+.{p}f}"
def tab_main():
    L = ["| Variant | Trades a day | Win rate | Net per trade | NET PTS PER DAY | Share of days at least +40 | t (week) | Chance score | Holdout net a day | Verdict |", "|---|---|---|---|---|---|---|---|---|---|"]
    for v in VARS + ["C30"]:
        x, e = NQ[v], ES[v]; a, b = x["full"], e["full"]
        vd = V.get(v, "reference, the working edge")
        L.append(f"| {v} | {a['tpd']:.2f} [{b['tpd']:.2f}] | {a['win']*100:.0f}% [{b['win']*100:.0f}%] | {f(a['npt'])} [{f(b['npt'])}] | {f(a['npd'])} [{f(b['npd'])}] | {a['p40']*100:.1f}% [{b['p40']*100:.1f}%] | {f(a['t'])} [{f(b['t'])}] | {x['placebo']:.3f} [{e['placebo']:.3f}] | {f(x['holdout']['npd'])} [{f(e['holdout']['npd'])}] | {vd} |")
    return "\n".join(L)
def tab_detail(M, name):
    L = [f"| {name} | Avg win | Avg loss | Total | PF | Max DD (daily) | Share at most -40 | Design a day | Holdout a day | Last 2y a day | Long a day | Short a day | +1 min a day | Double cost a day | Holm p |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in VARS + ["C30"]:
        x = M[v]; a = x["full"]; l1 = x["lat1"]["npd"] if x["lat1"] else float("nan")
        L.append(f"| {v} | {a['avgw']:.1f} | {a['avgl']:.1f} | {a['tot']:.0f} | {a['pf']:.2f} | {a['mdd']:.0f} | {a['m40']*100:.1f}% | {f(x['design']['npd'])} | {f(x['holdout']['npd'])} | {f(x['last2y']['npd'])} | {f(x['long']['npd'])} | {f(x['short']['npd'])} | {f(l1)} | {f(x['dbl']['npd'])} | {x.get('holm', float('nan')):.3f} |")
    return "\n".join(L)
def tab_f10(M):
    F = M["F10"]; L = ["| Portfolio | Full a day | Design a day | Holdout a day | Last 2y a day | t (full) | Share +40 | Share -40 | Max DD |", "|---|---|---|---|---|---|---|---|---|"]
    for k, nm in (("plain", "Plain sum, selected families plus C30"), ("equal_risk", "Equal risk weights, selected plus C30"), ("families_only_plain", "Selected families only, no C30"), ("c30", "C30 alone")):
        s = F[k]; L.append(f"| {nm} | {f(s['full']['npd'])} | {f(s['design']['npd'])} | {f(s['holdout']['npd'])} | {f(s['last2y']['npd'])} | {f(s['full']['t'])} | {s['full']['p40']*100:.1f}% | {s['full']['m40']*100:.1f}% | {s['full']['mdd']:.0f} |")
    return "\n".join(L)

g8 = NQ["F8info"]; g8e = ES["F8info"]
n_cand = [v for v in VARS if V[v] == "EDGE CANDIDATE"]; n_watch = [v for v in VARS if V[v] == "WATCH"]
F10n = NQ["F10"]
txt = f"""# r30 new strategy families on NQ and ES (research only, no orders)

Date 6 Nov 2026. Spec frozen before any run: spec.json, sha256 {SPEC_SHA}. No variant was added after results. Holm count: 15 variants a market (F1a, F1b, F2a, F2b, F3a, F3b, F4, F5a, F5b, F6a, F6b, F7, F8a, F8b, F9). F10 is a portfolio and is not in the count. Data: NQ.F and ES.F 1 minute bars with volume, 2016 to 9 Oct 2026 (full plus ext), universe {NQ['meta']['days']} NQ sessions ({NQ['meta']['design_days']} design 2016 to 2021, {NQ['meta']['holdout_days']} holdout 2022 to 2026), same filters as r29 and noise_stop05. Costs per side NQ 0.25 + 0.305, ES 0.25 + 0.122, plus 1 tick on stop exits. All "net a day" numbers are in points for one contract, averaged over every session including days with no trade.

## Answer in short

* Target is 40 to 50 NQ points a day. The best new family result is F9 (early trend day classifier) at {f(NQ['F9']['full']['npd'])} points a day on NQ. That is about one thirtieth of the target. The noise breakout C30 earns {f(NQ['C30']['full']['npd'])} a day over the full period and {f(NQ['C30']['holdout']['npd'])} in the holdout.
* Edge candidates by the frozen rule: {', '.join(n_cand) if n_cand else 'none'}. Watch: {', '.join(n_watch) if n_watch else 'none'}. The other {15 - len(n_cand) - len(n_watch)} variants are dead.
* Nothing passes Holm. The lowest Holm adjusted p among the positive variants is {min(NQ[v]['holm'] for v in VARS if NQ[v]['full']['npd'] > 0):.2f}.
* 40 to 50 points a day is mostly a sizing question, not an edge question. See the sizing section.

## Verdict table, NQ with ES in brackets

{tab_main()}

Chance score is the share of 1,000 random direction flips (each trade's gross sign flipped, costs kept) that did at least as well as the real result; below 0.05 is good. Verdict rules (frozen): EDGE CANDIDATE needs net a day above zero in full, design, holdout and last 2 years, weekly t at least 2.0, Holm p below 0.10, double cost still positive, chance score at most 0.05 and ES holdout positive. WATCH needs design and holdout both positive and weekly t at least 1.65. Everything else is DEAD. F4 in brackets is the same trade scaled to ES points, so it is not an independent replication.

## Full detail, NQ

{tab_detail(NQ, 'NQ')}

## Full detail, ES replication

{tab_detail(ES, 'ES')}

## F8 cross asset lead

No rates or dollar series exist in cache/lse. The only cross asset series are GC.F (gold) and SI.F (silver), so F8 uses GC.F. The GC 15 minute return does not predict the next 15 minutes of NQ. Design period gross correlation {g8['gross']['design']['corr']:+.4f} (weekly t of the signed gross {g8['gross']['design']['t_week_signed']:+.2f}), holdout correlation {g8['gross']['holdout']['corr']:+.4f} (t {g8['gross']['holdout']['t_week_signed']:+.2f}). The fitted sign was positive, so the rule followed gold. The rule trades 23 times a day and costs alone are about 25 points a day, so F8a loses {abs(NQ['F8a']['full']['npd']):.1f} points a day. With the 2 standard deviation filter (F8b, 1.2 trades a day) it still loses. ES shows the same picture. The very small Holm p for F8a and F8b is the p of a significant loss, not a gain.

## F10 portfolio

Components chosen on the design period only (positive net a day 2016 to 2021): {', '.join(F10n['selected'])}, plus C30 always. ES chose {', '.join(ES['F10']['selected'])}. Equal risk weights: {', '.join(f'{k} {v:.2f}' for k, v in F10n['weights'].items())}.

NQ

{tab_f10(NQ)}

ES

{tab_f10(ES)}

Reading it: the plain portfolio shows {f(F10n['plain']['full']['npd'])} a day over the full period and {f(F10n['plain']['holdout']['npd'])} in the holdout, but C30 alone earns {f(F10n['c30']['holdout']['npd'])} in the holdout, and the selected new families on their own earn {f(F10n['families_only_plain']['holdout']['npd'])} in the holdout and {f(F10n['families_only_plain']['last2y']['npd'])} over the last 2 years with a weekly t of only {f(F10n['families_only_plain']['full']['t'])} in full. The new families add little real value to C30 and add a lot of day to day swing (share of days at or below minus 40 rises from {F10n['c30']['full']['m40']*100:.0f}% to {F10n['plain']['full']['m40']*100:.0f}%). Selection used the design period, so these holdout numbers are fair, but five of fifteen variants passing a positive design mean is what chance gives.

## Sizing: 40 to 50 points a day as a sizing question

Dollar facts: one NQ point is $20, one MNQ point is $2. 40 to 50 NQ points is $800 to $1,000 a day.

Points a day needed per MNQ, to make 40 to 50 NQ points ($800 to $1,000):

| MNQ contracts | MNQ points a day each needed |
|---|---|
| 1 | 400 to 500 |
| 5 | 80 to 100 |
| 10 (one NQ) | 40 to 50 |
| 20 | 20 to 25 |
| 50 | 8 to 10 |
| 60 to 70 | about 6 to 8 |

So with the noise breakout's edge (C30 holdout {pnq_h:.1f} NQ points a day per NQ contract), the target needs {need_lo:.1f} to {need_hi:.1f} NQ contracts, that is {need_lo*10:.0f} to {need_hi*10:.0f} MNQ, every day.

What C30 delivers at $300 risk a trade in MNQ (risk unit = 0.5 band widths plus one tick, the H2 stop distance; C30 itself has no hard stop, so this is a nominal risk unit): median {sz['med_mnq']:.0f} MNQ a trade, average {sz['avg_mnq']:.1f}. That delivers {sz['mnq_pts_per_day']:.1f} MNQ points a day, which is {sz['nq_equiv_pts_per_day']:.2f} NQ points equivalent, or ${sz['usd_per_day']:.0f} a day over the full period (holdout ${sz['holdout_usd']:.0f} a day, {sz['holdout_nq_equiv']:.2f} NQ points equivalent). H2 (with the stop, same sizing, stop tick included) gives {h2['nq_equiv_pts_per_day']:.2f} NQ points equivalent, ${h2['usd_per_day']:.0f} a day (holdout ${h2['holdout_usd']:.0f}). The median risk for one MNQ is ${rm_a:.0f} a trade (holdout ${rm_h:.0f}), so a $300 budget buys about {300/rm_h:.1f} MNQ in the holdout. A day of 40 NQ points equivalent happens on {sz['days_ge_40_nq']*100:.0f}% of days at this size.

To actually average 40 to 50 NQ points a day with C30 you would hold {need_lo:.1f} to {need_hi:.1f} NQ contracts; risk a trade would then be about ${need_lo*10*rm_h:,.0f} to ${need_hi*10*rm_h:,.0f} (median band risk, holdout). C30's worst day on one contract was {worst:.0f} points and its max drawdown {dd_one:.0f} points over the full period (the worst holdout day was {worst_h:.0f}), so at that size the worst day would be about {worst*need_hi:,.0f} NQ points and the drawdown {dd_one*need_hi:,.0f} points, around ${abs(dd_one)*need_hi*20:,.0f}. The target is reachable on paper as a size question, but only by taking risk that is about {need_lo*10*rm_h/300:.0f} to {need_hi*10*rm_h/300:.0f} times the $300 plan. The edge itself (5 to 8 points a day) is unchanged by size.

## Key findings

1. No new family reaches the target and none passes Holm. F9 (trend day classifier by 10:30) is the only WATCH: {f(NQ['F9']['full']['npt'])} points a trade over {NQ['F9']['full']['n']} trades (about {NQ['F9']['full']['n']/NQ['meta']['days']*100:.0f} per 100 days), design {f(NQ['F9']['design']['npd'])} and holdout {f(NQ['F9']['holdout']['npd'])} a day, chance score {NQ['F9']['placebo']:.3f}, but weekly t {f(NQ['F9']['full']['t'])}, Holm {NQ['F9']['holm']:.2f}, and ES shows only {f(ES['F9']['full']['npd'])} a day. Too few trades to trust.
2. Mean reversion families lose. Market Profile 80 percent rule (F1a), the NQ versus ES z score (F4), gap fill (F3) and the lunch fade (F6a) are flat or negative after costs; F6b (follow the morning trend) is also negative. F1b looks good in the holdout ({f(NQ['F1b']['holdout']['npd'])} a day) but lost {f(NQ['F1b']['design']['npd'])} a day in the design period, which is a regime flip, not an edge, and ES does not agree.
3. The 15:00 to 15:30 lead from r27 does not hold. F5a is {f(NQ['F5a']['full']['npd'])} a day (holdout {f(NQ['F5a']['holdout']['npd'])}). The filtered F5b is positive ({f(NQ['F5b']['full']['npd'])} a day, chance score {NQ['F5b']['placebo']:.3f}) but weekly t is only {f(NQ['F5b']['full']['t'])} and ES shows zero, so it stays DEAD under the frozen rule. It is a thin lead at best.
4. The cross asset lead from gold is nothing (correlation near zero), and initial balance extension (F2) and the opening reversal (F7, 62 trades) do not clear costs reliably. The noise breakout stays the working edge: C30 {f(NQ['C30']['holdout']['npd'])} a day in the holdout, weekly t {f(NQ['C30']['full']['t'])} over the full period, but on ES the same rule earns only {f(ES['C30']['full']['npd'])} ES points a day (about ${ES['C30']['full']['npd']*50:.0f} a day on one ES), so the edge is much weaker outside NQ.

## Method notes and limits

* Signals use completed bars, entries at the next 1 minute open, flat at the 15:55 open except F5 (exit at the 15:59 close, not shifted by the latency test), F6 (13:30 open), F7 (10:30 open), F8 (15 minutes later).
* If a stop and a target are both touched in one 1 minute bar the stop is taken. Stops fill at the stop price or the open if the bar opens through it, plus one extra tick of cost.
* Placebo flips the sign of each trade gross and keeps costs, so it tests direction only. For stop and target families this is an approximation.
* Weekly t uses weekly sums of daily net points. Holm uses the two sided p of that t, so a significant loss gets a small p as well.
* Latency +1 minute shifts entries and time exits one 1 minute bar later; resting stops and targets are not shifted.
* F1 value area uses typical price per 1 minute bar in 1 point bins, a volume at price proxy, not tick data.
* F4 is a dollar neutral NQ against ES trade sized in MNQ against MES, net in NQ points per NQ equivalent unit. It is one trade, so ES is a rescaling of the same result.
* C30 sizing for ES is not reported; the sizing section is NQ only.
* Files here: spec.json, run_r30.py, build_report.py, results_NQ.json, results_ES.json, cum_NQ.csv, cum_ES.csv, daily_NQ.csv, daily_ES.csv, cum_net_NQ.png, daily_dist_best_vs_C30.png, run.log.
"""
open(OUT + "REPORT.md", "w").write(txt)
json.dump(dict(V=V, best=best, rm_h=rm_h, rm_a=rm_a, need=[need_lo, need_hi], pnq_h=pnq_h, worst=worst, dd=dd_one), open(OUT + "verdicts.json", "w"), indent=1)
print(best, V); print(rm_h, rm_a, need_lo, need_hi, worst, dd_one, worst_h)
