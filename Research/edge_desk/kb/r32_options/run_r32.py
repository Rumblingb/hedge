import sys, os, json, math, glob, hashlib, warnings, time
warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from scipy.special import ndtr
from scipy.stats import norm, skew as sskew, kurtosis as skurt

OUT = "/Users/brain/data/research/edge_desk_kb/r32_options/"
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
AC = ROOT + "/algo/data/cache/"
G = "/Users/brain/lse-edge/options/cache/gamma/"
SHA = hashlib.sha256(open(OUT + "spec.json", "rb").read()).hexdigest()
print("spec sha256", SHA, flush=True)
HSM = float(os.environ.get("HSM", "1")); TAG = os.environ.get("TAG", "")
COMM = 0.65; HS_MIN = 0.01; HS_PCT = 0.01
RNG = np.random.default_rng(3232)
RATE = {2020: .005, 2021: .001, 2022: .02, 2023: .05, 2024: .05, 2025: .043, 2026: .04}
QY = {"SPY": .013, "QQQ": .006}
UND = ["SPY", "QQQ"]


def hs(px):
    return np.maximum(HS_MIN, HS_PCT * px) * HSM


# ------------------------------------------------------------ data
def load_gex(u):
    g = pd.read_parquet(G + f"{u}_gex.parquet"); g["date"] = pd.to_datetime(g.date).dt.normalize()
    return g.set_index("date").S.astype(float)


def load_opts(u):
    fs = [f for f in sorted(glob.glob(G + u + "_2*.parquet")) if "_sq" not in f and "gex" not in f and "pin" not in f]
    parts = [pd.read_parquet(f, columns=["ts", "expiry", "opt_type", "strike", "close", "volume"]) for f in fs]
    d = pd.concat(parts, ignore_index=True); del parts
    d["ts"] = pd.to_datetime(d.ts, utc=True).dt.tz_convert(None).dt.normalize(); d["expiry"] = pd.to_datetime(d.expiry).dt.normalize()
    d = d.drop_duplicates(["ts", "expiry", "opt_type", "strike"], keep="last")
    d = d[(d.close > 0)]
    print(u, "option rows", len(d), "files", len(fs), flush=True)
    return d


class Chain:
    pass


def make_chain(d, cal):
    ch = Chain()
    d = d[d.ts.isin(cal)].copy()
    di = np.searchsorted(cal.values, d.ts.values).astype(np.int32)
    d["di"] = di; d["isC"] = (d.opt_type == "C"); d["expd"] = d.expiry.values.astype("datetime64[D]").astype("int64")
    d["code"] = d.groupby(["expd", "isC", "strike"], sort=True).ngroup().astype(np.int32)
    ch.ncode = int(d.code.max()) + 1
    first = d.drop_duplicates("code").sort_values("code")
    ch.K = first.strike.values.astype(float); ch.isC = first.isC.values; ch.expd = first.expd.values.astype(np.int64)
    d1 = d.sort_values(["code", "di"])
    ch.di1 = d1.di.values; ch.cl1 = d1.close.values.astype(float)
    ch.cs = np.searchsorted(d1.code.values, np.arange(ch.ncode + 1))
    d2 = d.sort_values("di")
    ch.code2 = d2.code.values; ch.cl2 = d2.close.values.astype(float); ch.vol2 = d2.volume.values.astype(float)
    ch.ds = np.searchsorted(d2.di.values, np.arange(len(cal) + 1))
    return ch


def price_on(ch, code, di):
    a, b = ch.cs[code], ch.cs[code + 1]
    arr = ch.di1[a:b]; j = np.searchsorted(arr, di, side="right") - 1
    if j < 0: return None, None
    return float(ch.cl1[a + j]), int(di - arr[j])


def bsp(S, K, T, sig, isC, r, q):
    sq = sig * np.sqrt(T); d1 = (np.log(S / K) + (r - q + .5 * sig ** 2) * T) / sq; d2 = d1 - sq
    c = S * np.exp(-q * T) * ndtr(d1) - K * np.exp(-r * T) * ndtr(d2)
    p = K * np.exp(-r * T) * ndtr(-d2) - S * np.exp(-q * T) * ndtr(-d1)
    return np.where(isC, c, p)


