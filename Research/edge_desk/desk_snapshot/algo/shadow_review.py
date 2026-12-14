"""Daily improvement review for the shadow book. Research and shadow only, no orders.

For every closed trade it asks what a fixed alternative would have done on the same trade: a stop at 1x or 2x the 14 day ATR known at entry, a time exit after 2 sessions (a fixed horizon known at entry),
a trailing stop of 2x ATR, half size, and scaling in (half at entry, half at the next close). The variants are fixed in advance; nothing here is tuned.
The score is growth: the sum of ln(1 + f x r) over the trades (f is the share of equity the trade used, r its return after the same costs), so half size is compared on risk as well as profit.
A running table by edge keeps the last 20, the last 60 and all live trades. A variant is FLAGGED only when it beats the rule over at least 60 live trades, over the last 60 AND over
all live trades, and also over the backtest trades (the same engine through the whole history, and in both halves of that history). A flag is a prompt to test it with the harness
(algo/harness.py); it never changes the book. With many edges and variants some will pass by luck, so a flag proves nothing by itself.
Overnight trades (close to the next open) have no price path inside the hold, so only half size applies to them.
"""
from __future__ import annotations
import json, math, os
import numpy as np, pandas as pd

VARIANTS = ["stop_1atr", "stop_2atr", "time_2", "trail_2atr", "half_size", "scale_in"]
LABEL = {"stop_1atr": "stop 1x ATR", "stop_2atr": "stop 2x ATR", "time_2": "time exit after 2 sessions", "trail_2atr": "trailing 2x ATR", "half_size": "half size", "scale_in": "scale in"}
MIN_FLAG_N = 60


def _g(f: float, r: float) -> float:
    x = 1 + f * r
    return math.log(x) if x > 1e-9 else -20.0


def trade_variants(P, tr: dict) -> dict:
    """Return per variant (on the full notional, after the same fees) for one closed trade. A variant that cannot apply to this trade is absent. 'rule' is always there."""
    sym = tr["symbol"]
    if tr.get("kind") == "option" or not P.has(sym): return {}
    side = 1 if str(tr["side"]) == "long" else -1; ie, ix = P.pos(sym, tr["entry_date"]), P.pos(sym, tr["exit_date"])
    if ie is None or ix is None or not tr["notional"]: return {}
    ent, ext = float(tr["entry_px"]), float(tr["exit_px"]); fee = float(tr["fees_usd"]) / float(tr["notional"])
    o, h, l, c = (P.arr(sym, k) for k in ("open", "high", "low", "close")); rule = side * (ext / ent - 1) - fee
    out = {"rule": rule, "half_size": 0.5 * rule}
    entry_close = tr["entry_fill"] == "close"; first = ie + 1 if entry_close else ie; exit_open = tr["exit_fill"] == "open"
    bars = list(range(first, ix + 1)); full = lambda k: not (k == ix and exit_open)
    atr = P.arr(sym, "atr14")[ie if entry_close else max(ie - 1, 0)]
    if atr == atr and atr > 0 and any(full(k) for k in bars):
        for m, name in ((1, "stop_1atr"), (2, "stop_2atr")):
            lvl, xp = ent - side * m * atr, None
            for k in bars:
                if side * (o[k] - lvl) <= 0: xp = o[k]; break
                if full(k) and side * ((l[k] if side > 0 else h[k]) - lvl) <= 0: xp = lvl; break
            out[name] = side * ((xp if xp is not None else ext) / ent - 1) - fee
        best, xp = ent, None
        for k in bars:
            lvl = best - side * 2 * atr
            if side * (o[k] - lvl) <= 0: xp = o[k]; break
            if full(k) and side * ((l[k] if side > 0 else h[k]) - lvl) <= 0: xp = lvl; break
            if full(k): best = max(best, c[k]) if side > 0 else min(best, c[k])
        out["trail_2atr"] = side * ((xp if xp is not None else ext) / ent - 1) - fee
    n = ix - ie
    if tr["exit_fill"] == "close" and n >= 2 and entry_close:
        out["time_2"] = side * (c[ie + 2] / ent - 1) - fee                       # fixed horizon known at entry, not half of the final holding time
        out["scale_in"] = 0.5 * rule + 0.5 * (side * (ext / c[ie + 1] - 1) - fee)
    return out


def _score(rows: list, var: str) -> tuple[int, float]:
    """(n applicable, growth difference variant minus rule in basis points of equity) over rows = [(f, variants dict)]."""
    n, d = 0, 0.0
    for f, v in rows:
        if var in v: n += 1; d += _g(f, v[var]) - _g(f, v["rule"])
    return n, 1e4 * d


