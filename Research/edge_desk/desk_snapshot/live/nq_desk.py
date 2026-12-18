"""NQ desk: live noise area levels, signals and crowd checks for today.

Usage
  python3 live/nq_desk.py            one snapshot now
  python3 live/nq_desk.py --watch    refresh every minute until 16:00 ET,
                                     log signals, notify on the Mac

Data: Yahoo Finance NQ=F one minute bars (free, about 10 minutes delayed).
Use the LEVELS against your own real time chart; the signal log is a paper
record. Rule: Zarattini, Aziz, Barbon noise area, 14 day lookback, checks at
10:00 to 15:30, flat 15:55. Crowd sizing: skip if order flow disagrees,
1x with one or two confirmations, 2x with all three (flow, volume, gap).
"""
from __future__ import annotations
import sys, os, json, math, time, subprocess
import numpy as np
import pandas as pd
import yfinance as yf

NY = "America/New_York"
SYM = "NQ=F"
RTH0, RTH1, FLAT = 570, 960, 955
CHECKS = list(range(600, 931, 30))
RISK_USD = 1200.0           # per band width, Topstep 50K plan
MNQ_PT = 2.0
MAX_MICROS = 20             # Topstep XFA starts at 2 lots; raise as the scaling plan allows
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "signals.csv")
STATE = os.path.join(HERE, "today.json")


def hhmm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


UK = "Europe/London"


def uk(m, day=None):
    """New York minute of day -> London clock time (handles both clock changes)."""
    day = day or pd.Timestamp.now(tz=NY).date()
    ts = (pd.Timestamp(day) + pd.Timedelta(minutes=int(m))).tz_localize(NY).tz_convert(UK)
    return ts.strftime("%H:%M")


CACHE = os.path.join(HERE, "cache_nq1m.parquet")


def _dl(s, e, tries=4):
    for k in range(tries):
        d = yf.download(SYM, start=s.to_pydatetime(), end=e.to_pydatetime(), interval="1m",
                        progress=False, prepost=True, auto_adjust=False)
        if len(d):
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d[["Open", "High", "Low", "Close", "Volume"]]
            d.columns = ["open", "high", "low", "close", "volume"]
            return d
        time.sleep(8 * (k + 1))          # Yahoo rate limit: back off
    return None


def fetch(days=29) -> pd.DataFrame:
    """History is cached; each refresh only downloads the last two days."""
    now = pd.Timestamp.now(tz="UTC")
    old = pd.read_parquet(CACHE) if os.path.exists(CACHE) else None
    frames = [old] if old is not None and len(old) else []
    s = (old.index.max() - pd.Timedelta(hours=2)) if frames else now - pd.Timedelta(days=days)
    while s < now:
        e = min(s + pd.Timedelta(days=6), now + pd.Timedelta(minutes=5))
        d = _dl(s, e)
        if d is not None:
            frames.append(d)
        s = e
    d = pd.concat(frames)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    d = d[d.index >= now - pd.Timedelta(days=days + 5)]
    d.to_parquet(CACHE)
    d = d.copy()
    d.index = d.index.tz_convert(NY)
    d["date"] = d.index.date
    d["mod"] = d.index.hour * 60 + d.index.minute
    return d


def sessions(d):
    out = {}
    for k, g in d[(d["mod"] >= RTH0) & (d["mod"] < RTH1)].groupby("date"):
        if g["mod"].iloc[0] > RTH0 + 5:
            continue
        out[k] = g
    return out


def phi(z):
    return 0.5 * (1 + np.vectorize(math.erf)(np.asarray(z) / math.sqrt(2)))


