import sys, os, json, math, time
sys.dont_write_bytecode = True
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np, pandas as pd
from datetime import timedelta
from algo import noise_stop05 as NS
from algo import intraday_lab as IL
OUT = "/Users/brain/data/research/edge_desk_kb/r30_newfamilies/"
CPS = {"NQ": 0.25 + 0.305, "ES": 0.25 + 0.122}; TICK = 0.25
VARS = ["F1a", "F1b", "F2a", "F2b", "F3a", "F3b", "F4", "F5a", "F5b", "F6a", "F6b", "F7", "F8a", "F8b", "F9"]
COLS = ["date", "side", "entry", "exit", "emin", "xmin", "stop", "gross", "cost"]

def load_raw(m):
    a = pd.read_parquet(f"{ROOT}/cache/lse/{m}.F_1m_full.parquet"); b = pd.read_parquet(f"{ROOT}/cache/lse/{m}.F_1m_ext.parquet")
    return NS.to_et(pd.concat([a, b[b.ts > a.ts.max()]]))

def overnight(et):
    idx = et.index; mod = np.asarray(idx.hour * 60 + idx.minute); naive = idx.tz_localize(None)
    key = naive.normalize() + pd.to_timedelta((mod >= 960).astype(int), unit="D")
    m = (mod < 570) | (mod >= 960)
    g = pd.DataFrame({"k": key[m], "h": et["high"].values[m], "l": et["low"].values[m]}).groupby("k").agg(h=("h", "max"), l=("l", "min"))
    return {k.date(): float(r.h - r.l) for k, r in g.iterrows()}

def ix(a, m):
    i = int(np.searchsorted(a["mod"], m))
    return i if i < len(a["mod"]) and a["mod"][i] <= m + 2 else -1

def agg(a, n):
    mod = a["mod"]; b = (mod - 570) // n
    ub, first = np.unique(b, return_index=True); last = np.r_[first[1:] - 1, len(b) - 1]
    return dict(end=570 + n * (ub + 1), o=a["open"][first], h=np.maximum.reduceat(a["high"], first), l=np.minimum.reduceat(a["low"], first), c=a["close"][last])

def bracket(a, i0, side, tgt, stp, flat, L, xclose=False):
    md = a["mod"]; n = len(md)
    if i0 < 0: return None
    i = i0 + L
    if i >= n: return None
    op, hi, lo, cl = a["open"], a["high"], a["low"], a["close"]; e = float(op[i])
    if xclose:
        kf = ix(a, flat)
        if kf < 0 or i > kf: return None
    else:
        kf = int(np.searchsorted(md, flat + L))
        if i >= kf: return None
    if side > 0:
        if (stp is not None and stp >= e) or (tgt is not None and tgt <= e): return None
    else:
        if (stp is not None and stp <= e) or (tgt is not None and tgt >= e): return None
    for k in range(i, min(kf, n)):
        if side > 0:
            if stp is not None and lo[k] <= stp:
                px = min(stp, op[k]) if k > i else stp; return (side, e, float(px), int(md[i]), int(md[k]), True)
            if tgt is not None and hi[k] >= tgt: return (side, e, float(tgt), int(md[i]), int(md[k]), False)
        else:
            if stp is not None and hi[k] >= stp:
                px = max(stp, op[k]) if k > i else stp; return (side, e, float(px), int(md[i]), int(md[k]), True)
            if tgt is not None and lo[k] <= tgt: return (side, e, float(tgt), int(md[i]), int(md[k]), False)
    if xclose: return (side, e, float(cl[kf]), int(md[i]), int(md[kf]), False)
    if kf < n: return (side, e, float(op[kf]), int(md[i]), int(md[kf]), False)
    return (side, e, float(cl[-1]), int(md[i]), int(md[-1]), False)

