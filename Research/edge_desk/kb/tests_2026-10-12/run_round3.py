import sys, pickle, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
from scipy import stats
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"; NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, NX); sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks"); sys.path.insert(0, ROOT); pd.set_option("display.width", 230)
import core as C; from mf import firms as F
days, daily, skip, dts, M, x = C.prepare(True)
# ---------------- A6c first (light)
px = yf.download(["QQQ", "SPY", "IWM", "DIA"], start="1999-01-01", auto_adjust=False, progress=False); rows = []
for s in ("QQQ", "SPY", "IWM", "DIA"):
    o, h, l, c = (px[k][s].dropna() for k in ("Open", "High", "Low", "Close")); dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean(); rsi = 100 - 100 / (1 + up / dn); ibs = (c - l) / (h - l)
    sig = ((rsi < 10) & (ibs < 0.25)).shift(1).fillna(False).astype(bool); oc = ((c / o - 1) * 1e4 - 2)[sig]; oc = oc[oc.index >= "2000-06-01"]; rest = ((c / o - 1) * 1e4)[~sig]
    g = oc.groupby(oc.index.strftime("%Y-%m")).agg(["sum", "count"]); m = g["sum"].sum() / g["count"].sum(); res = g["sum"] - m * g["count"]; t = m / (np.sqrt((res ** 2).sum()) / g["count"].sum() * np.sqrt(len(g) / (len(g) - 1))); hh = len(oc) // 2
    rows.append(dict(fund=s, trades=len(oc), mean_bp=m, t=t, p=2 * (1 - stats.t.cdf(abs(t), len(g) - 1)), win_pct=(oc > 0).mean() * 100, half1=oc[:hh].mean(), half2=oc[hh:].mean(), last5y=oc[oc.index >= "2021-10-01"].mean(), other_days_bp=rest.mean(), worst_bp=oc.min()))
A = pd.DataFrame(rows); pv = A.p.values; o_ = np.argsort(pv); adj = np.empty(len(pv)); mx = 0
for r_, i in enumerate(o_): mx = max(mx, min(1, pv[i] * (len(pv) - r_))); adj[i] = mx
A["p_holm"] = adj; A["passed"] = (A.half1 > 0) & (A.half2 > 0) & (A.t >= 2) & (A.p_holm <= 0.10); A.to_csv(OUT + "A6c_dip_day_etfs.csv", index=False); print("A6c dip day (open to close) on index funds, bp after 2bp cost"); print(A.round(2).to_string(index=False))
# ---------------- B2c
t, dser = pickle.load(open(NX + "keep.pkl", "rb"))[("NQ", "BASE")]; t = t.copy(); t["pts"] = t.gross - 1.11; t["yr"] = pd.to_datetime(t.date).dt.year
def mae_noise(tt):
    out = []
    for r in tt.itertuples():
        a = days[r.date]; m = (a["mod"] >= r.e_mod) & (a["mod"] <= r.x_mod); out.append(max(r.entry - a["low"][m].min(), 0.0) if r.side > 0 else max(a["high"][m].max() - r.entry, 0.0))
    return np.array(out)
hd = [d for d in dser.index if pd.Timestamp(d).year >= 2022]; hn = t[t.yr >= 2022].copy(); hn["mae"] = mae_noise(hn)
X = pd.DataFrame({k: (a["open"][0], a["high"].max(), a["low"].min(), a["close"][-1]) for k, a in days.items()}, index=["o", "h", "l", "c"]).T
dl = X.c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean(); rsi = 100 - 100 / (1 + up / dn); ibs = (X.c - X.l) / (X.h - X.l); sg = ((rsi < 10) & (ibs < 0.25)).shift(1).fillna(False).astype(bool)
dip = pd.DataFrame({"pts": X.c - X.o - 1.11, "mae": X.o - X.l})[sg.values & np.array([k not in skip for k in X.index])]; dip = dip[[pd.Timestamp(k).year >= 2022 for k in dip.index]]
print(f"\nB2c sources 2022 on: noise {len(hn)} trades mean {hn.pts.mean():+.1f} points; dip day {len(dip)} trades mean {dip.pts.mean():+.1f} points, worst {dip.pts.min():.0f}")
def build(mode):
    bn, bd = {}, {}
    nn = hn.pts - (0.5 * hn.pts.mean() if mode == "half" else 0.0); dd = dip.pts - (0.5 * dip.pts.mean() if mode == "half" else 0.0)
    for d, a, b in zip(hn.date, nn, hn.mae): bn.setdefault(d, []).append((a, b))
    for d, a, b in zip(dip.index, dd, dip.mae): bd.setdefault(d, []).append((a, b))
    return bn, bd
def day_pnl(trades, risk_usd, cap, dll):
    tot, n = 0.0, 0
    for p, m_, c in trades:
        n += 1
        if dll is not None and tot - m_ * 2.0 * c <= -dll: return -dll, n
        tot += p * 2.0 * c
        if dll is not None and tot <= -dll: return -dll, n
    return tot, n
F.day_pnl = day_pnl; TOP = F.FIRMS[0]; rng = np.random.default_rng(55); PATHS, H, B = 1500, 252, 10; paths = [[a + k for a in rng.integers(0, len(hd) - B, H // B + 1) for k in range(B)][:H] for _ in range(PATHS)]; rows = []
for mode in ("full", "half"):
    bn, bd = build(mode)
    def acct(ix, n_mic, d_mic):
        tbd = {i: ([(p, m_, n_mic) for p, m_ in bn.get(hd[ix[i]], [])] if n_mic else []) + ([(p, m_, d_mic) for p, m_ in bd.get(hd[ix[i]], [])] if d_mic else []) for i in range(H)}   # the dip trade is at the open, noise later: order noise first is a simplification, stated
        r = F.run_fleet(TOP, tbd, 0.0, 0.0, horizon=H, stagger=0, n_accounts=1); return r["net"], r["payouts"]
    R = {k: np.array([acct(ix, *k) for ix in paths]) for k in ((5, 0), (0, 1), (0, 2), (5, 1), (5, 2))}
    for lab, parts in (("one account: noise 5", [(5, 0)]), ("one account: dip 1 micro", [(0, 1)]), ("one account: dip 2 micros", [(0, 2)]), ("one account: noise 5 + dip 1 together", [(5, 1)]), ("one account: noise 5 + dip 2 together", [(5, 2)]),
                       ("TWO accounts: noise + noise", [(5, 0), (5, 0)]), ("TWO accounts: noise | dip 2", [(5, 0), (0, 2)]), ("TWO accounts: both rules in each (5 + 1)", [(5, 1), (5, 1)]), ("TWO accounts: both rules in each (5 + 2)", [(5, 2), (5, 2)])):
        net = sum(R[k][:, 0] for k in parts); pay = sum(R[k][:, 1] for k in parts); rows.append(dict(world=mode, setup=lab, median_net=np.median(net), mean_net=net.mean(), lose_pct=(net < 0).mean() * 100, no_payout_pct=(pay == 0).mean() * 100, p10=np.percentile(net, 10)))
Bc = pd.DataFrame(rows); Bc.to_csv(OUT + "B2c_two_rules_accounts.csv", index=False); print(Bc.pivot(index="setup", columns="world", values=["median_net", "mean_net", "lose_pct", "no_payout_pct"]).round(0).to_string())
