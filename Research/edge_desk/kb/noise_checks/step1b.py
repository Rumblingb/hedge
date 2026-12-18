import sys, pickle, json
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
from core import *
S = pickle.load(open("/tmp/nc_step1.pkl", "rb")); T = S["T"]
end = pd.to_datetime(max(pd.to_datetime(t.date).max() for t in T.values()))
cut2 = (end - pd.Timedelta(days=730)).date()
def per(t, p):
    d = pd.to_datetime(t.date)
    if p == "design": return t[t.year <= 2021]
    if p == "holdout": return t[t.year >= 2022]
    if p == "last2y": return t[d >= pd.Timestamp(cut2)]
    return t
def weeks(t):
    d = pd.to_datetime(t.date); return max((d.max() - d.min()).days / 7, 1)
def core(t, cost_mult=1.0):
    p = t.gross_pts - COST * cost_mult
    gp, gl = p[p > 0].sum(), -p[p < 0].sum()
    return dict(n=len(t), wk=len(t) / weeks(t), win=(p > 0).mean() * 100, gross=t.gross_pts.mean(), net=p.mean(),
                tot=p.sum(), pf=gp / gl if gl > 0 else np.nan, dd=maxdd(p.values), perwk=p.sum() / weeks(t))
def no_top5(t):
    ds = t.groupby("date").pnl_pts.sum().sort_values(ascending=False)
    k = int(np.ceil(0.05 * len(ds))); drop = set(ds.index[:k])
    r = t[~t.date.isin(drop)]
    return r.pnl_pts.mean(), r.pnl_pts.sum(), k
rows = []; pv = {}
for k, t in T.items():
    for p in ("design", "holdout", "last2y", "full"):
        s = per(t, p); c = core(s)
        r = dict(variant=k, period=p, **c)
        if p in ("holdout", "design", "last2y"):
            r["net2x"] = core(s, 2.0)["net"]
            r["long"] = s[s.side > 0].pnl_pts.mean(); r["short"] = s[s.side < 0].pnl_pts.mean()
            r["nlong"] = int((s.side > 0).sum())
            r["p"], r["pl_mean"], r["pl_sd"] = signflip(s.gross_pts.values)
            r["net_x5"], r["tot_x5"], r["k5"] = no_top5(s)
            pv[(k, p)] = r["p"]
        rows.append(r)
R_ = pd.DataFrame(rows); R_.to_pickle("/tmp/nc_stats.pkl")
# Holm across 5 variants on holdout (and design) placebo p, floor 1/2001
for p in ("holdout", "design", "last2y"):
    ks = list(T); raw = np.array([max(pv[(k, p)], 1 / 2001) for k in ks]); order = np.argsort(raw)
    adj = np.empty(5); run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1, raw[i] * (5 - rank))); adj[i] = run
    for k, a in zip(ks, adj): R_.loc[(R_.variant == k) & (R_.period == p), "holm"] = a
R_.to_pickle("/tmp/nc_stats.pkl")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(R_.round(2).drop(columns=["pl_sd", "pl_mean"]).to_string(index=False))
