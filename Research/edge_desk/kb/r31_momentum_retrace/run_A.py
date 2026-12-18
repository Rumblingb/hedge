from r31lib import *
import time, yfinance as yf
CACHE = "/tmp/r31cache/"; os.makedirs(CACHE, exist_ok=True)
rng = np.random.default_rng(SPEC["partB"] and 31)
ND = 1000
print("spec sha256", SHA, flush=True)

def get_ia(m, n):
    p = f"{CACHE}{m}_{n}.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    d = load_1m(m); r = make_bars(d, n); A = build_ia(r, n); pickle.dump(A, open(p, "wb")); return A

def get_daily():
    p = f"{CACHE}daily.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    D = {}
    for s in DMK:
        d = yf.download(s, start="2005-01-01", progress=False, auto_adjust=True)
        d.columns = [c[0].lower() for c in d.columns]; d = d[["open", "high", "low", "close", "volume"]].dropna(subset=["open", "high", "low", "close"])
        d = d[d.index <= pd.Timestamp("2026-11-06")]
        D[s] = d; print(s, len(d), d.index[0].date(), d.index[-1].date(), flush=True)
    pickle.dump(D, open(p, "wb")); return D

def summarize(rows, label):
    # rows: list of (depth, reach[4], newx, k, tbar_in_day)
    n = len(rows); res = {"label": label, "n": n}
    if n == 0: return res
    depth = np.array([r[0] for r in rows]); reach = np.array([r[1] for r in rows], float); newx = np.array([r[2] for r in rows], float)
    for i, f in enumerate(LV):
        res[f"p{int(f*1000)}"] = float(np.mean(np.isfinite(reach[:, i])))
        res[f"med_bars_{int(f*1000)}"] = float(np.nanmedian(reach[:, i])) if np.isfinite(reach[:, i]).any() else None
    res["p_newext"] = float(np.mean(np.isfinite(newx)))
    res["med_bars_newext"] = float(np.nanmedian(newx)) if np.isfinite(newx).any() else None
    r50 = np.isfinite(reach[:, 1]); res["p_newext_given_50"] = float(np.mean(np.isfinite(newx[r50]))) if r50.any() else None
    res["p_newext_given_lt38"] = float(np.mean(np.isfinite(newx[~np.isfinite(reach[:, 0])]))) if (~np.isfinite(reach[:, 0])).any() else None
    res["med_depth"] = float(np.median(depth)); res["mean_depth"] = float(np.mean(depth))
    return res

def placebo(evF, evdir, evb, pools, nd=ND):
    """evF: (n,) raw fwd of events (unsigned), evdir, evb bucket keys; returns event mean, placebo mean array"""
    m = np.isfinite(evF)
    evm = float(np.mean(evF[m] * evdir[m])) if m.any() else np.nan
    acc = np.zeros(nd); cnt = 0
    for b in set(evb[m].tolist()):
        sel = m & (evb == b); pl = pools.get(b)
        if pl is None or len(pl) < 5: continue
        dr = pl[rng.integers(0, len(pl), (nd, int(sel.sum())))]
        acc += (dr * evdir[sel][None, :]).sum(1); cnt += int(sel.sum())
    if cnt == 0: return evm, None, 0
    return evm, acc / cnt, cnt

def pstat(evm, pm):
    if pm is None: return {"event": evm, "placebo": None, "diff": None, "p": None}
    mu = float(pm.mean()); p = 2 * min(float((pm >= evm).mean()), float((pm <= evm).mean()))
    return {"event": evm, "placebo": mu, "diff": evm - mu, "p": max(p, 1 / ND)}