def value_area(a):
    tp = (a["high"] + a["low"] + a["close"]) / 3; bins = np.round(tp).astype(int); b0 = bins.min()
    v = np.bincount(bins - b0, weights=a["volume"]); tot = v.sum(); poc = int(np.argmax(v)); lo = hi = poc; acc = v[poc]
    while acc < 0.7 * tot and (lo > 0 or hi < len(v) - 1):
        up = v[hi + 1:hi + 3].sum() if hi < len(v) - 1 else -1.0
        dn = v[max(lo - 2, 0):lo].sum() if lo > 0 else -1.0
        if up >= dn: acc += v[hi + 1:hi + 3].sum(); hi = min(hi + 2, len(v) - 1)
        else: acc += v[max(lo - 2, 0):lo].sum(); lo = max(lo - 2, 0)
    return b0 + lo - 0.5, b0 + hi + 0.5, b0 + poc

def prior_feats(days, dates, on):
    """Per day features from previous sessions only (index j uses dates[<j])."""
    F = {}; base = {}; POS = {d: i for i, d in enumerate(dates)}
    for d in dates:
        a = days[d]; md = a["mod"]; m_ib = (md >= 570) & (md < 630)
        j = int(np.searchsorted(md, 720)) - 1; k0 = int(np.searchsorted(md, 575))
        ibh = a["high"][m_ib].max() if m_ib.any() else np.nan; ibl = a["low"][m_ib].min() if m_ib.any() else np.nan
        i900, i929 = ix(a, 900), ix(a, 929)
        r5 = a["close"][i929] - a["open"][i900] if i900 >= 0 and i929 >= 0 else np.nan
        base[d] = dict(ib=ibh - ibl, mm=abs(a["close"][j] - a["open"][0]) if j >= 0 else np.nan, fb=(a["high"][:k0].max() - a["low"][:k0].min()) if k0 > 0 else np.nan, r5=r5,
                       hi=a["high"].max(), lo=a["low"].min(), cl=a["close"][-1], on=on.get(d, np.nan))
    for j, d in enumerate(dates):
        if j < 20: F[d] = None; continue
        prev = dates[j - 20:j]; p = dates[j - 1]; f = {}
        f["pc"] = base[p]["cl"]; f["ib20"] = np.array([base[x]["ib"] for x in prev]); f["mm20"] = np.nanmean([base[x]["mm"] for x in prev])
        f["fb20"] = np.nanmean([base[x]["fb"] for x in prev]); f["r5sd"] = np.nanstd([base[x]["r5"] for x in prev], ddof=1)
        ons = np.array([base[x]["on"] for x in prev]); f["on_med"] = np.nanmedian(ons); f["on"] = base[d]["on"]
        pr = dates[j - 14:j]; trs = []
        for x in pr:
            ix_ = POS[x]; pcx = base[dates[ix_ - 1]]["cl"] if ix_ > 0 else base[x]["cl"]
            trs.append(max(base[x]["hi"] - base[x]["lo"], abs(base[x]["hi"] - pcx), abs(base[x]["lo"] - pcx)))
        f["atr"] = float(np.mean(trs)); f["va"] = value_area(days[p]); F[d] = f
    return F

def f1(a, f, L, var):
    VAL, VAH, _ = f["va"]; o = a["open"][0]
    if VAL <= o <= VAH: return []
    b = agg(a, 30 if var == "a" else 5); ins = (b["c"] >= VAL) & (b["c"] <= VAH)
    for k in range(1, len(ins)):
        if b["end"][k] > 930: break
        if ins[k] and ins[k - 1]:
            i0 = ix(a, b["end"][k])
            if i0 < 1: return []
            side = -1 if o > VAH else 1
            stp = a["high"][:i0].max() if side < 0 else a["low"][:i0].min()
            r = bracket(a, i0, side, VAL if side < 0 else VAH, stp, 955, L); return [r] if r else []
    return []

