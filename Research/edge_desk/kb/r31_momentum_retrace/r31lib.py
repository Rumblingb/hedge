import sys, os, json, math, hashlib, pickle, bisect
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
OUT = "/Users/brain/data/research/edge_desk_kb/r31_momentum_retrace/"
SPEC = json.load(open(OUT + "spec.json"))
SHA = hashlib.sha256(open(OUT + "spec.json", "rb").read()).hexdigest()
CPS = {"NQ": 0.555, "ES": 0.372}; XT = 0.25
LV = [0.382, 0.5, 0.618, 1.0]
DMK = ["NQ=F", "ES=F", "QQQ", "SPY", "IWM", "DIA", "GLD", "TLT", "BTC-USD", "ETH-USD"]

# ---------------- generic stats ----------------
def clt(x, keys):
    x = np.asarray(x, float); n = len(x)
    if n < 5: return float("nan")
    m = x.mean(); u = pd.Series(x - m).groupby(np.asarray(keys)).sum().values; G = len(u)
    if G < 3: return float("nan")
    se = math.sqrt((u ** 2).sum()) / n * math.sqrt(G / (G - 1))
    return m / se if se > 0 else float("nan")

def maxdd(x):
    c = np.r_[0.0, np.cumsum(x)]; return float((np.maximum.accumulate(c) - c).max())

def pnorm2(t):
    return float(math.erfc(abs(t) / math.sqrt(2))) if t == t else 1.0

def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj

# ---------------- intraday data ----------------
def load_1m(m):
    a = pd.read_parquet(f"{ROOT}/cache/lse/{m}.F_1m_full.parquet"); b = pd.read_parquet(f"{ROOT}/cache/lse/{m}.F_1m_ext.parquet")
    d = pd.concat([a, b[b.ts > a.ts.max()]])
    idx = pd.DatetimeIndex(pd.to_datetime(d.ts, utc=True)).tz_convert("America/New_York")
    d = d.set_index(idx)[["open", "high", "low", "close", "volume"]].astype(float)
    d = d[~d.index.duplicated()].sort_index().dropna(subset=["open", "high", "low", "close"])
    mod = d.index.hour * 60 + d.index.minute
    return d[(mod >= 570) & (mod < 960) & (d.index.dayofweek < 5)]

