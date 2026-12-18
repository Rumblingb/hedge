import sys, os, json, math, time
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np, pandas as pd
from datetime import date, timedelta
from algo import noise_stop05 as NS
from algo import intraday_lab as IL
OUT = "/Users/brain/data/research/edge_desk_kb/r29_vwap_ema/"
CPS = {"NQ": 0.25 + 0.305, "ES": 0.25 + 0.122}; TICK = 0.25
VARS = ["X1", "X2", "X3", "X4", "V1", "V2", "V3", "V4", "M1"]

def load(m):
    a = pd.read_parquet(f"{ROOT}/cache/lse/{m}.F_1m_full.parquet"); b = pd.read_parquet(f"{ROOT}/cache/lse/{m}.F_1m_ext.parquet")
    d = pd.concat([a, b[b.ts > a.ts.max()]])
    return NS.build_days(NS.to_et(d))

def agg(a, n):
    mod = a["mod"]; b = (mod - 570) // n
    ub, first = np.unique(b, return_index=True); last = np.r_[first[1:] - 1, len(b) - 1]
    return dict(end=570 + n * (ub + 1), o=a["open"][first], h=np.maximum.reduceat(a["high"], first), l=np.minimum.reduceat(a["low"], first), c=a["close"][last], vw=a["vw"][last])

def prep(days):
    dates = sorted(days); P = {}
    for d in dates:
        a = days[d]; tp = (a["high"] + a["low"] + a["close"]) / 3
        a["vw"] = np.cumsum(tp * a["volume"]) / np.maximum(np.cumsum(a["volume"]), 1)
        b5 = agg(a, 5); b15 = agg(a, 15)
        pc = np.r_[b5["c"][0], b5["c"][:-1]]
        b5["tr"] = np.maximum.reduce([b5["h"] - b5["l"], np.abs(b5["h"] - pc), np.abs(b5["l"] - pc)]); b5["tr"][0] = b5["h"][0] - b5["l"][0]
        P[d] = dict(b5=b5, b15=b15)
    def cont(key, tf, span=None, alpha=None):
        arr = np.concatenate([P[d][tf][key] for d in dates]); s = pd.Series(arr)
        v = (s.ewm(span=span, adjust=False) if span else s.ewm(alpha=alpha, adjust=False)).mean().values
        i = 0
        for d in dates:
            n = len(P[d][tf][key]); P[d][tf]["_" + key + str(span or "a")] = v[i:i + n]; i += n
    cont("c", "b5", 9); cont("c", "b5", 21); cont("c", "b15", 20); cont("c", "b15", 50); cont("tr", "b5", alpha=1 / 14)
    for d in dates:
        x = P[d]["b5"]; y = P[d]["b15"]
        x["e9"], x["e21"], x["atr"] = x["_c9"], x["_c21"], x["_tra"]
        y["e20"], y["e50"] = y["_c20"], y["_c50"]
        ix = np.searchsorted(y["end"], x["end"], side="right") - 1
        x["trend"] = np.where(ix >= 0, np.sign(y["e20"][np.maximum(ix, 0)] - y["e50"][np.maximum(ix, 0)]), 0)
    return P

def cross_state(x, end, prevok=True):
    s = np.sign(x); st = 0; out = np.zeros(len(x), int)
    for i in range(len(x)):
        if end[i] >= 585 and i >= 1:
            if s[i] > 0 and s[i - 1] <= 0: st = 1
            elif s[i] < 0 and s[i - 1] >= 0: st = -1
        out[i] = st
    return out

def run_pos(end, tgt, a, lag):
    mod, op = a["mod"], a["open"]; pos = 0; out = []; cur = None
    for i in range(len(end)):
        T = end[i]
        if T < 585 or T > 950: continue
        t = tgt[i]
        if t != pos:
            ix = np.searchsorted(mod, T) + lag
            if ix >= len(mod) or mod[ix] >= 955: break
            if pos != 0: out.append((pos, cur[0], op[ix], cur[1], mod[ix], False))
            if t != 0: cur = (op[ix], mod[ix])
            pos = t
    if pos != 0:
        ix = np.searchsorted(mod, 955) + lag
        px = op[ix] if ix < len(mod) else a["close"][-1]; xm = mod[ix] if ix < len(mod) else mod[-1]
        out.append((pos, cur[0], px, cur[1], xm, False))
    return out

