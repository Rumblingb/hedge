"""H-A and H-B: does the 0.5 band width stop survive slippage, earlier years and other markets. Follows PREREG.md."""
from engine import *
import core as C
from mf import noise_multi as NM
LSE = ROOT + "/cache/lse/"
def per(s, p):
    y = pd.to_datetime(list(s.index)).year; end = pd.to_datetime(list(s.index)).max(); d = pd.to_datetime(list(s.index))
    return {"design": s[y <= 2021], "holdout": s[y >= 2022], "last2y": s[d >= end - pd.Timedelta(days=730)], "full": s}[p]
MK = {}
days, _, skip, dates, M, x = C.prepare(True)
MK["NQ"] = dict(days=days, dates=dates, M=M, pc=x["pc"].to_dict(), skip=set(skip) | {d for d in dates if d not in x.index}, s0=C.RTH0, checks=list(C.VARIANTS["C30"]), flat=C.FLAT, cost=C.COST, tick=0.25, slips=[0, 4, 8, 16], prim=8)
for s in ("ES", "GC", "SI"):
    s0, s1, checks, flat, tick = NM.SESS[s]; d = load([p for p in (LSE + f"{s}.F_1m_full.parquet", LSE + f"{s}.F_1m_ext.parquet") if os.path.exists(p)])
    dy, pc, sk = session_days(d, s0, s1); dts, Mx = noise_matrix(dy, s0, s1)
    MK[s] = dict(days=dy, dates=dts, M=Mx, pc=pc, skip=sk, s0=s0, checks=checks, flat=flat, cost=NM.COST[s], tick=tick, slips=[0, 2, 4], prim=2)
rows, diffs, keep = [], [], {}
for s, m in MK.items():
    a = (m["days"], m["dates"], m["M"], m["pc"], m["skip"], m["s0"], m["checks"], m["flat"])
    base = run(*a); db = daily(base, m["dates"], m["cost"]); keep[(s, "BASE")] = (base, db)
    for p in ("design", "holdout", "last2y", "full"):
        q = per(db, p); tq = base[base.date.isin(set(q.index))]
        rows.append(dict(mkt=s, exit="BASE", mode="", slip_ticks=0, period=p, trades=len(tq), net_per_trade=(tq.gross - m["cost"]).mean(), total=q.sum(), maxdd=maxdd(q.values), worst_day=q.min(), stops=0))
    for k in (0.25, 0.5, 0.75, 1.0):
        for mode in ("touch", "close"):
            for sl in m["slips"]:
                t = run(*a, stop_k=k, mode=mode, slip=sl * m["tick"]); dt = daily(t, m["dates"], m["cost"])
                if k == 0.5 and mode == "touch" and sl == m["prim"]: keep[(s, "STOP")] = (t, dt)
                for p in ("design", "holdout", "last2y", "full"):
                    q = per(dt, p); b = per(db, p); tq = t[t.date.isin(set(q.index))]; dm, lo, hi = week_boot(q - b)
                    rows.append(dict(mkt=s, exit=f"STOP{k}", mode=mode, slip_ticks=sl, period=p, trades=len(tq), net_per_trade=(tq.gross - m["cost"]).mean(), total=q.sum(), maxdd=maxdd(q.values), worst_day=q.min(), stops=int((tq.reason == "stop").sum()),
                                     diff_total=q.sum() - b.sum(), diff_day=dm, lo=lo, hi=hi, primary=bool(mode == "touch" and sl == m["prim"])))
R = pd.DataFrame(rows); R.to_csv("/Users/brain/data/research/edge_desk_kb/noise_exits/exits_all.csv", index=False)
import pickle; pickle.dump({k: v for k, v in keep.items()}, open("/Users/brain/data/research/edge_desk_kb/noise_exits/keep.pkl", "wb"))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
f = lambda d: d.round(2).to_string(index=False)
print("== BASE =="); print(f(R[R.exit == "BASE"][["mkt", "period", "trades", "net_per_trade", "total", "maxdd", "worst_day"]]))
print("\n== PRIMARY CASE (touch stop, NQ 8 ticks, others 2 ticks): STOP minus BASE, per day, 95% range by weeks =="); P = R[R.primary == True]
print(f(P[["mkt", "exit", "period", "trades", "stops", "net_per_trade", "total", "diff_total", "diff_day", "lo", "hi", "maxdd", "worst_day"]]))
print("\n== k=0.5 slippage ladder, both modes =="); Q = R[(R.exit == "STOP0.5")]
print(f(Q[["mkt", "mode", "slip_ticks", "period", "net_per_trade", "total", "diff_total", "lo", "hi", "maxdd"]]))
