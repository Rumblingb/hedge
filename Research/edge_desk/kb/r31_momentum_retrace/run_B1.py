from r31lib import *
import time
CACHE = "/tmp/r31cache/"
rng = np.random.default_rng(31); ND = 1000
t0 = time.time()
print("spec sha256", SHA, flush=True)
SPL = pd.Timestamp("2021-06-01"); L2 = pd.Timestamp("2024-10-10")

def get_ia(m, n):
    p = f"{CACHE}{m}_{n}.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    d = load_1m(m); r = make_bars(d, n); A = build_ia(r, n); pickle.dump(A, open(p, "wb")); return A

def view(A, d):
    if d > 0: return A.o, A.h, A.l, A.c, A.ema
    return -A.o, -A.l, -A.h, -A.c, -A.ema

def sig_I1(A, ev, maxw):
    t, d, S, E, leg, atr = ev; o, h, l, c, ema = view(A, d); S = d * S; R = d * E
    end = min(A.dend[t], t + 1 + maxw); pb = None
    for j in range(t + 1, end):
        if l[j] <= S: return None
        if h[j] > R: R = h[j]; pb = l[j]
        else: pb = l[j] if pb is None else min(pb, l[j])
        if l[j] <= ema[j]:
            if c[j] > ema[j]: return (j, d, d * (pb - 0.25 * atr), d * R)
            return None
    return None

def sig_I2(A, ev, maxw):
    t, d, S, E, leg, atr = ev; o, h, l, c, ema = view(A, d); S = d * S; R = d * E
    end = min(A.dend[t], t + 1 + maxw); m = None
    for k in range(t + 2, end):
        j = k - 1
        if h[j] > R: R = h[j]; m = l[j]
        else: m = l[j] if m is None else min(m, l[j])
        lg = R - S
        if lg <= 0: return None
        dep = (R - m) / lg
        if dep > 0.786: return None
        stp = R - 0.786 * lg
        if l[k] <= stp: return None
        if 0.382 <= dep <= 0.618 and c[k] > o[k]: return (k, d, d * stp, d * R)
    return None

def sig_I3(A, ev, maxw):
    t, d, S, E, leg, atr = ev
    if t + 1 >= A.dend[t]: return None
    return (t, -d, E + d * atr, None)

def first(mask):
    ix = np.flatnonzero(mask); return int(ix[0]) if len(ix) else 10 ** 9

def sim(A, e, side, stop, tgt, dyn):
    day = A.day[e]; fi = A.fi[day]; fcl = A.fclose[day]; end = fi + 1 if fcl else fi
    if e >= end: return None
    lo = A.l[e:end]; hi = A.h[e:end]
    if side > 0:
        si = first(lo <= stop); ti = first(hi >= tgt) if tgt is not None else 10 ** 9
        di = first(hi >= A.ema[e:end]) if dyn else 10 ** 9
    else:
        si = first(hi >= stop); ti = first(lo <= tgt) if tgt is not None else 10 ** 9
        di = first(lo <= A.ema[e:end]) if dyn else 10 ** 9
    m = min(si, ti, di)
    if m < 10 ** 9:
        k = e + m
        if si == m:
            px = min(stop, A.o[k]) if side > 0 else max(stop, A.o[k])
            return k, float(px), True
        if ti == m:
            if k > e: px = max(tgt, A.o[k]) if side > 0 else min(tgt, A.o[k])
            else: px = tgt
            return k, float(px), False
        ev_ = A.ema[k]
        px = (A.o[k] if A.o[k] >= ev_ else ev_) if side > 0 else (A.o[k] if A.o[k] <= ev_ else ev_)
        return k, float(px), False
    if fcl: return fi, float(A.c[fi]), False
    return fi, float(A.o[fi]), False