def f2(a, f, L, var):
    md = a["mod"]; m = (md >= 570) & (md < 630)
    if not m.any(): return []
    ibh, ibl = a["high"][m].max(), a["low"][m].min(); rg = ibh - ibl
    if rg <= 0: return []
    if var == "b" and not (rg <= np.percentile(f["ib20"], 100 / 3)): return []
    b = agg(a, 5)
    for k in range(len(b["end"])):
        T = b["end"][k]
        if T < 635: continue
        if T > 930: break
        c = b["c"][k]
        if c > ibh: side = 1
        elif c < ibl: side = -1
        else: continue
        r = bracket(a, ix(a, T), side, ibh + rg if side > 0 else ibl - rg, (ibh + ibl) / 2, 955, L); return [r] if r else []
    return []

def f3(a, f, L, var):
    o = a["open"][0]; pc = f["pc"]; g = (o - pc) / pc
    if not (0.002 <= abs(g) <= 0.008): return []
    if var == "b" and not (f["on"] < f["on_med"]): return []
    gap = abs(o - pc); side = -1 if o > pc else 1; stp = o + gap if side < 0 else o - gap
    r = bracket(a, ix(a, 571), side, pc, stp, 955, L); return [r] if r else []

def f5(a, f, L, var):
    i900, i929 = ix(a, 900), ix(a, 929)
    if i900 < 0 or i929 < 0: return []
    ret = a["close"][i929] - a["open"][i900]
    if ret == 0: return []
    if var == "b" and not (abs(ret) > 0.5 * f["r5sd"]): return []
    r = bracket(a, ix(a, 930), 1 if ret > 0 else -1, None, None, 959, L, xclose=True); return [r] if r else []

def f6(a, f, L, var):
    j = int(np.searchsorted(a["mod"], 720)) - 1
    if j < 0: return []
    mv = a["close"][j] - a["open"][0]
    if mv == 0 or abs(mv) <= f["mm20"]: return []
    side = (-1 if mv > 0 else 1) * (1 if var == "a" else -1)
    r = bracket(a, ix(a, 720), side, None, None, 810, L); return [r] if r else []

def f7(a, f, L, var):
    k0 = int(np.searchsorted(a["mod"], 575))
    if k0 < 1: return []
    h, l = a["high"][:k0].max(), a["low"][:k0].min(); d = a["close"][k0 - 1] - a["open"][0]
    if d == 0 or (h - l) <= 2 * f["fb20"]: return []
    side = -1 if d > 0 else 1
    r = bracket(a, ix(a, 575), side, a["open"][0], h if side < 0 else l, 630, L); return [r] if r else []

def f9(a, f, L, var):
    md = a["mod"]; m = (md >= 570) & (md < 630)
    if not m.any(): return []
    ibh, ibl = a["high"][m].max(), a["low"][m].min(); rg = ibh - ibl; atr = f["atr"]; i929 = ix(a, 629)
    if rg <= 0 or atr <= 0 or i929 < 0: return []
    cl = (a["close"][i929] - ibl) / rg; gp = (a["open"][0] - f["pc"]) / atr
    if not (abs(gp) > 0.5 and rg / atr > 0.35): return []
    if cl >= 0.75: side = 1
    elif cl <= 0.25: side = -1
    else: return []
    r = bracket(a, ix(a, 630), side, None, ibl if side > 0 else ibh, 955, L); return [r] if r else []

SIMPLE = {"F1a": lambda a, f, L: f1(a, f, L, "a"), "F1b": lambda a, f, L: f1(a, f, L, "b"), "F2a": lambda a, f, L: f2(a, f, L, "a"), "F2b": lambda a, f, L: f2(a, f, L, "b"),
          "F3a": lambda a, f, L: f3(a, f, L, "a"), "F3b": lambda a, f, L: f3(a, f, L, "b"), "F5a": lambda a, f, L: f5(a, f, L, "a"), "F5b": lambda a, f, L: f5(a, f, L, "b"),
          "F6a": lambda a, f, L: f6(a, f, L, "a"), "F6b": lambda a, f, L: f6(a, f, L, "b"), "F7": lambda a, f, L: f7(a, f, L, ""), "F9": lambda a, f, L: f9(a, f, L, "")}