def iv_delta(S, K, T, px, isC, r, q):
    lo = np.full(len(px), .01); hi = np.full(len(px), 4.0)
    for _ in range(40):
        m = (lo + hi) / 2; big = bsp(S, K, T, m, isC, r, q) > px
        hi = np.where(big, m, hi); lo = np.where(big, lo, m)
    iv = (lo + hi) / 2
    ok = (bsp(S, K, T, np.full(len(px), .011), isC, r, q) < px) & (bsp(S, K, T, np.full(len(px), 3.9), isC, r, q) > px)
    sq = iv * np.sqrt(T); d1 = (np.log(S / K) + (r - q + .5 * iv ** 2) * T) / sq
    dl = np.where(isC, np.exp(-q * T) * ndtr(d1), -np.exp(-q * T) * ndtr(-d1))
    return iv, dl, ok


# ------------------------------------------------------------ strike selection
def day_candidates(ch, di, S, calnum, isC, dlo, dhi, u, year, monthly=False):
    a, b = ch.ds[di], ch.ds[di + 1]
    code = ch.code2[a:b]; px = ch.cl2[a:b]; vol = ch.vol2[a:b]
    m = (ch.isC[code] == isC)
    dte = ch.expd[code] - calnum[di]
    m &= (dte >= dlo) & (dte <= dhi) & (px >= 0.05)
    if monthly:
        ex = pd.to_datetime(ch.expd[code], unit="D")
        m &= ((ex.day >= 15) & (ex.day <= 21) & (ex.dayofweek == 4))
    if not m.any(): return None
    code, px, vol, dte = code[m], px[m], vol[m], dte[m]
    sel = vol >= 10
    if sel.sum() < 6: sel = vol >= 1
    code, px, vol, dte = code[sel], px[sel], vol[sel], dte[sel]
    K = ch.K[code]; T = dte / 365.0
    iv, dl, ok = iv_delta(S, K, T, px, isC, RATE[year], QY[u])
    ok &= (np.abs(dl) > 0.02)
    if ok.sum() < 3: return None
    return dict(code=code[ok], px=px[ok], dte=dte[ok], K=K[ok], dl=np.abs(dl[ok]), iv=iv[ok])


def pick_expiry(c, mode, mid=None):
    ex = np.unique(c["dte"])
    ex = [e for e in ex if (c["dte"] == e).sum() >= 2]
    if not ex: return None
    if mode == "min": return min(ex)
    return min(ex, key=lambda e: abs(e - mid))


def nearest(c, e, target):
    m = c["dte"] == e
    dd = np.abs(c["dl"][m] - target); j = int(np.argmin(dd))
    if dd[j] > 0.10: return None
    idx = np.where(m)[0][j]
    return idx