RES = {"spec_sha": SHA}
t0 = time.time()
# ---------- intraday ----------
HORS = SPEC["partA"]["forward_bars"]
for m in ["NQ", "ES"]:
    A = get_ia(m, 5); N = len(A.c)
    print(m, "5m bars", N, "days", len(A.ds), A.ts[0].date(), A.ts[-1].date(), round(time.time() - t0), flush=True)
    F = {}
    for h in HORS:
        f = np.full(N, np.nan); ok = (np.arange(N) + h < N)
        idx = np.arange(N)[ok]; same = A.day[idx + h] == A.day[idx]
        f[idx[same]] = (A.c[idx[same] + h] - A.c[idx[same]]) / A.atr[idx[same]]; F[h] = f
    vol = A.atr / A.c; dec = pd.qcut(pd.Series(vol).where(np.isfinite(vol)), 10, labels=False).values
    hour = (A.mod // 60).astype(int); bk = np.where(np.isfinite(dec), dec * 100 + hour, -1).astype(int)
    for k in [2, 3]:
        ev = find_events(A, k)
        print(m, "k", k, "events", len(ev), flush=True)
        for sub, cond in [("all", lambda t: True), ("before13", lambda t: A.mod[t] < 780)]:
            rows = []; keep = []; sw = []
            for (t, d, S, E, leg, atr) in ev:
                if not cond(t): continue
                r = track(A.h, A.l, t, d, E, leg, A.dend[t])
                if r is None: continue
                rows.append(r); keep.append((t, d)); sw.append(track_swing(A.h, A.l, t, d, S, E, A.dend[t]))
            if sub == "all": RES[f"S_intra_{m}_k{k}"] = sum_swing(sw, f"{m} k{k} swing")
            RES[f"A_intra_{m}_k{k}_{sub}"] = summarize(rows, f"{m} 5m k{k} {sub}")
            RES[f"A_intra_{m}_k{k}_{sub}"]["dist_depth"] = np.round(np.percentile([r[0] for r in rows], [10, 25, 50, 75, 90]), 3).tolist()
            if sub == "all":
                te = np.array([x[0] for x in keep]); de_ = np.array([x[1] for x in keep])
                for dd, nm in [(0, "both"), (1, "up"), (-1, "down")]:
                    sel = np.ones(len(te), bool) if dd == 0 else (de_ == dd)
                    RES[f"A_intra_{m}_k{k}_{nm}"] = summarize([rows[i] for i in np.nonzero(sel)[0]], f"{m} k{k} {nm}")
                    fw = {}
                    for h in HORS:
                        evF = F[h][te[sel]]; evd = de_[sel].astype(float); evb = bk[te[sel]]
                        pools = {}
                        for b in set(evb.tolist()):
                            pools[b] = F[h][(bk == b) & np.isfinite(F[h])]
                        evm, pm, cnt = placebo(evF, evd, evb, pools)
                        s = pstat(evm, pm); s["n"] = cnt; fw[str(h)] = s
                    RES[f"A_intra_{m}_k{k}_{nm}"]["fwd_atr"] = fw
    print(m, "done", round(time.time() - t0), flush=True)

# ---------- daily ----------
D = get_daily()
FD = SPEC["partA"]["forward_days"]
def dprep(d):
    c = d.close.values; o = d.open.values; h = d.high.values; l = d.low.values; N = len(c)
    r = np.r_[np.nan, c[1:] / c[:-1] - 1]
    sig = pd.Series(r).shift(1).rolling(20).std().values
    pc = np.r_[np.nan, c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc))); tr[0] = h[0] - l[0]
    atr = pd.Series(tr).rolling(20).mean().values
    return c, o, h, l, r, sig, atr