def to_df(rows, cps):
    df = pd.DataFrame(rows, columns=["date", "side", "entry", "exit", "emin", "xmin", "stop"])
    df["gross"] = df["side"] * (df["exit"] - df["entry"]); df["cost"] = 2 * cps + df["stop"].astype(float) * TICK; return df[COLS] if len(df) else pd.DataFrame(columns=COLS)

def netv(df, cm=1.0): return df["gross"].values - df["cost"].values * cm

def wk_t(daily, dates):
    s = pd.Series(daily, index=pd.to_datetime(list(dates))); iso = s.index.isocalendar()
    w = s.groupby([iso.year.values, iso.week.values]).sum(); n = len(w); sd = w.std(ddof=1)
    t = float(w.mean() / (sd / math.sqrt(n))) if n > 2 and sd > 0 else 0.0
    return t, math.erfc(abs(t) / math.sqrt(2))

def dailyv(df, dates, cm=1.0):
    if len(df) == 0: return np.zeros(len(dates))
    return pd.Series(netv(df, cm), index=df["date"].values).groupby(level=0).sum().reindex(list(dates)).fillna(0).values

def series_stats(daily, dates):
    nd = len(daily); t, p = wk_t(daily, dates); cum = np.cumsum(daily)
    return dict(days=nd, npd=float(daily.mean()), tot=float(daily.sum()), mdd=float((cum - np.maximum.accumulate(np.r_[0, cum])[1:]).min()), t=t, p=p,
                p40=float((daily >= 40).mean()), m40=float((daily <= -40).mean()))

def stats(df, dates, cm=1.0):
    dates = list(dates); dset = set(dates); d = df[df["date"].isin(dset)] if len(df) else df
    if len(d) == 0: return dict(n=0, days=len(dates), tpd=0, win=0, avgw=0, avgl=0, npt=0, npd=0, tot=0, pf=0, mdd=0, t=0, p=1.0, p40=0, m40=0)
    nt = netv(d, cm); daily = dailyv(d, dates, cm); w, l = nt[nt > 0], nt[nt <= 0]; ss = series_stats(daily, dates)
    ss.update(n=int(len(d)), tpd=len(d) / len(dates), win=float((nt > 0).mean()), avgw=float(w.mean()) if len(w) else 0, avgl=float(l.mean()) if len(l) else 0,
              npt=float(nt.mean()), pf=float(w.sum() / abs(l.sum())) if l.sum() < 0 else 99.0); return ss

def placebo(df, seed=30):
    if len(df) == 0: return 1.0
    rng = np.random.default_rng(seed); g = df["gross"].values; cost = df["cost"].values; act = float((g - cost).sum()); hit = 0
    for _ in range(10):
        sg = rng.choice([-1.0, 1.0], size=(100, len(g))); hit += int(((sg * g - cost).sum(axis=1) >= act).sum())
    return hit / 1000.0

def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for r, i in enumerate(o): run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj

# ---------- F4
def minute_grid(a, key, fill_from=None):
    s = pd.Series(a[key], index=a["mod"]).reindex(np.arange(570, 960)); return s.ffill().bfill().values

def sess_vwap(a):
    tp = (a["high"] + a["low"] + a["close"]) / 3; vw = np.cumsum(tp * a["volume"]) / np.maximum(np.cumsum(a["volume"]), 1)
    return pd.Series(vw, index=a["mod"]).reindex(np.arange(570, 960)).ffill().bfill().values

def f4_prep(daysN, daysE, U_all):
    G = {}
    for d in U_all:
        if d not in daysN or d not in daysE: continue
        n, e = daysN[d], daysE[d]
        cN, cE, oN, oE = minute_grid(n, "close"), minute_grid(e, "close"), minute_grid(n, "open"), minute_grid(e, "open"); vN, vE = sess_vwap(n), sess_vwap(e)
        T = np.arange(575, 960, 5); m = T - 570 - 1
        dev = (np.log(cN[m]) - np.log(cE[m])) - (np.log(vN[m]) - np.log(vE[m]))
        G[d] = dict(T=T, dev=dev, oN=oN, oE=oE)
    return G

