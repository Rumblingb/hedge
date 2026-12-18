"""r32 daily: T1, T1s, T2, T3, T4 on LSE vault daily futures. Research only, no orders."""
import sys, os, json, time, math, warnings
warnings.filterwarnings("ignore")
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
OUT = "/Users/brain/data/research/edge_desk_kb/r32_futures"
sys.path.insert(0, OUT + "/code")
import numpy as np, pandas as pd
import r32_common as C
t0 = time.time(); log = lambda *a: print(f"[{time.time()-t0:5.0f}s]", *a, flush=True)

# sym: (mult, tick_usd, commission round trip usd)
SPEC = {"ES": (50, 12.5, 3.78), "NQ": (20, 5.0, 3.78), "YM": (5, 5.0, 3.78), "RTY": (50, 5.0, 3.78), "GC": (100, 10.0, 4.32), "SI": (5000, 25.0, 4.32), "HG": (25000, 12.5, 4.32),
        "PL": (50, 5.0, 4.32), "CL": (1000, 10.0, 4.02), "NG": (10000, 10.0, 4.02), "HO": (42000, 4.2, 4.02), "ZC": (50, 12.5, 4.20), "ZW": (50, 12.5, 4.20), "LE": (400, 10.0, 4.20),
        "6E": (125000, 6.25, 4.22), "6J": (12500000, 6.25, 4.22), "ZF": (1000, 7.8125, 3.50), "ZN": (1000, 15.625, 3.50), "ZB": (1000, 31.25, 3.50)}
OOM = [s for s in SPEC if s not in ("ES", "NQ")]          # includes YM, RTY, GC, SI and the rest (17 markets)
T3M = ["ES", "NQ", "YM", "RTY"]

def load(sym):
    p = f"{ROOT}/cache/lse/{sym}.F_1d.parquet" if sym in ("ES", "NQ") else f"{OUT}/raw/{sym}_F_1d.parquet"
    d = pd.read_parquet(p, columns=["ts", "open", "high", "low", "close"]); ts = pd.to_datetime(d["ts"], utc=True)
    day = ts.dt.tz_localize(None).dt.normalize(); day = day.where(ts.dt.dayofweek != 6, day + pd.Timedelta(days=1))
    d = d.assign(day=day.values).groupby("day").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    d = d[d.index.dayofweek < 5].dropna()
    return d
