"""Capital and payout plan: what to do with each payout, when sizes may grow, and an honest projected range. Files only: no broker, no key, no order, never changes a size on its own.

  python3 -m algo.capital            print the plan state
  python3 -m algo.capital write      rewrite desk/CAPITAL_PLAN.md (the monthly blackbox phase does this)
  python3 -m algo.capital split 1200 split one amount with the payout split, nothing is saved

Inputs a person controls: algo/data/capital_policy.json (the numbers), algo/data/payouts.csv (every payout or milestone, typed by Rajiv, NEVER inferred).
Sizes: the size dial (algo/data/capital_state.json) only moves up one step at a time and only when every gate is open (see growth_gate). It is advice for a person, no execution code reads it.
Projection: a block bootstrap of daily returns, replay and forward kept apart. Replay is in sample and a bull run, so it is the optimistic end; the haircut line halves the average return.
Forward shows a range only after min_forward_days sessions, before that it says how many days exist.
"""
from __future__ import annotations
import csv, hashlib, json, math, os, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK = ZoneInfo("Europe/London")
BUCKETS = ("reserve", "new_combine_fees", "alpaca_core", "alpaca_tilts")
KINDS = ("payout", "milestone")
DEFAULT_POLICY = {
    "version": 1, "currency": "USD", "status": "DRAFT for Rajiv to review",
    "payout_split": {"reserve": 0.40, "new_combine_fees": 0.20, "alpaca_core": 0.25, "alpaca_tilts": 0.15},
    "milestone_split": {"reserve": 0.25, "new_combine_fees": 0.0, "alpaca_core": 0.50, "alpaca_tilts": 0.25},
    "reserve_target_usd": 3000.0,
    "combine_fee_unit_usd": 100.0, "combine_fee_note": "placeholder, set it from your Topstep invoices",
    "growth": {"base_size": 1.0, "max_size": 2.0, "step": 0.25, "min_forward_days": 60, "min_forward_trades": 30, "min_months_between_steps": 1,
               "max_drawdown_to_grow": 0.05, "reset_to_base_at_drawdown": 0.15, "loss_streak_days": 5, "loss_streak_trades": 4, "cooldown_sessions": 20,
               "require_stage": ["SMALL_LIVE", "FULL"], "require_evidence": ["FORWARD_SUPPORTED"]},
    "projection": {"horizons_days": [252, 756], "paths": 4000, "block_days": 10, "seed": 7, "haircut": 0.5, "assumed_monthly_add_usd": 0.0},
}


def data_dir() -> str: return journal.data_dir()
def policy_path() -> str: return os.path.join(data_dir(), "capital_policy.json")
def payouts_path() -> str: return os.path.join(data_dir(), "payouts.csv")
def state_path() -> str: return os.path.join(data_dir(), "capital_state.json")


def plan_path() -> str:
    return os.path.join(data_dir(), "CAPITAL_PLAN.md") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "CAPITAL_PLAN.md")


def ensure_files() -> list:
    """Create the policy and an empty payouts file once. Never overwrites a file a person has edited."""
    made = []; os.makedirs(data_dir(), exist_ok=True)
    if not os.path.exists(policy_path()):
        with open(policy_path(), "w") as f: json.dump(DEFAULT_POLICY, f, indent=1)
        made.append("capital_policy.json")
    if not os.path.exists(payouts_path()):
        with open(payouts_path(), "w", newline="") as f: csv.writer(f).writerow(["date", "account", "kind", "amount", "currency", "note"])
        made.append("payouts.csv")
    return made


def _merge(base, user):
    out = json.loads(json.dumps(base))
    for k, v in (user or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict): out[k] = _merge(out[k], v)
        else: out[k] = v
    return out