def f4_trades(G, dates, lag):
    rows = []; cost_rows = []
    for j, d in enumerate(dates):
        if d not in G or j < 20: continue
        prev = [x for x in dates[j - 20:j] if x in G]
        if len(prev) < 15: continue
        sd = np.concatenate([G[x]["dev"] for x in prev]).std()
        if sd <= 0: continue
        g = G[d]; z = g["dev"] / sd; T = g["T"]; pos = 0; ent = None
        for k in range(len(T)):
            t = int(T[k])
            if t > 955: break
            if pos != 0:
                if (pos == -1 and z[k] <= 0) or (pos == 1 and z[k] >= 0) or t >= 955:
                    xi = min(t + lag, 959) - 570; rows.append(_f4row(d, pos, ent, g["oN"][xi], g["oE"][xi], t)); pos = 0
                    continue
            if pos == 0 and 600 <= t <= 930 and abs(z[k]) > 2:
                ei = t + lag - 570; pos = -1 if z[k] > 0 else 1  # pos = NQ side
                ent = (g["oN"][ei], g["oE"][ei], t)
        if pos != 0:
            xi = min(955 + lag, 959) - 570; rows.append(_f4row(d, pos, ent, g["oN"][xi], g["oE"][xi], 955))
    return rows

def _f4row(d, pos, ent, xN, xE, xm):
    eN, eE, em = ent; qty = 2 * eN / (5 * eE)   # MES per MNQ
    usd = pos * (xN - eN) * 2 + (-pos) * (xE - eE) * 5 * qty
    cost_usd = 2 * (CPS["NQ"] * 2 + CPS["ES"] * 5 * qty)
    return (d, pos, eN, xN, em, xm, False, usd / 2.0, cost_usd / 2.0, qty)

def f4_df(rows, unit):
    if not rows: return pd.DataFrame(columns=COLS)
    df = pd.DataFrame(rows, columns=["date", "side", "entry", "exit", "emin", "xmin", "stop", "g", "c", "qty"])
    k = 1.0 if unit == "NQ" else 2.0 / 5.0   # NQ points per MNQ unit -> ES points: usd/5 instead of usd/2 (usd/2 * 2/5)
    df["gross"] = df["g"] * k; df["cost"] = df["c"] * k; return df[COLS]

# ---------- F8
def gc_prep(gc_et, dates):
    G = {}; idx = gc_et.index; mod = np.asarray(idx.hour * 60 + idx.minute); dts = np.asarray([x.date() for x in idx[::1]]) if False else None
    s = gc_et["close"]; sel = (mod >= 540) & (mod < 960) & (np.asarray(idx.dayofweek) < 5)
    s = s[sel]; mm = mod[sel]; days_ = pd.Series(s.index.date, index=s.index)
    for d, g in s.groupby(days_.values):
        G[d] = pd.Series(g.values, index=mm[(days_.values == d)]) if False else None
    return None

def gc_arrays(gc_et, dates):
    idx = gc_et.index; mod = np.asarray(idx.hour * 60 + idx.minute); sel = (mod >= 540) & (mod < 960) & (np.asarray(idx.dayofweek) < 5)
    s = pd.DataFrame({"c": gc_et["close"].values[sel], "m": mod[sel], "d": idx[sel].date}); out = {}
    for d, g in s.groupby("d"):
        if True:
            ser = pd.Series(g["c"].values, index=g["m"].values); ser = ser[~ser.index.duplicated(keep="last")]
            out[d] = ser.reindex(np.arange(540, 960)).ffill().values
    return out

def f8_pairs(days, gcA, dates, cps_unused=None):
    """returns dict date -> list of (T, gcret, nq_open_T, nq_open_T15, sd20 placeholder)"""
    P = {}
    for d in dates:
        if d not in gcA: continue
        g = gcA[d]; a = days[d]; rows = []
        for T in range(585, 931, 15):
            i0, i1 = ix(a, T), ix(a, T + 15)
            if i0 < 0 or i1 < 0 or a["mod"][i0] != T: continue
            c1, c0 = g[T - 1 - 540], g[T - 16 - 540]
            if not (np.isfinite(c1) and np.isfinite(c0) and c0 > 0): continue
            rows.append((T, math.log(c1 / c0), float(a["open"][i0]), float(a["open"][i1]), i0, i1))
        P[d] = rows
    return P

