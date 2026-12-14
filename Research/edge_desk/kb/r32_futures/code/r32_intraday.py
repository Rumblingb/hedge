"""r32 intraday: N1..N7 on NQ real futures 1m bars (LSE vault cache). Research only, no orders."""
import sys, os, json, time, math, warnings
warnings.filterwarnings("ignore")
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
OUT = "/Users/brain/data/research/edge_desk_kb/r32_futures"
sys.path.insert(0, ROOT); sys.path.insert(0, OUT + "/code"); os.chdir(ROOT)
import numpy as np, pandas as pd
from algo import noise_stop05 as NS
from mf import replicate as R
import r32_common as C

t0 = time.time()
RTH0, RTH1, FLAT, CHECKS, LOOK, TICK = NS.RTH0, NS.RTH1, NS.FLAT, NS.CHECKS, NS.LOOKBACK, NS.TICK
log = lambda *a: print(f"[{time.time()-t0:6.0f}s]", *a, flush=True)

# ---------------------------------------------------------------- data (light)
frames = []
for f in ("NQ.F_1m_full", "NQ.F_1m_ext"):
    d = pd.read_parquet(f"cache/lse/{f}.parquet", columns=["ts", "open", "high", "low", "close", "volume"])
    h = d["ts"].dt.hour; d = d[(h >= 13) & (h <= 20)]
    frames.append(d)