dev = {2: [], 3: [], "5d": []}  # per market lists
store = {}
for s in DMK:
    d = D[s]; c, o, h, l, r, sig, atr = dprep(d); N = len(c); store[s] = (c, o, h, l, r, sig, atr)
    f = {}
    for hh in FD:
        a = np.full(N, np.nan); a[:N - hh] = c[hh:] / c[:N - hh] - 1; f[hh] = a
    z = r / sig
    for k in [2, 3]:
        last = {1: -99, -1: -99}
        for t in range(21, N - 1):
            if not np.isfinite(z[t]) or abs(z[t]) < k: continue
            dd = 1 if z[t] > 0 else -1
            if t - last[dd] < 5: continue
            last[dd] = t; S = c[t - 1]; E = h[t] if dd > 0 else l[t]; leg = abs(E - S)
            if leg <= 0: continue
            dev[k].append((s, t, dd, E, leg, sig[t], {hh: f[hh][t] for hh in FD}))
    last = {1: -99, -1: -99}
    for t in range(25, N - 1):
        mv = c[t] - c[t - 5]
        if not np.isfinite(atr[t]) or abs(mv) < 2 * atr[t]: continue
        dd = 1 if mv > 0 else -1
        if t - last[dd] < 10: continue
        w = slice(t - 5, t + 1)
        if dd > 0:
            s0 = t - 5 + int(np.argmin(l[w])); S = l[s0]; E = h[s0:t + 1].max()
        else:
            s0 = t - 5 + int(np.argmax(h[w])); S = h[s0]; E = l[s0:t + 1].min()
        leg = abs(E - S)
        if leg <= 0: continue
        last[dd] = t; dev["5d"].append((s, t, dd, E, leg, sig[t] if np.isfinite(sig[t]) else np.nan, {hh: f[hh][t] for hh in FD}))
    store[s] = store[s] + (f,)
for key, evs in dev.items():
    for nm, dsel in [("both", 0), ("up", 1), ("down", -1)]:
        rows = []; keep = []; sw = []
        for (s, t, dd, E, leg, sg, fw) in evs:
            if dsel and dd != dsel: continue
            c, o, h, l = store[s][:4]
            r = track(h, l, t, dd, E, leg, min(len(c), t + 61))
            if r is None: continue
            rows.append(r); keep.append((s, t, dd, sg, fw))
            Sx = E - dd * leg
            sw.append(track_swing(h, l, t, dd, Sx, E, min(len(c), t + 61)))
        RES[f"S_daily_{key}_{nm}"] = sum_swing(sw, f"daily {key} {nm}")
        out = summarize(rows, f"daily {key} {nm}")
        # forward vs placebo, pooled over markets in percent and sigma units
        fwd = {}
        for hh in FD:
            tot_ev = []; tot_pl = None; cntall = 0
            evvals = []; plsum = np.zeros(ND); 
            for s in DMK:
                idx = [i for i, x in enumerate(keep) if x[0] == s]
                if not idx: continue
                c, o, h, l, r, sig, atr, f = store[s]
                dec = pd.qcut(pd.Series(sig).where(np.isfinite(sig)), 10, labels=False, duplicates="drop").values
                evF = np.array([keep[i][4][hh] for i in idx]); evd = np.array([keep[i][2] for i in idx], float)
                evb = np.array([int(dec[keep[i][1]]) if np.isfinite(dec[keep[i][1]]) else -1 for i in idx])
                pools = {b: f[hh][(dec == b) & np.isfinite(f[hh])] for b in set(evb.tolist()) if b >= 0}
                m_ = np.isfinite(evF) & (evb >= 0)
                if not m_.any(): continue
                evm, pm, cnt = placebo(np.where(m_, evF, np.nan), evd, evb, pools)
                if pm is None: continue
                evvals.append(evm * cnt); plsum += pm * cnt; cntall += cnt
            if cntall:
                evm = sum(evvals) / cntall; pm = plsum / cntall
                st = pstat(evm * 100, pm * 100); st["n"] = cntall; fwd[str(hh)] = st
        out["fwd_pct"] = fwd
        out["dist_depth"] = np.round(np.percentile([r[0] for r in rows], [10, 25, 50, 75, 90]), 3).tolist() if rows else None
        RES[f"A_daily_{key}_{nm}"] = out
        print("daily", key, nm, out["n"], round(time.time() - t0), flush=True)
json.dump(RES, open(OUT + "results_A.json", "w"), indent=1, default=float)
print("A done", round(time.time() - t0), flush=True)
