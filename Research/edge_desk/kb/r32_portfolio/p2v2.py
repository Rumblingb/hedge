import sys, json, warnings; warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/r32_portfolio")
import numpy as np, pandas as pd
from engine2 import run, boot_idx
from p2_lib2 import *
print("band median", bw_med, flush=True)
P = 5000; T = 312; rows = []
for edge in ["back", "design", "zero", "half"]:
    D = design_days if edge == "design" else len(cal)
    idx = boot_idx(np.random.default_rng(3202), P, T, D)
    for size in (0, 1):
        for rp in (0.10, 0.15, 0.25, 0.40):
            risk = rp * MLL[size]
            for vn, (name, st) in variants.items():
                pnl, low, c = day_arrays(name, size, risk, 0.5 * DLL[size] if st else None, edge)
                r = run({size: pnl[idx]}, {size: low[idx]}, P, T, nslots=1, base_type=size, cps=(252,), track_first=True)
                s = r["snaps"][252]; passed = r["res1"] == 1
                pdays = r["pass_day"][passed] + 1
                ok60 = passed & (r["pass_day"] <= T - 61)
                blow = ((r["xfa_fail"] >= 0) & (r["xfa_fail"] <= r["pass_day"] + 60))[ok60].mean() if ok60.any() else np.nan
                rows.append(dict(edge=edge, size=["50K", "150K"][size], risk_pct=rp, risk_usd=risk, contracts=c, variant=vn,
                                 p_pass_first=passed.mean(), pass_rate_all=float(r["n_pass"].sum() / r["cum_fee"].size / max(1e-9, r["snaps"][252]["nbuy"].mean())),
                                 p_paid_given_funded=float(r["n_firstpay"].sum() / max(1.0, r["n_pass"].sum())),
                                 med_days_to_pass=float(np.median(pdays)) if len(pdays) else np.nan, p_blow60=blow,
                                 payouts12=float(s["pay"].mean()), fees12=float(s["fee"].mean()), net_month=float(s["net"].mean() / 12),
                                 net_med=float(np.median(s["net"])), net_p10=float(np.percentile(s["net"], 10)), p_neg=float((s["net"] < 0).mean()),
                                 p_payout=float((s["npay"] > 0).mean()), combines=float(s["nbuy"].mean())))
    print(edge, "done", flush=True)
df = pd.DataFrame(rows); df.to_csv(OUT + "p2v2_single.csv", index=False)
h = df[df.edge == "half"].sort_values("net_month", ascending=False); best = {}
for sz in ("50K", "150K"): best[sz] = h[h["size"] == sz].iloc[0].to_dict()
json.dump(best, open(OUT + "p2v2_best.json", "w"), indent=1, default=float)
print(json.dumps(best, indent=1, default=float))
P2 = 3000; T2 = 756; res = []
for edge in ("back", "half", "zero"):
    idx = boot_idx(np.random.default_rng(3203), P2, T2, len(cal)); arr = {}
    for sz in ("50K", "150K"):
        size = 0 if sz == "50K" else 1; b = best[sz]; name, st = variants[b["variant"]]
        pnl, low, c = day_arrays(name, size, b["risk_usd"], 0.5 * DLL[size] if st else None, edge)
        arr[size] = (pnl[idx], low[idx])
    for mode, sw in (("50K only", None), ("switch to 150K after 3 payouts", 3)):
        pn = {0: arr[0][0]}; lw = {0: arr[0][1]}
        if sw: pn[1] = arr[1][0]; lw[1] = arr[1][1]
        r = run(pn, lw, P2, T2, nslots=5, base_type=0, switch_after=sw, wallet0=500.0, cps=(252, 504, 756))
        for cp in (252, 504, 756):
            sn = r["snaps"][cp]; s = sn["net"]
            res.append(dict(edge=edge, mode=mode, month=cp // 21, p10=np.percentile(s, 10), median=np.median(s), p90=np.percentile(s, 90), mean=s.mean(),
                            p_neg=(s < 0).mean(), payouts=sn["pay"].mean(), fees=sn["fee"].mean(), alive=sn["alive"].mean()))
    print("fleet", edge, flush=True)
fd = pd.DataFrame(res); fd.to_csv(OUT + "p2v2_fleet.csv", index=False)
print(fd.round(2).to_string())