def run_rule(A, evs, rule, cps, L=0):
    kind = rule["kind"]; tg = rule["tgt"]; maxw = rule["maxw"]
    sf = {"I1": sig_I1, "I2": sig_I2, "I3": sig_I3}[kind]
    rows = []; last = -1
    for ev in evs:
        s = sf(A, ev, maxw)
        if s is None: continue
        j, side, stop, tE = s
        if j < last: continue
        e = j + 1 + L
        if e >= len(A.c) or A.day[e] != A.day[j]: continue
        if e >= A.fi[A.day[e]] or A.mod[e] > 930: continue
        entry = float(A.o[e]); atr = ev[5]
        if kind == "I3":
            stop = ev[3] + ev[1] * atr
            if (side > 0 and stop >= entry) or (side < 0 and stop <= entry): continue
            tgt = None; dyn = True; tdist = abs(entry - A.ema[j]) / atr
        else:
            if (side > 0 and stop >= entry) or (side < 0 and stop <= entry): continue
            if tg == "ext": tgt = tE
            else: tgt = entry + side * 2 * abs(entry - stop)
            if (side > 0 and tgt <= entry) or (side < 0 and tgt >= entry): continue
            dyn = False; tdist = abs(tgt - entry) / atr
        r = sim(A, e, side, stop, tgt, dyn)
        if r is None: continue
        xi, px, sflag = r
        gross = side * (px - entry); cost = 2 * cps + (XT if sflag else 0.0)
        rows.append((A.ts[e], A.week[e], side, entry, px, gross, cost, sflag, e, xi, int(A.mod[e]), atr, abs(entry - stop) / atr, tdist))
        last = xi
    df = pd.DataFrame(rows, columns=["ts", "week", "side", "entry", "exit", "gross", "cost", "stopx", "e", "xi", "mod", "atr", "sd", "td"])
    return df

def stats(df, ndays, cm=1.0):
    if len(df) == 0: return {"n": 0}
    net = (df.gross - cm * df.cost).values; n = len(net); w = net[net > 0]; lo_ = net[net <= 0]
    yrs = ndays / 252
    s = {"n": n, "per_year": n / yrs, "per_day": n / ndays, "win": float((net > 0).mean()), "avg_win": float(w.mean()) if len(w) else 0.0,
         "avg_loss": float(lo_.mean()) if len(lo_) else 0.0, "net": float(net.mean()), "gross": float(df.gross.mean()), "cost": float((cm * df.cost).mean()), "total": float(net.sum()),
         "t": clt(net, df.week.values), "mdd": maxdd(net), "net_day": float(net.sum() / ndays)}
    s["payoff"] = abs(s["avg_win"] / s["avg_loss"]) if s["avg_loss"] != 0 else None
    return s

