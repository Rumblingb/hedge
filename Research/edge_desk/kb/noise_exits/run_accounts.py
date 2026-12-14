"""H-D: one Topstep 50K account at several micros against several copied accounts. Rules from mf/topstep.py. Follows PREREG.md.
Source days: NQ noise rule, holdout 2022 to Oct 2026 (published exit, and the 0.5 stop at the primary slippage as a risk tool).
Paths: 252 trading days from 10 day blocks. Two worlds: backtest as is, and each trade's net cut by half the average trade."""
from engine import *
import pickle
from mf import topstep as TS
N = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; K = pickle.load(open(N + "keep.pkl", "rb")); COST = 1.11
import core as C
DAYS = C.prepare(True)[0]
def mae_pts(t):
    """Worst move against each trade in points, from the 1 minute bars between its entry and exit."""
    out = []
    for r in t.itertuples():
        a = DAYS[r.date]; m = (a["mod"] >= r.e_mod) & (a["mod"] <= r.x_mod)
        out.append(max(r.entry - a["low"][m].min(), 0.0) if r.side > 0 else max(a["high"][m].max() - r.entry, 0.0))
    return np.array(out)
def day_pnl_intraday(tbd, day, pol):
    """Replaces mf.topstep.day_pnl_usd: the daily loss limit is also hit when the open loss inside a trade reaches it."""
    c = int(pol.risk_usd // 2); tot, n = 0.0, 0
    for pnl, mae in tbd.get(day, []):
        n += 1
        if tot - mae * 2.0 * c <= -pol.dll: return -pol.dll, n
        tot += pnl * 2.0 * c
        if tot <= -pol.dll: return -pol.dll, n
    return tot, n
TS.day_pnl_usd = day_pnl_intraday
def source(key, haircut):
    t, dser = K[key]; t = t[pd.to_datetime(t.date).dt.year >= 2022].copy(); net = t.gross - COST; t["mae"] = mae_pts(t)
    if haircut: net = net - 0.5 * net.mean()
    t["net"] = net; by = {d: list(zip(g.net, g.mae)) for d, g in t.groupby("date")}; dates = [d for d in dser.index if pd.Timestamp(d).year >= 2022]
    return [by.get(d, []) for d in dates], float(net.mean()), len(net)
rng = np.random.default_rng(3); PATHS, H, B = 2000, 252, 10; rows = []
SIZES = [1, 2, 3, 5, 10, 15, 20]
for key, lab in (("NQ", "BASE"), ("NQ", "STOP")):
    for hc in (False, True):
        src, mean_tr, ntr = source((key, lab), hc); L = len(src); res = {c: [] for c in SIZES}
        for _ in range(PATHS):
            starts = rng.integers(0, L - B, H // B + 1); seq = [src[s + k] for s in starts for k in range(B)][:H]
            tbd = {i: seq[i] for i in range(H)}; days = list(range(H)); weeks = [i // 5 for i in days]
            for c in SIZES:
                pol = TS.Policy(risk_usd=2.0 * c, **{k: v for k, v in TS.SIZES["50K"].items()})
                r = TS.run_fleet(days, tbd, pol, weeks, n_accounts=1, horizon_days=H, stagger=0); res[c].append((r["net"], r["paid"], r["fees"], r["payouts"], r["combines"]))
        for c in SIZES:
            a = np.array(res[c]); rows.append(dict(exit=lab, world="half edge" if hc else "backtest", micros=c, mean_trade_pts=mean_tr, median_net=np.median(a[:, 0]), mean_net=a[:, 0].mean(), p10=np.percentile(a[:, 0], 10), p90=np.percentile(a[:, 0], 90),
                                         lose_pct=(a[:, 0] < 0).mean() * 100, no_payout_pct=(a[:, 3] == 0).mean() * 100, combines=a[:, 4].mean(), fees=a[:, 2].mean()))
        pickle.dump({c: np.array(res[c])[:, 0] for c in SIZES}, open(N + f"acct_{lab}_{int(hc)}.pkl", "wb"))
R = pd.DataFrame(rows); R.to_csv(N + "accounts.csv", index=False); pd.set_option("display.width", 250); print(R.round(1).to_string(index=False))
print("\nSame total size, split across copied accounts (net over 252 days, backtest and half edge worlds, published exit):")
for hc in (0, 1):
    X = pickle.load(open(N + f"acct_BASE_{hc}.pkl", "rb"))
    for tot, splits in ((10, [(1, 10), (2, 5), (5, 2), (10, 1)]), (15, [(1, 15), (3, 5), (5, 3), (15, 1)]), (20, [(1, 20), (2, 10), (4, 5)])):
        for n, c in splits:
            v = n * X[c]; print(f"  world {'half' if hc else 'full'} | total {tot} micros = {n} account(s) x {c}: median ${np.median(v):,.0f}, mean ${v.mean():,.0f}, lose {100*(v<0).mean():.0f}%, worst 10% ${np.percentile(v,10):,.0f}")
