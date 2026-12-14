import sys, pickle, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"; NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, NX); sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks"); sys.path.insert(0, ROOT)
import core as C; from mf import topstep as TS
days, daily, skip, dts, M, x = C.prepare(True); TICK = 0.25; COST = 0.61
def orb15(a):
    md, op, hi, lo, cl = a["mod"], a["open"], a["high"], a["low"], a["close"]; r = (md >= 570) & (md < 585)
    if r.sum() < 12: return None
    H, L = hi[r].max(), lo[r].min(); cand = np.where((md >= 585) & (md < 690))[0]; e = None
    for i in cand:
        if cl[i] > H: e = (i, 1); break
        if cl[i] < L: e = (i, -1); break
    if e is None: return None
    i, s = e; ef = cl[i] + s * TICK; stop = L if s > 0 else H; Rpts = s * (ef - stop) + TICK
    if Rpts <= 0: return None
    tgt = ef + s * 2 * Rpts; mae = 0.0; fill = None; why = "flat"
    for k in range(i + 1, len(md)):
        if md[k] >= 955: fill = op[k] - s * TICK; break
        mae = max(mae, s * (ef - (lo[k] if s > 0 else hi[k])))
        if (s > 0 and lo[k] <= stop) or (s < 0 and hi[k] >= stop): fill = (min(stop, op[k]) if s > 0 else max(stop, op[k])) - s * TICK; why = "stop"; break
        if (s > 0 and hi[k] >= tgt) or (s < 0 and lo[k] <= tgt): fill = tgt; why = "target"; break
    if fill is None: fill = cl[-1] - s * TICK
    return dict(side=s, entry=ef, exit=fill, R_pts=Rpts, pts=s * (fill - ef) - COST, mae=max(mae, 0.0), why=why)
rows = []
for d in dts:
    if d in skip: continue
    r = orb15(days[d])
    if r: r["date"] = d; rows.append(r)
O = pd.DataFrame(rows); O["R"] = O.pts / O.R_pts; O["yr"] = pd.to_datetime(O.date).dt.year; O.to_csv(OUT + "A5_orb15_trades.csv", index=False)
def tweek(s, dates):
    w = pd.Series(np.asarray(s, float), index=pd.to_datetime(list(dates))); g = w.groupby([w.index.isocalendar().year.values, w.index.isocalendar().week.values]).sum(); return g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))
print(f"A5a ORB15_2R on NQ futures: {len(O)} trades, mean R {O.R.mean():+.3f}, t(week) {tweek(O.R, O.date):+.2f}, win {100*(O.pts>0).mean():.0f}%, exits {O.why.value_counts().to_dict()}")
print("   2016-21 mean R %+.3f (n %d) | 2022+ %+.3f (n %d) | last 2y %+.3f | mean points %+.2f | by year R: %s" % (O.R[O.yr <= 2021].mean(), (O.yr <= 2021).sum(), O.R[O.yr >= 2022].mean(), (O.yr >= 2022).sum(), O.R[pd.to_datetime(O.date) >= "2024-10-10"].mean(), O.pts.mean(), O.groupby("yr").R.sum().round(1).to_dict()))
Pd = pd.read_parquet(ROOT + "/outputs/robust/breakouts_trades.parquet"); Pd = Pd[(Pd.id == "A1|t0=30|stop=open|exit=TR|on=0") & (Pd.inst == "NQ")].copy(); Pd["date"] = pd.to_datetime(Pd.date).dt.date; Pd["yr"] = pd.to_datetime(Pd.date).dt.year
print(f"A5b PDH/PDL break (frozen study trades): {len(Pd)} trades {Pd.date.min()} to {Pd.date.max()}, mean {Pd.net.mean():+.2f} points, t(week) {tweek(Pd.net, Pd.date):+.2f}; 2016-21 {Pd.net[Pd.yr<=2021].mean():+.2f}, 2022+ {Pd.net[Pd.yr>=2022].mean():+.2f}, last 2y {Pd.net[pd.to_datetime(Pd.date)>=pd.Timestamp('2024-07-24')].mean():+.2f}")
t, dser = pickle.load(open(NX + "keep.pkl", "rb"))[("NQ", "BASE")]; t = t.copy(); t["pts"] = t.gross - 1.11; dates = list(dser.index)
def mae_noise(tt):
    out = []
    for r in tt.itertuples():
        a = days[r.date]; m = (a["mod"] >= r.e_mod) & (a["mod"] <= r.x_mod); out.append(max(r.entry - a["low"][m].min(), 0.0) if r.side > 0 else max(a["high"][m].max() - r.entry, 0.0))
    return np.array(out)
