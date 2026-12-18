from r31lib import *
import time
CACHE = "/tmp/r31cache/"
rng = np.random.default_rng(3131); ND = 1000
t0 = time.time()
print("spec sha256", SHA, flush=True)
D = pickle.load(open(CACHE + "daily.pkl", "rb"))
SPLD = pd.Timestamp("2015-12-31"); L2 = pd.Timestamp("2024-10-10")
MULT = {"NQ=F": 20, "ES=F": 50}

def cps(m, px):
    if m in MULT: return 0.25 / px + 2.5 / (px * MULT[m])
    if m.endswith("-USD"): return 0.001 + 0 * px
    return 0.0002 + 0 * px

class DA: pass

def prep(m):
    d = D[m]; a = DA(); a.m = m; a.dates = pd.DatetimeIndex(d.index).tz_localize(None) if d.index.tz is not None else pd.DatetimeIndex(d.index)
    a.c = d.close.values.astype(float); a.o = d.open.values.astype(float); a.h = d.high.values.astype(float); a.l = d.low.values.astype(float); N = len(a.c); a.N = N
    s = pd.Series(a.c); r = s.pct_change()
    a.r = r.values; a.sig = r.shift(1).rolling(20).std().values; a.z = a.r / a.sig
    a.sma20 = s.rolling(20).mean().values; a.sma50 = s.rolling(50).mean().values; a.sma200 = s.rolling(200).mean().values
    a.hh20 = s.shift(1).rolling(20).max().values; a.hh252 = s.shift(1).rolling(252).max().values
    dl = s.diff(); up = dl.clip(lower=0); dn = (-dl).clip(lower=0)
    ru = up.ewm(alpha=0.5, adjust=False).mean(); rd = dn.ewm(alpha=0.5, adjust=False).mean()
    a.rsi2 = (100 - 100 / (1 + ru / rd.replace(0, np.nan))).fillna(100).values
    rg = a.h - a.l; a.ibs = np.where(rg > 0, (a.c - a.l) / np.where(rg > 0, rg, 1), np.nan)
    r20 = (s / s.shift(20) - 1).values; rk = np.full(N, np.nan); srt = []
    for i in range(N):
        v = r20[i]
        if np.isfinite(v):
            bisect.insort(srt, v)
            if len(srt) >= 252: rk[i] = bisect.bisect_right(srt, v) / len(srt)
    a.rank = rk
    return a

def mk(a, side, ei, xi, epx):
    return dict(m=a.m, side=side, ei=ei, xi=xi, epx=epx, xpx=a.o[xi], sg=a.sig[ei - 1] if ei >= 1 else np.nan)

def gen_D1(a, L=0):
    out = []; N = a.N; i = 252; armed = -999
    while i < N - 2:
        sig = False
        if 0 < i - armed <= 20 and a.c[i] > a.sma200[i] and a.c[i] <= a.sma20[i]: sig = True; armed = -999
        elif a.c[i] > a.sma200[i] and a.rank[i] >= 0.8: armed = i
        if not sig: i += 1; continue
        ei = i + 1 + L; x = None
        for k in range(ei, N - 1):
            if a.c[k] > a.hh20[k] or a.c[k] < a.sma50[k] or k + 1 - ei >= 15: x = k + 1; break
        if ei >= N or x is None: break
        out.append(mk(a, 1, ei, x, a.o[ei])); i = x
    return out

def gen_ev(a, kind, L=0, hold=5):
    out = []; N = a.N; cur = 0
    for s in range(21, N - 2):
        if s < cur or not np.isfinite(a.z[s]): continue
        if kind in ("D2", "D2b"):
            if a.z[s] > -2.5: continue
            u = None
            if kind == "D2":
                for q in range(s + 1, min(s + 11, N - 1)):
                    if a.c[q] > a.c[q - 1]: u = q; break
                if u is None: continue
                ei = u + 1 + L; epx = None
            else:
                ei = s + 1 + L
        else:
            if (kind == "D3b" and a.z[s] < 2.5) or (kind != "D3b" and a.z[s] < 2.5): continue
            ei = s + 1 + L
        xi = ei + hold
        if xi >= N: break
        epx = a.c[ei - 1] if kind == "D2b" else a.o[ei]
        out.append(mk(a, -1 if kind == "D3b" else 1, ei, xi, epx)); cur = xi
    return out