def placebo_pool(A, df, npool=20000):
    sd = float(df.sd.median()); td = float(df.td.median()); lshare = float((df.side > 0).mean())
    hrs = (df["mod"].values // 60)
    ok = (A.pos >= 1) & (A.mod <= 930) & np.isfinite(A.atr) & (np.arange(len(A.c)) < A.fi[A.day]) & (np.arange(len(A.c)) < len(A.c) - 1)
    cand = {h: np.flatnonzero(ok & (A.mod // 60 == h)) for h in range(9, 16)}
    out = np.empty(npool); k = 0
    for i in range(npool):
        h = int(hrs[rng.integers(0, len(hrs))]); cs = cand.get(h)
        if cs is None or len(cs) == 0: out[i] = np.nan; continue
        e = int(cs[rng.integers(0, len(cs))]); side = 1 if rng.random() < lshare else -1
        atr = A.atr[e - 1]; entry = A.o[e]
        stop = entry - side * sd * atr; tgt = entry + side * td * atr
        r = sim(A, e, side, stop, tgt, False)
        if r is None: out[i] = np.nan; continue
        xi, px, sf = r; out[i] = side * (px - entry) - (2 * CPS_[0] + (XT if sf else 0.0))
    return out[np.isfinite(out)]

RULES = {
 "I1a": dict(kind="I1", tgt="ext", maxw=24, tf=5, k=2),
 "I1b": dict(kind="I1", tgt="2R", maxw=24, tf=5, k=2),
 "I2": dict(kind="I2", tgt="ext", maxw=36, tf=5, k=2),
 "I3": dict(kind="I3", tgt=None, maxw=0, tf=5, k=3),
 "I4a": dict(kind="I1", tgt="ext", maxw=12, tf=15, k=1.5),
 "I4b": dict(kind="I1", tgt="2R", maxw=12, tf=15, k=1.5),
}
RES = {"spec_sha": SHA}; TR = {}
for m in ["NQ", "ES"]:
    CPS_ = [CPS[m]]
    for name, R in RULES.items():
        A = get_ia(m, R["tf"]); nd = len(A.ds)
        evs = find_events(A, R["k"])
        df = run_rule(A, evs, R, CPS[m]); df1 = run_rule(A, evs, R, CPS[m], L=1)
        key = f"{m}_{name}"; ts = pd.to_datetime(df.ts)
        out = {"events": len(evs), "ndays": nd, "all": stats(df, nd)}
        yd = pd.to_datetime(pd.Series(A.date)).drop_duplicates()
        nd_d = int((yd < SPL).sum()); nd_h = int((yd >= SPL).sum()); nd_l = int((yd >= L2).sum())
        out["design"] = stats(df[ts < SPL], nd_d); out["holdout"] = stats(df[ts >= SPL], nd_h); out["last2"] = stats(df[ts >= L2], nd_l)
        out["long"] = stats(df[df.side > 0], nd); out["short"] = stats(df[df.side < 0], nd)
        out["latency"] = stats(df1, nd); out["dbl"] = stats(df, nd, cm=2.0)
        # random entry placebo
        pool = placebo_pool(A, df)
        net = (df.gross - df.cost).values; n = len(net)
        if n and len(pool) > 100:
            dr = pool[rng.integers(0, len(pool), (ND, n))].mean(1)
            out["placebo"] = {"mean": float(dr.mean()), "sd": float(dr.std()), "chance": float((dr >= net.mean()).mean()), "pool_mean": float(pool.mean())}
        out["t_p"] = pnorm2(out["all"].get("t", float("nan"))) if n else 1.0
        RES[key] = out; TR[key] = df[["ts", "side", "entry", "exit", "gross", "cost", "stopx", "e", "xi"]].copy()
        a = out["all"]
        print(key, "n", a.get("n"), "net", round(a.get("net", 0), 3), "t", round(a.get("t", 0), 2), "win", round(a.get("win", 0), 3), "chance", out.get("placebo", {}).get("chance"), round(time.time() - t0), flush=True)
json.dump(RES, open(OUT + "results_B_intra.json", "w"), indent=1, default=float)
pickle.dump(TR, open("/tmp/r31cache/trades_intra.pkl", "wb"))
print("B1 done", flush=True)

# ---------- example chart: NQ I1a ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
A = get_ia("NQ", 5); df = TR["NQ_I1a"]; df = df[(pd.to_datetime(df.ts) >= "2025-01-01") & (df.gross > 5) & (~df.stopx)]
row = df.iloc[0]; e = int(row.e); xi = int(row.xi); evs = find_events(A, 2); pick = None
for ev in evs:
    s = sig_I1(A, ev, 24)
    if s and s[0] == e - 1: pick = (ev, s); break
ev, s = pick; t = ev[0]; day = A.day[e]; a, b = A.ds[day], A.de[day]
x = np.arange(a, b); tm = [f"{A.mod[i]//60}:{A.mod[i]%60:02d}" for i in x]
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=90)
for i in x:
    col = "#2a7" if A.c[i] >= A.o[i] else "#c33"
    ax.plot([i, i], [A.l[i], A.h[i]], color=col, lw=0.8); ax.plot([i, i], [A.o[i], A.c[i]], color=col, lw=3)
ax.plot(x, A.ema[a:b], color="#36c", lw=1.4, label="EMA20")
ax.axvspan(t - 6.5, t + 0.5, color="#fc3", alpha=0.25, label="impulse (6 bars)")
side = int(row.side)
ax.scatter([e], [row.entry], marker="^" if side > 0 else "v", s=90, color="k", zorder=5, label="I1a entry")
ax.scatter([xi], [row.exit], marker="x", s=80, color="#a0a", zorder=5, label="exit (target)")
ax.axhline(s[2], color="#c33", ls=":", lw=1, label="stop"); ax.axhline(s[3], color="#2a7", ls=":", lw=1, label="target: impulse extreme")
ax.set_xticks(x[::6]); ax.set_xticklabels([tm[i] for i in range(0, len(tm), 6)], rotation=45, fontsize=7)
ax.set_title(f"NQ 5 minute, {pd.Timestamp(A.date[a]).date()}: first winning I1a trade in 2025 (illustration, not typical)", fontsize=9)
ax.legend(fontsize=7, loc="best"); fig.tight_layout(); fig.savefig(OUT + "chart_example_I1.png"); print("chart2 saved", flush=True)
