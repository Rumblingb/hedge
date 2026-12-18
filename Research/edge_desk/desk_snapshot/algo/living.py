"""Living algo, one command a day: state, genie, journal settle, intraday paper journal (NQ, ES lab strategies), BTC Sunday reopen journal, ladder, and on Fridays the scorecard.

  python3 -m algo.living daily [--scorecard] [--fresh-state] [--no-health]
  python3 -m algo.living preopen        (pre open brief: desk/briefs/brief_YYYYMMDD.md, also printed)

Each step runs inside algo.log.step(). One failure does not stop the next step; the exit code is 1 if any step failed.
The daily run shares one marker per UK day with python3 -m algo.blackbox run --phase close (after 21:20 UK a finished day is not run twice, --force overrides; before 21:20 it runs unmarked).
Everything here is paper and shadow: no orders, no broker, no keys, never creates algo/ARMED. Run it by hand or from a scheduler Rajiv sets up himself.
"""
from __future__ import annotations
import contextlib, io, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
from algo import log, journal, ladder
from algo.log import step

UK = ZoneInfo("Europe/London")
NY = ZoneInfo("America/New_York")


def _captured(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): out = fn(*a, **k)
    return out, buf.getvalue()


def _save_text(name: str, text: str):
    os.makedirs(log.LOGDIR, exist_ok=True)
    p = os.path.join(log.LOGDIR, f"{name}_{datetime.now(UK):%Y%m%d}.txt"); open(p, "w").write(text); return p


def s_state(argv):
    from algo import genie
    st, src = genie.load_state("--fresh-state" in argv); added = ladder.seed()
    return f"state as of {st['as_of']} ({src}); ladder seeded with {len(added)} new edges"


def s_genie(argv):
    from algo import genie
    plan, text = _captured(genie.main, [a for a in argv if a == "--fresh-state"]); p = _save_text("living_genie", text)
    fires = [e["name"] for e in plan["edges"] if e["fire"]]
    return (f"{len(fires)} fire ({', '.join(fires) or 'none'}), {len(plan['paper_orders'])} paper orders planned, "
            f"{plan['journal_rows_recorded']} would trades journalled, {len(plan['data_quality'])} data warnings; full text {os.path.basename(p)}")


def s_settle(argv):
    from algo import intents
    imp = journal.import_external(); rel = journal.relabel_reconstructed(); res = journal.settle(); ir = intents.settle()
    bad = f", {len(res['failed'])} data problems left open" if res["failed"] else ""
    return (f"imported {imp['dip']} dip and {imp['noise']} NQ rows; {rel['relabelled']} after the fact rows relabelled reconstructed; settled {res['settled']}, still open {res['open']}{bad}; "
            f"intents priced {ir['settled']}, waiting {ir['waiting']}" + (f", {len(ir['failed'])} problems" if ir["failed"] else ""))


def s_intraday(argv):
    """Rebuild the latest finished NQ and ES sessions from Yahoo 1m bars with the intraday lab engine and journal the trades (source paper)."""
    from algo import intraday_lab
    r = intraday_lab.paper()
    return f"{r['rows']} new intraday paper rows, sessions {', '.join(sorted(set(r['days']))) or 'none'}" + (f"; {'; '.join(r['notes'])}" if r["notes"] else "")


def s_btc_sunday(argv):
    """BTC_SUNDAY_REOPEN: journal the latest finished weekends from Yahoo BTC-USD hourly bars (source paper)."""
    from algo import btc_sunday
    r = btc_sunday.paper()
    return f"{r['rows']} new BTC_SUNDAY_REOPEN rows (weekends with a trade: {', '.join(r['weekends']) or 'none'})"


def s_ladder(argv):
    rep, _ = _captured(ladder.evaluate); by = {}
    for r in rep["edges"]: by[r["stage"]] = by.get(r["stage"], 0) + 1
    ch = "; ".join(f"{c['edge']} {c['from']} to {c['to']}" for c in rep["changes"]) or "no stage changes"
    return ", ".join(f"{v} {k}" for k, v in by.items()) + f"; {ch}; alarms: {', '.join(r['edge'] for r in rep['edges'] if r['alarm']) or 'none'}"


