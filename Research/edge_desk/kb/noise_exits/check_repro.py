from engine import *
import core as C
days, daily_, skip, dates, M, x = C.prepare(True)
t0, _ = C.run_variant(days, dates, M, x, skip, C.VARIANTS["C30"])
pc = x["pc"].to_dict(); skipset = set(skip) | {d for d in dates if d not in x.index}
t1 = run(days, dates, M, pc, skipset, C.RTH0, C.VARIANTS["C30"], C.FLAT)
print("published engine:", len(t0), round((t0.gross_pts - C.COST).mean(), 3), round(t0.gross_pts.sum(), 1))
print("my engine BASE  :", len(t1), round((t1.gross - C.COST).mean(), 3), round(t1.gross.sum(), 1))
h = t1[pd.to_datetime(t1.date).dt.year >= 2022]; print("holdout:", len(h), round((h.gross - C.COST).mean(), 2), "(report says 1012, +8.12)")
t2 = run(days, dates, M, pc, skipset, C.RTH0, C.VARIANTS["C30"], C.FLAT, stop_k=0.5, mode="close", slip=0.0)
h2 = t2[pd.to_datetime(t2.date).dt.year >= 2022]; print("H2 close stop, no slip: all", len(t2), "holdout", len(h2), round((h2.gross - C.COST).mean(), 2), "stops", int((t2.reason == "stop").sum()), "(report says 2477 trades, 1010 stops, holdout +8.90)")
