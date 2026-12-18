"""POST HOC LEADS H1 and H2 on the noise area rule. Same code path, data and costs as core.py."""
import sys, pickle
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
from core import *


def run_variant2(days, dates, M, x, skip, exit_checks, entry_checks, stop_bw=None, lookback=14):
    """Copy of core.run_variant. Exits are tested at exit_checks, entries only at entry_checks.
    If stop_bw is set, every 1 minute close is tested: a close stop_bw band widths or more
    against the entry price exits at the next minute's open."""
    out = []; entry_set = set(int(c) for c in entry_checks)
    for j, d in enumerate(dates):
        if j < lookback or d in skip or d not in x.index:
            continue
        sig = np.nanmean(M[j - lookback:j], axis=0)
        a = days[d]
        o = a["open"][0]; pc = x.loc[d, "pc"]
        if not np.isfinite(pc):
            continue
        up_b, dn_b = max(o, pc), min(o, pc)
        md, op, cl = a["mod"], a["open"], a["close"]
        tp = (a["high"] + a["low"] + cl) / 3
        vw = np.cumsum(tp * a["volume"]) / np.maximum(np.cumsum(a["volume"]), 1)
        idx = {m: i for i, m in enumerate(md)}
        st = dict(pos=0, entry=0.0, e_mod=0, risk=0.0, ie=0, epx=0.0, evw=0.0, scan=0)

        def rec(side, px, why, xm, ix):
            out.append(dict(date=d, side=side, entry=st["entry"], exit=px, reason=why, e_mod=st["e_mod"], x_mod=int(xm),
                            ie=st["ie"], ix=ix, bw=st["risk"], pnl_pts=side * (px - st["entry"]) - COST,
                            gross_pts=side * (px - st["entry"]), epx=st["epx"], evw=st["evw"]))
        for c in list(exit_checks) + [FLAT]:
            ip = idx.get(c - 1); io = idx.get(c)
            if ip is None or io is None:
                continue
            if stop_bw is not None and st["pos"]:
                for k in range(st["scan"], ip + 1):
                    if st["pos"] * (cl[k] - st["entry"]) <= -stop_bw * st["risk"]:
                        rec(st["pos"], op[k + 1], "stop", md[k + 1], k + 1); st["pos"] = 0; break
                st["scan"] = ip + 1
            px, s_ = cl[ip], sig[c - 1 - RTH0]
            U, L_ = up_b * (1 + s_), dn_b * (1 - s_)
            fill = op[io]
            if c == FLAT:
                if st["pos"]:
                    rec(st["pos"], fill, "time", c, io)
                break
            if st["pos"] > 0 and px <= max(U, vw[ip]):
                rec(1, fill, "trail", c, io); st["pos"] = 0
            elif st["pos"] < 0 and px >= min(L_, vw[ip]):
                rec(-1, fill, "trail", c, io); st["pos"] = 0
            if st["pos"] == 0 and c in entry_set:
                if px > U:
                    st.update(pos=1, entry=fill, e_mod=c, risk=s_ * o, ie=io, epx=px, evw=vw[ip], scan=io)
                elif px < L_:
                    st.update(pos=-1, entry=fill, e_mod=c, risk=s_ * o, ie=io, epx=px, evw=vw[ip], scan=io)
    return pd.DataFrame(out)


if __name__ == "__main__":
    days, daily, skip, dates, M, x = prepare(True)
    C30 = VARIANTS["C30"]; C5 = VARIANTS["C5"]
    chk = run_variant2(days, dates, M, x, skip, C30, C30, None)
    S1 = pickle.load(open("/tmp/nc_step1.pkl", "rb")); T = dict(S1["T"])
    same = len(chk) == len(T["C30"]) and np.allclose(chk.pnl_pts.values, T["C30"].sort_values(["date", "e_mod"]).pnl_pts.values)
    print("C30 identity check:", same, len(chk), flush=True)
    H = {"H1": run_variant2(days, dates, M, x, skip, C5, C30, None),
         "H2": run_variant2(days, dates, M, x, skip, C30, C30, 0.5)}
    for k, t in H.items():
        t["year"] = pd.to_datetime(t.date).dt.year
        t = t.sort_values(["date", "e_mod"]).reset_index(drop=True); H[k] = t
        t.drop(columns=["ie", "ix"]).round(3).to_csv(f"{OUT}/trades_{k}.csv", index=False)
        print(k, len(t), (t.reason == "stop").sum(), "stop exits", flush=True)
    pickle.dump(dict(H=H, same=same), open("/tmp/nc_step6.pkl", "wb"))
