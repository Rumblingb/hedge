"""Entry and exit timing review for the rules the scoreboard marks MAKING MONEY. Report only: no live rule, weight or size is changed, and there is no send path.

For each such rule (close in, close out rules only) the live entry and live exit are compared with standard alternatives that were frozen BEFORE any result was looked at:
  entries  close   (live: buy the close of the signal day)        next_open  (buy the next session open)
  exits    live    (the rule's own exit)   time5  (sell the close 5 sessions after the signal)   atr3  (chandelier: close below the highest close since entry minus 3 x ATR14, at most 20 sessions)
           sma5    (signal reversal: first close above the 5 day average, at most 20 sessions)
So 2 x 4 = 8 variants (a variant identical to live is dropped). Costs and slippage are the live shadow book costs (shadow_rules.SLIP_BP, PROXY_BP for close fills, the rule's cost_bp per side) for every variant.
Procedure: the first 70 percent of the rule's sessions choose the variant with the best Sharpe of the daily marks. Only that chosen variant (and live, as the baseline) is then scored on the last 30 percent.
A winner is flagged only if it beats live out of sample on Sharpe AND the paired per trade improvement has t >= 1.65. Seven alternatives were tried per rule, so a flag is a lead for a pre registered test, never a reason to change the live rule.
Entry days and live exits come from algo/data/book_true_trades.json, prices from algo/data/cache.

  python3 -m algo.timing_review          write desk/TIMING_REVIEW.md
"""
from __future__ import annotations
import json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import scoreboard as SB

UK = ZoneInfo("Europe/London")
ROOT = SB.ROOT
SPLIT = 0.70
HOLD_TIME = 5
ATR_MULT, ATR_N, CAP = 3.0, 14, 20
SMA_N = 5
# rule -> (symbol, share of notional per lot). Only close in, close out rules are supported (the open based and overnight rules have no close vs next open question).
SPEC = {"IBS_QQQ": ("QQQ", 1.0), "TURN_OF_MONTH": ("SPY", 1.0), "SPY_NEG_GAMMA_5D": ("SPY", 0.2), "monday_rebound_qqq": ("QQQ", 1.0), "tlt_monthend_lastday": ("TLT", 1.0)}
ENTRIES = ("close", "next_open")
EXITS = ("live", "time5", "atr3", "sma5")


def out_path() -> str:
    return os.path.join(SB.out_dir(), "TIMING_REVIEW.md")


def load_px(sym: str) -> pd.DataFrame:
    d = pd.read_parquet(SB._read("cache", f"{sym}.parquet")); d.index = pd.to_datetime(d.index).normalize(); d = d[~d.index.duplicated()].sort_index()
    d = d.dropna(subset=["Open", "Close", "High", "Low"]); tr = pd.concat([d.High - d.Low, (d.High - d.Close.shift()).abs(), (d.Low - d.Close.shift()).abs()], axis=1).max(axis=1)
    d["atr"] = tr.rolling(ATR_N).mean(); d["sma"] = d.Close.rolling(SMA_N).mean(); return d


def load_trades(rule: str) -> list:
    t = json.load(open(SB._read("book_true_trades.json")))
    return [(pd.Timestamp(x["entry_date"]), pd.Timestamp(x["exit_date"])) for x in t if x["rule"] == rule]


def costs(rule: str, sym: str):
    from algo import shadow_rules as R
    return float(R.SLIP_BP.get(sym, 2.0)), float(R.PROXY_BP), float(R.RULES[rule]["cost_bp"])


def exit_index(d: pd.DataFrame, i: int, mode: str, j_live: int) -> int | None:
    n = len(d); C = d.Close.values
    if mode == "live": return j_live if j_live < n else None
    if mode == "time5": return i + HOLD_TIME if i + HOLD_TIME < n else None
    end = min(i + CAP, n - 1)
    if mode == "atr3":
        hi = C[i]
        for k in range(i + 1, end + 1):
            a = d.atr.values[k]
            if not np.isnan(a) and C[k] < hi - ATR_MULT * a: return k
            hi = max(hi, C[k])
        return end if i + CAP < n else None
    if mode == "sma5":
        for k in range(i + 1, end + 1):
            s = d.sma.values[k]
            if not np.isnan(s) and C[k] > s: return k
        return end if i + CAP < n else None
    raise ValueError(mode)