def build_entry(ch, u, di, rule, cal, calnum, S):
    year = cal[di].year; Sd = S[di]
    if not np.isfinite(Sd): return None
    if rule in ("O1", "O2"): isC, lo, hi, mode, mid = True, 30, 45, "mid", 37.5
    elif rule in ("O3", "O4"): isC, lo, hi, mode, mid = (rule == "O3"), 7, 14, "mid", 10.5
    elif rule == "O5": isC, lo, hi, mode, mid = True, 8, 40, "min", None
    elif rule in ("O6", "O6b"): isC, lo, hi, mode, mid = False, 28, 45, "mid", 35
    elif rule == "O7": isC, lo, hi, mode, mid = False, 60, 90, "mid", 75
    c = day_candidates(ch, di, Sd, calnum, isC, lo, hi, u, year, monthly=rule in ("O6", "O6b"))
    if c is None: return None
    e = pick_expiry(c, mode, mid)
    if e is None: return None
    def leg(target, sign):
        j = nearest(c, e, target)
        return None if j is None else (int(c["code"][j]), sign, float(c["px"][j]), float(c["K"][j]), float(c["dl"][j]))
    if rule == "O1": legs = [leg(.40, 1)]
    elif rule == "O2": legs = [leg(.50, 1), leg(.25, -1)]
    elif rule == "O3": legs = [leg(.60, 1)]
    elif rule == "O4": legs = [leg(.30, -1), leg(.15, 1)]
    elif rule == "O5": legs = [leg(.50, 1)]
    elif rule in ("O6", "O6b"): legs = [leg(.30, -1)]
    elif rule == "O7": legs = [leg(.10, 1)]
    if any(l is None for l in legs): return None
    if rule == "O2" and not (legs[1][3] > legs[0][3]): return None
    if rule == "O4" and not (legs[1][3] < legs[0][3]): return None
    V0 = sum(l[1] * l[2] for l in legs)
    hs0 = sum(hs(l[2]) for l in legs); comm = COMM * len(legs) / 100.0
    if rule in ("O1", "O2", "O3", "O5"):
        risk = V0 + hs0 + comm; den = risk / 0.01
        if risk <= 0.01: return None
    elif rule == "O4":
        width = legs[0][3] - legs[1][3]; credit = -V0 - hs0
        risk = width - credit + comm
        if risk <= 0.05 or credit <= 0: return None
        den = risk / 0.01
    elif rule in ("O6", "O6b"):
        risk = legs[0][3]; den = legs[0][3]
    else:
        risk = Sd; den = Sd
    dmin = {"O1": 5, "O2": 5, "O3": 1, "O4": 1, "O5": 0, "O6": 5, "O6b": 5, "O7": 30}[rule]
    return dict(u=u, di=di, rule=rule, legs=legs, e=float(e), expd=int(calnum[di] + e), V0=V0, hs0=hs0, comm=comm, risk=risk, den=den, dmin=dmin,
                width=(legs[0][3] - legs[1][3]) if rule == "O4" else None, S0=Sd)


def kexit_cap(ent, di_entry, h, calnum, ncal):
    """first k <= h with dte<=dmin else h; also bounded by calendar end"""
    kmax = min(h, ncal - 1 - di_entry)
    for k in range(1, kmax + 1):
        if ent["expd"] - calnum[di_entry + k] <= ent["dmin"]: return k
    return kmax if kmax == h else None


def V_at(ch, ent, k):
    v = 0.0; stale = 0
    for (code, sg, p0, K, dl) in ent["legs"]:
        p, age = price_on(ch, code, ent["di"] + k)
        if p is None: p = p0; age = k
        v += sg * p; stale = max(stale, age)
    return v, stale


def eval_h(ch, ent, h, calnum, ncal):
    """returns net_unit, kx, stale_max, path V list"""
    di = ent["di"]
    kx = kexit_cap(ent, di, h, calnum, ncal)
    if kx is None: return None
    Vs = [ent["V0"]]; stale = 0; stopped = False
    cost_exit_fn = lambda k: sum(hs(price_on(ch, l[0], di + k)[0] or l[2]) for l in ent["legs"])
    for k in range(1, kx + 1):
        v, st = V_at(ch, ent, k); Vs.append(v); stale = max(stale, st)
        if ent["rule"] == "O4":
            net = (v - ent["V0"]) - ent["hs0"] - cost_exit_fn(k) - 2 * ent["comm"]
            if net <= -0.5 * ent["risk"]:
                kx = k; break
    kx = len(Vs) - 1
    net = (Vs[-1] - ent["V0"]) - ent["hs0"] - cost_exit_fn(kx) - 2 * ent["comm"] + ent["comm"] * 0  # entry comm included once in risk, exit once here
    return net, kx, stale, Vs


def opt_daily(ch, ent, kx, Vs):
    """daily marked P&L in % equity by cal index; costs on entry and exit days"""
    di = ent["di"]; den = ent["den"]; out = {}
    ex_cost = sum(hs(price_on(ch, l[0], di + kx)[0] or l[2]) for l in ent["legs"])
    out[di] = -(ent["hs0"] + ent["comm"]) / den
    for k in range(1, kx + 1):
        out[di + k] = out.get(di + k, 0.0) + (Vs[k] - Vs[k - 1]) / den
    out[di + kx] += -(ex_cost + ent["comm"]) / den
    return out


# ------------------------------------------------------------ signals
def rsi2(c):
    dl = c.diff(); up = dl.clip(lower=0); dn = (-dl).clip(lower=0)
    ru = up.ewm(alpha=.5, adjust=False).mean(); rd = dn.ewm(alpha=.5, adjust=False).mean()
    return (100 - 100 / (1 + ru / rd.replace(0, np.nan))).fillna(100)