def f8_trades(P, dates, sign, var, lag, days):
    rows = []
    for j, d in enumerate(dates):
        if d not in P or j < 20: continue
        if var == "b":
            allr = [r[1] for x in dates[j - 20:j] if x in P for r in P[x]]
            if len(allr) < 100: continue
            sd = np.std(allr)
        for (T, gr, o0, o1, i0, i1) in P[d]:
            if var == "b" and not (abs(gr) > 2 * sd): continue
            if gr == 0: continue
            a = days[d]; side = int(np.sign(gr)) * sign
            e = float(a["open"][min(i0 + lag, len(a["open"]) - 1)]); x = float(a["open"][min(i1 + lag, len(a["open"]) - 1)])
            rows.append((d, side, e, x, T, T + 15, False))
    return rows

def run_market(m, gcA_all=None):
    t0 = time.time(); et = load_raw(m); days = NS.build_days(et); on = overnight(et); dates_all = sorted(days); cps = CPS[m]
    roll = IL.roll_days(); dates = dates_all
    print(m, "days", len(days), round(time.time() - t0), flush=True)
    F = prior_feats(days, dates, on); print(m, "feats", round(time.time() - t0), flush=True)
    sess = {}; U = []
    for j, D in enumerate(dates):
        if j < 14 or D in roll: continue
        s = NS.session(days, D, roll)
        if s["status"] in ("traded", "no_trade"): sess[D] = s; U.append(D)
    print(m, "universe", len(U), round(time.time() - t0), flush=True)
    last = U[-1]; d_des = [d for d in U if d.year <= 2021]; d_hol = [d for d in U if d.year >= 2022]; d_l2 = [d for d in U if d > last - timedelta(days=730)]
    trades = {}; lat = {}
    for v in VARS:
        if v in ("F4", "F8a", "F8b"): continue
        r0, r1 = [], []
        for D in U:
            f = F[D]
            if f is None: continue
            for tr in SIMPLE[v](days[D], f, 0): r0.append((D,) + tr)
            for tr in SIMPLE[v](days[D], f, 1): r1.append((D,) + tr)
        trades[v] = to_df(r0, cps); lat[v] = to_df(r1, cps); print(m, v, len(r0), round(time.time() - t0), flush=True)
    return dict(et=et, days=days, on=on, dates=dates, U=U, sess=sess, F=F, trades=trades, lat=lat, d=(d_des, d_hol, d_l2), cps=cps, t0=t0)