def run_v3(p, a, lag, morning):
    b = p["b5"]; end = b["end"]; mod, op, hi, lo, cl = a["mod"], a["open"], a["high"], a["low"], a["close"]
    out = []; free = -1; ent = 0; lim = 690 if morning else 950
    for i in range(1, len(end)):
        T = end[i]
        if T < 585 or T > lim: continue
        if ent >= 2: break
        vw = b["vw"][i]; c = b["c"][i]; side = 0
        if b["e9"][i] > b["e21"][i] and b["c"][i - 1] > b["vw"][i - 1] and b["l"][i] <= vw and c > vw: side = 1
        elif b["e9"][i] < b["e21"][i] and b["c"][i - 1] < b["vw"][i - 1] and b["h"][i] >= vw and c < vw: side = -1
        if not side: continue
        ie = np.searchsorted(mod, T) + lag
        if ie >= len(mod) or mod[ie] >= 955 or ie <= free: continue
        entry = op[ie]; stop = vw - side * 0.5 * b["atr"][i]; R = side * (entry - stop)
        if R <= 0: continue
        target = entry + side * 2 * R; xp = None; isstop = False; k = len(mod) - 1
        for k in range(ie, len(mod)):
            if mod[k] >= 955: xp = op[k]; break
            if side == 1:
                if lo[k] <= stop: xp = min(op[k], stop) if k > ie else stop; isstop = True; break
                if hi[k] >= target: xp = target; break
            else:
                if hi[k] >= stop: xp = max(op[k], stop) if k > ie else stop; isstop = True; break
                if lo[k] <= target: xp = target; break
        if xp is None: xp = cl[-1]; k = len(mod) - 1
        out.append((side, entry, xp, mod[ie], mod[k], isstop)); ent += 1; free = k
    return out

def day_trades(v, p, a, lag):
    b5, b15 = p["b5"], p["b15"]
    if v in ("X1", "X2"):
        st = cross_state(b5["e9"] - b5["e21"], b5["end"]); end = b5["end"]; c, vw = b5["c"], b5["vw"]
    elif v in ("X3", "X4"):
        st = cross_state(b15["e20"] - b15["e50"], b15["end"]); end = b15["end"]; c, vw = b15["c"], b15["vw"]
    elif v in ("V1", "V2"):
        st = cross_state(b5["c"] - b5["vw"], b5["end"]); end = b5["end"]
        if v == "V2": st = np.where(st == b5["trend"], st, 0)
    elif v == "V3": return run_v3(p, a, lag, False)
    elif v == "V4": return run_v3(p, a, lag, True)
    if v in ("X2", "X4"): st = np.where(((st == 1) & (c > vw)) | ((st == -1) & (c < vw)), st, 0)
    return run_pos(end, st, a, lag)

def to_df(rows):
    df = pd.DataFrame(rows, columns=["date", "side", "entry", "exit", "emin", "xmin", "stop"])
    df["gross"] = df["side"] * (df["exit"] - df["entry"]); return df

def netv(df, cps, cm=1.0): return df["gross"].values - 2 * cps * cm - df["stop"].values * TICK * cm

def wk_t(daily, dates):
    s = pd.Series(daily, index=pd.to_datetime(list(dates)))
    iso = s.index.isocalendar(); w = s.groupby([iso.year.values, iso.week.values]).sum()
    n = len(w); sd = w.std(ddof=1)
    t = float(w.mean() / (sd / math.sqrt(n))) if n > 2 and sd > 0 else 0.0
    return t, math.erfc(abs(t) / math.sqrt(2))