t["mae"] = mae_noise(t)
D = pd.DataFrame({"noise": t.groupby("date").pts.sum(), "pdh": Pd.groupby("date").net.sum(), "orb": O.groupby("date").pts.sum()}).reindex(dates).fillna(0.0)
D22 = D[[pd.Timestamp(d).year >= 2022 and d <= Pd.date.max() for d in D.index]]; print("daily P&L correlation 2022 on (points):"); print(D22.corr().round(3).to_string()); print("daily sd points:", D22.std().round(1).to_dict(), "| mean:", D22.mean().round(2).to_dict())
sd = D22.std(); mic = {"noise": 5, "pdh": max(1, int(round(5 * sd.noise / sd.pdh))), "orb": max(1, int(round(5 * sd.noise / sd.orb)))}; print("micros for equal daily swing:", mic)
hd = list(D22.index); src = {}
for nm, tb, pc, mc in (("noise", t, "pts", "mae"), ("pdh", Pd, "net", "mae"), ("orb", O, "pts", "mae")):
    by = {}
    for d, a, b in zip(tb.date, tb[pc], tb[mc]): by.setdefault(d, []).append((float(a), float(b)))
    src[nm] = [by.get(d, []) for d in hd]
def day_pnl(tbd, day, pol):
    c = int(pol.risk_usd // 2); tot, k = 0.0, 0
    for pnl, m_ in tbd.get(day, []):
        k += 1
        if tot - m_ * 2.0 * c <= -pol.dll: return -pol.dll, k
        tot += pnl * 2.0 * c
        if tot <= -pol.dll: return -pol.dll, k
    return tot, k
TS.day_pnl_usd = day_pnl; rng = np.random.default_rng(21); PATHS, H, B = 1500, 252, 10; res = {k: [] for k in ("noise", "pdh", "orb")}
for _ in range(PATHS):
    st = rng.integers(0, len(hd) - B, H // B + 1); ix = [a + k for a in st for k in range(B)][:H]     # the same days for all three, so the link between rules is kept
    for nm in res:
        pol = TS.Policy(risk_usd=2.0 * mic[nm], buffer=1500, week_lock=True, path="standard", combine_fee=95.0, **TS.SIZES["50K"]); r = TS.run_fleet(list(range(H)), {i: src[nm][ix[i]] for i in range(H)}, pol, [i // 5 for i in range(H)], n_accounts=1, horizon_days=H, stagger=0); res[nm].append((r["net"], r["payouts"]))
A = {k: np.array(v) for k, v in res.items()}; rows = []
for lab, net, pay in (("one account, noise", A["noise"][:, 0], A["noise"][:, 1]), ("one account, PDH break", A["pdh"][:, 0], A["pdh"][:, 1]), ("one account, ORB15", A["orb"][:, 0], A["orb"][:, 1]),
                      ("COPIES: 3 x noise", 3 * A["noise"][:, 0], 3 * A["noise"][:, 1]), ("MIXED: noise + PDH + ORB15", A["noise"][:, 0] + A["pdh"][:, 0] + A["orb"][:, 0], A["noise"][:, 1] + A["pdh"][:, 1] + A["orb"][:, 1]),
                      ("TWO: noise + PDH, plus noise copy", 2 * A["noise"][:, 0] + A["pdh"][:, 0], 2 * A["noise"][:, 1] + A["pdh"][:, 1])):
    rows.append(dict(setup=lab, median_net=np.median(net), mean_net=net.mean(), lose_pct=(net < 0).mean() * 100, no_payout_pct=(pay == 0).mean() * 100, p10=np.percentile(net, 10), p90=np.percentile(net, 90)))
Bf = pd.DataFrame(rows); Bf.to_csv(OUT + "B2_mixed_accounts.csv", index=False); pd.set_option("display.width", 220); print(Bf.round(0).to_string(index=False))
# sensitivity (added after the main result, labelled as such): the two extra rules with their edge removed
z = {}
for nm, tb, pc in (("pdh", Pd[Pd.yr >= 2022], "net"), ("orb", O[O.yr >= 2022], "pts")):
    mu = tb[pc].mean(); z[nm] = [[(a - mu, b) for a, b in day] for day in src[nm]]
rng = np.random.default_rng(21); rz = {k: [] for k in ("noise", "pdh", "orb")}
for _ in range(PATHS):
    st = rng.integers(0, len(hd) - B, H // B + 1); ix = [a + k for a in st for k in range(B)][:H]
    for nm in rz:
        s_ = src[nm] if nm == "noise" else z[nm]; pol = TS.Policy(risk_usd=2.0 * mic[nm], buffer=1500, week_lock=True, path="standard", combine_fee=95.0, **TS.SIZES["50K"])
        r = TS.run_fleet(list(range(H)), {i: s_[ix[i]] for i in range(H)}, pol, [i // 5 for i in range(H)], n_accounts=1, horizon_days=H, stagger=0); rz[nm].append((r["net"], r["payouts"]))
Z = {k: np.array(v) for k, v in rz.items()}; net = Z["noise"][:, 0] + Z["pdh"][:, 0] + Z["orb"][:, 0]; pay = Z["noise"][:, 1] + Z["pdh"][:, 1] + Z["orb"][:, 1]
print(f"SENSITIVITY, MIXED with the two extra rules at ZERO edge: median {np.median(net):.0f}, mean {net.mean():.0f}, lose {100*(net<0).mean():.0f}%, no payout {100*(pay==0).mean():.0f}%")