def analyse(d):
    ss = sessions(d)
    today = pd.Timestamp.now(tz=NY).date()
    past = [k for k in ss if k < today and len(ss[k]) >= 250]
    if len(past) < 14:
        raise SystemExit(f"only {len(past)} full sessions available, need 14")
    grid = np.arange(RTH0, RTH1)
    prof = []
    for k in past[-14:]:
        g = ss[k]; o = g.open.iloc[0]
        c = pd.Series(g.close.values, index=g["mod"].values).reindex(grid).ffill()
        prof.append(np.abs(c.values / o - 1))
    sig = np.nanmean(np.vstack(prof), axis=0)
    prev = ss[past[-1]]
    pc = prev.close.iloc[-1]
    sig1 = np.std(np.diff(prev.close.values))
    vbase = {}
    for c in CHECKS:
        vs = [ss[k][(ss[k]["mod"] >= c - 30) & (ss[k]["mod"] < c)].volume.sum() for k in past[-20:]]
        vbase[c] = float(np.mean(vs))
    res = {"date": str(today), "prior_close": float(pc), "sessions_used": [str(x) for x in past[-14:]],
           "checks": [], "events": [], "open": None, "last": None, "last_time": None}
    g = ss.get(today)
    if g is None or not len(g):
        for c in CHECKS:
            s_ = sig[c - 1 - RTH0]
            res["checks"].append({"time": hhmm(c), "uk": uk(c), "sigma_pct": round(s_ * 100, 3),
                                  "band_pts_from_ref": round(s_ * pc, 1)})
        return res
    o = float(g.open.iloc[0]); res["open"] = o
    res["gap_pts"] = round(o - pc, 2)
    res["last"] = float(g.close.iloc[-1]); res["last_time"] = uk(int(g["mod"].iloc[-1]))
    up_b, dn_b = max(o, pc), min(o, pc)
    md = g["mod"].values; cl = g.close.values; op = g.open.values; vol = g.volume.values
    tp = (g.high.values + g.low.values + cl) / 3
    vw = np.cumsum(tp * vol) / np.maximum(np.cumsum(vol), 1)
    idx = {m: i for i, m in enumerate(md)}
    pos, entry, e_time, size = 0, None, None, 0
    for c in CHECKS + [FLAT]:
        s_ = sig[min(c, RTH1) - 1 - RTH0]
        U, L = up_b * (1 + s_), dn_b * (1 - s_)
        row = {"time": hhmm(c), "uk": uk(c), "upper": round(U, 2), "lower": round(L, 2), "band_pts": round(s_ * o, 1)}
        ip, io = idx.get(c - 1), idx.get(c)
        if ip is None:
            row["status"] = "upcoming"
            if c != FLAT:
                res["checks"].append(row)
            continue
        px = float(cl[ip]); fill = float(op[io]) if io is not None else px
        row.update({"price": round(px, 2), "vwap": round(float(vw[ip]), 2)})
        act = "no signal"
        if c == FLAT:
            if pos:
                res["events"].append({"time": hhmm(c), "uk": uk(c), "action": "flat at 15:55", "side": pos, "price": fill,
                                      "pnl_pts": round(pos * (fill - entry), 2), "micros": size})
            break
        if pos > 0 and px <= max(U, vw[ip]):
            res["events"].append({"time": hhmm(c), "uk": uk(c), "action": "exit long", "price": fill,
                                  "pnl_pts": round(fill - entry, 2), "micros": size}); pos = 0; act = "exit long"
        elif pos < 0 and px >= min(L, vw[ip]):
            res["events"].append({"time": hhmm(c), "uk": uk(c), "action": "exit short", "price": fill,
                                  "pnl_pts": round(entry - fill, 2), "micros": size}); pos = 0; act = "exit short"
        if pos == 0 and (px > U or px < L):
            side = 1 if px > U else -1
            k0 = idx.get(c - 30) or 0
            z = np.diff(cl[k0:ip + 1]) / max(sig1, 1e-9); vv = vol[k0 + 1:ip + 1]
            imb = float((vv * (2 * phi(z) - 1)).sum() / max(vv.sum(), 1)) if len(vv) else 0.0
            flow_ok = np.sign(imb) == side
            vol_ok = vol[k0:ip + 1].sum() >= vbase.get(c, np.inf)
            gap_ok = np.sign(o - pc) == side
            score = int(flow_ok) + int(vol_ok) + int(gap_ok)
            w = 0 if not flow_ok else (2 if score == 3 else 1)
            bw = s_ * o
            micros = int(min(MAX_MICROS, w * RISK_USD // max(bw * MNQ_PT, 1e-9)))
            ev = {"time": hhmm(c), "uk": uk(c), "action": ("BUY" if side > 0 else "SELL") if w else "signal skipped (flow disagrees)",
                  "side": side, "price": fill, "band_pts": round(bw, 1), "flow_imbalance": round(imb, 3),
                  "flow_ok": bool(flow_ok), "volume_ok": bool(vol_ok), "gap_ok": bool(gap_ok),
                  "crowd_score": score, "size_weight": w, "micros": micros}
            res["events"].append(ev)
            if w:
                pos, entry, e_time, size = side, fill, c, micros
            act = ev["action"]
        row["status"] = act
        res["checks"].append(row)
    res["position"] = {"side": pos, "entry": entry, "since": hhmm(e_time) if e_time else None, "micros": size}
    return res


def show(r):
    print(f"\nNQ desk {r['date']}   prior close {r['prior_close']:.2f}", end="")
    if r["open"] is None:
        print("   (before the open: bands as points from the reference price)")
        for c in r["checks"]:
            print(f"  {c['uk']} UK ({c['time']} ET)  band {c['band_pts_from_ref']:7.1f} pts  ({c['sigma_pct']:.3f}%)")
        return
    print(f"   open {r['open']:.2f}   gap {r['gap_pts']:+.2f}   last {r['last']:.2f} at {r['last_time']} UK (delayed)")
    print("  UK     (ET)     upper      lower     band   status")
    for c in r["checks"]:
        print(f"  {c['uk']}  ({c['time']})  {c['upper']:9.2f}  {c['lower']:9.2f}  {c['band_pts']:6.1f}   {c.get('status', '')}"
              + (f"   px {c['price']:.2f} vwap {c['vwap']:.2f}" if "price" in c else ""))
    for e in r["events"]:
        print("  EVENT", json.dumps(e))
    p = r.get("position", {})
    print(f"  position: {'flat' if not p.get('side') else ('LONG' if p['side'] > 0 else 'SHORT')}"
          + (f" {p['micros']} MNQ from {p['entry']:.2f} at {p['since']}" if p.get("side") else ""))


def notify(msg):
    try:
        subprocess.run(["osascript", "-e", f'display notification "{msg}" with title "NQ desk"'], timeout=5)
    except Exception:
        pass


def log_events(r, seen):
    new = []
    for e in r.get("events", []):
        key = (r["date"], e["time"], e["action"])
        if key in seen:
            continue
        seen.add(key); new.append(e)
        pd.DataFrame([{"date": r["date"], **e}]).to_csv(LOG, mode="a", header=not os.path.exists(LOG), index=False)
    return new


def main():
    watch = "--watch" in sys.argv
    seen = set()
    if os.path.exists(LOG):
        try:
            old = pd.read_csv(LOG)
            seen = set(zip(old.date.astype(str), old.time.astype(str), old.action.astype(str)))
        except Exception:
            pass
    while True:
        try:
            r = analyse(fetch())
            json.dump(r, open(STATE, "w"), indent=1, default=str)
            show(r)
            for e in log_events(r, seen):
                notify(f"{e.get('uk', e['time'])} UK {e['action']} {e.get('micros', '')} MNQ @ {e['price']:.2f}")
        except Exception as ex:
            print("error:", ex, flush=True)
        now = pd.Timestamp.now(tz=NY)
        if not watch or now.hour * 60 + now.minute > 16 * 60 + 20:
            break
        sys.stdout.flush()
        time.sleep(60)


if __name__ == "__main__":
    main()