def backtest_table(P, trades: list, W: dict, asof) -> dict:
    """Variant results on the unit engine's backtest trades (all history up to asof) per rule: n, growth difference in bp of equity at the edge's book weight, and for each half of the history."""
    out = {}; asof = pd.Timestamp(asof).date().isoformat(); by: dict = {}
    for t in trades:
        if t["exit_date"] > asof or t["rule"] == "bk_chan_pairs_ewa_ewc": continue
        w = (W.get("edges") or {}).get(t["rule"])
        if not w or w["frac"] <= 0: continue
        v = trade_variants(P, t)
        if v: by.setdefault(t["rule"], []).append((t["exit_date"], w["frac"] * float(t["notional"]), v))
    for rk, rows in by.items():
        rows.sort(key=lambda r: r[0]); half = len(rows) // 2; res = {"trades": len(rows)}
        for var in VARIANTS:
            n, d = _score([(f, v) for _, f, v in rows], var); n1, d1 = _score([(f, v) for _, f, v in rows[:half]], var); n2, d2 = _score([(f, v) for _, f, v in rows[half:]], var)
            res[var] = {"n": n, "delta_bp": round(d, 1), "h1_bp": round(d1, 1), "h2_bp": round(d2, 1)}
        out[rk] = res
    return out


def live_table(closed: pd.DataFrame, P, W: dict) -> dict:
    """Running table from the shadow book's own closed trades: last 20, last 60 and all, per edge and variant."""
    table = {}
    if closed is None or not len(closed): return table
    for edge, g in closed[closed.kind != "option"].groupby("edge"):
        g = g.sort_values("exit_date"); rows = []
        for r in g.to_dict("records"):
            f = float(r.get("frac_equity") or 0.0)
            if not f > 0: continue
            v = trade_variants(P, r)
            if v: rows.append((f, v))
        if not rows: continue
        ent = {"trades": len(rows)}
        for var in VARIANTS:
            n20, d20 = _score(rows[-20:], var); n60, d60 = _score(rows[-60:], var); na, da = _score(rows, var)
            ent[var] = {"n20": n20, "d20": round(d20, 1), "n60": n60, "d60": round(d60, 1), "n": na, "d": round(da, 1)}
        table[str(edge)] = ent
    return table


def flags(live: dict, bt: dict, rule_of: dict) -> list:
    """Variants that beat the rule over 60+ live trades (last 60 and all) and the backtest (all, and both halves). Empty most days, by design."""
    out = []
    for edge, ent in live.items():
        b = bt.get(rule_of.get(edge, edge))
        if not b: continue
        for var in VARIANTS:
            x, y = ent[var], b.get(var)
            if x["n"] >= MIN_FLAG_N and x["d60"] > 0 and x["d"] > 0 and y and y["delta_bp"] > 0 and y["h1_bp"] > 0 and y["h2_bp"] > 0:
                out.append(f"{edge}: {LABEL[var]} beat the rule over {x['n']} live trades ({x['d']:+.0f}bp of equity, last 60 {x['d60']:+.0f}bp) and the backtest ({y['delta_bp']:+.0f}bp, both halves positive). Test it with the harness before any change")
    return out


def regime_notes(P, D, feeds, gamma_mod=None) -> list:
    from algo import gamma
    D = pd.Timestamp(D); L = []
    L.append("Gamma proxy: " + gamma.describe("QQQ", D + pd.Timedelta(days=1)) + "; " + gamma.describe("SPY", D + pd.Timedelta(days=1)))
    try:
        def last(sym):
            d = P.f[sym]; k = d.index.searchsorted(D, side="right") - 1; return float(d["Close"].iloc[k])
        v, v3, v9 = last("^VIX"), last("^VIX3M"), last("^VIX9D")
        L.append(f"Vol term: VIX {v:.1f}, VIX/VIX3M {v / v3:.3f} ({'backwardation, stress' if v / v3 >= 1 else 'contango, calm'}), VIX9D/VIX {v9 / v:.3f} ({'short term fear above spot vol' if v9 / v > 1 else 'normal'})")
    except Exception as e: L.append(f"Vol term data unavailable ({type(e).__name__})")
    try:
        from algo import shadow_rules as R
        nxt = pd.Timestamp(R.next_session(D)); ev = feeds.events(nxt.date()) if feeds is not None else None
        today = feeds.events(D.date()) if feeds is not None else None
        L.append("Event days: " + (f"today {'none' if not today else ', '.join(sorted({e['event'] for e in today}))}; next session {nxt:%a %d %b} {'none' if not ev else ', '.join(sorted({e['event'] for e in ev}))}" if (ev is not None or today is not None)
                                   else "calendar unavailable, treat the next session as possibly an event day"))
        if nxt.weekday() == 4 and nxt.day <= 7: L.append(f"{nxt:%a %d %b} is the first Friday of the month (NFP by rule): the condor skips it")
    except Exception as e: L.append(f"Event calendar unavailable ({type(e).__name__})")
    return L