def gen_IBS(a, L=0):
    out = []; N = a.N; i = 252
    while i < N - 2:
        if a.rsi2[i] < 10 and a.ibs[i] < 0.25:
            ei = i + 1 + L; x = None
            for k in range(ei, N - 1):
                if a.rsi2[k] > 50 or k + 1 - ei >= 20: x = k + 1; break
            if ei >= N or x is None: break
            out.append(mk(a, 1, ei, x, a.o[ei])); i = x
        else: i += 1
    return out

def gen_D4(a, L=0):
    out = []; N = a.N; i = 253; H = None; hday = -1; armed = False
    while i < N - 2:
        if a.c[i] > a.hh252[i]: H = a.c[i]; hday = i; armed = True
        elif armed:
            if a.c[i] > H: H = a.c[i]; hday = i
            dd = 1 - a.c[i] / H
            if dd > 0.08 or i - hday > 60: armed = False
            elif 0.03 <= dd <= 0.08 and a.c[i] > a.sma50[i]:
                ei = i + 1 + L; x = None
                for k in range(ei, N - 1):
                    if a.c[k] > H or a.c[k] < a.sma50[k] or k + 1 - ei >= 20: x = k + 1; break
                if ei >= N or x is None: break
                out.append(mk(a, 1, ei, x, a.o[ei])); armed = False; i = x; continue
        i += 1
    return out

RULES = {
 "D1": lambda a, L: gen_D1(a, L), "D2": lambda a, L: gen_ev(a, "D2", L, 5), "D2b": lambda a, L: gen_ev(a, "D2b", L, 5),
 "D3a5": lambda a, L: gen_ev(a, "D3", L, 5), "D3a20": lambda a, L: gen_ev(a, "D3", L, 20), "D3b": lambda a, L: gen_ev(a, "D3b", L, 5),
 "D4": lambda a, L: gen_D4(a, L), "IBS": lambda a, L: gen_IBS(a, L)}
AM = {m: prep(m) for m in DMK}
print("prepped", round(time.time() - t0), flush=True)

def to_df(tr):
    rows = []
    for t in tr:
        a = AM[t["m"]]; ci = cps(t["m"], t["epx"]); co = cps(t["m"], t["xpx"])
        gross = t["side"] * (t["xpx"] / t["epx"] - 1)
        rows.append((t["m"], a.dates[t["ei"]], a.dates[t["xi"]], t["side"], gross, float(ci + co), float(ci), float(co), t["sg"], t["xi"] - t["ei"], t["ei"], t["xi"], t["epx"]))
    return pd.DataFrame(rows, columns=["m", "ed", "xd", "side", "gross", "cost", "ci", "co", "sg", "hold", "ei", "xi", "epx"])

def tstats(df, years, cm=1.0):
    if len(df) == 0: return {"n": 0}
    net = (df.gross - cm * df.cost).values * 100; n = len(net); w = net[net > 0]; lo = net[net <= 0]
    key = df.ed.dt.year.values * 100 + df.ed.dt.month.values
    s = {"n": n, "per_year": n / years, "win": float((net > 0).mean()), "avg_win": float(w.mean()) if len(w) else 0.0, "avg_loss": float(lo.mean()) if len(lo) else 0.0,
         "net": float(net.mean()), "gross": float(df.gross.mean() * 100), "cost": float(cm * df.cost.mean() * 100), "t": clt(net, key), "mean_hold": float(df.hold.mean())}
    s["payoff"] = abs(s["avg_win"] / s["avg_loss"]) if s["avg_loss"] != 0 else None
    return s