DATA = {s: load(s) for s in SPEC}
cal = pd.DatetimeIndex(sorted(set().union(*[set(d.index) for d in DATA.values()]))); cnt = pd.Series(0, index=cal)
for d in DATA.values(): cnt.loc[d.index] += 1
cal = cal[cnt.loc[cal] >= 5]; ncal = len(cal)
log("calendar", cal[0].date(), cal[-1].date(), ncal, {s: len(d) for s, d in DATA.items()})
mkey = lambda ix: ix.year.to_numpy() * 100 + ix.month.to_numpy()
mid = cal[ncal // 2]
SPLIT = {"h1": (cal[0], mid - pd.Timedelta(days=1)), "h2": (mid, cal[-1]), "last2y": (cal[-1] - pd.Timedelta(days=730), cal[-1])}

def cost_rt(sym, px, cm):   # round trip cost as a fraction of notional
    mult, tick, comm = SPEC[sym]; return cm * (comm + 2 * tick) / (px * mult)

def rsi2(c):
    d = np.diff(c, prepend=np.nan); g = np.where(d > 0, d, 0.0); l = np.where(d < 0, -d, 0.0); n = len(c); ag = np.full(n, np.nan); al = np.full(n, np.nan)
    if n < 4: return ag
    ag[2] = g[1:3].mean(); al[2] = l[1:3].mean()
    for i in range(3, n): ag[i] = (ag[i - 1] + g[i]) / 2; al[i] = (al[i - 1] + l[i]) / 2
    rs = np.where(al > 0, ag / np.where(al > 0, al, 1), np.inf); return 100 - 100 / (1 + rs)

# ----------------------------------------------------------------- trade generators
def gen_dsig(sym, kind, lag, cm):
    d = DATA[sym]; o, c = d.o.to_numpy(), d.c.to_numpy(); n = len(c); r = np.r_[np.nan, c[1:] / c[:-1] - 1]
    sd = pd.Series(r).shift(1).rolling(20).std().to_numpy(); z = r / sd
    side, H = (-1, 20) if kind == "T1s" else (1, 5 if kind == "T2" else 20)
    sig = (z < -2.5) if side < 0 else (z > 2.5)
    out = []; free = -1
    for t in np.where(np.nan_to_num(sig, nan=0).astype(bool))[0]:
        e = t + 1 + lag; x = e + H - 1
        if e <= free or x >= n or d.index[e] < cal[0]: continue
        free = x; cr = cost_rt(sym, o[e], cm)
        path = [c[e] / o[e] - 1] + [c[k] / c[k - 1] - 1 for k in range(e + 1, x + 1)]
        out.append(dict(sym=sym, e=e, x=x, side=side, path=np.array(path) * side, cost=cr, ret=side * (c[x] / o[e] - 1) - cr, edate=d.index[e], xdate=d.index[x]))
    return out

def gen_ibs(sym, lag, cm):
    d = DATA[sym]; o, h, l, c = (d[k].to_numpy() for k in ("o", "h", "l", "c")); n = len(c); rs = rsi2(c); ibs = (c - l) / np.where(h > l, h - l, np.nan)
    out = []; free = -1
    for t in np.where((rs < 10) & (ibs < 0.25))[0]:
        e = t + 1 + lag
        if e <= free or e >= n - 2 or d.index[e] < cal[0]: continue
        x = None
        for k in range(e, n - 1):
            if rs[k] > 50: x = k; break
        if x is None: break
        xe = x + 1 + lag
        if xe >= n: break
        free = xe; cr = cost_rt(sym, o[e], cm)
        path = [c[e] / o[e] - 1] + [c[k] / c[k - 1] - 1 for k in range(e + 1, xe)] + [o[xe] / c[xe - 1] - 1]
        out.append(dict(sym=sym, e=e, x=xe, side=1, path=np.array(path), cost=cr, ret=o[xe] / o[e] - 1 - cr, edate=d.index[e], xdate=d.index[xe]))
    return out

def portfolio(trs, markets):
    pnl = pd.DataFrame(0.0, index=cal, columns=markets); pos = pd.DataFrame(0.0, index=cal, columns=markets)
    for t in trs:
        di = DATA[t["sym"]].index; days = di[t["e"]:t["x"] + 1]; p = t["path"].copy(); p[0] -= t["cost"] / 2; p[-1] -= t["cost"] / 2
        ps_ = pd.Series(p, index=days); ps_ = ps_[ps_.index.isin(cal)]
        pnl.loc[ps_.index, t["sym"]] += ps_.values; pos.loc[ps_.index, t["sym"]] = 1.0
    avail = pd.DataFrame({m: pd.Series(1.0, index=DATA[m].index).reindex(cal).fillna(0.0) for m in markets})
    nav = avail.sum(axis=1).clip(lower=1)
    return pnl.sum(axis=1) / nav, pos.sum(axis=1)

def trade_stats(trs):
    if not trs: return dict(n=0)
    r = np.array([t["ret"] for t in trs]); ed = pd.DatetimeIndex([t["edate"] for t in trs]); ct = C.cluster_t(r, mkey(ed))
    per = {}
    for s in sorted({t["sym"] for t in trs}):
        rr = np.array([t["ret"] for t in trs if t["sym"] == s]); per[s] = dict(n=len(rr), mean=float(rr.mean()))
    return dict(n=len(r), mean=float(r.mean()), win=float((r > 0).mean()), t=ct["t"], p1=ct["p1"], median=float(np.median(r)), per_market=per,
                markets_positive=int(sum(v["mean"] > 0 for v in per.values())), markets_traded=len(per), avg_hold=float(np.mean([len(t["path"]) for t in trs])))

def placebo_entry(kind, actual_trs, markets, n=1000, seed=5):
    """random entry dates, same count per market and same hold, pooled mean trade return."""
    rng = np.random.default_rng(seed); tot = np.zeros(n); cnt = 0; act = np.mean([t["ret"] for t in actual_trs])
    for m in markets:
        tm = [t for t in actual_trs if t["sym"] == m]
        if not tm: continue
        d = DATA[m]; o, c = d.o.to_numpy(), d.c.to_numpy(); nn = len(c)
        holds = np.array([t["x"] - t["e"] for t in tm]); side = np.array([t["side"] for t in tm])
        lo, hi = 25, nn - holds.max() - 3
        e = rng.integers(lo, hi, size=(n, len(tm))); x = e + holds[None, :]
        if kind == "ibs": ret = o[x] / o[e] - 1   # exit at the open, holds measured to the exit open
        else: ret = c[x] / o[e] - 1
        costs = (SPEC[m][2] + 2 * SPEC[m][1]) / (o[e] * SPEC[m][0])
        ret = side[None, :] * ret - costs
        tot += ret.sum(axis=1); cnt += len(tm)
    sim = tot / cnt
    return float((sim >= act).mean()), float(np.percentile(sim, 95))

def summarize(name, s, u, trs, markets, kind, extra=None):
    r = C.summarize_series(s, mkey, SPLIT)
    eq = (1 + s.to_numpy()).cumprod(); ddp, _ = C.max_dd(eq); yrs = (s.index[-1] - s.index[0]).days / 365.25; cagr = eq[-1] ** (1 / yrs) - 1
    r.update(name=name, type="broker only", max_dd_pct=ddp, cagr=float(cagr), mar=float(cagr / abs(ddp)) if ddp < 0 else float("nan"), unit="percent of capital, equal weight across markets",
             avg_units_held=float(u.mean()), notional="capital split equally over available markets, 1 unit notional each when in a trade")
    if trs is not None: r["trades"] = trade_stats(trs)
    if extra: r.update(extra)
    return r

res = {}; series = {}
def run_dsig(kind, markets):
    outs = {}
    for cond, (lag, cm) in {"base": (0, 1.0), "lat": (1, 1.0), "dbl": (0, 2.0)}.items():
        trs = [t for m in markets for t in gen_dsig(m, kind, lag, cm)]; s, u = portfolio(trs, markets); outs[cond] = (trs, s, u)
    trs, s, u = outs["base"]; r = summarize(kind, s, u, trs, markets, kind)
    pp, p95 = placebo_entry("dsig", trs, markets); r.update(placebo_p=pp, placebo_95=p95)
    for cd in ("lat", "dbl"):
        ct = C.cluster_t(outs[cd][1].to_numpy(), mkey(cal)); r[f"{cd}_mean_day"] = ct["mean"]; r[f"{cd}_t"] = ct["t"]; r[f"{cd}_trade_mean"] = trade_stats(outs[cd][0])["mean"]
    return r, s, u, trs

for kind in ("T1", "T1s", "T2"):
    r, s, u, trs = run_dsig(kind, OOM); res[kind] = r; series[kind] = (s, u)
    log(kind, "trades", r["trades"]["n"], "mean %.4f%%" % (100 * r["trades"]["mean"]), "trade t %.2f" % r["trades"]["t"], "markets+", r["trades"]["markets_positive"], "/", r["trades"]["markets_traded"], "day t %.2f" % r["t"], "placebo p", r["placebo_p"])
# in-sample reference markets (not part of the test)
ref = [t for m in ("ES", "NQ") for t in gen_dsig(m, "T1", 0, 1.0)]; res["T1"]["reference_ES_NQ"] = trade_stats(ref)
log("ES NQ ref (in original 10)", res["T1"]["reference_ES_NQ"]["n"], res["T1"]["reference_ES_NQ"].get("mean"))

# T3
outs = {}
for cond, (lag, cm) in {"base": (0, 1.0), "lat": (1, 1.0), "dbl": (0, 2.0)}.items():
    trs = [t for m in T3M for t in gen_ibs(m, lag, cm)]; s, u = portfolio(trs, T3M); outs[cond] = (trs, s, u)
trs, s, u = outs["base"]; r = summarize("T3", s, u, trs, T3M, "ibs"); pp, p95 = placebo_entry("ibs", trs, T3M); r.update(placebo_p=pp, placebo_95=p95)
for cd in ("lat", "dbl"):
    ct = C.cluster_t(outs[cd][1].to_numpy(), mkey(cal)); r[f"{cd}_mean_day"] = ct["mean"]; r[f"{cd}_t"] = ct["t"]; r[f"{cd}_trade_mean"] = trade_stats(outs[cd][0])["mean"]
res["T3"] = r; series["T3"] = (s, u)
log("T3", r["trades"]["n"], "mean %.4f%%" % (100 * r["trades"]["mean"]), "trade t %.2f" % r["trades"]["t"], "day t %.2f" % r["t"], "placebo p", r["placebo_p"])

# T4
CL = pd.DataFrame({m: DATA[m].c.reindex(cal).ffill() for m in SPEC}); RET = CL.pct_change().fillna(0.0)
first = pd.Series({m: DATA[m].index[0] for m in SPEC}); active_mask = pd.DataFrame({m: (cal >= first[m]) for m in SPEC}, index=cal)
COSTU = pd.DataFrame({m: [(SPEC[m][2] / 2 + SPEC[m][1]) / (CL[m].iloc[i] * SPEC[m][0]) for i in range(ncal)] for m in SPEC}, index=cal)   # per side per unit
def t4(lag=0, cm=1.0, signs=None):
    mom = CL.shift(252) ; sig = np.sign(CL / mom - 1); vol = RET.rolling(60).std() * math.sqrt(252)
    size = (0.10 / vol).clip(upper=3.0)
    if signs is not None: sig = signs.where(sig.notna())
    pos = (sig * size).shift(1 + lag)             # signal known at the close, trade at that close, earns the next day
    pnl = pos * RET - cm * COSTU * pos.diff().abs().fillna(0)
    ok = pos.notna() & active_mask
    return pnl.where(ok), pos.where(ok)
pn, ps = t4(); s4 = pn.mean(axis=1, skipna=True).dropna(); u4 = ps.abs().sum(axis=1)
first_sig = s4.index[0]; s4 = s4.reindex(cal[cal >= first_sig]).fillna(0.0); u4 = u4.reindex(s4.index).fillna(0.0); CALT = s4.index
res_t4 = summarize("T4", s4, u4, None, list(SPEC), "tsmom"); res_t4["first_active_day"] = str(first_sig.date())
for cd, kw in (("lat", dict(lag=1)), ("dbl", dict(cm=2.0))):
    p2, _ = t4(**kw); sc = p2.mean(axis=1, skipna=True).reindex(CALT).fillna(0.0); ct = C.cluster_t(sc.to_numpy(), mkey(CALT)); res_t4[f"{cd}_mean_day"] = ct["mean"]; res_t4[f"{cd}_t"] = ct["t"]
rng = np.random.default_rng(9); mon = pd.Series(range(ncal)).groupby(mkey(cal)).ngroup().to_numpy(); nm = mon.max() + 1; sim = np.zeros(1000)
for i in range(1000):
    sg = pd.DataFrame(rng.choice([-1.0, 1.0], size=(nm, len(SPEC)))[mon], index=cal, columns=list(SPEC)); pp_, _ = t4(signs=sg)
    sim[i] = pp_.mean(axis=1, skipna=True).reindex(CALT).fillna(0.0).mean()
res_t4["placebo_p"] = float((sim >= s4.mean()).mean()); res_t4["placebo_95"] = float(np.percentile(sim, 95))
res["T4"] = res_t4; series["T4"] = (s4, u4)
log("T4", "mean/day %.5f%%" % (100 * s4.mean()), "t %.2f" % res_t4["t"], "sharpe %.2f" % res_t4["sharpe_ann"], "placebo p", res_t4["placebo_p"])

for name, (s, u) in series.items():
    pd.DataFrame({"date": s.index.date, "pnl_pct_of_notional": 100 * s.values, "units_held": u.values}).to_csv(f"{OUT}/series/{name}.csv", index=False)
json.dump(dict(res=res, calendar=[str(cal[0].date()), str(cal[-1].date()), ncal], split={k: [str(a.date()), str(b.date())] for k, (a, b) in SPLIT.items()}), open(f"{OUT}/series/daily_results.json", "w"), default=float, indent=1)
log("done")