def load_policy() -> dict:
    """{"policy": dict, "valid": bool, "problems": [...]}. An invalid policy applies no split and blocks growth until a person fixes it."""
    ensure_files(); problems = []
    try: user = json.load(open(policy_path()))
    except (OSError, ValueError) as e: return {"policy": json.loads(json.dumps(DEFAULT_POLICY)), "valid": False, "problems": [f"capital_policy.json unreadable ({type(e).__name__})"]}
    pol = _merge(DEFAULT_POLICY, user)
    for name in ("payout_split", "milestone_split"):
        sp = pol[name]; vals = [sp.get(b) for b in BUCKETS]
        if any(not isinstance(v, (int, float)) or v < 0 or v != v for v in vals) or abs(sum(vals) - 1.0) > 1e-6: problems.append(f"{name} must have {', '.join(BUCKETS)}, each 0 or more, adding up to 1 (now {sum(v for v in vals if isinstance(v, (int, float))):.4f})")
    g = pol["growth"]
    if not (0 < g["step"] <= 1 and g["base_size"] > 0 and g["max_size"] >= g["base_size"]): problems.append("growth: need 0 < step <= 1 and max_size >= base_size > 0")
    if not (0 <= g["max_drawdown_to_grow"] < g["reset_to_base_at_drawdown"] <= 1): problems.append("growth: max_drawdown_to_grow must be below reset_to_base_at_drawdown")
    if not (isinstance(pol["reserve_target_usd"], (int, float)) and pol["reserve_target_usd"] >= 0 and pol["combine_fee_unit_usd"] > 0): problems.append("reserve_target_usd must be 0 or more and combine_fee_unit_usd above 0")
    return {"policy": pol, "valid": not problems, "problems": problems}


# ------------------------------------------------------------------ payouts and the split
def load_payouts() -> dict:
    """{"rows": [valid rows by date], "problems": [...]}. A bad line is reported and ignored, never fixed or guessed."""
    ensure_files(); rows, problems = [], []
    with open(payouts_path(), newline="") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):
            if not any((v or "").strip() for v in r.values()): continue
            try:
                d = date.fromisoformat((r.get("date") or "").strip()); amt = float((r.get("amount") or "").replace(",", "")); kind = (r.get("kind") or "").strip().lower()
                if not (amt > 0 and amt == amt and amt != float("inf")): raise ValueError("amount must be above 0")
                if kind not in KINDS: raise ValueError(f"kind must be {' or '.join(KINDS)}")
                if not (r.get("account") or "").strip(): raise ValueError("account is empty")
            except (ValueError, TypeError) as e: problems.append(f"payouts.csv line {n}: {e}"); continue
            key = hashlib.sha256("|".join((r.get(c) or "").strip() for c in ("date", "account", "kind", "amount")).encode()).hexdigest()[:10]
            rows.append({"id": key, "date": d, "account": r["account"].strip(), "kind": kind, "amount": amt, "currency": (r.get("currency") or "USD").strip() or "USD", "note": (r.get("note") or "").strip()})
    return {"rows": sorted(rows, key=lambda x: (x["date"], x["id"])), "problems": problems}


