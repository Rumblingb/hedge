import sys, pickle, warnings, time; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
from scipy import stats
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"; NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, NX); sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks"); sys.path.insert(0, ROOT)
pd.set_option("display.width", 230)
import core as C; from mf import firms as F
days, daily, skip, dts, M, x = C.prepare(True)
# ------------------------------------------------------------------ B5
t, dser = pickle.load(open(NX + "keep.pkl", "rb"))[("NQ", "BASE")]; t = t.copy(); t["pts"] = t.gross - 1.11; t["yr"] = pd.to_datetime(t.date).dt.year
def mae_noise(tt):
    out = []
    for r in tt.itertuples():
        a = days[r.date]; m = (a["mod"] >= r.e_mod) & (a["mod"] <= r.x_mod); out.append(max(r.entry - a["low"][m].min(), 0.0) if r.side > 0 else max(a["high"][m].max() - r.entry, 0.0))
    return np.array(out)
h = t[t.yr >= 2022].copy(); h["mae"] = mae_noise(h); hd = [d for d in dser.index if pd.Timestamp(d).year >= 2022]
def day_pnl(trades, risk_usd, cap, dll):
    c = int(min(cap, risk_usd // 2)); tot, n = 0.0, 0
    for p, m_ in trades:
        n += 1
        if dll is not None and tot - m_ * 2.0 * c <= -dll: return -dll, n
        tot += p * 2.0 * c
        if dll is not None and tot <= -dll: return -dll, n
    return tot, n
F.day_pnl = day_pnl
def src(mode):
    net = h.pts - {"full": 0.0, "half": 0.5 * h.pts.mean(), "zero": h.pts.mean()}[mode]; by = {}
    for d, a, b in zip(h.date, net, h.mae): by.setdefault(d, []).append((a, b))
    return [by.get(d, []) for d in hd]
rng = np.random.default_rng(33); PATHS, H, B = 1500, 252, 10; paths = [[a + k for a in rng.integers(0, len(hd) - B, H // B + 1) for k in range(B)][:H] for _ in range(PATHS)]; rows = []
for mode in ("full", "half", "zero"):
    s = src(mode)
    for f in F.FIRMS:
        for mic in (5, 10):
            out = np.array([[r["net"], r["payouts"], r["fees"]] for r in (F.run_fleet(f, {i: s[ix[i]] for i in range(H)}, 2.0 * mic, 0.0, horizon=H, stagger=0, n_accounts=1) for ix in paths)])
            rows.append(dict(firm=f.name, micros=mic, world=mode, median_net=np.median(out[:, 0]), mean_net=out[:, 0].mean(), lose_pct=(out[:, 0] < 0).mean() * 100, no_payout_pct=(out[:, 1] == 0).mean() * 100, fees=out[:, 2].mean()))
B5 = pd.DataFrame(rows); B5.to_csv(OUT + "B5_firms.csv", index=False); print("B5 firms, one account, one year (dollars)"); print(B5.pivot_table(index=["firm", "micros"], columns="world", values=["median_net", "mean_net", "lose_pct"])[[("median_net", "full"), ("mean_net", "full"), ("lose_pct", "full"), ("median_net", "half"), ("mean_net", "half"), ("mean_net", "zero"), ("lose_pct", "zero")]].round(0).to_string())
# ------------------------------------------------------------------ D7
PAIRS = [("KO", "PEP"), ("XOM", "CVX"), ("GLD", "SLV"), ("SPY", "IWM"), ("QQQ", "SPY"), ("XLE", "XOP"), ("EWG", "EWQ"), ("V", "MA"), ("HD", "LOW"), ("GS", "MS"), ("UPS", "FDX"), ("EWU", "EWL")]
px = yf.download(sorted({s for p in PAIRS for s in p}), start="2005-01-01", auto_adjust=True, progress=False)["Close"]
def pair_trades(a, b):
    df = pd.concat([np.log(px[a]), np.log(px[b])], axis=1, keys=["a", "b"]).dropna(); n = len(df); av, bv = df.a.values, df.b.values; idx = df.index; rows = []; i = 252
    while i < n - 1:
        xw, yw = bv[i - 251:i + 1], av[i - 251:i + 1]; beta = np.cov(xw, yw)[0, 1] / np.var(xw, ddof=1); alpha = yw.mean() - beta * xw.mean(); sp = yw - (alpha + beta * xw)
        lag, dlt = sp[:-1] - sp.mean(), np.diff(sp); k = (lag * (dlt - dlt.mean())).sum() / (lag ** 2).sum()
        if k >= 0 or not (0.3 < beta < 3): i += 1; continue
        hl = -np.log(2) / np.log(1 + k); L = int(min(60, max(10, round(hl)))); z = (sp[-1] - sp[-L:].mean()) / sp[-L:].std(ddof=1)
        if abs(z) <= 2: i += 1; continue
        side = -1 if z > 0 else 1; j = i + 1; maxh = int(min(60, max(5, 3 * hl)))
        while j < n - 1:
            sps = av[j - 251:j + 1] - (alpha + beta * bv[j - 251:j + 1]); zj = (sps[-1] - sps[-L:].mean()) / sps[-L:].std(ddof=1)
            if abs(zj) < 0.5 or abs(zj) > 4 or j - i >= maxh: break
            j += 1
        ra, rb = np.exp(av[j] - av[i]) - 1, np.exp(bv[j] - bv[i]) - 1; gross = side * ra - side * beta * rb; rows.append((idx[i], (gross - 4e-4 * (1 + beta)) / (1 + beta) * 1e4, j - i)); i = j + 1
    return pd.DataFrame(rows, columns=["date", "bp", "hold"])
rows = []
for a, b in PAIRS:
    T = pair_trades(a, b)
    if len(T) < 20: rows.append(dict(pair=f"{a}/{b}", trades=len(T))); continue
    g = T.groupby(T.date.dt.strftime("%Y-%m")).bp.agg(["sum", "count"]); m = g["sum"].sum() / g["count"].sum(); res = g["sum"] - m * g["count"]; tt = m / (np.sqrt((res ** 2).sum()) / g["count"].sum() * np.sqrt(len(g) / (len(g) - 1))); hh = len(T) // 2
    rows.append(dict(pair=f"{a}/{b}", trades=len(T), mean_bp=m, t=tt, p=2 * (1 - stats.t.cdf(abs(tt), len(g) - 1)), win_pct=(T.bp > 0).mean() * 100, half1=T.bp[:hh].mean(), half2=T.bp[hh:].mean(), avg_hold=T.hold.mean(), last5y=T.bp[T.date >= "2021-10-01"].mean()))
D7 = pd.DataFrame(rows); pv = D7.p.fillna(1).values; o = np.argsort(pv); adj = np.empty(len(pv)); mx = 0
for r_, i in enumerate(o): mx = max(mx, min(1, pv[i] * (len(pv) - r_))); adj[i] = mx
D7["p_holm"] = adj; D7["passed"] = (D7.mean_bp > 0) & (D7.half1 > 0) & (D7.half2 > 0) & (D7.t >= 2) & (D7.p_holm <= 0.10); D7.to_csv(OUT + "D7_pairs.csv", index=False); print("\nD7 pairs (bp per trade on gross capital, after costs)"); print(D7.round(2).to_string(index=False))
# ------------------------------------------------------------------ G6
from algo import jev_battery as J
from sklearn.linear_model import LogisticRegression; from sklearn.ensemble import HistGradientBoostingClassifier; from sklearn.preprocessing import StandardScaler; from sklearn.pipeline import make_pipeline
def bars(sym):
    d = pd.concat([pd.read_parquet(ROOT + f"/cache/lse/{sym}.F_1m_full.parquet"), pd.read_parquet(ROOT + f"/cache/lse/{sym}.F_1m_ext.parquet")]); d["ts"] = pd.to_datetime(d["ts"], utc=True); d = d.drop_duplicates("ts").sort_values("ts").set_index("ts")
    return d.rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume"})[["Open", "High", "Low", "Close", "Volume"]].astype(float)
t0 = time.time(); NQ, ES = bars("NQ"), bars("ES"); et = NQ.index.tz_convert("America/New_York"); dlist = sorted(set(et.date)); pos = pd.Series(np.arange(len(NQ)), index=NQ.index); rows = []
day_start = {d: i for d, i in zip(*np.unique(et.date, return_index=True))}; keys = sorted(day_start); kpos = {d: n for n, d in enumerate(keys)}
esd = ES.index.tz_convert("America/New_York").date; es_start = {d: i for d, i in zip(*np.unique(esd, return_index=True))}; ekeys = sorted(es_start)
for d in keys:
    if d.weekday() >= 5 or kpos[d] < 4: continue
    lo = day_start[keys[kpos[d] - 4]]; hi = day_start[keys[kpos[d] + 1]] if kpos[d] + 1 < len(keys) else len(NQ); w = NQ.iloc[lo:hi]
    if d in es_start:
        ei = ekeys.index(d); ew = ES.iloc[es_start[ekeys[max(0, ei - 2)]]:(es_start[ekeys[ei + 1]] if ei + 1 < len(ekeys) else len(ES))]
    else: ew = None
    for hh, mm in J.REPLAY_SLOTS:
        ts = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz="America/New_York").tz_convert("UTC").to_pydatetime(); s = J.state_snapshot("NQ", ts, w, ew)
        if not s: continue
        f = J.outcome_bp(w, ts)
        if f is None or not s.get("atr_bp"): continue
        risk = s["atr_bp"] * np.sqrt(12); s["fwd"] = f; s["risk"] = risk; s["y"] = 0 if f > 0.25 * risk else (1 if f < -0.25 * risk else 2); s["day"] = str(d); rows.append(s)
S = pd.DataFrame(rows); S.to_parquet(OUT + "G6_states.parquet"); print(f"\nG6 states built: {len(S)} in {time.time()-t0:.0f}s; label mix up/down/flat {np.bincount(S.y)/len(S)}")
feats = ["tod_min", "r5", "r15", "r30", "r60", "r_open", "vwap_atr", "or_pos", "vol_s", "vol_l", "vol_ratio", "pdh_atr", "pdl_atr", "atr_bp", "div30_bp"]; S[feats] = S[feats].astype(float); S["yr"] = S.day.str[:4].astype(int)
tr = S[S.yr <= 2023]; te = S[S.yr >= 2024]; jw = S[(S.day >= "2026-07-27") & (S.day <= "2026-10-09")]; base = np.bincount(tr.y, minlength=3) / len(tr); med = tr[feats].median()
models = {"logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)), "boosted trees": HistGradientBoostingClassifier(random_state=0)}; rng = np.random.default_rng(4); rows = []
for nm, mdl in models.items():
    mdl.fit(tr[feats].fillna(med), tr.y)
    for lab, Z in (("test 2024 to Oct 2026", te), ("Jev window", jw)):
        P = mdl.predict_proba(Z[feats].fillna(med)); Y = np.eye(3)[Z.y.values]; bm = ((P - Y) ** 2).sum(1); bb = ((base - Y) ** 2).sum(1); dd = pd.Series(bm - bb).groupby(Z.day.values).agg(["sum", "count"]); ix = rng.integers(0, len(dd), (4000, len(dd))); bs = dd["sum"].values[ix].sum(1) / dd["count"].values[ix].sum(1)
        top = P.argmax(1); conf = P.max(1); sure = (conf > 0.5) & (top < 2); Rm = np.where(top == 0, 1, -1) * Z.fwd.values / Z.risk.values
        rows.append(dict(model=nm, window=lab, states=len(Z), days=Z.day.nunique(), brier=bm.mean(), brier_base=bb.mean(), gap=(bm - bb).mean(), lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), top_right_pct=(top == Z.y.values).mean() * 100, always_common_pct=np.bincount(Z.y, minlength=3).max() / len(Z) * 100, calls_over_50pct=int(sure.sum()), R_following_them=Rm[sure].mean() if sure.sum() else np.nan))
G6 = pd.DataFrame(rows); G6["passed"] = (G6.hi < 0) & (G6.window == "test 2024 to Oct 2026"); G6.to_csv(OUT + "G6_classifier.csv", index=False); print(G6.round(4).to_string(index=False))
