"""H-C: plain published noise rule on Alpaca tradable assets we hold 5 minute bars for. Follows PREREG.md."""
from engine import *
N = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; LSE = ROOT + "/cache/lse/"
A = {"QQQ": (N + "QQQ_5m.parquet", 2), "SPY": (N + "SPY_5m.parquet", 2)}
A.update({s: (LSE + f"{s}_5m.parquet", 4) for s in ("AAPL", "AMZN", "AVGO", "GOOGL", "META", "MSFT", "NVDA")})
rows = []
for s, (p, bp) in A.items():
    d = load([p]); days, pc, skip = session_days(d, 570, 960, 5); dates, M = noise_matrix(days, 570, 960, 5)
    t = run(days, dates, M, pc, skip, 570, list(range(600, 931, 30)), 955, bar=5)
    t["g_bp"] = t.gross / t.entry * 1e4; t["n_bp"] = t.g_bp - bp; h = len(t) // 2
    dd = t.n_bp.groupby(t.date).sum(); wk = pd.Series(dd.values, index=pd.to_datetime(list(dd.index))); w = wk.groupby([wk.index.isocalendar().year.values, wk.index.isocalendar().week.values]).sum()
    rows.append(dict(asset=s, first=str(t.date.min()), last=str(t.date.max()), days=len(dates), skipped=len(skip), trades=len(t), win=(t.n_bp > 0).mean() * 100, gross_bp=t.g_bp.mean(), cost_bp=bp, net_bp=t.n_bp.mean(),
                     net_2x_cost=(t.g_bp - 2 * bp).mean(), half1=t.n_bp[:h].mean(), half2=t.n_bp[h:].mean(), t_week=w.mean() / (w.std(ddof=1) / np.sqrt(len(w))), long_bp=t.n_bp[t.side > 0].mean(), short_bp=t.n_bp[t.side < 0].mean(),
                     p_flip=signflip(t.g_bp.values, bp), last2y=t.n_bp[pd.to_datetime(t.date) >= pd.Timestamp("2024-10-10")].mean()))
    t.to_csv(N + f"trades_{s}.csv", index=False)
R = pd.DataFrame(rows); raw = R.p_flip.values; order = np.argsort(raw); adj = np.empty(len(raw)); runmax = 0
for rank, i in enumerate(order): runmax = max(runmax, min(1, raw[i] * (len(raw) - rank))); adj[i] = runmax
R["p_holm"] = adj; R["pass"] = (R.net_bp > 0) & (R.half1 > 0) & (R.half2 > 0) & (R.p_holm <= 0.10) & (R.net_2x_cost > 0)
R.to_csv(N + "alpaca_assets.csv", index=False); pd.set_option("display.width", 260); print(R.round(3).to_string(index=False))