def make_bars(d, n):
    idx = d.index; mod = np.asarray(idx.hour * 60 + idx.minute); nv = idx.tz_localize(None)
    key = nv.normalize(); b = (mod - 570) // n
    g = pd.DataFrame({"date": key, "b": b, "o": d.open.values, "h": d.high.values, "l": d.low.values, "c": d.close.values})
    r = g.groupby(["date", "b"], sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last")).reset_index()
    cnt = r.groupby("date").b.transform("count")
    r = r[cnt * n >= 200].reset_index(drop=True)
    return r

class IA:
    pass

def build_ia(r, n):
    A = IA(); A.n = n
    A.o = r.o.values; A.h = r.h.values; A.l = r.l.values; A.c = r.c.values
    A.mod = (570 + r.b.values * n).astype(int); A.date = r.date.values
    N = len(A.c); first = np.r_[True, A.date[1:] != A.date[:-1]]
    A.first = first; ds = np.nonzero(first)[0]; de = np.r_[ds[1:], N]
    A.ds = ds; A.de = de; A.day = np.cumsum(first) - 1
    A.dend = de[A.day]; A.dstart = ds[A.day]; A.pos = np.arange(N) - A.dstart
    fl = np.full(len(ds), -1); fmod = 955 if n == 5 else 945
    for k in range(len(ds)):
        m = A.mod[ds[k]:de[k]]; j = np.nonzero(m == fmod)[0]
        fl[k] = ds[k] + j[0] if len(j) else de[k] - 1
    A.fi = fl; A.fclose = np.array([not (A.mod[fl[k]] == fmod) for k in range(len(ds))])
    pc = np.r_[np.nan, A.c[:-1]]
    tr = np.where(first, A.h - A.l, np.maximum(A.h - A.l, np.maximum(abs(A.h - pc), abs(A.l - pc))))
    A.atr = pd.Series(tr).rolling(14).mean().values
    ema = np.empty(N); a = 2 / 21; c = A.c; o = A.o
    ema[0] = c[0]
    for i in range(1, N):
        e0 = ema[i - 1] + (o[i] - c[i - 1]) if first[i] else ema[i - 1]
        ema[i] = a * c[i] + (1 - a) * e0
    A.ema = ema
    dt = pd.DatetimeIndex(A.date)
    A.week = (dt.isocalendar().year.values * 100 + dt.isocalendar().week.values).astype(int)
    A.ts = dt
    return A

def find_events(A, k, cool=6):
    c = A.c; N = len(c); s = pd.Series(c)
    mn = s.shift(1).rolling(6).min().values; mx = s.shift(1).rolling(6).max().values
    cmax = s.rolling(7).max().values; cmin = s.rolling(7).min().values
    ok = (A.pos >= 6) & np.isfinite(A.atr) & (A.atr > 0)
    up = ok & (c - mn >= k * A.atr) & (c >= cmax)
    dn = ok & (mx - c >= k * A.atr) & (c <= cmin)
    ev = []; last = {1: -99, -1: -99}
    for t in np.nonzero(up | dn)[0]:
        d = 1 if up[t] and (not dn[t] or (c[t] - mn[t]) >= (mx[t] - c[t])) else -1
        if t - last[d] < cool: continue
        w = slice(t - 6, t + 1)
        if d > 0:
            s0 = t - 6 + int(np.argmin(c[w])); S = A.l[s0]; E = A.h[s0:t + 1].max()
        else:
            s0 = t - 6 + int(np.argmax(c[w])); S = A.h[s0]; E = A.l[s0:t + 1].min()
        leg = abs(E - S)
        if leg <= 0: continue
        last[d] = t; ev.append((t, d, S, E, leg, A.atr[t]))
    return ev

def track(hi, lo, t, d, E, leg, end):
    if t + 1 >= end: return None
    if d > 0: h = hi[t + 1:end]; l = lo[t + 1:end]; EE = E
    else: h = -lo[t + 1:end]; l = -hi[t + 1:end]; EE = -E
    ne = np.nonzero(h > EE)[0]; k = int(ne[0]) if len(ne) else len(h)
    newx = k + 1 if k < len(h) else np.nan
    if k == 0: return 0.0, [np.nan] * 4, newx, k
    cum = (EE - np.minimum.accumulate(l[:k])) / leg
    reach = []
    for f in LV:
        ix = np.nonzero(cum >= f)[0]; reach.append(float(ix[0] + 1) if len(ix) else np.nan)
    return float(cum[-1]), reach, newx, k

def track_swing(hi, lo, t, d, S, E, end):
    """swing retrace: leg follows the running extreme. Stage 1 = first pullback of 38.2 percent of the running leg.
    Stage 2 = from that swing peak R1, do 50/62/100 percent get reached before a new extreme beyond R1."""
    if t + 1 >= end: return None
    if d > 0: H = hi[t + 1:end]; L = lo[t + 1:end]; SS = S; R = E
    else: H = -lo[t + 1:end]; L = -hi[t + 1:end]; SS = -S; R = -E
    n = len(H); m = R; R1 = None; j1 = None
    for j in range(n):
        if H[j] > R: R = H[j]; m = R
        else:
            if L[j] < m: m = L[j]
            leg = R - SS
            if leg > 0 and (R - m) / leg >= 0.382: R1 = R; j1 = j; break
    if R1 is None: return {"s1": False}
    leg = R1 - SS; out = {"s1": True, "t1": j1 + 1, "lv": [np.nan] * 3, "resume": np.nan}
    mm = m
    for j in range(j1, n):
        if j > j1 and H[j] > R1: out["resume"] = float(j - j1); break
        if L[j] < mm: mm = L[j]
        dep = (R1 - mm) / leg
        for i, f in enumerate((0.5, 0.618, 1.0)):
            if dep >= f and np.isnan(out["lv"][i]): out["lv"][i] = float(j - j1)
    return out

def sum_swing(rows, label):
    n = len(rows); res = {"label": label, "n": n}
    if n == 0: return res
    s1 = [r for r in rows if r["s1"]]; res["p_pullback38"] = len(s1) / n
    if s1:
        res["med_bars_to_38"] = float(np.median([r["t1"] for r in s1]))
        lv = np.array([r["lv"] for r in s1], float)
        for i, f in enumerate((50, 62, 100)):
            res[f"cond_p{f}"] = float(np.mean(np.isfinite(lv[:, i])))
            res[f"cond_med_bars_{f}"] = float(np.nanmedian(lv[:, i])) if np.isfinite(lv[:, i]).any() else None
        rs = np.array([r["resume"] for r in s1], float); res["cond_p_resume"] = float(np.mean(np.isfinite(rs)))
        res["cond_med_bars_resume"] = float(np.nanmedian(rs)) if np.isfinite(rs).any() else None
        res["n_s1"] = len(s1)
    return res