def s_scorecard(argv):
    from algo import scorecard
    return f"wrote {scorecard.write()}"


def s_gamma(argv):
    """Round 15: extend the SPY and QQQ dealer gamma proxy with the new session (small LSEG pull, budget checked and logged), tag any untagged journal rows."""
    from algo import gamma
    r = gamma.update(); t = journal.tag_gamma_all()
    bad = f"; notes: {'; '.join(r['notes'])}" if r["notes"] else ""
    return (f"rows added {r['added']}, last dates {r['last']}, {r['gb']:.4f} GB pulled; {gamma.describe('QQQ')}; {gamma.describe('SPY')}; "
            f"{t['tagged']} journal rows newly gamma tagged{bad}")


def s_book_true(argv):
    """True daily marks for all 18 sources, the corrected whole book study, the gate (demotes failing rules in the shadow book) and the book scale the genie applies. Cached per last session."""
    from algo import book_true
    o = book_true.run(log=lambda *a, **k: None)
    return f"{o['n_sources']} sources through {o['asof']}, book scale {o['scale']['recommended']}, demoted now {', '.join(o['demoted_now']) or 'none'} ({len(o['demoted_all'])} in all)"


def s_evidence(argv):
    """Evidence reconciliation: the receipt (algo/data/evidence/receipt_YYYYMMDD.json) and desk/EVIDENCE.md, rebuilt every run. Status labels everywhere are read from it."""
    from algo import evidence
    evidence.log_condor_weight()
    r = evidence.build(); c = r["counts"]; od = sum(x["overdue_open"] for x in r["rules"].values()); ms = r["missing_sessions"]
    miss = len(ms["shadow"].get("missing", [])) + len(ms["genie"].get("missing", []))
    by = {}
    for x in r["rules"].values(): by[x["status"]] = by.get(x["status"], 0) + 1
    msg = (f"{len(r['rules'])} rules ({', '.join(f'{v} {k}' for k, v in sorted(by.items()))}); forward settled {c['forward_settled']}, reconstructed {c['reconstructed']}, replay rows {c['replay_rows']}, open rows {c['open']} ({od} overdue); "
            f"missing sessions {miss}; flagged for review {len(r['multitest']['flagged_for_review'])}; condor {r['rules']['ODTE_QQQ']['status']} weight {evidence.condor_weight()}; EVIDENCE.md rebuilt")
    try:                                              # the proof tracker (desk/PROOF.md) reads the forward rows the steps above just settled. Never raises and never marks this step failed: an error is loud in the summary and in algo/health.py
        from algo import proof
        msg += " | " + proof.summary_line(proof.run_safe())
    except Exception as e: msg += f" | PROOF ERROR ({type(e).__name__}: {str(e)[:80]})"
    return msg


def s_fwdrules(argv):
    """The two rules Rajiv approved for paper with honest forward capture (6 Oct 2026): register them (ladder and frozen study numbers), then GLD_DONCHIAN55 and NQ_PDH_PDL_BREAK write tonight's
    intent before the fill and price what can be priced. Journal and shadow only, no orders. A failure in one rule does not stop the other."""
    from algo import studies, gld_donchian, nq_pdh, nq_orb15, btc_shock, ibs_multi, noise_stop05
    out = []
    try: reg = studies.register(); out.append("registered: " + ", ".join(f"{k} {v}" for k, v in reg.items()))
    except Exception as e: out.append(f"registration failed ({type(e).__name__}: {str(e)[:60]})")
    for nm, mod in (("GLD_DONCHIAN55", gld_donchian), ("NQ_PDH_PDL_BREAK", nq_pdh), ("NQ_ORB15_2R", nq_orb15), ("BTC_SHOCK_FOLLOW_24H", btc_shock), ("IBS_MULTI", ibs_multi), ("NOISE_STOP05", noise_stop05)):
        try:
            r = mod.run(); ev, st = r["evening"], r["settle"]
            out.append(f"{nm}: {ev.get('note') or 'ok'}; wrote {ev.get('written', 0)}" + (f"; MISSED {ev['missed']}" if ev.get("missed") else "") + f"; settled {st}; chain {'ok' if r['chain_ok'] else 'BROKEN'}")
        except Exception as e: out.append(f"{nm} failed ({type(e).__name__}: {str(e)[:80]})")
    msg = " | ".join(out); bad = any("failed" in x or "BROKEN" in x for x in out)
    try:                                              # INSIDER_BUY_100K: EDGAR Form 4 signals written as intents. Never raises and never marks this step failed: a feed problem is loud in the summary, desk/INSIDER_FEED.md and algo/health.py
        from algo import insider_feed
        msg += " | " + insider_feed.summary_line(insider_feed.run_safe())
    except Exception as e: msg += f" | INSIDER_FEED ERROR ({type(e).__name__}: {str(e)[:80]})"
    if bad: raise RuntimeError(msg)
    return msg