UN = pd.DatetimeIndex(sorted(set().union(*[set(AM[m].dates) for m in DMK])))
UN = UN[UN >= pd.Timestamp("2005-01-03")]
wk = np.where(UN.dayofweek >= 5, 2 * (UN.dayofweek - 5) * 0, 0)
def monday(ix):
    return ix + pd.to_timedelta(np.where(ix.dayofweek == 5, 2, np.where(ix.dayofweek == 6, 1, 0)), unit="D")
PIX = monday(UN); PU = pd.DatetimeIndex(sorted(set(PIX)))
UPOS = {d: i for i, d in enumerate(UN)}
def pmap(dates):
    return np.searchsorted(PU.values, monday(pd.DatetimeIndex(dates)).values)

def portfolio(df, cm=1.0, cap=5):
    order = {m: i for i, m in enumerate(DMK)}
    d = df.copy(); d["pr"] = d.m.map(order); d = d.sort_values(["ed", "pr"])
    acc = []; open_x = []
    for r in d.itertuples():
        open_x = [x for x in open_x if x > r.ed]
        if len(open_x) >= cap: continue
        open_x.append(r.xd); acc.append(r)
    ret = np.zeros(len(PU)); gross_w = np.zeros(len(PU))
    for r in acc:
        a = AM[r.m]; w = 0.2 * float(np.clip(0.01 / r.sg, 0.25, 1.0)) if np.isfinite(r.sg) and r.sg > 0 else 0.2
        ei, xi = r.ei, r.xi
        p = np.r_[r.epx, a.c[ei:xi], a.o[xi]]; rr = p[1:] / p[:-1] - 1
        pos = pmap(a.dates[ei:xi + 1]); v = r.side * w * rr
        v[0] -= w * cm * r.ci; v[-1] -= w * cm * r.co
        np.add.at(ret, pos, v); np.add.at(gross_w, pos, w)
    return pd.Series(ret, index=PU), pd.Series(gross_w, index=PU), len(acc)

def pstats(s, g=None):
    s = s[s.index >= pd.Timestamp("2006-01-01")]
    if len(s) < 50: return {}
    yrs = (s.index[-1] - s.index[0]).days / 365.25; eq = (1 + s).cumprod(); sd = s.std()
    o = {"cagr": float(eq.iloc[-1] ** (1 / yrs) - 1), "vol": float(sd * math.sqrt(252)), "sharpe": float(s.mean() / sd * math.sqrt(252)) if sd > 0 else None,
         "mdd": float((eq / eq.cummax() - 1).min()), "ann_arith": float(s.mean() * 252)}
    if g is not None: o["exposure"] = float(g[g.index >= pd.Timestamp("2006-01-01")].mean())
    return o

def nw_alpha(y, x, lag=5):
    X = np.c_[np.ones(len(x)), x]; b = np.linalg.solve(X.T @ X, X.T @ y); e = y - X @ b; n = len(y)
    XtXi = np.linalg.inv(X.T @ X); S = (X * e[:, None]).T @ (X * e[:, None])
    for l_ in range(1, lag + 1):
        w = 1 - l_ / (lag + 1); G = (X[l_:] * e[l_:, None]).T @ (X[:-l_] * e[:-l_, None]); S += w * (G + G.T)
    V = XtXi @ S @ XtXi; return b[0] * 252, b[0] / math.sqrt(V[0, 0]), b[1]

# buy and hold basket
bh = pd.DataFrame({m: pd.Series(AM[m].r, index=AM[m].dates) for m in DMK})
bh = bh[bh.index >= pd.Timestamp("2005-01-03")].mean(axis=1, skipna=True)
BH = pd.Series(0.0, index=PU)
np.add.at(BH.values, pmap(bh.index), bh.values) if False else None
tmp = np.zeros(len(PU)); np.add.at(tmp, pmap(bh.index), bh.fillna(0).values); BH = pd.Series(tmp, index=PU)
BHs = pstats(BH)

