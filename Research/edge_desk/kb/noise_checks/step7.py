import sys, pickle
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
from core import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = pickle.load(open("/tmp/nc_step1.pkl", "rb")); T = dict(S["T"]); H = pickle.load(open("/tmp/nc_step6.pkl", "rb"))["H"]
R0 = pd.read_pickle("/tmp/nc_stats.pkl")
end = max(pd.to_datetime(t.date).max() for t in T.values()); cut2 = (end - pd.Timedelta(days=730)).date()
def per(t, p):
    d = pd.to_datetime(t.date)
    return {"design": t[t.year <= 2021], "holdout": t[t.year >= 2022], "last2y": t[d >= pd.Timestamp(cut2)]}.get(p, t)
def weeks(t): d = pd.to_datetime(t.date); return max((d.max() - d.min()).days / 7, 1)
def core_(t, m=1.0):
    p = t.gross_pts - COST * m; gp, gl = p[p > 0].sum(), -p[p < 0].sum()
    return dict(n=len(t), wk=len(t) / weeks(t), win=(p > 0).mean() * 100, gross=t.gross_pts.mean(), net=p.mean(), tot=p.sum(),
                pf=gp / gl if gl > 0 else np.nan, dd=maxdd(p.values), perwk=p.sum() / weeks(t))
def no5(t):
    ds = t.groupby("date").pnl_pts.sum().sort_values(ascending=False); k = int(np.ceil(0.05 * len(ds)))
    r = t[~t.date.isin(set(ds.index[:k]))]; return r.pnl_pts.mean(), k
rows = []
for k, t in H.items():
    for p in ("design", "holdout", "last2y", "full"):
        s = per(t, p); r = dict(variant=k, period=p, **core_(s))
        if p != "full":
            r["net2x"] = core_(s, 2.0)["net"]; r["long"] = s[s.side > 0].pnl_pts.mean(); r["short"] = s[s.side < 0].pnl_pts.mean()
            r["nlong"] = int((s.side > 0).sum()); r["p"], _, _ = signflip(s.gross_pts.values); r["net_x5"], r["k5"] = no5(s)
        rows.append(r)
R1 = pd.DataFrame(rows)
A = pd.concat([R0, R1], ignore_index=True)
for p in ("holdout", "design", "last2y"):
    sub = A[(A.period == p) & A.p.notna() & A.variant.isin(["C30", "C30_off", "C15", "C10", "C5", "H1", "H2"])]
    raw = np.maximum(sub.p.values, 1 / 2001); order = np.argsort(raw); m = len(raw); adj = np.empty(m); run = 0
    for rank, i in enumerate(order): run = max(run, min(1, raw[i] * (m - rank))); adj[i] = run
    A.loc[sub.index, "holm7"] = adj
A.to_pickle("/tmp/nc_stats2.pkl")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(A[A.variant.isin(["C30", "H1", "H2"])].round(3).drop(columns=["pl_mean", "pl_sd", "holm", "nlong", "k5"], errors="ignore").to_string(index=False))
# chart days
files = open(f"{OUT}/chart_files.txt").read().split("\n")
cd = [(f[:10], f.split("_")[1]) for f in files if f[:2] == "20"]
dayp = {k: t.assign(d=t.date.astype(str)).groupby("d").pnl_pts.sum() for k, t in {**T, **H}.items()}
L = ["| Day | type | C30 | C5 | H1 | H2 |", "|---|---|---|---|---|---|"]
for d, lab in cd:
    L.append(f"| {d} | {lab} | " + " | ".join(f"{dayp[k].get(d, 0.0):+.1f}" for k in ("C30", "C5", "H1", "H2")) + " |")
L.append("| total of the 12 days | | " + " | ".join(f"{sum(dayp[k].get(d, 0.0) for d, _ in cd):+.0f}" for k in ("C30", "C5", "H1", "H2")) + " |")
open("/tmp/nc_days.md", "w").write("\n".join(L)); print("\n".join(L))
# chart
fig, ax = plt.subplots(figsize=(12, 7), dpi=100)
for k, col, lw in (("C30", "#0f172a", 2.4), ("H1", "#dc2626", 1.8), ("H2", "#94a3b8", 1.4)):
    t = {**T, **H}[k]; s = t.groupby(pd.to_datetime(t.date)).pnl_pts.sum().cumsum()
    ax.plot(s.index, s.values, color=col, lw=lw, label=f"{k} ({s.iloc[-1]:+.0f})")
ax.axvline(pd.Timestamp("2022-01-01"), color="#cbd5e1", ls="--")
ax.set_title("POST HOC LEAD H1 (entries at :00 and :30, exits checked every 5 minutes) vs C30, cumulative net points", fontsize=12)
ax.set_ylabel("cumulative net points per contract"); ax.legend(loc="upper left", frameon=False)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(f"{OUT}/H1_vs_C30_cumulative.png"); plt.close(fig)