def split(amount: float, kind: str, policy: dict, reserve_so_far: float = 0.0) -> dict:
    """Split one amount. The reserve takes its share only up to reserve_target_usd, the rest of that share goes to the Alpaca core. Returns dollars per bucket plus how many combine fees it funds."""
    sp = policy["milestone_split"] if kind == "milestone" else policy["payout_split"]; out = {b: amount * float(sp[b]) for b in BUCKETS}
    room = max(0.0, float(policy["reserve_target_usd"]) - reserve_so_far)
    if out["reserve"] > room: out["alpaca_core"] += out["reserve"] - room; out["reserve"] = room
    out["combine_fees_funded"] = int(out["new_combine_fees"] // float(policy["combine_fee_unit_usd"]))
    return out


def allocations(policy: dict, rows: list) -> dict:
    """Every recorded row split in order, plus totals. Derived from payouts.csv each time, so it can never drift from what was recorded."""
    tot = {b: 0.0 for b in BUCKETS}; per = []
    for r in rows:
        a = split(r["amount"], r["kind"], policy, tot["reserve"])
        for b in BUCKETS: tot[b] += a[b]
        per.append(dict(r, **a))
    return {"rows": per, "totals": tot, "amount": sum(r["amount"] for r in rows), "combine_fees_funded": int(tot["new_combine_fees"] // float(policy["combine_fee_unit_usd"]))}


# ------------------------------------------------------------------ growth gate and the size dial
def _equity_rows() -> list:
    p = os.path.join(data_dir(), "shadow", "equity.csv")
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def loss_streaks(policy: dict, rows: list | None = None) -> dict:
    """Trailing run of losing sessions in the shadow book, the trailing run of losing forward trades, and sessions since the last streak ended."""
    g = policy["growth"]; rows = _equity_rows() if rows is None else rows; pnl = [float(r["pnl_day"]) for r in rows]
    run = 0
    for v in reversed(pnl):
        if v < 0: run += 1
        else: break
    last_end, cur = None, 0
    for i, v in enumerate(pnl):
        if v < 0: cur += 1
        else:
            if cur >= g["loss_streak_days"]: last_end = i
            cur = 0
    if cur >= g["loss_streak_days"]: last_end = len(pnl)
    since = (len(pnl) - last_end) if last_end is not None else None
    trades = []
    for e in journal.all_edges():
        for r in journal.settled(e):
            if journal.is_forward(r):
                try: trades.append((r.get("exit_date") or r.get("date") or "", float(r["result_bp"])))
                except (TypeError, ValueError): continue
    trades.sort(); tr_run = 0
    for _, v in reversed(trades):
        if v < 0: tr_run += 1
        else: break
    return {"loss_days_now": run, "loss_trades_now": tr_run, "forward_trades": len(trades), "sessions_since_streak": since, "sessions": len(pnl)}


def candidates(policy: dict) -> list:
    """Edges allowed to grow: ladder stage and evidence receipt status both meet the policy. Nothing is guessed: no receipt means none."""
    from algo import ladder
    g = policy["growth"]; out = []
    try: names = list(ladder.load()["edges"])
    except Exception: return out
    for n in names:
        if ladder.stage_of(n) in g["require_stage"] and ladder.evidence_label(n) in g["require_evidence"]: out.append(n)
    return out


def growth_gate(policy_info: dict | None = None, now: datetime | None = None) -> dict:
    """{"allowed": bool, "reasons": [why not], "inputs": {...}}. Growth needs every gate open; any closed gate is a plain reason."""
    from algo import accounts
    pi = policy_info or load_policy(); pol = pi["policy"]; g = pol["growth"]; now = now or datetime.now(UK); why = []
    if not pi["valid"]: why.append("the policy file is invalid: " + "; ".join(pi["problems"]))
    sh = accounts.shadow_snapshot(); ls = loss_streaks(pol); st = load_state(); cand = candidates(pol)
    hard = [c for c in accounts.check_limits() if c["level"] == "HARD"]
    if hard: why.append(f"{len(hard)} hard risk limit(s) breached: " + "; ".join(f"{c['where']}: {c['msg']}" for c in hard[:3]))
    if not sh.get("available"): why.append("shadow book not available: " + str(sh.get("why")))
    else:
        if sh["governor"] < 1.0: why.append(f"the drawdown governor is at x{sh['governor']:.2f}")
        if sh["drawdown"] > g["max_drawdown_to_grow"]: why.append(f"drawdown {100 * sh['drawdown']:.1f}% is above the {100 * g['max_drawdown_to_grow']:.0f}% allowed for growth")
        if sh["days"] < g["min_forward_days"]: why.append(f"only {sh['days']} shadow sessions of forward data, {g['min_forward_days']} needed")
    if ls["loss_days_now"] >= g["loss_streak_days"]: why.append(f"a loss streak is running: {ls['loss_days_now']} losing sessions in a row")
    if ls["loss_trades_now"] >= g["loss_streak_trades"]: why.append(f"the last {ls['loss_trades_now']} forward trades all lost")
    if ls["sessions_since_streak"] is not None and ls["sessions_since_streak"] < g["cooldown_sessions"]: why.append(f"only {ls['sessions_since_streak']} sessions since the last loss streak, {g['cooldown_sessions']} needed")
    if ls["forward_trades"] < g["min_forward_trades"]: why.append(f"only {ls['forward_trades']} forward settled trades, {g['min_forward_trades']} needed")
    if not cand: why.append(f"no edge is at {'/'.join(g['require_stage'])} with evidence {'/'.join(g['require_evidence'])} (growth in live size needs Rajiv's promotion and forward proof)")
    if st.get("last_step_date"):
        try:
            m = (now.year - int(st["last_step_date"][:4])) * 12 + now.month - int(st["last_step_date"][5:7])
            if m < g["min_months_between_steps"]: why.append(f"the last step was {st['last_step_date']}, at least {g['min_months_between_steps']} month(s) between steps")
        except ValueError: pass
    if st["size_multiplier"] >= g["max_size"] - 1e-9: why.append(f"already at the maximum size x{g['max_size']}")
    return {"allowed": not why, "reasons": why, "inputs": {"shadow": {k: sh.get(k) for k in ("drawdown", "governor", "days", "equity")}, "streaks": ls, "candidates": cand}}


def load_state() -> dict:
    try: s = json.load(open(state_path()))
    except (OSError, ValueError): s = {}
    s.setdefault("size_multiplier", float(DEFAULT_POLICY["growth"]["base_size"])); s.setdefault("last_step_date", None); s.setdefault("history", []); return s


def decide(now: datetime | None = None, apply: bool = False, policy_info: dict | None = None) -> dict:
    """The monthly size decision: grow one step only when every gate is open, cut to base size after a deep drawdown, otherwise hold. apply=True saves it (the monthly phase does)."""
    pi = policy_info or load_policy(); pol = pi["policy"]; g = pol["growth"]; now = now or datetime.now(UK); gate = growth_gate(pi, now); st = load_state(); cur = float(st["size_multiplier"]); new, action = cur, "hold"
    dd = (gate["inputs"]["shadow"] or {}).get("drawdown")
    if pi["valid"] and dd is not None and dd >= g["reset_to_base_at_drawdown"] and cur > g["base_size"]: new, action = float(g["base_size"]), "cut"
    elif gate["allowed"]: new, action = min(g["max_size"], round(cur + g["step"], 6)), "grow"
    res = {"action": action, "from": cur, "to": new, "gate": gate, "when": now.strftime("%Y-%m-%d")}
    if apply and action != "hold":
        st["size_multiplier"] = new; st["history"] = (st["history"] + [{"date": res["when"], "action": action, "from": cur, "to": new, "reasons": gate["reasons"]}])[-60:]
        if action == "grow": st["last_step_date"] = res["when"]
        with open(state_path(), "w") as f: json.dump(st, f, indent=1)
    return res


# ------------------------------------------------------------------ projection
def shadow_replay_returns(since: str = "2016-01-01") -> pd.Series:
    """Daily returns of the shadow book sized with today's weights over history (algo/data/book_true_series.parquet, true daily marks). In sample, days before a rule existed count as flat."""
    S = pd.read_parquet(os.path.join(data_dir(), "book_true_series.parquet")); W = json.load(open(os.path.join(data_dir(), "shadow", "weights.json")))["edges"]
    cols = [k for k, v in W.items() if v["frac"] > 0 and k in S.columns]
    port = sum(S[k].fillna(0.0) * W[k]["frac"] for k in cols); port.index = pd.to_datetime(port.index)
    return port[port.index >= pd.Timestamp(since)]


def shadow_forward_returns() -> pd.Series:
    rows = _equity_rows()
    return pd.Series([float(r["pnl_pct"]) / 100 for r in rows], index=pd.to_datetime([r["date"] for r in rows]), dtype=float)


def bootstrap(r, horizons, paths=4000, block=10, seed=7, monthly_add=0.0, start=1.0) -> dict:
    """Block bootstrap of daily returns. Returns, per horizon in sessions, the 5, 25, 50, 75 and 95 percent equity multiples, P(ending below start) and P(a drawdown of 20 percent or more)."""
    r = np.asarray(r, float); r = r[np.isfinite(r)]; n = len(r); rng = np.random.default_rng(seed); H = max(horizons); out = {}
    if n < block * 3: return {"error": f"only {n} returns"}
    nb = math.ceil(H / block); idx = (rng.integers(0, n - block + 1, size=(paths, nb))[:, :, None] + np.arange(block)[None, None, :]).reshape(paths, -1)[:, :H]
    R = r[idx]; eq = np.empty_like(R); e = np.full(paths, float(start))
    for t in range(H):
        e = e * (1 + R[:, t]) + (monthly_add if (t + 1) % 21 == 0 else 0.0); eq[:, t] = e
    peak = np.maximum.accumulate(eq, axis=1); dd = 1 - eq / peak
    for h in horizons:
        v = eq[:, h - 1]; q = np.percentile(v, [5, 25, 50, 75, 95])
        out[str(h)] = {"p5": float(q[0]), "p25": float(q[1]), "p50": float(q[2]), "p75": float(q[3]), "p95": float(q[4]), "p_below_start": float((v < start).mean()), "p_dd20": float((dd[:, :h].max(axis=1) >= 0.20).mean())}
    return out


def projection(policy: dict, start_equity: float) -> dict:
    """Replay (plain and haircut) and forward, kept apart. Multiples of start_equity; start_equity itself comes from the caller."""
    pr = policy["projection"]; hz = pr["horizons_days"]; out = {"start_equity": start_equity, "horizons": hz, "sources": {}}
    srcs = {"shadow_book": (shadow_replay_returns, shadow_forward_returns)}
    for name, (rep, fwd) in srcs.items():
        d = {}
        try:
            r = rep(); d["replay_days"] = int(len(r)); d["replay_mean_bp"] = float(r.mean() * 1e4)
            d["replay"] = bootstrap(r.to_numpy(), hz, pr["paths"], pr["block_days"], pr["seed"], pr["assumed_monthly_add_usd"] / max(start_equity, 1.0))
            d["replay_haircut"] = bootstrap((r - pr["haircut"] * r.mean()).to_numpy(), hz, pr["paths"], pr["block_days"], pr["seed"], pr["assumed_monthly_add_usd"] / max(start_equity, 1.0))
        except Exception as e: d["replay_error"] = f"{type(e).__name__}: {str(e)[:80]}"
        try:
            f = fwd(); d["forward_days"] = int(len(f))
            d["forward"] = bootstrap(f.to_numpy(), hz, pr["paths"], min(pr["block_days"], max(1, len(f) // 4)), pr["seed"], pr["assumed_monthly_add_usd"] / max(start_equity, 1.0)) if len(f) >= policy["growth"]["min_forward_days"] else None
        except Exception as e: d["forward_error"] = f"{type(e).__name__}: {str(e)[:80]}"
        out["sources"][name] = d
    p2 = os.path.join(data_dir(), "portfolio2", "replay_daily.csv")
    if os.path.exists(p2):
        try:
            r = pd.read_csv(p2, index_col=0, parse_dates=True)["ret"]
            out["sources"]["ai_core_tilts"] = {"replay_days": int(len(r)), "replay_mean_bp": float(r.mean() * 1e4), "replay": bootstrap(r.to_numpy(), hz, pr["paths"], pr["block_days"], pr["seed"]),
                                               "replay_haircut": bootstrap((r - pr["haircut"] * r.mean()).to_numpy(), hz, pr["paths"], pr["block_days"], pr["seed"]), "forward_days": 0, "forward": None}
        except Exception as e: out["sources"]["ai_core_tilts"] = {"replay_error": f"{type(e).__name__}: {str(e)[:80]}"}
    return out


def start_equity() -> tuple:
    """(dollars, where it came from): the enabled Alpaca balances typed in accounts.json, else the shadow book equity."""
    from algo import accounts
    a = [x for x in accounts.load()["accounts"] if x["enabled"] and x["type"] in ("alpaca_paper", "alpaca_live") and x["balance"] > 0]
    if a: return sum(x["balance"] for x in a), "Alpaca balances typed in accounts.json"
    sh = accounts.shadow_snapshot()
    return (float(sh["equity"]), "shadow book equity (no Alpaca balance entered)") if sh.get("available") else (100_000.0, "default 100,000 (no shadow book yet)")


# ------------------------------------------------------------------ the page
def _money(v: float) -> str: return f"${v:,.0f}"


def render(now: datetime | None = None) -> str:
    now = now or datetime.now(UK); pi = load_policy(); pol = pi["policy"]; g = pol["growth"]; po = load_payouts(); al = allocations(pol, po["rows"]); gate = growth_gate(pi, now); st = load_state()
    eq0, eq_src = start_equity(); pj = projection(pol, eq0); ps, ms = pol["payout_split"], pol["milestone_split"]; pct = lambda x: f"{100 * x:.0f}%"
    L = [f"# Capital and payout plan ({pol['status']})", "", f"Written {now:%a %d %b %Y %H:%M} UK by python3 -m algo.capital write. Nothing here moves money or changes a size by itself. Every number comes from algo/data/capital_policy.json, so changing that file changes this page on the next monthly run.", "",
         "## What this plan is for", "",
         "The only purpose is to grow the strategies over time and take profit. That means three things: bank part of every payout so a bad stretch cannot force us out, keep paying for new combine attempts so the prop sleeve keeps getting chances, and put the rest into the Alpaca account in two parts, a core and tilts. Sizes grow slowly, one step at a time, only on proof, and shrink fast when things go wrong.", "",
         "## The rules", "",
         "1. Payouts are typed by Rajiv into algo/data/payouts.csv, one line each (date, account, kind, amount, currency, note). The system never works out a payout from a balance, a journal or a broker, and ignores any line it cannot read.",
         f"2. A recorded payout is split: reserve {pct(ps['reserve'])}, new combine fees {pct(ps['new_combine_fees'])}, Alpaca core {pct(ps['alpaca_core'])}, Alpaca tilts {pct(ps['alpaca_tilts'])}. A recorded equity milestone (kind milestone) uses its own split: reserve {pct(ms['reserve'])}, new combine fees {pct(ms['new_combine_fees'])}, Alpaca core {pct(ms['alpaca_core'])}, Alpaca tilts {pct(ms['alpaca_tilts'])}.",
         f"3. The reserve fills first, up to {_money(pol['reserve_target_usd'])}. Once it is full, the reserve share goes to the Alpaca core. The core means always long equal risk QQQ, SPY, GLD and BTC. The tilts are the rule sleeves (BTC trend, Monday QQQ, IBS QQQ, GLD Donchian) at half size.",
         f"4. Combine fees are counted in units of {_money(pol['combine_fee_unit_usd'])} ({pol['combine_fee_note']}). The fee share of each payout says how many new attempts it pays for.",
         f"5. A size step is +{g['step']:g} of the base size, never more than one step in {g['min_months_between_steps']} month, never above x{g['max_size']:g}. A step needs every gate open: the evidence ladder (an edge at {' or '.join(g['require_stage'])} with forward status {' or '.join(g['require_evidence'])}), at least {g['min_forward_trades']} forward settled trades, at least {g['min_forward_days']} forward sessions, drawdown no more than {100 * g['max_drawdown_to_grow']:.0f}%, the drawdown governor at 1.0, no hard risk limit breached, and no loss streak.",
         f"6. Never increase risk after a loss streak. A streak is {g['loss_streak_days']} losing sessions in a row or {g['loss_streak_trades']} forward trades in a row. After a streak ends, no growth for {g['cooldown_sessions']} sessions.",
         f"7. Cuts are quick. The drawdown governor already scales exposure down from a 10% drawdown. If the shadow drawdown reaches {100 * g['reset_to_base_at_drawdown']:.0f}% the size dial goes straight back to base size x{g['base_size']:g}.",
         "8. A person decides everything that touches live money: arming, promotion to small live, moving payouts between accounts. This page is advice and a record, not an instruction to any program.", ""]
    L += ["## Payouts recorded", ""]
    if al["rows"]:
        L += ["| date | account | kind | amount | reserve | combine fees | Alpaca core | Alpaca tilts |", "|---|---|---|---|---|---|---|---|"]
        for r in al["rows"]: L.append(f"| {r['date']} | {r['account']} | {r['kind']} | {_money(r['amount'])} | {_money(r['reserve'])} | {_money(r['new_combine_fees'])} | {_money(r['alpaca_core'])} | {_money(r['alpaca_tilts'])} |")
        t = al["totals"]; L += ["", f"Totals: {_money(al['amount'])} recorded. Reserve {_money(t['reserve'])}, combine fees {_money(t['new_combine_fees'])} (pays for {al['combine_fees_funded']} new attempts), Alpaca core {_money(t['alpaca_core'])}, Alpaca tilts {_money(t['alpaca_tilts'])}."]
    else: L.append("No payout or milestone has been recorded yet. Nothing is allocated. Rajiv adds a line to algo/data/payouts.csv when one happens.")
    L += [f"* payouts.csv: {p}" for p in po["problems"]] + [f"* policy: {p}" for p in pi["problems"]]
    L += ["", "## Size dial", "", f"Size multiplier now x{st['size_multiplier']:g} (base x{g['base_size']:g}, maximum x{g['max_size']:g}). Growth is {'ALLOWED this month' if gate['allowed'] else 'NOT allowed'}."]
    L += [f"* {w}" for w in gate["reasons"]] or ["* every gate is open"]
    L += [f"* last decisions: " + "; ".join(f"{h['date']} {h['action']} x{h['from']:g} to x{h['to']:g}" for h in st["history"][-3:])] if st["history"] else []
    L += ["", "## Projected path, with honest ranges", "", f"Start: {_money(eq0)} ({eq_src}). No payouts are assumed unless assumed_monthly_add_usd is set in the policy (now {_money(pol['projection']['assumed_monthly_add_usd'])} a month). Numbers are the equity multiple of the start, from a block bootstrap of daily returns, {pol['projection']['paths']} paths.",
          "Replay is in sample and a bull run, so it is the optimistic end. The haircut line cuts the average daily return in half. Forward appears only when there are enough forward sessions. Replay and forward are never mixed."]
    for name, d in pj["sources"].items():
        L += ["", f"### {name}", ""]
        if "replay_error" in d: L.append(f"* replay unavailable ({d['replay_error']})")
        else: L.append(f"* replay window {d['replay_days']} sessions, mean {d['replay_mean_bp']:.1f} bp a day")
        for label, key in (("replay", "replay"), ("replay with the average return halved", "replay_haircut")):
            for h, v in (d.get(key) or {}).items():
                if h == "error": L.append(f"* {label}: {v}"); continue
                L.append(f"* {label}, {int(h) // 252 if int(h) % 252 == 0 else h} year{'s' if int(h) != 252 else ''}: middle {v['p50']:.2f}x, 25 to 75 percent {v['p25']:.2f}x to {v['p75']:.2f}x, 5 to 95 percent {v['p5']:.2f}x to {v['p95']:.2f}x, chance of ending below start {100 * v['p_below_start']:.0f}%, chance of a 20% drawdown on the way {100 * v['p_dd20']:.0f}%")
        fd = d.get("forward_days", 0)
        if d.get("forward"):
            for h, v in d["forward"].items(): L.append(f"* forward, {h} sessions: middle {v['p50']:.2f}x, 5 to 95 percent {v['p5']:.2f}x to {v['p95']:.2f}x")
        else: L.append(f"* forward: {fd} sessions of forward data, {g['min_forward_days']} needed before a range is shown, so no forward range yet")
    L += ["", "The prop sleeve is not projected here: its path depends on passing combines, and we have no forward combine results yet.", "", "Paper and shadow only. Nothing here sends an order."]
    return "\n".join(L) + "\n"


def write(now: datetime | None = None) -> str:
    text = render(now); p = plan_path(); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: f.write(text)
    return p


def summary_line() -> str:
    pi = load_policy(); st = load_state(); po = load_payouts(); al = allocations(pi["policy"], po["rows"])
    try: gate = growth_gate(pi)
    except Exception as e: return f"capital plan: gate unavailable ({type(e).__name__}: {str(e)[:60]})"
    return (f"size dial x{st['size_multiplier']:g}, growth {'allowed' if gate['allowed'] else 'blocked (' + str(len(gate['reasons'])) + ' gates closed)'}; {len(po['rows'])} payouts recorded ({_money(al['amount'])})"
            + (f"; {len(po['problems']) + len(pi['problems'])} file problems" if po["problems"] or pi["problems"] else ""))


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv; cmd = argv[0] if argv else "show"
    if cmd == "write": print(write()); return 0
    if cmd == "split":
        pi = load_policy(); print(json.dumps(split(float(argv[1]), argv[2] if len(argv) > 2 else "payout", pi["policy"]), indent=1)); return 0
    print(summary_line()); return 0


if __name__ == "__main__":
    sys.exit(main())