def prep_und(u, cal, Sser):
    d = pd.read_parquet(AC + u + ".parquet"); d.index = pd.to_datetime(d.index).tz_localize(None).normalize() if d.index.tz is not None else pd.to_datetime(d.index).normalize()
    d = d[~d.index.duplicated()].sort_index()
    c = d.Close; r = c.pct_change(); z = r / r.shift(1).rolling(20).std()
    ibs = (c - d.Low) / (d.High - d.Low); rs = rsi2(c); sma200 = c.rolling(200).mean()
    pc = c.shift(1); tr = pd.concat([d.High - d.Low, (d.High - pc).abs(), (d.Low - pc).abs()], axis=1).max(axis=1)
    atr_ratio = tr.rolling(14).mean() / c
    nm = pd.Series(d.index[1:].append(pd.DatetimeIndex([d.index[-1] + pd.Timedelta(days=3)])), index=d.index)
    lastm = pd.Series(nm.dt.month.values != d.index.month, index=d.index)
    F = pd.DataFrame(dict(z=z, ibs=ibs, rs=rs, sma=sma200, c=c, lastm=lastm, atr=atr_ratio))
    return F.reindex(cal)


def signals(F, cal):
    n = len(cal); out = {}
    z = F.z.values; ev = []; cur = 0
    for s in range(21, n - 22):
        if s < cur or not np.isfinite(z[s]): continue
        if z[s] > 2.5:
            ei = s + 1; ev.append((ei, 20)); cur = ei + 20
    out["D3"] = ev
    ev = []; i = 0; rs = F.rs.values; ibs = F.ibs.values
    while i < n - 1:
        if rs[i] < 10 and ibs[i] < 0.25 and np.isfinite(ibs[i]):
            j = i + 1
            while j < n and not (rs[j] > 50): j += 1
            if j >= n: break
            ev.append((i, j - i)); i = j
        i += 1
    out["IBS"] = ev
    ev = []; lm = F.lastm.values; cl = F.c.values; sm = F.sma.values
    for i in range(200, n - 4):
        if lm[i] and cl[i] > sm[i]: ev.append((i, 3))
    out["TOM"] = ev
    return out


# ------------------------------------------------------------ stats
def maxdd(x):
    c = np.r_[0.0, np.cumsum(x)]; return float((np.maximum.accumulate(c) - c).max())


def clt(x, keys):
    x = np.asarray(x, float); n = len(x)
    if n < 5: return float("nan")
    m = x.mean(); u = pd.Series(x - m).groupby(np.asarray(keys)).sum().values; Gc = len(u)
    if Gc < 3: return float("nan")
    se = math.sqrt((u ** 2).sum()) / n * math.sqrt(Gc / (Gc - 1))
    return m / se if se > 0 else float("nan")


def p2(t):
    return float(math.erfc(abs(t) / math.sqrt(2))) if t == t else 1.0


def sharpe_d(x):
    s = x.std()
    return float(x.mean() / s * math.sqrt(252)) if s > 0 else float("nan")


def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r_, i in enumerate(o):
        run = max(run, min(1.0, (m - r_) * ps[i])); adj[i] = run
    return adj


# ------------------------------------------------------------ main
t0 = time.time()
gex = {u: load_gex(u) for u in UND}
od = {u: load_opts(u) for u in UND}
dsets = [set(od[u].ts.unique()) for u in UND] + [set(gex[u].index) for u in UND]
cal = pd.DatetimeIndex(sorted(set.intersection(*dsets)))
cal = cal[(cal >= "2020-01-02")]
gaps = pd.Series(cal).diff().dt.days.value_counts().sort_index()
print("cal", cal[0].date(), cal[-1].date(), len(cal), "max gap days", int(gaps.index.max()), flush=True)
n = len(cal); calnum = cal.values.astype("datetime64[D]").astype("int64")
S = {u: gex[u].reindex(cal).values.astype(float) for u in UND}
ch = {}
for u in UND:
    ch[u] = make_chain(od[u], cal); print(u, "contracts", ch[u].ncode, "rows", len(od[u]), flush=True)
    chain_info = od[u].groupby("ts").size().describe()