def s_health(argv):
    """Health check: every step logged output for every finished trading day, and the shadow report exists for each. Raises (so the run exits non zero) on any problem."""
    from algo import health
    r = health.check(); health.write(r); ln = health.line(r)
    if not r["ok"]: raise RuntimeError(ln)
    return ln


def s_prereg(argv):
    """Pre registered convexity hypotheses: append to an evidence log only when a qualifying fresh event occurred. Never sizes anything."""
    from algo import prereg
    r = prereg.check(); s = prereg.summary()
    return (f"NFP events logged now {len(r['nfp_logged'])}, earnings events logged now {len(r['earnings_logged'])}, pending earnings reports {r['pending']}; totals "
            + ", ".join(f"{k} {v['events']} of {v['needed']}" for k, v in s.items()) + (f"; {'; '.join(r['notes'])}" if r["notes"] else ""))


def s_shadow(argv):
    """Shadow book: process every new finished session, mark to market, write desk/shadow/pnl_YYYYMMDD.md. Shadow only, nothing is sent."""
    from algo import shadow_book
    r = shadow_book.run(log=lambda *a, **k: None)
    return f"{r['headline']}; {r['recon']}; flags: {len(r['flags'])}; report {os.path.basename(r['report'])}"


def _events(now):
    """US red folder events in UK time: the live weekly feed from algo.state, else the events saved in the latest state file."""
    try:
        from algo import state
        return state.calendar_week(), "live feed"
    except Exception:
        import glob, json
        from algo import genie
        files = sorted(glob.glob(os.path.join(genie.DATA, "state_*.json")))
        ev = json.load(open(files[-1])).get("events_this_week", []) if files else []
        return (ev if isinstance(ev, list) else []), "saved state (live feed unavailable)"


def _earnings(now, days=2):
    """Earnings in the 62 name universe today and tomorrow (UK dates), from the genie earnings cache."""
    import json
    from datetime import timedelta
    from algo import genie_edges as E
    p = os.path.join(journal.data_dir(), "genie_earnings_cache.json")
    if not os.path.exists(p): return [], "no earnings cache yet (run python3 -m algo.genie once)"
    c, want, out = json.load(open(p)), {(now + timedelta(days=k)).date() for k in range(days)}, []
    for t in E.EARN_UNIVERSE:
        for ds in c.get(t + "|all", {}).get("dates", []):
            dt = datetime.fromisoformat(ds).astimezone(UK)
            if dt.date() in want: out.append((dt, t, "after the US close" if datetime.fromisoformat(ds).hour >= 16 else "before the US open"))
    return sorted(out), ""


