"""Noise area engine that also records each trade's worst open loss (MAE)."""
import numpy as np, pandas as pd
from mf import robust as RB


def run_mae(P, lookback=14, k=1.0, first=600, last=930, spacing=30):
    out = []
    checks = list(range(first, last + 1, spacing))
    for j, d in enumerate(P.dates):
        if j < max(lookback, 20) or d in P.skip or not np.isfinite(P.pc[d]):
            continue
        sig = P.M[j - lookback:j].mean(axis=0)
        a = P.days[d]; o = a["open"][0]; pc = P.pc[d]
        up_b, dn_b = max(o, pc), min(o, pc)
        md, op, cl, hi, lo, vol = a["mod"], a["open"], a["close"], a["high"], a["low"], np.nan_to_num(a["volume"])
        vw = np.cumsum((hi + lo + cl) / 3 * vol) / np.maximum(np.cumsum(vol), 1)
        idx = {m: i for i, m in enumerate(md)}
        pos = 0
        for c in checks + [RB.FLAT]:
            ip, io = idx.get(c - 1), idx.get(min(c, RB.FLAT))
            if ip is None or io is None:
                continue
            px, s_ = cl[ip], k * sig[c - 1 - RB.RTH0]
            U, Lb = up_b * (1 + s_), dn_b * (1 - s_)
            fill = op[io]
            ex = (c == RB.FLAT and pos) or (pos > 0 and px <= max(U, vw[ip])) or (pos < 0 and px >= min(Lb, vw[ip]))
            if pos and ex:
                seg_lo, seg_hi = lo[ie:io + 1].min(), hi[ie:io + 1].max()
                mae = (entry - seg_lo) if pos > 0 else (seg_hi - entry)
                out.append((d, pos, entry, fill, risk, e_mod, c, max(mae, 0.0)))
                pos = 0
            if c == RB.FLAT:
                break
            if pos == 0 and (px > U or px < Lb):
                pos, entry, ie, e_mod, risk = (1 if px > U else -1), fill, io, c, max(s_ * o, 2.0)
    t = pd.DataFrame(out, columns=["date", "side", "entry", "exit", "risk_pts", "mod", "exit_mod", "mae_pts"])
    t["gross_pts"] = t.side * (t.exit - t.entry)
    return t