del od
F = {u: prep_und(u, cal, None) for u in UND}
sig = {u: signals(F[u], cal) for u in UND}
for u in UND: print(u, {k: len(v) for k, v in sig[u].items()}, flush=True)
vix = pd.read_parquet(AC + "_VIX.parquet").Close; vix3 = pd.read_parquet(AC + "_VIX3M.parquet").Close
for s_ in (vix, vix3): s_.index = pd.to_datetime(s_.index).normalize()
vix = vix.reindex(cal, method="ffill").values; vix3 = vix3.reindex(cal, method="ffill").values
month_key = np.array([f"{d.year}-{d.month:02d}" for d in cal])

# real entry lists: (u, di, h)
def third_fridays():
    out = []
    for y in range(2019, 2027):
        for m in range(1, 13):
            d = pd.Timestamp(y, m, 1); d = d + pd.Timedelta(days=(4 - d.dayofweek) % 7 + 14); out.append(d)
    return out
tf = third_fridays()
o6_entries = []
for f in tf:
    nxt = np.searchsorted(cal.values, np.datetime64(f), side="left")
    if 0 <= nxt < n - 1 and cal[nxt] == f: o6_entries.append(int(nxt))
REAL = {}
for u in UND:
    REAL[("O1", u)] = [(di, 20) for di, h in sig[u]["D3"]]
    REAL[("O2", u)] = list(REAL[("O1", u)])
    REAL[("O3", u)] = list(sig[u]["IBS"]); REAL[("O4", u)] = list(sig[u]["IBS"])
    REAL[("O5", u)] = list(sig[u]["TOM"])
REAL[("O6", "SPY")] = [(di, 60) for di in o6_entries]
REAL[("O6b", "SPY")] = [(di, 60) for di in o6_entries if vix[di] < vix3[di]]
RULES = ["O1", "O2", "O3", "O4", "O5", "O6", "O6b"]
UNDS = {r: (["SPY"] if r in ("O6", "O6b") else UND) for r in RULES}
ENT = {}
def get_ent(rule, u, di):
    r_ = "O6" if rule == "O6b" else rule
    k = (r_, u, di)
    if k not in ENT: ENT[k] = build_entry(ch[u], u, di, rule if rule != "O6b" else "O6", cal, calnum, S[u])
    return ENT[k]

def under_trade(rule, u, ent, h):
    di = ent["di"]; hh = min(h, n - 1 - di)
    if rule in ("O6", "O6b"):   # underlying held to the same dte rule exit date
        hh = kexit_cap(ent, di, h, calnum, n) or hh
    x0, x1 = S[u][di], S[u][di + hh]; cost = 0.0002 * (x0 + x1)
    atr = F[u].atr.values[di] * x0
    ur = 0.01 * (x1 - x0 - cost) / (2 * atr) if np.isfinite(atr) and atr > 0 else np.nan
    un = (x1 - x0 - cost) / ent["den"]
    return ur, un, hh

def under_daily(u, di, hh, ent, mode):
    x = S[u]; out = {}
    if mode == "risk":
        atr = F[u].atr.values[di] * x[di]; sh = 0.01 / (2 * atr)
    else:
        sh = 1.0 / ent["den"]
    out[di] = -0.0002 * x[di] * sh
    for k in range(1, hh + 1): out[di + k] = out.get(di + k, 0.0) + sh * (x[di + k] - x[di + k - 1])
    out[di + hh] -= 0.0002 * x[di + hh] * sh
    return out

