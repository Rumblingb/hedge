from r31lib import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import norm
A_ = json.load(open(OUT + "results_A.json")); BI = json.load(open(OUT + "results_B_intra.json")); BD = json.load(open(OUT + "results_B_daily.json"))
names = []; rec = {}
for k, v in BI.items():
    if k == "spec_sha": continue
    a = v["all"]; rec[k] = dict(kind="intra", n=a["n"], rate=f'{a["per_day"]:.2f}/day', win=a["win"], net=a["net"], unit="pts", t=a["t"], sharpe=a["net_day"], chance=v["placebo"]["chance"],
        des=v["design"]["net"], hold=v["holdout"]["net"], l2=v["last2"]["net"], lat=v["latency"]["net"], dbl=v["dbl"]["net"], gross=a["gross"], cost=a["cost"])
for k, v in BD.items():
    if k in ("spec_sha", "bh", "IBS"): continue
    a = v["all"]; rec[k] = dict(kind="daily", n=a["n"], rate=f'{a["per_year"]:.1f}/yr', win=a["win"], net=a["net"], unit="%", t=a["t"], sharpe=v["port"]["sharpe"], chance=v["placebo"]["chance"],
        des=v["design"]["net"], hold=v["holdout"]["net"], l2=v["last2"]["net"], lat=v["latency"]["net"], dbl=v["dbl"]["net"], gross=a["gross"], cost=a["cost"])
keys = list(rec); ps = np.array([1 - norm.cdf(rec[k]["t"]) if rec[k]["t"] == rec[k]["t"] else 1.0 for k in keys]); adj = holm(ps)
print("HOLM COUNT", len(keys), flush=True)
def verdict(r):
    ok = r["net"] > 0 and r["t"] >= 2 and r["des"] > 0 and r["hold"] > 0 and r["l2"] > 0 and r["lat"] > 0 and r["dbl"] > 0 and r["chance"] <= 0.05
    if ok: return "EDGE CANDIDATE"
    if r["net"] > 0 and (r["t"] >= 1.5 or (r["hold"] > 0 and r["chance"] <= 0.10)): return "WATCH"
    return "DEAD"
for i, k in enumerate(keys): rec[k]["p1"] = float(ps[i]); rec[k]["holm"] = float(adj[i]); rec[k]["verdict"] = verdict(rec[k])
json.dump(rec, open(OUT + "verdicts.json", "w"), indent=1, default=float)
for k in keys:
    r = rec[k]; print(k, r["n"], round(r["win"], 3), round(r["net"], 3), round(r["t"], 2), round(r["sharpe"], 2), round(r["chance"], 3), round(r["hold"], 3), "holm", round(r["holm"], 4), r["verdict"])
# chart 1
fig, ax = plt.subplots(1, 2, figsize=(10, 4), dpi=90)
lab = ["38%", "50%", "62%", "100%"]; w = 0.2
series = [("NQ 5m 2xATR", A_["A_intra_NQ_k2_all"], "#36c"), ("ES 5m 2xATR", A_["A_intra_ES_k2_all"], "#8ac"), ("Daily 2 sigma up", A_["A_daily_2_up"], "#2a7"), ("Daily 2 sigma down", A_["A_daily_2_down"], "#c33")]
for i, (nm, d, c) in enumerate(series):
    ax[0].bar(np.arange(4) + (i - 1.5) * w, [d[f"p{int(f*1000)}"] * 100 for f in LV], w, label=nm, color=c)
ax[0].set_xticks(range(4)); ax[0].set_xticklabels(lab); ax[0].set_ylabel("% of impulses"); ax[0].set_title("Retraces this far BEFORE a new extreme", fontsize=9); ax[0].legend(fontsize=7)
sw = [("NQ 5m 2xATR", A_["S_intra_NQ_k2"], "#36c"), ("ES 5m 2xATR", A_["S_intra_ES_k2"], "#8ac"), ("Daily 2 sigma up", A_["S_daily_2_up"], "#2a7"), ("Daily 2 sigma down", A_["S_daily_2_down"], "#c33")]
lab2 = ["50%", "62%", "100%", "new extreme\nfirst"]
for i, (nm, d, c) in enumerate(sw):
    ax[1].bar(np.arange(4) + (i - 1.5) * w, [d["cond_p50"] * 100, d["cond_p62"] * 100, d["cond_p100"] * 100, d["cond_p_resume"] * 100], w, label=nm, color=c)
ax[1].set_xticks(range(4)); ax[1].set_xticklabels(lab2, fontsize=8); ax[1].set_title("After a 38% pullback of the running leg, share that go on to...", fontsize=9)
fig.tight_layout(); fig.savefig(OUT + "chart_retracement.png"); print("chart1 saved")
