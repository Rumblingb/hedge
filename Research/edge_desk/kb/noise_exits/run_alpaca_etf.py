"""H-E: data check (Alpaca QQQ vs LSE QQQ), then the plain noise rule on the 12 ETF family. Follows the PREREG addendum."""
from engine import *
N = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; AB = N + "alpaca_bars/"; BP = 2
def one(path):
    d = load([path])
    if "alpaca_bars" in path:   # amendment: drop early close days (after hours prints make them look like full sessions)
        r = d[(d["mod"] >= 570) & (d["mod"] < 960)]; tot = r.groupby("et_date").volume.sum(); late = r[r["mod"] >= 785].groupby("et_date").volume.sum().reindex(tot.index, fill_value=0)
        d = d[~d["et_date"].isin(set(tot.index[(late / tot) < 0.10]))]
    days, pc, skip = session_days(d, 570, 960, 5); dates, M = noise_matrix(days, 570, 960, 5)
    t = run(days, dates, M, pc, skip, 570, list(range(600, 931, 30)), 955, bar=5); t["g_bp"] = t.gross / t.entry * 1e4; t["n_bp"] = t.g_bp - BP
    return t, len(dates), len(skip)
a, na, _ = one(AB + "QQQ_5m.parquet"); l, nl, _ = one(N + "QQQ_5m.parquet")
ja = a.n_bp.groupby(a.date).sum(); jl = l.n_bp.groupby(l.date).sum(); j = pd.concat([ja, jl], axis=1, keys=["alpaca", "lse"]).fillna(0)
ra = pd.read_parquet(AB + "QQQ_5m.parquet").set_index("ts"); rl = pd.read_parquet(N + "QQQ_5m.parquet").set_index("ts"); c = ra.join(rl, lsuffix="_a", rsuffix="_l", how="inner")
rth = c[(c.index.tz_convert("America/New_York").hour * 60 + c.index.tz_convert("America/New_York").minute).isin(range(570, 960))]
diff = abs(a.n_bp.sum() / l.n_bp.sum() - 1) * 100
print(f"DATA CHECK QQQ: session days alpaca {na} lse {nl}; shared session bars {len(rth)}; median abs close gap {((rth.close_a/rth.close_l-1).abs().median()*1e4):.2f} bp; bars with gap over 5bp {((rth.close_a/rth.close_l-1).abs()>5e-4).mean()*100:.2f}%")
print(f"  rule on alpaca: {len(a)} trades, net {a.n_bp.mean():+.2f} bp a trade, total {a.n_bp.sum():+.0f} bp | on lse: {len(l)} trades, {l.n_bp.mean():+.2f}, total {l.n_bp.sum():+.0f} | totals differ {diff:.1f}% | daily corr {j.alpaca.corr(j.lse):.3f}")
if diff > 10: print("STOP: over the 10% bar in the prereg. Family not run."); raise SystemExit
rows = []
for s in ("IWM", "DIA", "TLT", "IEF", "GLD", "SLV", "USO", "UNG", "FXE", "EEM", "XLE", "XLF"):
    if not os.path.exists(AB + f"{s}_5m.parquet"): print(s, "no data"); continue
    t, nd, ns = one(AB + f"{s}_5m.parquet"); h = len(t) // 2; t.to_csv(N + f"trades_alpaca_{s}.csv", index=False)
    dd = t.n_bp.groupby(t.date).sum(); wk = pd.Series(dd.values, index=pd.to_datetime(list(dd.index))); w = wk.groupby([wk.index.isocalendar().year.values, wk.index.isocalendar().week.values]).sum()
    rows.append(dict(asset=s, days=nd, skipped=ns, trades=len(t), win=(t.n_bp > 0).mean() * 100, gross_bp=t.g_bp.mean(), net_bp=t.n_bp.mean(), net_2x_cost=(t.g_bp - 2 * BP).mean(), half1=t.n_bp[:h].mean(), half2=t.n_bp[h:].mean(),
                     t_week=w.mean() / (w.std(ddof=1) / np.sqrt(len(w))), last1y=t.n_bp[pd.to_datetime(t.date) >= pd.Timestamp("2025-10-10")].mean(), p_flip=signflip(t.g_bp.values, BP)))
R = pd.DataFrame(rows); raw = R.p_flip.values; order = np.argsort(raw); adj = np.empty(len(raw)); mx = 0
for rank, i in enumerate(order): mx = max(mx, min(1, raw[i] * (len(raw) - rank))); adj[i] = mx
R["p_holm"] = adj; R["pass"] = (R.net_bp > 0) & (R.half1 > 0) & (R.half2 > 0) & (R.p_holm <= 0.10) & (R.net_2x_cost > 0)
R.to_csv(N + "alpaca_etf_family.csv", index=False); pd.set_option("display.width", 250); print(R.round(3).to_string(index=False))