res = {}; daily_opt = {}; trades_all = {}
for rule in RULES:
    rows = []; dO = np.zeros(n); dU = np.zeros(n); dN = np.zeros(n)
    for u in UNDS[rule]:
        for (di, h) in REAL[(rule, u)]:
            ent = get_ent(rule, u, di)
            if ent is None: continue
            ev = eval_h(ch[u], ent, h, calnum, n)
            if ev is None: continue
            net, kx, stale, Vs = ev
            pct = net / ent["den"]; ror = net / ent["risk"]
            ur, un, hh = under_trade(rule, u, ent, h)
            for kk, v in opt_daily(ch[u], ent, kx, Vs).items(): dO[kk] += v
            if rule not in ("O6", "O6b"):
                for kk, v in under_daily(u, di, hh, ent, "risk").items(): dU[kk] += v
            for kk, v in under_daily(u, di, hh, ent, "notional").items(): dN[kk] += v
            rows.append(dict(rule=rule, u=u, di=di, date=str(cal[di].date()), h=h, kx=kx, stale=stale, pct=pct, ror=ror, ur=ur, un=un,
                             K=[l[3] for l in ent["legs"]], dl=[round(l[4], 3) for l in ent["legs"]], dte=ent["e"], px0=round(ent["V0"], 3)))
    tr = pd.DataFrame(rows).sort_values("di") if rows else pd.DataFrame()
    trades_all[rule] = tr; daily_opt[rule] = (dO, dU, dN)
    print(rule, "signals", sum(len(REAL[(rule, u)]) for u in UNDS[rule]), "filled", len(tr), flush=True)

# ------------------------------------------------------------ placebo
holds_needed = {}
def placebo(rule, tr):
    if tr.empty: return float("nan"), float("nan")
    draws = []
    pools = {}
    for u in UNDS[rule]:
        hs_real = tr[tr.u == u].h.values
        if len(hs_real) == 0: continue
        hset = sorted(set(hs_real)); vals = {}
        for di in range(5, n - 45):
            ent = get_ent("O6" if rule == "O6b" else rule, u, di)
            if ent is None: continue
            row = {}
            for h in hset:
                ev = eval_h(ch[u], ent, h, calnum, n)
                if ev is not None: row[h] = ev[0] / ent["den"]
            if row: vals[di] = row
        pools[u] = (hs_real, vals)
    real = tr.pct.mean(); cnt = 0; ms = []
    for _ in range(500):
        tot = []
        for u, (hs_real, vals) in pools.items():
            keys = list(vals.keys())
            pick = RNG.choice(len(keys), size=len(hs_real), replace=True)
            for pi, h in zip(pick, hs_real):
                v = vals[keys[pi]].get(h)
                if v is None: v = np.mean([x for x in vals[keys[pi]].values()])
                tot.append(v)
        ms.append(np.mean(tot))
    ms = np.array(ms)
    return float(ms.mean()), float((ms >= real).mean())

def stats(rule, tr, dO, dU, dN):
    s = dict(rule=rule, trades=int(len(tr)))
    if len(tr) == 0: return s
    pct = tr.pct.values; ror = tr.ror.values
    s["win"] = float((pct > 0).mean()); w = ror[ror > 0]; l = ror[ror <= 0]
    s["avg_win_R"] = float(w.mean()) if len(w) else float("nan"); s["avg_loss_R"] = float(l.mean()) if len(l) else float("nan")
    s["payoff"] = float(w.mean() / abs(l.mean())) if len(w) and len(l) and l.mean() != 0 else float("nan")
    s["ret_per_trade_on_risk"] = float(ror.mean()); s["mean_pct_equity"] = float(pct.mean() * 100)
    s["annual_ret_pct"] = float(dO.mean() * 252 * 100); s["sharpe"] = sharpe_d(dO)
    s["skew"] = float(sskew(ror)) if len(ror) > 2 else float("nan")
    s["best_R"] = float(ror.max()); s["worst_R"] = float(ror.min())
    s["maxdd_pct_equity"] = maxdd(dO * 100)
    k = max(1, int(math.ceil(0.05 * len(pct)))); top = np.sort(pct)[::-1][:k].sum(); tot = pct.sum()
    s["top5pct_profit_share"] = float(top / tot) if tot > 0 else float("nan")
    hlf = len(tr) // 2; s["half1_R"] = float(ror[:hlf].mean()); s["half2_R"] = float(ror[hlf:].mean())
    last = tr.date.values >= str((cal[-1] - pd.Timedelta(days=730)).date()); s["last2y_n"] = int(last.sum()); s["last2y_R"] = float(ror[last].mean()) if last.any() else float("nan")
    keys = month_key[tr.di.values]; t = clt(pct, keys); s["t_month"] = float(t); s["p_two_sided"] = p2(t)
    s["placebo_mean_pct"], s["placebo_p"] = placebo(rule, tr)
    # paired
    if rule not in ("O6", "O6b"):
        d1 = pct - tr.ur.values; s["paired_vs_riskunder_mean_pct"] = float(np.nanmean(d1) * 100)
        s["paired_vs_riskunder_t"] = float(clt(d1[np.isfinite(d1)], keys[np.isfinite(d1)]))
        s["under_risk_mean_R"] = float(np.nanmean(tr.ur.values) / 0.01); s["under_risk_sharpe"] = sharpe_d(dU); s["under_risk_win"] = float((tr.ur > 0).mean())
    d2 = pct - tr.un.values; s["paired_vs_equalnotional_mean_pct"] = float(np.mean(d2) * 100); s["paired_vs_equalnotional_t"] = float(clt(d2, keys))
    s["under_notional_mean_pct"] = float(tr.un.mean() * 100); s["under_notional_sharpe"] = sharpe_d(dN)
    s["stale_gt1_share"] = float((tr.stale > 1).mean())
    return s