def stats(df, dates, cps, cm=1.0, gross_override=None):
    dates = list(dates); nd = len(dates)
    d = df[df["date"].isin(set(dates))].sort_values(["date", "emin"]) if len(df) else df
    if len(d) == 0: return dict(n=0, days=nd, tpd=0, win=0, avgw=0, avgl=0, npt=0, npd=0, tot=0, pf=0, mdd=0, t=0, p=1.0)
    nt = netv(d, cps, cm); daily = pd.Series(nt, index=d["date"].values).groupby(level=0).sum().reindex(dates).fillna(0).values
    w, l = nt[nt > 0], nt[nt <= 0]; cum = np.cumsum(nt); mdd = float((cum - np.maximum.accumulate(np.r_[0, cum])[1:]).min())
    t, p = wk_t(daily, dates)
    return dict(n=int(len(d)), days=nd, tpd=len(d) / nd, win=float((nt > 0).mean()), avgw=float(w.mean()) if len(w) else 0, avgl=float(l.mean()) if len(l) else 0,
                npt=float(nt.mean()), npd=float(nt.sum() / nd), tot=float(nt.sum()), pf=float(w.sum() / abs(l.sum())) if l.sum() < 0 else 99.0, mdd=mdd, t=t, p=p)

def placebo(df, cps, seed=29):
    if len(df) == 0: return 1.0
    rng = np.random.default_rng(seed); g = df["gross"].values; cost = 2 * cps + df["stop"].values * TICK; act = float((g - cost).sum()); hit = 0
    for _ in range(10):
        sg = rng.choice([-1.0, 1.0], size=(100, len(g))); tot = (sg * g - cost).sum(axis=1); hit += int((tot >= act).sum())
    return hit / 1000.0

def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj

def daily_series(df, dates, cps):
    if len(df) == 0: return np.zeros(len(dates))
    return pd.Series(netv(df, cps), index=df["date"].values).groupby(level=0).sum().reindex(list(dates)).fillna(0).values

def run_market(m):
    t0 = time.time(); days = load(m); roll = IL.roll_days(); cps = CPS[m]
    P = prep(days); dates = sorted(days); print(m, "days", len(days), "prep", round(time.time() - t0), flush=True)
    sess = {}; U = []
    for j, D in enumerate(dates):
        if j < 14 or D in roll: continue
        s = NS.session(days, D, roll)
        if s["status"] in ("traded", "no_trade"): sess[D] = s; U.append(D)
    print(m, "universe", len(U), round(time.time() - t0), flush=True)
    last = U[-1]; d_des = [d for d in U if d.year <= 2021]; d_hol = [d for d in U if d.year >= 2022]; d_l2 = [d for d in U if d > last - timedelta(days=730)]
    trades = {}; lat = {}
    for v in VARS:
        if v == "M1": continue
        rows = []; rows1 = []
        for D in U:
            for tr in day_trades(v, P[D], days[D], 0): rows.append((D,) + tr)
            for tr in day_trades(v, P[D], days[D], 1): rows1.append((D,) + tr)
        trades[v] = to_df(rows); lat[v] = to_df(rows1); print(m, v, len(rows), round(time.time() - t0), flush=True)
    c30 = []; m1 = []; rm = []
    for D in U:
        p5 = P[D]["b5"]
        for t in sess[D]["c30"]:
            ix = np.searchsorted(p5["end"], t["entry_min"], side="right") - 1
            side = t["side"]; row = (D, side, t["entry"], t["exit"], t["entry_min"], t["exit_min"], False)
            c30.append(row)
            ok = ix >= 0 and np.sign(p5["e9"][ix] - p5["e21"][ix]) == side
            (m1 if ok else rm).append(row)
    trades["C30"] = to_df(c30); trades["M1"] = to_df(m1); removed = to_df(rm); lat["M1"] = trades["M1"]; lat["C30"] = trades["C30"]
    res = {}
    for v in VARS + ["C30"]:
        df = trades[v]; r = {}
        r["full"] = stats(df, U, cps); r["design"] = stats(df, d_des, cps); r["holdout"] = stats(df, d_hol, cps); r["last2y"] = stats(df, d_l2, cps)
        r["long"] = stats(df[df.side == 1], U, cps); r["short"] = stats(df[df.side == -1], U, cps)
        r["lat1"] = stats(lat[v], U, cps) if v not in ("M1", "C30") else None
        r["dbl"] = stats(df, U, cps, 2.0); r["placebo"] = placebo(df, cps); res[v] = r
    adj = holm([res[v]["full"]["p"] for v in VARS])
    for v, a in zip(VARS, adj): res[v]["holm"] = float(a)
    dc, dm = daily_series(trades["C30"], U, cps), daily_series(trades["M1"], U, cps); diff = dm - dc; t, p = wk_t(diff, U)
    res["M1_paired"] = dict(days=len(U), diff_per_day=float(diff.mean()), diff_total=float(diff.sum()), t=t, p=p, c30_per_day=float(dc.mean()), m1_per_day=float(dm.mean()),
                            kept=int(len(trades["M1"])), removed=int(len(removed)), removed_npt=float(netv(removed, cps).mean()) if len(removed) else 0, kept_npt=float(netv(trades["M1"], cps).mean()),
                            diff_design=float(diff[[U.index(d) for d in d_des]].mean()), diff_holdout=float(diff[[U.index(d) for d in d_hol]].mean()),
                            t_holdout=wk_t(diff[[U.index(d) for d in d_hol]], d_hol)[0])
    res["meta"] = dict(first=str(U[0]), last=str(last), days=len(U), cps=cps)
    cum = {v: np.cumsum(daily_series(trades[v], U, cps)).tolist() for v in VARS}
    with open(OUT + f"results_{m}.json", "w") as f: json.dump(res, f, indent=1)
    pd.DataFrame(cum, index=[str(d) for d in U]).round(2).to_csv(OUT + f"cum_{m}.csv")
    print(m, "done", round(time.time() - t0), flush=True)
    return dict(P=P, days=days, U=U, trades=trades, res=res)