def daily(book, D, P, W: dict, feeds=None) -> tuple[str, dict]:
    """The report section and the flags. Writes the running table to <data>/shadow/review_table.json."""
    from algo import shadow_book as SB
    D = pd.Timestamp(D); ds = D.date().isoformat(); closed = SB._csv("closed_trades"); bt = (W or {}).get("review_backtest") or {}
    live = live_table(closed, P, W); rule_of = {n: n for n in live}
    fl = flags(live, bt if isinstance(bt, dict) and "error" not in bt else {}, rule_of)
    with open(os.path.join(SB.sdir(), "review_table.json"), "w") as f: json.dump({"date": ds, "live": live, "backtest": bt, "flags": fl}, f, indent=1)
    L = ["## Daily improvement review", ""]
    today = closed[(closed.exit_date == ds) & (closed.kind != "option")] if len(closed) else closed
    if len(today):
        L.append(f"Trades closed today: {len(today)}. What fixed alternatives would have done on each (growth difference against the rule, basis points of equity; blank means the variant does not apply):")
        L += ["", "| edge | symbol | net $ | " + " | ".join(LABEL[v] for v in VARIANTS) + " |", "|---|---|---|" + "---|" * len(VARIANTS)]
        for r in today.to_dict("records"):
            v = trade_variants(P, r); f = float(r.get("frac_equity") or 0.0); cells = []
            for var in VARIANTS: cells.append(f"{1e4 * (_g(f, v[var]) - _g(f, v['rule'])):+.1f}" if (var in v and f > 0) else "")   # NaN f gives an empty cell
            L.append(f"| {r['edge']} | {r['symbol']} | {r['net_usd']:+,.0f} | " + " | ".join(cells) + " |")
    else: L.append("No trades closed today.")
    if isinstance(bt, dict) and bt and "error" not in bt:
        L += ["", f"Backtest standing (all history up to {W.get('asof')}, each variant against the rule at the edge's book weight; growth difference in bp of equity over all its trades, positive means the variant beat the rule):", "",
              "| edge | trades | best variant | all | half 1 | half 2 | beats the rule in both halves |", "|---|---|---|---|---|---|---|"]
        for rk, b in sorted(bt.items()):
            cand = [v for v in VARIANTS if b[v]["n"]]; best = max(cand, key=lambda v: b[v]["delta_bp"]); y = b[best]
            both = [LABEL[v] for v in cand if b[v]["h1_bp"] > 0 and b[v]["h2_bp"] > 0]
            L.append(f"| {rk} | {b['trades']} | {LABEL[best]} | {y['delta_bp']:+.0f} | {y['h1_bp']:+.0f} | {y['h2_bp']:+.0f} | {', '.join(both) or 'none'} |")
    pairs = [(e, ent) for e, ent in live.items() if ent["trades"] >= 1]
    if pairs:
        L += ["", f"Running table (live shadow trades, growth difference against the rule in bp of equity, `n` trades the variant applies to). Backtest column: the same variant over the whole history up to {W.get('asof', 'the last weights date')} at the edge's book weight.", "",
              "| edge | live trades | best backtest variant | backtest bp (all / half 1 / half 2) | live last 20 | last 60 | all live |", "|---|---|---|---|---|---|---|"]
        for e, ent in sorted(pairs):
            b = bt.get(e) if isinstance(bt, dict) else None
            if not b: L.append(f"| {e} | {ent['trades']} | no backtest trades | | | | |"); continue
            best = max(VARIANTS, key=lambda v: b[v]["delta_bp"] if b[v]["n"] else -1e9); y, x = b[best], ent[best]
            L.append(f"| {e} | {ent['trades']} | {LABEL[best]} (n {y['n']}) | {y['delta_bp']:+.0f} / {y['h1_bp']:+.0f} / {y['h2_bp']:+.0f} | {x['d20']:+.1f} (n {x['n20']}) | {x['d60']:+.1f} (n {x['n60']}) | {x['d']:+.1f} (n {x['n']}) |")
    L += ["", "Flags (a variant must beat the rule over 60+ live trades AND the backtest, both halves): " + ("none. Most days there is nothing to flag, and that is the honest answer with a few weeks of trades." if not fl else "")]
    L += [f"* {x}" for x in fl]
    L += ["", "Regime notes", ""] + [f"* {x}" for x in regime_notes(P, D, feeds)]
    return "\n".join(L), {"flags": fl, "table": live}