def main():
    gc_et = load_raw_gc(); res_all = {}; keep = {}
    for m in ("NQ", "ES"):
        R = run_market(m); days, U, dates, cps, t0 = R["days"], R["U"], R["dates"], R["cps"], R["t0"]; d_des, d_hol, d_l2 = R["d"]; trades, lat = R["trades"], R["lat"]
        # F4: pair the two markets
        other = "ES" if m == "NQ" else "NQ"
        if "pair" not in keep: keep["pair"] = {}
        keep[m] = R
        res_all[m] = None
    # F4 and F8 need both markets loaded
    NQ, ES = keep["NQ"], keep["ES"]
    G = f4_prep(NQ["days"], ES["days"], sorted(set(NQ["days"]) & set(ES["days"])))
    print("F4 prep", len(G), flush=True)
    for m in ("NQ", "ES"):
        R = keep[m]; days, U, dates, cps = R["days"], R["U"], R["dates"], R["cps"]; trades, lat = R["trades"], R["lat"]
        for lg, store in ((0, trades), (1, lat)):
            Us = set(U); rows = [r for r in f4_trades(G, dates, lg) if r[0] in Us]
            store["F4"] = f4_df(rows, m)
        print(m, "F4 trades", len(trades["F4"]), flush=True)
        gcA = gc_arrays(gc_et, U); P = f8_pairs(days, gcA, dates)
        R["P8"] = P
    # F8 sign from NQ design period
    xs, ys = [], []
    for d in keep["NQ"]["U"]:
        if d.year <= 2021 and d in keep["NQ"]["P8"]:
            for (T, gr, o0, o1, i0, i1) in keep["NQ"]["P8"][d]: xs.append(gr); ys.append(math.log(o1 / o0))
    xs, ys = np.array(xs), np.array(ys); slope = float(np.polyfit(xs, ys, 1)[0]); SIGN = 1 if slope > 0 else -1; corr = float(np.corrcoef(xs, ys)[0, 1])
    print("F8 design slope", slope, "corr", corr, "sign", SIGN, "n", len(xs), flush=True)
    f8info = dict(design_slope=slope, design_corr=corr, sign=SIGN, n_pairs=int(len(xs)))
    for m in ("NQ", "ES"):
        R = keep[m]; days, U, dates, cps, P = R["days"], R["U"], R["dates"], R["cps"], R["P8"]
        # gross predictive stat for this market
        pr = []
        for d in U:
            for (T, gr, o0, o1, i0, i1) in P.get(d, []): pr.append((d, gr, math.log(o1 / o0)))
        pdf = pd.DataFrame(pr, columns=["d", "x", "y"]); info = {}
        for nm, sub in (("design", pdf[[x.year <= 2021 for x in pdf.d]]), ("holdout", pdf[[x.year >= 2022 for x in pdf.d]])):
            c = float(np.corrcoef(sub.x, sub.y)[0, 1]); sub = sub.assign(p=sub.x * SIGN * sub.y)
            dd = sub.groupby("d").p.sum(); tt, _ = wk_t(dd.values, dd.index); info[nm] = dict(corr=c, n=int(len(sub)), t_week_signed=tt)
        R["f8gross"] = info
        for var in ("a", "b"):
            for lg, store in ((0, R["trades"]), (1, R["lat"])):
                Us = set(U); rows = [r for r in f8_trades(P, dates, SIGN, var, lg, days) if r[0] in Us]
                store["F8" + var] = to_df(rows, cps)
            print(m, "F8" + var, len(R["trades"]["F8" + var]), flush=True)
        # C30 and H2 trades
        c30, h2, sz = [], [], []
        for D in U:
            for t in R["sess"][D]["c30"]: c30.append((D, t["side"], t["entry"], t["exit"], t["entry_min"], t["exit_min"], False))
            for t in R["sess"][D]["h2"]: h2.append((D, t["side"], t["entry"], t["exit"], t["entry_min"], t["exit_min"], t["reason"] == "stop"))
        R["trades"]["C30"] = to_df(c30, cps); R["trades"]["H2"] = to_df(h2, cps)
        # stats
        res = {}; d_des, d_hol, d_l2 = R["d"]
        for v in VARS + ["C30"]:
            df = R["trades"][v]; r = {}
            r["full"] = stats(df, U); r["design"] = stats(df, d_des); r["holdout"] = stats(df, d_hol); r["last2y"] = stats(df, d_l2)
            r["long"] = stats(df[df.side == 1], U); r["short"] = stats(df[df.side == -1], U)
            r["lat1"] = stats(R["lat"][v], U) if v in R["lat"] else None
            r["dbl"] = stats(df, U, 2.0); r["placebo"] = placebo(df); res[v] = r
        adj = holm([res[v]["full"]["p"] for v in VARS])
        for v, a_ in zip(VARS, adj): res[v]["holm"] = float(a_)
        res["F8info"] = dict(f8info, gross=R["f8gross"])
        # F10 portfolio
        daily = {v: dailyv(R["trades"][v], U) for v in VARS + ["C30"]}
        iU = {d: i for i, d in enumerate(U)}; ides = [iU[d] for d in d_des]; ihol = [iU[d] for d in d_hol]; il2 = [iU[d] for d in d_l2]
        sel = [v for v in VARS if daily[v][ides].mean() > 0]; comp = sel + ["C30"]
        sds = {v: daily[v][ides].std(ddof=1) for v in comp}; med = float(np.median(list(sds.values()))); w = {v: med / sds[v] if sds[v] > 0 else 0.0 for v in comp}
        plain = sum(daily[v] for v in comp); eq = sum(w[v] * daily[v] for v in comp); fam = sum(daily[v] for v in sel) if sel else np.zeros(len(U))
        def S(x): return dict(full=series_stats(x, U), design=series_stats(x[ides], d_des), holdout=series_stats(x[ihol], d_hol), last2y=series_stats(x[il2], d_l2))
        res["F10"] = dict(selected=sel, weights={v: float(w[v]) for v in comp}, plain=S(plain), equal_risk=S(eq), families_only_plain=S(fam), c30=S(daily["C30"]))
        res["meta"] = dict(first=str(U[0]), last=str(U[-1]), days=len(U), cps=cps, design_days=len(d_des), holdout_days=len(d_hol))
        # sizing with $300 risk, MNQ
        sizing = {}
        for nm, key in (("C30", "c30"), ("H2", "h2")):
            byday = {}; nsum = {}
            for D in U:
                tot_usd = 0.0; tot_mnq_pts = 0.0; ncon = []
                for t in R["sess"][D][key]:
                    risk = (0.5 * t["band_width"] + TICK) * 2.0; n = max(1, int(300 // risk)); ncon.append(n)
                    net = t["net_pts"] + (TICK if (key == "h2" and t["reason"] == "stop") else 0.0) * 0  # engine already nets costs; extra stop tick handled below
                    if key == "h2" and t["reason"] == "stop": net = t["net_pts"] - TICK
                    tot_usd += net * 2.0 * n; tot_mnq_pts += net * n
                byday[D] = (tot_usd, tot_mnq_pts, ncon)
            usd = np.array([byday[d][0] for d in U]); mp = np.array([byday[d][1] for d in U]); alln = [n for d in U for n in byday[d][2]]
            one = np.array([sum((t["net_pts"] - (TICK if (key == "h2" and t["reason"] == "stop") else 0.0)) for t in R["sess"][d][key]) for d in U])
            sizing[nm] = dict(avg_mnq=float(np.mean(alln)), med_mnq=float(np.median(alln)), usd_per_day=float(usd.mean()), mnq_pts_per_day=float(mp.mean()), nq_equiv_pts_per_day=float(mp.mean() / 10.0),
                              holdout_usd=float(usd[ihol].mean()), holdout_nq_equiv=float(mp[ihol].mean() / 10.0), one_nq_pts_per_day=float(one.mean()), one_nq_holdout=float(one[ihol].mean()),
                              days_ge_40_nq=float(((mp / 10.0) >= 40).mean()), best_day_nq_equiv=float((mp / 10.0).max()))
        res["sizing"] = sizing
        res_all[m] = res
        with open(OUT + f"results_{m}.json", "w") as f: json.dump(res, f, indent=1, default=float)
        cum = {v: np.cumsum(daily[v]).tolist() for v in VARS + ["C30"]}
        cum["F10_plain"] = np.cumsum(plain).tolist(); cum["F10_eq"] = np.cumsum(eq).tolist()
        pd.DataFrame(cum, index=[str(d) for d in U]).round(2).to_csv(OUT + f"cum_{m}.csv")
        pd.DataFrame({v: daily[v] for v in VARS + ["C30"]}, index=[str(d) for d in U]).round(3).to_csv(OUT + f"daily_{m}.csv")
        print(m, "done", round(time.time() - R["t0"]), flush=True)

def load_raw_gc():
    a = pd.read_parquet(f"{ROOT}/cache/lse/GC.F_1m_full.parquet"); b = pd.read_parquet(f"{ROOT}/cache/lse/GC.F_1m_ext.parquet")
    return NS.to_et(pd.concat([a, b[b.ts > a.ts.max()]]))

if __name__ == "__main__":
    main()