def placebo_daily(df):
    n = len(df); acc = np.zeros(ND)
    for r in df.itertuples():
        a = AM[r.m]; h = int(r.hold); lo = 253; hi = a.N - h - 2
        if hi <= lo: n -= 1; continue
        idx = rng.integers(lo, hi, ND)
        e = a.o[idx]; x = a.o[idx + h]
        acc += r.side * (x / e - 1) - (cps(r.m, e) + cps(r.m, x))
    return acc / max(n, 1)

TRD = {}
RES = {"spec_sha": SHA, "bh": BHs}; YRS = (UN[-1] - pd.Timestamp("2005-01-03")).days / 365.25
PORT = {}
for name, f in RULES.items():
    tr = [t for m in DMK for t in f(AM[m], 0)]; df = to_df(tr)
    dfl = to_df([t for m in DMK for t in f(AM[m], 1)])
    ed = df.ed; out = {"all": tstats(df, YRS)}
    out["design"] = tstats(df[ed <= SPLD], (SPLD - pd.Timestamp("2005-01-03")).days / 365.25); out["holdout"] = tstats(df[ed > SPLD], (UN[-1] - SPLD).days / 365.25)
    out["last2"] = tstats(df[ed >= L2], (UN[-1] - L2).days / 365.25)
    out["long"] = tstats(df[df.side > 0], YRS); out["short"] = tstats(df[df.side < 0], YRS)
    out["latency"] = tstats(dfl, YRS); out["dbl"] = tstats(df, YRS, cm=2.0)
    out["by_market"] = {m: tstats(df[df.m == m], YRS) for m in DMK}
    yr = df.ed.dt.year
    out["extra"] = {"ex_crypto": tstats(df[~df.m.str.endswith("-USD")], YRS), "ex_2020": tstats(df[yr != 2020], YRS), "ex_2008_09": tstats(df[~yr.isin([2008, 2009])], YRS),
                    "equity_etfs_only": tstats(df[df.m.isin(["QQQ", "SPY", "IWM", "DIA"])], YRS), "ex_best_5pct": tstats(df.loc[(df.gross - df.cost) < (df.gross - df.cost).quantile(0.95)], YRS)}
    TRD[name] = df
    net = (df.gross - df.cost).values * 100
    pm = placebo_daily(df) * 100
    out["placebo"] = {"mean": float(pm.mean()), "sd": float(pm.std()), "chance": float((pm >= net.mean()).mean())}
    out["t_p"] = pnorm2(out["all"]["t"])
    pr, gw, nacc = portfolio(df); out["port"] = pstats(pr, gw); out["port"]["n_accepted"] = nacc
    out["port_design"] = pstats(pr[pr.index <= SPLD]); out["port_holdout"] = pstats(pr[pr.index > SPLD]); out["port_last2"] = pstats(pr[pr.index >= L2])
    out["port_latency"] = pstats(portfolio(dfl)[0]); out["port_dbl"] = pstats(portfolio(df, cm=2.0)[0])
    if (df.side > 0).all():
        y = pr[pr.index >= pd.Timestamp("2006-01-01")]; x = BH.loc[y.index]
        al, ta, be = nw_alpha(y.values, x.values); out["alpha"] = {"alpha_ann": float(al), "t": float(ta), "beta": float(be), "excess_cagr": float(out["port"]["cagr"] - BHs["cagr"])}
    PORT[name] = pr; RES[name] = out
    a = out["all"]
    print(name, "n", a["n"], "net%", round(a["net"], 3), "t", round(a["t"], 2), "win", round(a["win"], 3), "chance", round(out["placebo"]["chance"], 3), "sharpe", out["port"].get("sharpe"), round(time.time() - t0), flush=True)
json.dump(RES, open(OUT + "results_B_daily.json", "w"), indent=1, default=float)
pickle.dump(PORT, open(CACHE + "port.pkl", "wb")); pickle.dump(TRD, open(CACHE + "trades_daily.pkl", "wb"))
print("B2 done", flush=True)
