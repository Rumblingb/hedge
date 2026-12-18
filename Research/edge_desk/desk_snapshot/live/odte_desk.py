"""QQQ 0DTE strangle paper desk: the pre registered July study, run live on paper.

Rule (lse-edge/options/PREREGISTRATION.md, H5/H7 cell): at 15:00 New York sell the
same day expiry call and put nearest 30 delta, hedge the net delta with QQQ shares
every 30 minutes, hold to the 16:00 close. Costs: $0.65 commission per option leg,
1 cent slippage per leg, half a cent per share hedged.

Yahoo option quotes are about 15 minutes late, so each step runs 16 minutes after
its clock time using quotes from that time:  entry 15:16 (15:00 prices), hedge
15:46 (15:30 prices), settle 16:20 (16:00 close). Paper record only.
  python3 live/odte_desk.py entry | hedge | settle | status
"""
from __future__ import annotations
import os, sys, json, math
import numpy as np, pandas as pd, yfinance as yf

NY = "America/New_York"
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "odte_state.json")
JOURNAL = os.path.join(HERE, "odte_journal.csv")
COMM, SLIP, SHARE_HS, TARGET = 0.65, 0.01, 0.005, 0.30
YEAR_MIN = 252 * 390                       # trading time, as in the study


def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs(S, K, T, v, kind):
    if T <= 0 or v <= 0:
        return max(0.0, (S - K) if kind == "c" else (K - S)), (1.0 if (kind == "c" and S > K) else (-1.0 if kind == "p" and S < K else 0.0))
    d1 = (math.log(S / K) + 0.5 * v * v * T) / (v * math.sqrt(T)); d2 = d1 - v * math.sqrt(T)
    if kind == "c":
        return S * ncdf(d1) - K * ncdf(d2), ncdf(d1)
    return K * ncdf(-d2) - S * ncdf(-d1), ncdf(d1) - 1


def implied(price, S, K, T, kind):
    lo, hi = 1e-3, 5.0
    if price <= max(0.0, (S - K) if kind == "c" else (K - S)) + 1e-4:
        return None
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if bs(S, K, T, mid, kind)[0] > price:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def spot_at(minute):
    d = yf.download("QQQ", period="1d", interval="1m", progress=False, prepost=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d.index = d.index.tz_convert(NY)
    m = d.index.hour * 60 + d.index.minute
    row = d[m <= minute]
    return float(row.Close.iloc[-1]), str(row.index[-1])


def deltas(S, legs, minute):
    T = max(16 * 60 - minute, 0) / YEAR_MIN
    return sum(-bs(S, l["K"], T, l["iv"], l["kind"])[1] for l in legs) * 100   # short options, per strangle


def entry():
    today = pd.Timestamp.now(tz=NY).date()
    t = yf.Ticker("QQQ")
    if str(today) not in t.options:
        print("no same day expiry today"); return
    S, ts = spot_at(900)
    T = 60 / YEAR_MIN
    ch = t.option_chain(str(today)); legs = []
    for kind, df in (("c", ch.calls), ("p", ch.puts)):
        df = df[(df.bid > 0) & (df.ask > 0)].copy()
        df["mid"] = (df.bid + df.ask) / 2
        df["iv"] = [implied(m, S, k, T, kind) for m, k in zip(df.mid, df.strike)]
        df = df.dropna(subset=["iv"])
        df["delta"] = [bs(S, k, T, v, kind)[1] for k, v in zip(df.strike, df.iv)]
        r = df.iloc[(df.delta.abs() - TARGET).abs().argmin()]
        legs.append({"kind": kind, "K": float(r.strike), "mid": float(r.mid), "bid": float(r.bid), "ask": float(r.ask),
                     "iv": float(r.iv), "delta": float(r.delta), "symbol": r.contractSymbol})
    credit = sum(l["mid"] - SLIP for l in legs) * 100
    net = deltas(S, legs, 900)
    st = {"date": str(today), "spot_entry": S, "spot_time": ts, "legs": legs, "credit": round(credit, 2),
          "shares": round(-net, 2), "hedge_log": [[900, S, round(-net, 2)]],
          "hedge_cost": round(abs(net) * SHARE_HS, 2)}
    json.dump(st, open(STATE, "w"), indent=1)
    print(json.dumps(st, indent=1))
    return st


def hedge(minute=930):
    st = json.load(open(STATE))
    S, _ = spot_at(minute)
    target = -deltas(S, st["legs"], minute)
    trade = target - st["shares"]
    st["hedge_log"].append([minute, S, round(target, 2)])
    st["hedge_cost"] = round(st["hedge_cost"] + abs(trade) * SHARE_HS, 2)
    st["shares"] = round(target, 2)
    json.dump(st, open(STATE, "w"), indent=1)
    print(f"hedge at {minute // 60}:{minute % 60:02d}  QQQ {S:.2f}  shares {target:+.1f}")
    return st


def settle():
    st = json.load(open(STATE))
    S, ts = spot_at(959)
    settle_cost = sum(max(0.0, (S - l["K"]) if l["kind"] == "c" else (l["K"] - S)) for l in st["legs"]) * 100
    log = st["hedge_log"] + [[960, S, 0.0]]
    hedge_pnl = sum(log[i][2] * (log[i + 1][1] - log[i][1]) for i in range(len(log) - 1))
    costs = 2 * COMM + st["hedge_cost"] + abs(st["shares"]) * SHARE_HS
    pnl = st["credit"] - settle_cost + hedge_pnl - costs
    row = {"date": st["date"], "spot_entry": st["spot_entry"], "close": S, "k_call": st["legs"][0]["K"],
           "k_put": st["legs"][1]["K"], "credit": st["credit"], "settle_cost": round(settle_cost, 2),
           "hedge_pnl": round(hedge_pnl, 2), "costs": round(costs, 2), "pnl": round(pnl, 2)}
    j = pd.read_csv(JOURNAL) if os.path.exists(JOURNAL) else pd.DataFrame()
    if j.empty or not (j.date.astype(str) == st["date"]).any():
        pd.DataFrame([row]).to_csv(JOURNAL, mode="a", header=not os.path.exists(JOURNAL), index=False)
    print(json.dumps(row))
    return row


if __name__ == "__main__":
    {"entry": entry, "hedge": hedge, "settle": settle,
     "status": lambda: print(open(STATE).read() if os.path.exists(STATE) else "no position")}[sys.argv[1] if len(sys.argv) > 1 else "status"]()
