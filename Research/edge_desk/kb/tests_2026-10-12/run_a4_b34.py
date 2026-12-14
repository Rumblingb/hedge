import sys, pickle, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"; NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"
t, dser = pickle.load(open(NX + "keep.pkl", "rb"))[("NQ", "BASE")]; t = t.sort_values(["date", "e_mod"]).reset_index(drop=True); t["pts"] = t.gross - 1.11; t["R"] = t.pts / t.bw; t["yr"] = pd.to_datetime(t.date).dt.year
loss = (t.pts < 0).values; n = len(t); s1 = np.zeros(n, bool); s2 = np.zeros(n, bool); s3 = np.zeros(n, bool)
for i in range(2, n): s1[i] = loss[i - 1] and loss[i - 2] and not s1[i - 1]
for d, g in t.groupby("date"):
    k = 0
    for i in g.index:
        if k >= 2: s2[i] = True
        k = k + 1 if loss[i] else 0
dp = t.groupby("date").pts.sum(); dates = list(dser.index); prev = {dates[i]: dates[i - 1] for i in range(1, len(dates))}
s3 = t.date.map(lambda d: dp.get(prev.get(d), 0.0) < 0).values
rows = []
for nm, m in (("S1 skip after two losses in a row", s1), ("S2 stop for the day after two losses", s2), ("S3 skip the day after a losing day", s3)):
    r = dict(rule=nm, skipped=int(m.sum()), kept=int((~m).sum()))
    for lab, sel in (("2016-21", t.yr <= 2021), ("2022+", t.yr >= 2022), ("all", t.yr > 0)):
        r[f"skipped_R_{lab}"] = t.R[m & sel].mean(); r[f"kept_R_{lab}"] = t.R[~m & sel].mean()
    tt, p = stats.ttest_ind(t.R[m], t.R[~m], equal_var=False); r.update(t=tt, p=p, pts_given_up=t.pts[m].sum(), total_pts=t.pts.sum(), helps=bool(r["skipped_R_2016-21"] < r["kept_R_2016-21"] and r["skipped_R_2022+"] < r["kept_R_2022+"] and tt <= -2)); rows.append(r)
A = pd.DataFrame(rows); A.to_csv(OUT + "A4_skip_rules.csv", index=False); pd.set_option("display.width", 250); print("A4"); print(A.round(3).to_string(index=False))
# ------------------------------------------------------------- B3, B4
sys.path.insert(0, NX); sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"; sys.path.insert(0, ROOT)
import core as C; from mf import topstep as TS
DAYS = C.prepare(True)[0]
def mae(tt):
    out = []
    for r in tt.itertuples():
        a = DAYS[r.date]; m = (a["mod"] >= r.e_mod) & (a["mod"] <= r.x_mod); out.append(max(r.entry - a["low"][m].min(), 0.0) if r.side > 0 else max(a["high"][m].max() - r.entry, 0.0))
    return np.array(out)
def day_pnl(tbd, day, pol):
    c = int(pol.risk_usd // 2); tot, k = 0.0, 0
    for pnl, m_ in tbd.get(day, []):
        k += 1
        if tot - m_ * 2.0 * c <= -pol.dll: return -pol.dll, k
        tot += pnl * 2.0 * c
        if tot <= -pol.dll: return -pol.dll, k
    return tot, k
TS.day_pnl_usd = day_pnl
h = t[t.yr >= 2022].copy(); h["mae"] = mae(h); hd = [d for d in dates if pd.Timestamp(d).year >= 2022]
def src(hc):
    net = h.pts - (0.5 * h.pts.mean() if hc else 0.0); by = {}
    for d, a, b in zip(h.date, net, h.mae): by.setdefault(d, []).append((a, b))
    return [by.get(d, []) for d in hd]
rng = np.random.default_rng(9); PATHS, H, B = 1500, 252, 10; paths = [rng.integers(0, len(hd) - B, H // B + 1) for _ in range(PATHS)]
def sim(pol, hc):
    s = src(hc); out = []
    for st in paths:
        seq = [s[a + k] for a in st for k in range(B)][:H]; r = TS.run_fleet(list(range(H)), {i: seq[i] for i in range(H)}, pol, [i // 5 for i in range(H)], n_accounts=1, horizon_days=H, stagger=0); out.append((r["net"], r["payouts"], r["combines"]))
    a = np.array(out); return dict(median_net=np.median(a[:, 0]), mean_net=a[:, 0].mean(), lose_pct=(a[:, 0] < 0).mean() * 100, payouts=a[:, 1].mean(), combines=a[:, 2].mean())
rows = []
for buf in (0, 1500, 3000):
    for wl in (True, False):
        for path in ("standard", "consistency"):
            for hc in (False, True):
                pol = TS.Policy(risk_usd=10.0, buffer=buf, week_lock=wl, path=path, combine_fee=95.0, **TS.SIZES["50K"]); rows.append(dict(test="B3", size="50K", micros=5, buffer=buf, week_lock=wl, path=path, world="half" if hc else "full", **sim(pol, hc)))
for size, fee, ms in (("50K", 95, (5,)), ("100K", 145, (5, 10)), ("150K", 195, (5, 10, 15))):
    for mc in ms:
        for hc in (False, True):
            pol = TS.Policy(risk_usd=2.0 * mc, buffer=1500, week_lock=True, path="standard", combine_fee=float(fee), **TS.SIZES[size]); rows.append(dict(test="B4", size=size, micros=mc, buffer=1500, week_lock=True, path="standard", world="half" if hc else "full", **sim(pol, hc)))
Bf = pd.DataFrame(rows); Bf.to_csv(OUT + "B3_B4_account_policy.csv", index=False)
w = Bf.pivot_table(index=["test", "size", "micros", "buffer", "week_lock", "path"], columns="world", values=["median_net", "mean_net", "lose_pct", "payouts"]).round(0); print("\nB3 and B4"); print(w.to_string())