def charts(R):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    U, P, days, tr = R["U"], R["P"], R["days"], R["trades"]
    x2 = tr["X2"]; v3 = tr["V3"]; cand = [d for d in U[-400:] if (x2.date == d).sum() >= 2 and (v3.date == d).sum() >= 1]
    D = cand[-1] if cand else U[-1]; b = P[D]["b5"]; hh = lambda mn: mn / 60.0
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=90)
    t = hh(b["end"]); ax.plot(t, b["c"], color="#888", lw=1, label="5m close"); ax.plot(t, b["e9"], color="#1b7", lw=1.2, label="EMA9"); ax.plot(t, b["e21"], color="#d62", lw=1.2, label="EMA21"); ax.plot(t, b["vw"], color="#36c", lw=1.5, label="VWAP")
    for _, r in x2[x2.date == D].iterrows():
        ax.plot(hh(r.emin), r.entry, "^" if r.side == 1 else "v", color="k", ms=8); ax.plot(hh(r.xmin), r.exit, "x", color="k", ms=8)
    for _, r in v3[v3.date == D].iterrows():
        ax.plot(hh(r.emin), r.entry, "s", color="#a0c", ms=8, mfc="none", mew=2); ax.plot(hh(r.xmin), r.exit, "D", color="#a0c", ms=6, mfc="none", mew=2)
    ax.plot([], [], "k^", label="X2 entry (up long, down short)"); ax.plot([], [], "kx", label="X2 exit"); ax.plot([], [], "s", color="#a0c", mfc="none", label="V3 entry"); ax.plot([], [], "D", color="#a0c", mfc="none", label="V3 exit")
    ax.set_title(f"NQ example day {D}, ET hours"); ax.set_xlabel("hour ET"); ax.set_ylabel("points"); ax.legend(fontsize=7, ncol=2); fig.tight_layout(); fig.savefig(OUT + "example_day_NQ.png"); plt.close(fig)
    cum = pd.read_csv(OUT + "cum_NQ.csv", index_col=0); cum.index = pd.to_datetime(cum.index)
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=90)
    for v in cum.columns: ax.plot(cum.index, cum[v], lw=1.2, label=v)
    ax.axhline(0, color="k", lw=0.5); ax.axvline(pd.Timestamp("2022-01-01"), color="#999", ls="--", lw=0.8); ax.set_title("NQ cumulative net points, one contract, costs in (dashed = holdout start)"); ax.set_ylabel("points"); ax.legend(fontsize=7, ncol=3); fig.tight_layout(); fig.savefig(OUT + "cum_net_NQ.png"); plt.close(fig)
    print("example day", D)

if __name__ == "__main__":
    R = run_market("NQ"); charts(R); run_market("ES")