def preopen(argv=None) -> int:
    """Pre open brief for the day: red folder events, earnings, market state, PAPER edges, NQ desk, warnings."""
    import glob, json, subprocess
    from algo import genie
    now = datetime.now(UK); today = f"{now:%a %d %b}"; warns, L = [], []
    ev, evsrc = _events(now); tomorrow = f"{now + __import__('datetime').timedelta(days=1):%a %d %b}"
    today_ev = [e for e in ev if e["uk"].startswith(today)]; tom_ev = [e for e in ev if e["uk"].startswith(tomorrow)]
    earn, enote = _earnings(now)
    try: st, src = genie.load_state(False); reg = genie.regime(st); state_line = f"{reg['text']} (state as of {st['as_of']}, {src})"
    except BaseException as e: st, state_line = None, f"state unavailable ({e})"; warns.append("no saved market state")
    if st and (now.date() - datetime.fromisoformat(st["as_of"]).date()).days > 3: warns.append(f"market state is old (as of {st['as_of']}), run python3 -m algo.living daily --fresh-state")
    try: L_ = ladder.load()["edges"]
    except Exception: L_ = {}
    armed = [n for n, e in L_.items() if e["stage"] in ("PAPER", "SMALL_LIVE", "FULL")]
    plans = sorted(glob.glob(os.path.join(journal.data_dir(), "genie_plan_*.json"))); plan = json.load(open(plans[-1])) if plans else None
    edges_txt = []
    for n in armed:
        r = next((x for x in (plan or {}).get("edges", []) if x["name"] == n), None)
        if r is None: edges_txt.append(f"* {n} ({L_[n]['stage']}, evidence {ladder.evidence_label(n)}): no plan line yet, run python3 -m algo.living daily"); continue
        o = [f"{q['side']} {q['symbol']} {('$' + format(q['notional'], ',')) if q.get('notional') else q.get('qty', '')}" for q in r.get("orders", [])]
        extra = " Decides at 15:40 ET (20:40 UK) with today's bar, run_daily.py close leg." if n == "IBS_QQQ" else " Rebalances on the run_daily.py open leg." if n == "BTC_TREND" else " Live desk trades it, genie only reports." if n == "NOISE_NQ" else ""
        edges_txt.append(f"* {n} ({L_[n]['stage']}, evidence {ladder.evidence_label(n)}): {r['reason']}. Plan: {'; '.join(o) or 'no order'}.{extra}")
    if plan and plan["generated_uk"][:10] != now.strftime("%Y-%m-%d"): warns.append(f"the genie plan is from {plan['generated_uk'][:10]}, run python3 -m algo.living daily first")
    pg = subprocess.run(["pgrep", "-f", "live/desk_daemon.py"], capture_output=True, text=True).stdout.split()
    nq = f"RUNNING (pid {pg[0]})" if pg else "NOT RUNNING"
    if not pg: warns.append("NQ desk daemon (live/desk_daemon.py) is not running, restart it before 14:30 UK if Rajiv wants the noise trade")
    for e in today_ev + tom_ev:
        when = "today" if e in today_ev else "tomorrow"
        warns.append(f"US red folder {when} at {e['uk'][-5:]} UK: {e['event']} (forecast {e.get('forecast')}, previous {e.get('previous')})")
    if any(e["uk"].endswith("13:30") for e in today_ev + tom_ev): warns.append("13:30 UK data is one hour before the US open: expect a gap and wide spreads, the NQ desk sees the first check at 15:00 UK")
    if today_ev: warns.append("ODTE_QQQ skips a red folder day (genie already applies this)")
    for dt, t, when in earn:
        day = "today" if dt.strftime("%a %d %b") == today else "tomorrow"
        warns.append(f"earnings {day}: {t} {when} ({dt:%a %H:%M} UK); EARNINGS_GAP_CONT looks at the reaction day after it")
    openrows = sum(1 for e in journal.all_edges() for r in journal.load(e) if r["result_bp"] == "")
    if openrows: warns.append(f"{openrows} paper journal rows are open; python3 -m algo.living daily settles the matured ones")
    ph = "the 20:50 UK check: python3 -m algo.overnight_dip check (SPY and IWM dip, paper journal); next morning after 14:31 UK: python3 -m algo.overnight_dip settle"
    head = (f"{len(today_ev)} US red folder events today ({', '.join(sorted({e['event'] for e in today_ev})[:3]) or 'none'}), "
            f"{sum(1 for d, *_ in earn if d.strftime('%a %d %b') == today)} earnings today and {sum(1 for d, *_ in earn if d.strftime('%a %d %b') != today)} tomorrow in the universe, "
            f"NQ desk {nq.split(' (')[0].lower()}, {len(warns)} warnings")
    L += [f"# Pre open brief, {now:%a %d %b %Y} ({now:%H:%M} UK)", "", f"Headline: {head}.", "", "## US red folder events (UK time)"]
    L += [f"* Today {e['uk'][-5:]}: {e['event']}, forecast {e.get('forecast')}, previous {e.get('previous')}" for e in today_ev] or ["* None today"]
    L += [f"* Tomorrow {e['uk'][-5:]}: {e['event']}" for e in tom_ev] + [f"* Source: {evsrc}", "", "## Earnings today and tomorrow (62 name universe, UK time)"]
    L += [f"* {dt:%a %d %b %H:%M} UK: {t}, {when}" for dt, t, when in earn] or [f"* None found {enote}".strip()]
    L += ["", "## Market state", state_line, "", "## Edges armed at PAPER, and what each would do at today's close"] + (edges_txt or ["* none"])
    extra = ["", "## Dealer gamma (Round 15 proxy from option volume, information only)"]
    try:
        from algo import gamma as G
        sk, why = G.skip_condor(datetime.now(NY).date())
        extra += [f"* {G.describe('QQQ')}", f"* {G.describe('SPY')}", f"* 0DTE condor gamma gate today: {'SKIP, ' if sk else 'allowed on gamma, '}{why} (event day, Fed, NFP, VIX9D/VIX and VIX/VIX3M skips still apply)",
                  f"* NQ noise band: {G.noise_band_note()}"]
        if sk and "stale" in why: warns.append("gamma table is stale, run python3 -m algo.gamma update")
    except BaseException as e: extra += [f"* gamma unavailable ({type(e).__name__}: {str(e)[:80]})"]; warns.append("gamma table unavailable")
    extra += ["", "## Evidence (forward and reconstructed are counted separately)"]
    try:
        from algo import intents as IN
        ic = IN.counts(); fw = sum(ladder.stats(n, "forward")["n"] for n in L_); rc = sum(ladder.stats(n, "reconstructed")["n"] for n in L_)
        today_i = [i for i in IN.load() if i["written_at"][:10] == datetime.now(UK).astimezone(__import__("datetime").timezone.utc).strftime("%Y-%m-%d") or i["planned_entry_at"][:10] == datetime.now(UK).strftime("%Y-%m-%d")]
        extra += [f"* Forward evidence (priced intents and verified captures): {fw} settled trades. Reconstructed after the fact, never forward: {rc} settled trades.",
                  f"* Intents written by the genie before entry: {ic['intents']} ({ic['settled']} priced, {ic['waiting']} waiting). Planned for today's open: " + (", ".join(f"{i['rule']} {i['side']} {i['symbol']} ({i['planned_entry_at'][11:16]} {'UTC' if i['planned_entry_at'].endswith('+00:00') else 'ET'})" for i in today_i) or "none")]
    except BaseException as e: extra += [f"* evidence counts unavailable ({type(e).__name__}: {str(e)[:80]})"]
    try:
        from algo import evidence as EV
        rc = EV.latest_receipt()
        if rc is None: extra += ["* Evidence receipt: none yet (python3 -m algo.living daily builds it)"]; warns.append("no evidence receipt yet")
        else:
            by = {}
            for x in rc["rules"].values(): by[x["status"]] = by.get(x["status"], 0) + 1
            od = sum(x["overdue_open"] for x in rc["rules"].values()); ms = rc["missing_sessions"]
            extra += [f"* Evidence receipt {rc['date']} (statuses are read from it, replay never counts as forward): " + ", ".join(f"{v} {k}" for k, v in sorted(by.items())),
                      f"* Counts in the receipt, kept apart: forward settled {rc['counts']['forward_settled']}, reconstructed {rc['counts']['reconstructed']}, replay rows {rc['counts']['replay_rows']}, simulated shadow fills only in the shadow book, broker confirmed fills 0. Open rows {rc['counts']['open']}, overdue {od}.",
                      f"* 0DTE condor: {rc['rules']['ODTE_QQQ']['status']}, shadow weight {EV.condor_weight()} (journal only until synchronized bid and ask quotes with size exist)"]
            try:
                hl = [l for l in open(os.path.join(journal.data_dir(), "HEALTH.md") if os.environ.get("LIVING_DATA_DIR") else os.path.join(journal.ROOT, "desk", "HEALTH.md")).read().splitlines() if l.startswith("HEALTH")]
                if hl:
                    extra.append("* " + hl[0])
                    if hl[0].startswith("HEALTH FAILED"): warns.append(hl[0][:240])
            except Exception: pass
            if (now.date() - datetime.fromisoformat(rc["date"]).date()).days > 1: warns.append(f"the evidence receipt is from {rc['date']}, run python3 -m algo.living daily")
            if od: warns.append(f"{od} open journal rows are overdue (their exit session finished); see desk/EVIDENCE.md")
            if ms["shadow"].get("missing"): warns.append(f"shadow book missing sessions: {', '.join(ms['shadow']['missing'][:5])}")
            if ms["genie"].get("missing"): warns.append(f"no genie plan file for sessions: {', '.join(ms['genie']['missing'][:5])}")
    except BaseException as e: extra += [f"* evidence receipt unavailable ({type(e).__name__}: {str(e)[:80]})"]
    extra += ["", "## Shadow book (paper only)"]
    try:
        from algo import shadow_book as SB
        extra += SB.brief_lines()
    except BaseException as e: extra += [f"* shadow book unavailable ({type(e).__name__}: {str(e)[:80]})"]
    L += extra
    L += ["", "## Desk", f"* NQ desk (live/desk_daemon.py): {nq}", f"* Paper journal: {openrows} open rows", f"* {ph}", "", "## Warnings"] + ([f"* {w}" for w in warns] or ["* none"])
    L += ["", "Paper and shadow only. Nothing here sends an order."]
    text = "\n".join(L); d = os.path.join(journal.data_dir(), "briefs") if os.environ.get("LIVING_DATA_DIR") else os.path.join(journal.ROOT, "desk", "briefs")
    os.makedirs(d, exist_ok=True); p = os.path.join(d, f"brief_{now:%Y%m%d}.md"); open(p, "w").write(text + "\n")
    print(text); print(f"\nwritten {p}"); return 0