df = pd.concat(frames).drop_duplicates("ts").sort_values("ts").reset_index(drop=True); del frames, d
et = NS.to_et(df); del df
mins = np.asarray(et.index.hour * 60 + et.index.minute); r = et[(mins >= RTH0) & (mins < RTH1) & (np.asarray(et.index.dayofweek) < 5)]
days = {}
dd = np.asarray([x.date() for x in r.index])
for d, g in r.groupby(dd, sort=True):
    if len(g) < NS.MIN_BARS: continue
    a = {k: g[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")}
    a["mod"] = np.asarray(g.index.hour * 60 + g.index.minute, dtype=int); a["tsn"] = g.index.asi8.copy(); days[d] = a
del et, r, dd
dates = sorted(days); roll = {pd.Timestamp(x).date() for x in R.roll_window_days(range(2016, 2028))}
log("sessions", len(dates), dates[0], dates[-1])
A = np.vstack([NS.absmove(days[d]) for d in dates])
valid = []   # (j, date, sig, pc)
for j, d in enumerate(dates):
    if j < LOOK or d in roll: continue
    sig = np.nanmean(A[j - LOOK:j], axis=0); pc = float(days[dates[j - 1]]["close"][-1])
    if not np.isfinite(pc) or not np.isfinite(sig[CHECKS[0] - 1 - RTH0]): continue
    valid.append((j, d, sig, pc))
log("valid sessions", len(valid))


# ---------------------------------------------------------------- engine
def sim(a, sig, pc, stop_bw=None, pyr=False, lat=0, cm=1.0, max_losses=None):
    o = float(a["open"][0]); up_b, dn_b = max(o, pc), min(o, pc); md, op, cl = a["mod"], a["open"], a["close"]
    tp = (a["high"] + a["low"] + cl) / 3; vol = a["volume"]; vw = np.cumsum(tp * vol) / np.maximum(np.cumsum(vol), 1)
    idx = {int(m): i for i, m in enumerate(md)}; n = len(md); out = []; cost = NS.COST_PTS * cm; tick = TICK * cm
    st = dict(pos=0, fills=[], bw=0.0, scan=0, moved=False, last=0.0, em=0); losses = [0]

    def finish(X, why, xm):
        side = st["pos"]; u = len(st["fills"]); gross = sum(side * (X - f) for f in st["fills"]); net = gross - cost * u
        out.append(dict(side=side, units=u, entry=st["fills"][0], exit=float(X), reason=why, gross=float(gross), cost=float(cost * u), net=float(net), bw=float(st["bw"]), entry_min=st["em"], exit_min=int(xm)))
        if net < 0: losses[0] += 1
        st["pos"] = 0; st["fills"] = []; st["moved"] = False
    for c in list(CHECKS) + [FLAT]:
        ip, io = idx.get(c - 1), idx.get(c)
        if ip is None or io is None: continue
        iof = min(io + lat, n - 1)
        if st["pos"] and (stop_bw is not None or st["moved"]):
            s = st["pos"]; first = st["fills"][0]
            for k in range(st["scan"], ip + 1):
                hit = (s * (cl[k] - first) <= 0) if st["moved"] else (s * (cl[k] - first) <= -stop_bw * st["bw"])
                if hit:
                    kx = min(k + 1 + lat, n - 1); finish(op[kx] - s * tick, "stop", md[kx]); break
            st["scan"] = ip + 1
        px, s_ = cl[ip], sig[c - 1 - RTH0]; U, L_ = up_b * (1 + s_), dn_b * (1 - s_); fill = op[iof]
        if c == FLAT:
            if st["pos"]: finish(fill, "time", c)
            break
        if st["pos"] > 0 and px <= max(U, vw[ip]): finish(fill, "trail", c)
        elif st["pos"] < 0 and px >= min(L_, vw[ip]): finish(fill, "trail", c)
        fresh = False
        if st["pos"] == 0 and (px > U or px < L_) and not (max_losses and losses[0] >= max_losses):
            st.update(pos=1 if px > U else -1, fills=[float(fill)], bw=s_ * o, scan=iof, moved=False, last=float(fill), em=c); fresh = True
        if st["pos"] and pyr and not fresh and len(st["fills"]) < 3 and st["pos"] * (px - st["last"]) >= 0.5 * st["bw"]:
            st["fills"].append(float(fill)); st["last"] = float(fill)
            if len(st["fills"]) == 2: st["moved"] = True; st["scan"] = max(st["scan"], iof)
    return out


# ---------------------------------------------------------------- validation against the desk simulate
log("validating against algo.noise_stop05.simulate on every 4th session")
bad = 0; nchk = 0
for q, (j, d, sig, pc) in enumerate(valid):
    if q % 4: continue
    a = days[d]; ref = dict(a); ref["ts"] = list(pd.DatetimeIndex(a["tsn"], tz="UTC").tz_convert(NS.ET))
    for sb in (None, 0.5):
        r1 = NS.simulate(ref, sig, pc, sb); r2 = sim(a, sig, pc, sb)
        nchk += 1
        if len(r1) != len(r2) or any(abs(x["net_pts"] - y["net"]) > 1e-3 for x, y in zip(r1, r2)): bad += 1
log("validation sessions checked", nchk, "mismatches", bad)
assert bad == 0

# ---------------------------------------------------------------- run cores
CORES = {"N1": dict(stop_bw=None), "N2": dict(stop_bw=0.5), "N3": dict(stop_bw=None, pyr=True), "N4": dict(stop_bw=0.5, pyr=True), "N7": dict(stop_bw=0.5, max_losses=2)}
COND = {"base": dict(), "lat": dict(lat=1), "dbl": dict(cm=2.0)}
trades = {}
for cn, kw in CORES.items():
    for cd, kk in COND.items():
        rows = []
        for (j, d, sig, pc) in valid:
            for t in sim(days[d], sig, pc, **kw, **kk): t["date"] = d; rows.append(t)
        trades[(cn, cd)] = pd.DataFrame(rows)
        log("core", cn, cd, len(rows), "trades")
for k in ("N1", "N2", "N3", "N4", "N7"):
    trades[(k, "base")].to_parquet(f"{OUT}/series/trades_{k}.parquet", index=False)

# ---------------------------------------------------------------- sizes
vdates = [v[1] for v in valid]; bw14 = np.array([v[2][-1] for v in valid])
size5 = {}
for i, d in enumerate(vdates):
    if i < 250: size5[d] = 1.0
    else: size5[d] = 1.5 if bw14[i] >= np.percentile(bw14[i - 250:i], 100 * 2 / 3) else 0.75
ec = pd.read_parquet("cache/lse/econ_calendar_us.parquet", columns=["date", "time", "event"])
pay = ec[ec.event.str.match(r"^Non Farm Payrolls [A-Z]{3}$", na=False)]; cpi = ec[ec.event.str.match(r"^(CPI( [A-Z]{3})?|Inflation Rate (MoM|YoY) [A-Z]{3})$", na=False)]; fomc = ec[ec.event == "Fed Interest Rate Decision"]
log("payroll times", pay.time.value_counts().head(3).to_dict(), "cpi times", cpi.time.value_counts().head(3).to_dict(), "fomc times", fomc.time.value_counts().head(3).to_dict())
ds = lambda x: {pd.Timestamp(v).date() for v in x}
D_pay, D_cpi, D_fomc = ds(pay.date), ds(cpi.date), ds(fomc.date)
log("event days", len(D_pay), len(D_cpi), len(D_fomc), "last event dates", max(D_pay), max(D_cpi), max(D_fomc))
size6 = {d: (1.5 if (d in D_pay or d in D_cpi) else 0.5 if d in D_fomc else 1.0) for d in vdates}
log("size5 mean", np.mean(list(size5.values())), "size6 mean", np.mean(list(size6.values())))

# ---------------------------------------------------------------- variants
def mk(base_key, cond, sizemap=None):
    t = trades[(base_key, cond)].copy()
    if t.empty: return t
    sz = t["date"].map(sizemap).to_numpy(float) if sizemap else np.ones(len(t))
    t["size"] = sz
    for col in ("gross", "cost", "net"): t[col] = t[col] * sz
    t["eff_units"] = t["units"] * sz
    return t
VAR = {"N1": ("N1", None), "N2": ("N2", None), "N3": ("N3", None), "N4": ("N4", None), "N5": ("N2", size5), "N6": ("N2", size6), "N7": ("N7", None)}
SPLIT = {"design": ("2016-01-01", "2021-12-31"), "holdout": ("2022-01-01", "2026-12-31"), "last2y": ("2024-10-10", "2026-12-31")}
wkey = lambda ix: (ix.isocalendar().year.to_numpy() * 100 + ix.isocalendar().week.to_numpy())
vidx = pd.DatetimeIndex([pd.Timestamp(d) for d in vdates])

def day_series(t):
    s = pd.Series(0.0, index=vidx); u = pd.Series(0.0, index=vidx)
    if len(t):
        g = t.groupby("date")["net"].sum(); g.index = pd.DatetimeIndex([pd.Timestamp(x) for x in g.index]); s.loc[g.index] = g.values
        gu = t.groupby("date")["eff_units"].max(); gu.index = pd.DatetimeIndex([pd.Timestamp(x) for x in gu.index]); u.loc[gu.index] = gu.values
    return s, u

def placebo(t, n=1000, seed=3):
    rng = np.random.default_rng(seed); g = t["gross"].to_numpy(); c = t["cost"].to_numpy(); act = (g - c).mean()
    eps = rng.choice([-1.0, 1.0], size=(n, len(g))); sim_ = (eps * g).mean(axis=1) - c.mean()
    return float((sim_ >= act).mean()), float(np.percentile(sim_, 95))

res = {}; series = {}
for name, (bk, sm) in VAR.items():
    t = mk(bk, "base", sm); s, u = day_series(t); series[name] = (s, u, t)
    r = C.summarize_series(s, wkey, SPLIT)
    n = len(t); r.update(name=name, type="prop legal", n_trades=n, trades_per_week=n / (len(s) / 5),
                         net_per_trade=float(t.net.mean()), win_rate=float((t.net > 0).mean()), avg_units_per_trade=float(t.eff_units.mean()),
                         net_per_trade_per_unit=float(t.net.mean() / t.eff_units.mean()), mean_day_per_unit=float(s.mean() / max(t.eff_units.mean(), 1e-9)),
                         net_per_trade_design=float(t[t.date < pd.Timestamp("2022-01-01").date()].net.mean()), net_per_trade_holdout=float(t[t.date >= pd.Timestamp("2022-01-01").date()].net.mean()),
                         n_design=int((t.date < pd.Timestamp("2022-01-01").date()).sum()), n_holdout=int((t.date >= pd.Timestamp("2022-01-01").date()).sum()))
    eq = 50000 + 2.0 * s.cumsum().to_numpy(); ddp, ddabs = C.max_dd(eq); yrs = (vidx[-1] - vidx[0]).days / 365.25
    cagr = (eq[-1] / 50000) ** (1 / yrs) - 1 if eq[-1] > 0 else -1.0
    r.update(max_dd_pts=float(ddabs / 2.0), max_dd_pct=ddp, cagr=float(cagr), mar=float(cagr / abs(ddp)) if ddp < 0 else float("nan"), total_pts=float(s.sum()), notional=50000, unit="1 MNQ ($2 a point)")
    r["usd_per_300_risk_per_trade"] = float((t.net / t.bw * 600).mean()); r["usd_per_300_risk_total"] = float((t.net / t.bw * 600).sum())
    pp, p95 = placebo(t); r.update(placebo_p=pp, placebo_95=p95)
    for cd in ("lat", "dbl"):
        tc = mk(bk, cd, sm); sc, _ = day_series(tc); ct = C.cluster_t(sc.to_numpy(), wkey(vidx))
        r[f"{cd}_mean_day"] = ct["mean"]; r[f"{cd}_t"] = ct["t"]; r[f"{cd}_net_per_trade"] = float(tc.net.mean())
    res[name] = r
    log(name, "trades", n, "net/trade %.2f" % r["net_per_trade"], "mean/day %.3f" % r["mean_day"], "t %.2f" % r["t"], "hold net/trade %.2f" % r["net_per_trade_holdout"])

# paired vs N2
pair = {}
for name, ref in (("N3", "N2"), ("N4", "N2"), ("N5", "N2"), ("N6", "N2"), ("N7", "N2"), ("N3", "N1")):
    d = series[name][0] - series[ref][0]; ct = C.cluster_t(d.to_numpy(), wkey(vidx)); hm = d[d.index >= "2022-01-01"]; dm = d[d.index < "2022-01-01"]
    pair[f"{name}-{ref}"] = dict(mean_day=ct["mean"], t=ct["t"], p1=ct["p1"], total=float(d.sum()), mean_day_design=float(dm.mean()), mean_day_holdout=float(hm.mean()),
                                 t_holdout=C.cluster_t(hm.to_numpy(), wkey(hm.index))["t"], ci=C.block_boot_ci(d.to_numpy()))
    # per unit of exposure ratio
    pair[f"{name}-{ref}"]["dd_variant"] = res[name]["max_dd_pts"]; pair[f"{name}-{ref}"]["dd_ref"] = res[ref]["max_dd_pts"]
    log("paired", name, "vs", ref, "mean/day %.3f t %.2f hold %.3f" % (ct["mean"], ct["t"], pair[f"{name}-{ref}"]["mean_day_holdout"]))

# save per strategy series
for name, (s, u, t) in series.items():
    pd.DataFrame({"date": s.index.date, "pnl_points_per_unit": s.values, "units_held": u.values}).to_csv(f"{OUT}/series/{name}.csv", index=False)
json.dump(dict(res=res, pair=pair, sessions=len(vidx), first=str(vdates[0]), last=str(vdates[-1]), validation=dict(checked=nchk, mismatches=bad),
               size5_mean=float(np.mean(list(size5.values()))), size6_mean=float(np.mean(list(size6.values()))), event_days=[len(D_pay), len(D_cpi), len(D_fomc)]),
          open(f"{OUT}/series/intraday_results.json", "w"), default=float, indent=1)
log("done")
