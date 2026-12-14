import sys, json, warnings; warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/r32_portfolio")
import numpy as np, pandas as pd
from engine import run, boot_idx, RULES
OUT = "/Users/brain/data/research/edge_desk_kb/r32_portfolio/"
F = "/Users/brain/data/research/edge_desk_kb/r32_futures/series/"
DLL = {0: 1000.0, 1: 3000.0}; MLL = {0: 2000.0, 1: 4500.0}
cal = pd.read_csv(F + "N2.csv", parse_dates=["date"]).date
cal_pos = {d: i for i, d in enumerate(cal)}
def load(n):
    t = pd.read_parquet(F + f"trades_{n}.parquet"); t["date"] = pd.to_datetime(t["date"])
    t = t.sort_values(["date", "exit_min"]); t["R"] = t.net / (0.5 * t.bw); t["di"] = t.date.map(cal_pos)
    return t
TR = {"N2": load("N2"), "N7": load("N7")}
bw_med = float(TR["N2"][TR["N2"].date >= TR["N2"].date.max() - pd.Timedelta(days=730)].bw.median())
bw_all = float(TR["N2"].bw.median())
print("band median last 2y", bw_med, "all", bw_all)
DESIGN_END = pd.Timestamp("2021-12-31")
design_days = int((cal <= DESIGN_END).sum())
def day_arrays(name, size, risk, stop, edge):
    t = TR[name]; mean_all = t.R.mean()
    shift = {"back": 0.0, "design": 0.0, "zero": mean_all, "half": 0.5 * mean_all}[edge]
    D = design_days if edge == "design" else len(cal)
    c = max(1, int(round(risk / bw_med))); k = bw_med * c
    pnl = np.zeros(D); low = np.zeros(D)
    sub = t[t.di < D]
    for di, g in sub.groupby("di"):
        run_ = 0.0; lo = 0.0
        for r in (g.R.values - shift):
            if stop is not None and run_ <= -stop: break
            run_ += r * k; lo = min(lo, run_)
        pnl[di] = run_; low[di] = lo
    dll = DLL[size]
    pnl = np.maximum(pnl, -dll); low = np.maximum(np.minimum(low, pnl), -dll)
    return pnl, low, c
P = 5000; T = 312; CP = (252,)
rows = []
variants = {"base": ("N2", False), "a_N7": ("N7", False), "b_daily_stop": ("N2", True), "a+b": ("N7", True)}
edges = ["back", "design", "zero", "half"]
for edge in edges:
    D = design_days if edge == "design" else len(cal)
    idx = boot_idx(np.random.default_rng(3202), P, T, D)
    for size in (0, 1):
        for rp in (0.10, 0.15, 0.25, 0.40):
            risk = rp * MLL[size]
            for vn, (name, st) in variants.items():
                stop = 0.5 * DLL[size] if st else None
                pnl, low, c = day_arrays(name, size, risk, stop, edge)
                r = run({0: pnl[idx]} if size == 0 else {1: pnl[idx]}, {0: low[idx]} if size == 0 else {1: low[idx]}, P, T, nslots=1, base_type=size, cps=CP, track_first=True)
                s = r["snaps"][252]
                passed = r["res1"] == 1
                pdays = r["pass_day"][passed] + 1
                ok60 = passed & (r["pass_day"] <= T - 61)
                blow = ((r["xfa_fail"] >= 0) & (r["xfa_fail"] <= r["pass_day"] + 60))[ok60].mean() if ok60.any() else np.nan
                rows.append(dict(edge=edge, size=["50K", "150K"][size], risk_pct=rp, risk_usd=risk, contracts=c, variant=vn,
                                 p_pass=passed.mean(), p_fail_first=(r["res1"] == -1).mean(), med_days_to_pass=float(np.median(pdays)) if len(pdays) else np.nan,
                                 p_blow60=blow, payouts12=float(s["pay"].mean()), fees12=float(s["fee"].mean()),
                                 net_month=float(s["net"].mean() / 12), net_p10=float(np.percentile(s["net"], 10)), net_med=float(np.median(s["net"])),
                                 p_payout=float((s["npay"] > 0).mean()), combines=float(s["nbuy"].mean())))
    print(edge, "done", flush=True)
df = pd.DataFrame(rows); df.to_csv(OUT + "p2_single.csv", index=False)
# best per size on half edge
h = df[df.edge == "half"].sort_values("net_month", ascending=False)
best = {}
for sz in ("50K", "150K"):
    b = h[h["size"] == sz].iloc[0]; best[sz] = b.to_dict()
json.dump(best, open(OUT + "p2_best.json", "w"), indent=1, default=float)
print(json.dumps(best, indent=1, default=float))
# ---------- fleet
P2 = 3000; T2 = 756; res = []
def getsetting(sz):
    b = best[sz]; size = 0 if sz == "50K" else 1
    return size, b["risk_usd"], b["variant"]
for edge in ("back", "half", "zero"):
    idx = boot_idx(np.random.default_rng(3203), P2, T2, len(cal))
    arr = {}
    for sz in ("50K", "150K"):
        size, risk, vn = getsetting(sz); name, st = variants[vn]
        pnl, low, c = day_arrays(name, size, risk, 0.5 * DLL[size] if st else None, edge)
        arr[size] = (pnl[idx], low[idx])
    for mode, sw in (("50K only", None), ("switch to 150K after 3 payouts", 3)):
        pn = {0: arr[0][0]}; lw = {0: arr[0][1]}
        if sw: pn[1] = arr[1][0]; lw[1] = arr[1][1]
        r = run(pn, lw, P2, T2, nslots=5, base_type=0, switch_after=sw, wallet0=4 * 95.0, cps=(252, 504, 756))
        for cp in (252, 504, 756):
            s = r["snaps"][cp]["net"]
            res.append(dict(edge=edge, mode=mode, month=cp // 21, p10=np.percentile(s, 10), median=np.median(s), p90=np.percentile(s, 90), mean=s.mean(),
                            p_pos=(s > 0).mean(), payouts=r["snaps"][cp]["pay"].mean(), fees=r["snaps"][cp]["fee"].mean(), alive=r["snaps"][cp]["alive"].mean()))
    print("fleet", edge, flush=True)
fd = pd.DataFrame(res); fd.to_csv(OUT + "p2_fleet.csv", index=False)
print(fd.round(0).to_string())