def trade_path(d: pd.DataFrame, rule: str, sym: str, share: float, i: int, j: int, entry: str) -> tuple[dict, float]:
    """Daily unit returns (times share) of one trade as {session index: return}, plus the whole trade return per unit notional. Same cost model as the live shadow book."""
    slip, proxy, cost = costs(rule, sym); O, C = d.Open.values, d.Close.values; out = {}
    if entry == "close": pin = C[i] * (1 + (slip + proxy) / 1e4); k0 = i + 1; out[i] = -share * cost / 1e4
    else:
        if i + 1 > j: return {}, 0.0
        pin = O[i + 1] * (1 + slip / 1e4); k0 = i + 1; out[i + 1] = -share * cost / 1e4
    last = pin; tot = 0.0
    first = k0 if entry == "close" else i + 1
    for k in range(first, j + 1):
        px = C[k] * (1 - (slip + proxy) / 1e4) if k == j else C[k]
        r = px / last - 1; out[k] = out.get(k, 0.0) + share * r; tot += r; last = px
    out[j] = out.get(j, 0.0) - share * cost / 1e4; tot -= 2 * cost / 1e4
    return out, tot


def variant(rule: str, entry: str, exit_: str) -> dict:
    """Daily mark series (indexed by date) and per signal trade returns for one variant of one rule."""
    sym, share = SPEC[rule]; d = load_px(sym); pos = {t: n for n, t in enumerate(d.index)}; days = {}; trades = {}
    for ent, ex in load_trades(rule):
        if ent not in pos or ex not in pos: continue
        i, jl = pos[ent], pos[ex]; j = exit_index(d, i, exit_, jl)
        if j is None or j <= i: continue
        path, tot = trade_path(d, rule, sym, share, i, j, entry)
        for k, r in path.items(): days[k] = days.get(k, 0.0) + r
        trades[ent] = tot
    s = pd.Series({d.index[k]: r for k, r in days.items()}).sort_index() if days else pd.Series(dtype=float)
    return {"daily": s, "trades": pd.Series(trades).sort_index()}


def _stats(s: pd.Series, idx: pd.DatetimeIndex, tr: pd.Series) -> dict:
    x = s.reindex(idx).fillna(0.0).values
    return {"sharpe": SB.sharpe(x), "mean_trade_bp": 1e4 * float(tr.mean()) if len(tr) else float("nan"), "n": int(len(tr)), "hit": float((tr > 0).mean()) if len(tr) else float("nan"), "max_dd": SB.max_dd(x), "total": float(np.expm1(SB._lg(x).sum()))}