R = {}
for rule in RULES:
    dO, dU, dN = daily_opt[rule]
    R[rule] = stats(rule, trades_all[rule], dO, dU, dN); print(rule, "stats done", round(time.time() - t0), flush=True)
ps = np.array([R[r].get("p_two_sided", 1.0) for r in RULES]); hp = holm(ps)
srs = np.array([sharpe_d(daily_opt[r][0]) / math.sqrt(252) for r in RULES])
N_ = len(RULES); g = 0.5772; var_sr = np.nanvar(srs); sr0 = math.sqrt(var_sr) * ((1 - g) * norm.ppf(1 - 1 / N_) + g * norm.ppf(1 - 1 / (N_ * math.e)))
for i, r in enumerate(RULES):
    R[r]["holm_p"] = float(hp[i]); R[r]["holm_count"] = N_
    x = daily_opt[r][0]; T = len(x); sk = sskew(x); ku = skurt(x, fisher=False); sr = srs[i]
    den = math.sqrt(max(1e-9, 1 - sk * sr + (ku - 1) / 4 * sr ** 2))
    R[r]["dsr"] = float(norm.cdf((sr - sr0) * math.sqrt(T - 1) / den))
    st = R[r]
    if st["trades"] == 0: st["verdict"] = "NO TRADES"; continue
    pos = st["ret_per_trade_on_risk"] > 0
    cand = pos and (st["holm_p"] < 0.10 or (st["t_month"] >= 2 and st["placebo_p"] < 0.05)) and st["half1_R"] > 0 and st["half2_R"] > 0 and (st["last2y_R"] != st["last2y_R"] or st["last2y_R"] >= 0) and st["trades"] >= 20
    watch = pos and (st["t_month"] >= 1.5 or st["placebo_p"] < 0.10)
    st["verdict"] = "EDGE CANDIDATE" if cand else ("WATCH" if watch else "DEAD")
    st["small_sample_warning"] = bool(st["trades"] < 30)
print("sr0", sr0, flush=True)

# ------------------------------------------------------------ O7 tail hedge
rolls = []; dH = np.zeros(n); di = 0
while di < n - 31:
    ent = build_entry(ch["SPY"], "SPY", di, "O7", cal, calnum, S["SPY"])
    if ent is None: di += 1; continue
    ev = eval_h(ch["SPY"], ent, 400, calnum, n)
    if ev is None:
        kx = n - 1 - di
        ev = eval_h(ch["SPY"], ent, kx, calnum, n)
        if ev is None: break
    net, kx, stale, Vs = ev
    for kk, v in opt_daily(ch["SPY"], ent, kx, Vs).items(): dH[kk] += v
    rolls.append(dict(date=str(cal[di].date()), kx=kx, dte0=ent["e"], K=ent["legs"][0][3], S0=ent["S0"], delta=round(ent["legs"][0][4], 3),
                      premium_pct_notional=ent["legs"][0][2] / ent["S0"] * 100, ask_pct=(ent["legs"][0][2] + hs(ent["legs"][0][2])) / ent["S0"] * 100,
                      net_pct_notional=net / ent["S0"] * 100, stale=stale, ent=ent, Vs=Vs, di=di))
    di = di + kx
    if kx == 0: break
