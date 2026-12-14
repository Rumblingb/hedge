import sys, json, warnings; warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/r32_portfolio")
import numpy as np, pandas as pd
import p2_lib as L
import engine
from engine import run, boot_idx
FM = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
for _k in (0, 1): engine.RULES[_k]['fee'] *= FM
SUF = '' if FM == 1.0 else f'_fee{int(FM)}x'
OUT = L.OUT
best = json.load(open(OUT + "p2_best.json"))
P = 3000; M = 60; DPM = 21; T = M * DPM
rng = np.random.default_rng(3203)
mb = pd.read_csv(OUT + "p1_ball_monthly.csv", index_col=0, parse_dates=True).iloc[:, 0].values
spy_d = pd.read_csv("/Users/brain/data/research/edge_desk_kb/r27_portfolio/daily_returns.csv", index_col=0, parse_dates=True).SPY
spy_m = ((1 + spy_d).resample("ME").prod() - 1).values
def gov(dd):
    return np.where(dd <= 0.10, 1.0, np.maximum(0.25, 1 - (dd - 0.10) / 0.15 * 0.75))
def mblocks(arr, n, shape, blk=3):
    P_, M_ = shape; nb = -(-M_ // blk)
    st = rng.integers(0, len(arr) - blk + 1, (P_, nb))
    return arr[(st[:, :, None] + np.arange(blk)).reshape(P_, -1)[:, :M_]]
LEV = 1.2   # 12% vol cap over the 10% vol base book; half Kelly of the planning case is far above the cap so the cap binds
KP = {0.0: "zero edge", 0.5: "half edge", 1.0: "backtest edge"}
edgename = {"back": 1.0, "half": 0.5, "zero": 0.0}
variants = L.variants
results = {}; fans = {}
for edge, k in edgename.items():
    idx = boot_idx(np.random.default_rng(3203), P, T, len(L.cal))
    arr = {}
    for sz in ("50K", "150K"):
        size = 0 if sz == "50K" else 1; b = best[sz]; name, st = variants[b["variant"]]
        pnl, low, c = L.day_arrays(name, size, b["risk_usd"], 0.5 * L.DLL[size] if st else None, edge)
        arr[size] = (pnl[idx], low[idx])
    # broker monthly returns with edge factor
    mu = mb.mean(); rb = mblocks(mb, P, (P, M)); rb = rb - mu + k * mu
    sp = mblocks(spy_m, P, (P, M))
    for budget in (0, 300, 1000):
        r = run({0: arr[0][0], 1: arr[1][0]}, {0: arr[0][1], 1: arr[1][1]}, P, T, nslots=5, base_type=0, switch_after=3,
                wallet0=500.0 if budget == 0 else 0.0, budget=float(budget), sweep=budget > 0, cps=(), monthly=True)
        B = np.zeros(P); idxv = np.ones(P); pk = np.ones(P); W = np.zeros((P, M)); Bcomp = np.zeros((P, M))
        for m in range(M):
            B = B + r["b_in"][:, m] + r["c_in"][:, m]
            g = gov(1 - idxv / pk)
            ret = LEV * g * rb[:, m]
            B = B * (1 + ret); idxv = idxv * (1 + ret); pk = np.maximum(pk, idxv)
            W[:, m] = B + r["fw_m"][:, m]
        # SPY benchmark: same cash flows
        S = np.zeros(P); WS = np.zeros((P, M))
        for m in range(M):
            inflow = (500.0 if m == 0 else 0.0) if budget == 0 else float(budget)
            S = (S + inflow) * (1 + sp[:, m]); WS[:, m] = S
        seed = 500.0 if budget == 0 else 0.0
        own_in = seed + budget * M
        # attribution
        contrib = own_in - r["fee_wallet"]
        payouts = r["cum_pay"] - r["fee_fund"]
        final = W[:, -1]; comp = final - contrib - payouts
        def hit(Wm, months):
            return float((Wm[:, :months].max(1) >= 100000).mean())
        hm = (W >= 100000); first = np.where(hm.any(1), hm.argmax(1) + 1, 0)
        out = dict(edge=edge, budget=budget,
                   P2=hit(W, 24), P3=hit(W, 36), P5=hit(W, 60), med_months_to_100k=float(np.median(first[first > 0])) if (first > 0).any() else np.nan,
                   w_y1=float(np.median(W[:, 11])), w_y2=float(np.median(W[:, 23])), w_y3=float(np.median(W[:, 35])), w_y4=float(np.median(W[:, 47])), w_y5=float(np.median(W[:, 59])),
                   mean_final=float(final.mean()), p90_final=float(np.percentile(final, 90)), p10_final=float(np.percentile(final, 10)),
                   sh_contrib=float(contrib.mean() / final.mean()), sh_payouts=float(payouts.mean() / final.mean()), sh_broker=float(comp.mean() / final.mean()),
                   spy_P2=hit(WS, 24), spy_P3=hit(WS, 36), spy_P5=hit(WS, 60), spy_w_y1=float(np.median(WS[:, 11])), spy_w_y3=float(np.median(WS[:, 35])), spy_w_y5=float(np.median(WS[:, 59])),
                   p_final_below_own=float((final < own_in).mean()), own_in=own_in)
        results[(edge, budget)] = out
        if budget == 300: fans[edge] = np.percentile(W, [10, 25, 50, 75, 90], axis=0)
        print(edge, budget, {a: round(b, 3) if isinstance(b, float) else b for a, b in out.items() if a in ("P2", "P3", "P5", "w_y3", "w_y5", "spy_w_y5", "sh_payouts")}, flush=True)
df = pd.DataFrame(list(results.values())); df.to_csv(OUT + f"p3_path{SUF}.csv", index=False)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
x = np.arange(1, M + 1) / 12
for a, (edge, f) in zip(ax, fans.items()):
    a.fill_between(x, f[0], f[4], alpha=0.18, label="p10 to p90"); a.fill_between(x, f[1], f[3], alpha=0.3, label="p25 to p75"); a.plot(x, f[2], label="median")
    a.axhline(100000, ls="--", lw=0.8, color="grey"); a.set_yscale("symlog", linthresh=1000); a.set_title({"back": "backtest edge", "half": "half edge", "zero": "zero edge"}[edge], fontsize=9); a.set_xlabel("years")
ax[0].set_ylabel("wealth, $ (log above 1k)"); ax[0].legend(fontsize=7); fig.suptitle("Path to $100,000 with $300 a month (3,000 paths)", fontsize=10)
fig.tight_layout(); fig.savefig(OUT + f"path_fans_300{SUF}.png", dpi=90)