def daily(argv=None) -> int:
    argv = sys.argv[2:] if argv is None else argv
    gate = None                                                                  # one close run per UK day whoever starts it (algo/blackbox.py): a finished run is not repeated, --force overrides
    try:
        from algo import blackbox as BB
        gate, why = BB.claim("close", datetime.now(UK), caller="living daily", force="--force" in argv, external=True)
        if gate is None:
            print(f"LIVING ALGO daily skipped: the close phase is {why.replace('_', ' ')} for today (marker in algo/data/blackbox/markers). Use --force to run it again."); return 0
    except Exception: gate = None                                                # the marker is a convenience: any problem with it runs the day unmarked
    steps = [("state", s_state), ("fwdrules", s_fwdrules), ("gamma", s_gamma), ("booktrue", s_book_true), ("genie", s_genie), ("settle", s_settle), ("intraday", s_intraday), ("btcsunday", s_btc_sunday), ("shadow", s_shadow), ("evidence", s_evidence), ("ladder", s_ladder), ("prereg", s_prereg)]
    if "--scorecard" in argv or datetime.now(UK).weekday() == 4: steps.append(("scorecard", s_scorecard))
    if "--no-health" not in argv: steps.append(("health", s_health))                # last: it reads what the other steps just logged
    results = []
    try:
        for name, fn in steps:
            try:
                with step(f"living.{name}") as S:
                    msg = fn(argv); S["summary"] = msg
                results.append((name, "ok", msg))
            except (Exception, SystemExit) as e:
                results.append((name, "FAILED", f"{type(e).__name__}: {str(e)[:(900 if name == 'health' else 150)]}"))
    finally:
        if gate is not None: gate.finish(bool(results) and all(s_ == "ok" for _, s_, _ in results), [{"step": n, "status": s_, "msg": m[:200]} for n, s_, m in results], note="living daily")
    print(f"LIVING ALGO daily, {datetime.now(UK):%a %d %b %Y %H:%M} UK. Paper and shadow only, no orders.")
    for name, status, msg in results: print(f"  {status:6s} {name:9s} {msg}")
    failed = [n for n, s, _ in results if s != "ok"]
    print("ALL STEPS OK" if not failed else f"FAILED STEPS: {', '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("daily", "preopen"): raise SystemExit("usage: python3 -m algo.living daily [--scorecard] [--fresh-state] [--no-health] | preopen")
    sys.exit(preopen() if sys.argv[1] == "preopen" else daily())