hedge_years = pd.Series(dH * 100, index=cal).groupby(cal.year).sum()
span = (cal[-1] - cal[rolls[0]["di"]]).days / 365.25 if rolls else 1
cost_ann = -float(dH.sum() * 100) / span
spy_ret = pd.Series(S["SPY"], index=cal).pct_change()
worst = spy_ret.nsmallest(20)
wd = []
for d, rr in worst.items():
    t_ = cal.get_loc(d); row = dict(date=str(d.date()), spy_ret_pct=round(rr * 100, 2))
    cov = [r for r in rolls if r["di"] <= t_ - 1 and r["di"] + r["kx"] >= t_]
    if not cov: row["note"] = "no put held"; wd.append(row); continue
    r_ = cov[0]; code = r_["ent"]["legs"][0][0]; a, b = ch["SPY"].cs[code], ch["SPY"].cs[code + 1]; arr = ch["SPY"].di1[a:b]
    p0, age0 = price_on(ch["SPY"], code, t_ - 1); p1, age1 = price_on(ch["SPY"], code, t_)
    j = np.searchsorted(arr, t_, side="left"); pn = float(ch["SPY"].cl1[a + j]) if j < len(arr) and arr[j] - t_ <= 3 else None
    notional = S["SPY"][t_ - 1]
    row.update(K=r_["K"], print_today=(age1 == 0), print_prev=(age0 == 0), chg_marks_pct_notional=round((p1 - p0) / notional * 100, 3),
               chg_to_next_print_pct_notional=(round((pn - p0) / notional * 100, 3) if pn is not None else None))
    wd.append(row)
o7 = dict(rolls=len(rolls), years=round(span, 2), annual_net_cost_pct_notional=round(cost_ann, 3), by_year_pnl_pct_notional=hedge_years.round(3).to_dict(),
          avg_premium_ask_pct_notional=round(float(np.mean([r["ask_pct"] for r in rolls])), 3), avg_roll_net_pct_notional=round(float(np.mean([r["net_pct_notional"] for r in rolls])), 3),
          avg_hold_sessions=round(float(np.mean([r["kx"] for r in rolls])), 1), total_pnl_pct_notional=round(float(dH.sum() * 100), 2), worst20=wd)
w_ok = [w for w in wd if "chg_marks_pct_notional" in w]
o7["worst20_mean_chg_marks"] = round(float(np.mean([w["chg_marks_pct_notional"] for w in w_ok])), 3) if w_ok else None
o7["worst20_mean_chg_next_print"] = round(float(np.mean([w["chg_to_next_print_pct_notional"] for w in w_ok if w.get("chg_to_next_print_pct_notional") is not None])), 3) if w_ok else None
o7["worst20_print_today"] = int(sum(1 for w in w_ok if w["print_today"]))
o7["worst20_mean_spy_ret"] = round(float(worst.mean() * 100), 2)
for r_ in rolls: r_.pop("ent"); r_.pop("Vs"); r_.pop("di")
o7["roll_table"] = rolls

# ------------------------------------------------------------ save
sfx = TAG
for rule in RULES:
    pd.DataFrame(dict(date=cal.strftime("%Y-%m-%d"), pnl=daily_opt[rule][0] * 100)).to_csv(OUT + f"{rule}{sfx}.csv", index=False)
    trades_all[rule].to_csv(OUT + f"trades_{rule}{sfx}.csv", index=False)
pd.DataFrame(dict(date=cal.strftime("%Y-%m-%d"), pnl=dH * 100)).to_csv(OUT + f"O7{sfx}.csv", index=False)
json.dump(dict(spec_sha256=SHA, hs_mult=HSM, cal_start=str(cal[0].date()), cal_end=str(cal[-1].date()), sessions=int(n), pnl_units="percent of equity per day; O1-O5 at 1% risk per trade, O6/O6b 100% cash collateral, O7 100% notional",
               rules=R, O7=o7, sr0=sr0), open(OUT + f"strategies{sfx}.json", "w"), indent=1, default=float)
print("DONE", round(time.time() - t0), flush=True)