def review_rule(rule: str, df: pd.DataFrame) -> dict:
    sym, share = SPEC[rule]; live_s = df[rule]; first = live_s[live_s != 0].index[0]; sess = df.index[df.index >= first]; cut = sess[int(SPLIT * len(sess))]
    i1, i2 = sess[sess < cut], sess[sess >= cut]; res = {}; seen = set()
    for en in ENTRIES:
        for ex in EXITS:
            v = variant(rule, en, ex)
            sig = (tuple(np.round(v["daily"].values, 10)), tuple(v["trades"].index)) if len(v["daily"]) else None
            if (en, ex) != ("close", "live") and sig in seen: continue                   # identical to a variant already counted (for example time5 on a rule whose live exit is 5 sessions)
            seen.add(sig); res[(en, ex)] = v
    live = res[("close", "live")]
    t1 = lambda v: v["trades"][v["trades"].index < cut]; t2 = lambda v: v["trades"][v["trades"].index >= cut]
    first_tab = {k: _stats(v["daily"], i1, t1(v)) for k, v in res.items()}
    best = max(first_tab, key=lambda k: (first_tab[k]["sharpe"] if not np.isnan(first_tab[k]["sharpe"]) else -9))
    chosen = res[best]; out = {"rule": rule, "symbol": sym, "cut": str(cut.date()), "first": str(first.date()), "variants": {f"{k[0]} + {k[1]}": v for k, v in first_tab.items()}, "chosen": f"{best[0]} + {best[1]}", "live": "close + live",
                               "chosen_is_live": best == ("close", "live"), "n_variants": len(res)}
    a = res[("close", "live")]["daily"].reindex(sess).fillna(0.0); b = df[rule].reindex(sess).fillna(0.0)
    out["replica_corr"] = float(np.corrcoef(a.values, b.values)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")
    out["replica_total_gap"] = float(np.expm1(SB._lg(a.values).sum()) - np.expm1(SB._lg(b.values).sum()))
    out["live_oos"] = _stats(live["daily"], i2, t2(live)); out["chosen_oos"] = _stats(chosen["daily"], i2, t2(chosen))
    if not out["chosen_is_live"]:
        common = t2(chosen).index.intersection(t2(live).index); dlt = (t2(chosen)[common] - t2(live)[common]).values
        out["paired_n"] = int(len(dlt)); out["paired_mean_bp"] = 1e4 * float(dlt.mean()) if len(dlt) else float("nan")
        out["paired_t"] = float(dlt.mean() / (dlt.std(ddof=1) / np.sqrt(len(dlt)))) if len(dlt) > 2 and dlt.std(ddof=1) > 0 else float("nan")
        wins = out["chosen_oos"]["sharpe"] > out["live_oos"]["sharpe"] and out["paired_t"] >= SB.T_ONE_SIDED_5
        out["flag"] = "WINS OUT OF SAMPLE" if wins else "does not confirm out of sample"
    else:
        out["flag"] = "live was already the best on the first 70 percent"
    return out


def build(now: datetime | None = None, sb: dict | None = None) -> dict:
    now = now or datetime.now(UK); sb = sb or SB.build(now); df = SB.load_series()
    mm = sorted(k for k, r in sb["rows"].items() if r["verdict"] == "MAKING MONEY" and r["in_book"])
    res = [review_rule(k, df) for k in mm if k in SPEC]; skipped = [k for k in mm if k not in SPEC]
    return {"generated_uk": now.strftime("%Y-%m-%d %H:%M"), "asof": sb["asof"], "rules": res, "skipped": skipped, "making_money": mm}


def render(o: dict) -> str:
    f, p = SB._f, SB._p
    L = ["# Entry and exit timing review", "", f"Generated {o['generated_uk']} UK by python3 -m algo.timing_review (weekly blackbox phase). Report only: no live rule is changed.", "",
         "Rules reviewed: the scoreboard's MAKING MONEY rules that are in the book: " + (", ".join(o["making_money"]) or "none") + ".", ""]
    if o["skipped"]: L += ["Not reviewed (open based or overnight fills, so a close versus next open question does not apply): " + ", ".join(o["skipped"]) + ".", ""]
    L += ["Frozen alternatives (decided before looking): entry at the close (live) or the next open; exit by the live rule, a 5 session time exit, a 3 ATR chandelier trailing stop (at most 20 sessions), or signal reversal (first close above the 5 day average, at most 20 sessions). Same costs and slippage as the live shadow book for every variant. The first 70 percent of each rule's sessions picks the variant with the best Sharpe; only that pick and the live rule are scored on the last 30 percent. A winner needs a better out of sample Sharpe AND a paired per trade improvement of t 1.65 or more. With about seven alternatives tried per rule, treat any flag as a lead for a pre registered test.", ""]
    for r in o["rules"]:
        L += [f"## {r['rule']} ({r['symbol']})", "", f"Sessions from {r['first']}; split at {r['cut']} (70 percent before, 30 percent after). Replica check: the live variant's daily marks correlate {f(r['replica_corr'], 3)} with the scoreboard's true marks (total return gap {p(r['replica_total_gap'])}).", "",
              "First 70 percent, all variants:", "", "| Entry + exit | Sharpe | Mean bp per trade | Trades | Hit rate | Max DD |", "|---|---|---|---|---|---|"]
        for k, v in sorted(r["variants"].items(), key=lambda kv: -(kv[1]["sharpe"] if not np.isnan(kv[1]["sharpe"]) else -9)):
            L.append(f"| {k}{' (live)' if k == r['live'] else ''}{' (CHOSEN)' if k == r['chosen'] else ''} | {f(v['sharpe'])} | {f(v['mean_trade_bp'], 1)} | {v['n']} | {p(v['hit'], 0)} | {p(v['max_dd'])} |")
        lo, co = r["live_oos"], r["chosen_oos"]
        L += ["", "Last 30 percent (the chosen variant and live only):", "", "| Variant | Sharpe | Mean bp per trade | Trades | Hit rate | Max DD |", "|---|---|---|---|---|---|",
              f"| live (close + live) | {f(lo['sharpe'])} | {f(lo['mean_trade_bp'], 1)} | {lo['n']} | {p(lo['hit'], 0)} | {p(lo['max_dd'])} |"]
        if not r["chosen_is_live"]: L.append(f"| chosen ({r['chosen']}) | {f(co['sharpe'])} | {f(co['mean_trade_bp'], 1)} | {co['n']} | {p(co['hit'], 0)} | {p(co['max_dd'])} |")
        L += ["", f"Result: **{r['flag']}**." + ("" if r["chosen_is_live"] else f" Paired per trade improvement {f(r['paired_mean_bp'], 1)} bp over {r['paired_n']} trades, t {f(r['paired_t'], 1)}. Live rule NOT changed."), ""]
    if not o["rules"]: L += ["No rule to review."]
    return "\n".join(L) + "\n"


def headline(o: dict) -> str:
    if not o["rules"]: return "no MAKING MONEY rule with a close in, close out structure to review"
    bits = [f"{r['rule']}: {r['flag']}" + ("" if r["chosen_is_live"] else f" (chosen {r['chosen']})") for r in o["rules"]]
    return "; ".join(bits)


def write(now: datetime | None = None) -> str:
    o = build(now); p = out_path(); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(render(o)); return p


def main(argv=None) -> int:
    o = build(); p = out_path(); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(render(o)); print(f"wrote {p}"); print(headline(o)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
