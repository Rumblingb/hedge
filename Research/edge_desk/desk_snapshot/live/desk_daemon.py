"""NQ desk daemon: runs all day, every weekday, New York clock.

  All times are shown in UK (London) time. The US session is 14:30 to 21:00 UK
  (13:30 to 20:00 in the one or two weeks a year when only the UK clock has changed).
  14:30 UK  brief: today's US news in UK time, band widths, edge health
  first minute the open is in the data (about 14:41 UK): exact levels + notification
  09:31 to 16:00  live signals every minute (nq_desk.analyse), paper log,
                  Mac notification on every new signal
  16:10  end of day report: paper trades in R and dollars, running record
         against the backtest, edge health alarm

Files (live/): brief_YYYYMMDD.md, report_YYYYMMDD.md, signals.csv,
journal.csv (one row per paper trade), health.json, my_trades.csv (yours).
Start:  nohup python3 -u live/desk_daemon.py > live/daemon.log 2>&1 &
"""
from __future__ import annotations
import os, sys, json, time, math
import urllib.request
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nq_desk as ND

NY = "America/New_York"
HERE = ND.HERE
JOURNAL = os.path.join(HERE, "journal.csv")
HEALTH = os.path.join(HERE, "health.json")
MINE = os.path.join(HERE, "my_trades.csv")
COST_PTS, COST_USD = 1.11, 1.22
# backtest expectation per trade taken (2016 to 2026, after cost), from run_noise_robust.py
EXPECT = {"plain": (0.089, 1.05), "crowd": (0.197, 1.9)}     # (mean R, sd R per trade)


def now_ny():
    return pd.Timestamp.now(tz=NY)


def news_today():
    cache = os.path.join(HERE, "ff_week.json")
    try:
        req = urllib.request.Request("https://nfs.faireconomy.media/ff_calendar_thisweek.json",
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            ev = json.load(r)
        json.dump(ev, open(cache, "w"))
    except Exception as ex:
        if not os.path.exists(cache):
            return [f"(calendar unavailable right now: {ex}; check forexfactory.com)"]
        ev = json.load(open(cache))           # the feed limits requests: use this week's saved copy
    today = now_ny().date()
    out = []
    for e in ev:
        if e.get("country") != "USD" or e.get("impact") not in ("High", "Medium"):
            continue
        t = pd.Timestamp(e["date"]).tz_convert(NY)
        if t.date() == today:
            out.append(f"{t.tz_convert(ND.UK):%H:%M} UK {e['impact']:6s} {e['title']}")
    return out or ["no medium or high impact US releases"]


def morning_brief():
    d = ND.fetch()
    r = ND.analyse(d)
    lines = [f"# NQ morning brief {r['date']}", "", f"Prior close {r['prior_close']:.2f}", "",
             "## US news today (UK time)"] + [f"- {x}" for x in news_today()]
    lines += ["", "## Band width at each check (points from the reference price)",
              "Reference = the open if it is above the prior close for the upper band, below it for the lower band.", ""]
    for c in r["checks"]:
        if "band_pts_from_ref" in c:
            mic = int(ND.RISK_USD // max(c["band_pts_from_ref"] * ND.MNQ_PT, 1e-9))
            lines.append(f"- {c['uk']} UK  {c['band_pts_from_ref']:.0f} pts  ({c['sigma_pct']:.3f}%)  1x = {min(mic, ND.MAX_MICROS)} MNQ")
    lines += ["", health_text()]
    p = os.path.join(HERE, f"brief_{now_ny():%Y%m%d}.md")
    open(p, "w").write("\n".join(lines))
    ND.notify("Morning brief ready")
    print("\n".join(lines), flush=True)


def levels_note(r):
    rows = [c for c in r["checks"] if c.get("status") == "upcoming"]
    lines = [f"# NQ levels {r['date']} (UK time)", "",
             f"Prior close {r['prior_close']:.2f}, open {r['open']:.2f}, gap {r['gap_pts']:+.2f}", "",
             "| Check (UK) | Buy above | Sell below | Band | MNQ 1x / 2x |", "|---|---|---|---|---|"]
    for c in rows:
        m1 = int(min(ND.MAX_MICROS, ND.RISK_USD // (c["band_pts"] * ND.MNQ_PT)))
        m2 = int(min(ND.MAX_MICROS, 2 * ND.RISK_USD // (c["band_pts"] * ND.MNQ_PT)))
        lines.append(f"| {c['uk']} | {c['upper']:,.2f} | {c['lower']:,.2f} | {c['band_pts']:.0f} | {m1} / {m2} |")
    open(os.path.join(HERE, f"levels_{now_ny():%Y%m%d}.md"), "w").write("\n".join(lines))
    if rows:
        c = rows[0]
        ND.notify(f"Levels live. {c['uk']} UK: buy above {c['upper']:,.0f}, sell below {c['lower']:,.0f}")
    print("\n".join(lines), flush=True)


def trades_from_events(date, events):
    rows, open_ev = [], None
    for e in events:
        a = e["action"]
        if a in ("BUY", "SELL"):
            open_ev = e
        elif a.startswith("exit") or a.startswith("flat"):
            if open_ev is None:
                continue
            pts = e["pnl_pts"]; mic = open_ev["micros"]; bw = open_ev["band_pts"]
            w = open_ev["size_weight"]
            rows.append({"date": date, "entry_time": open_ev["time"], "exit_time": e["time"],
                         "side": open_ev["side"], "entry": open_ev["price"], "exit": e["price"],
                         "pts": pts, "band_pts": bw, "crowd_score": open_ev["crowd_score"], "weight": w,
                         "micros": mic, "R_plain": round((pts - COST_PTS) / bw, 3),
                         "R_crowd": round(w * (pts - COST_PTS) / bw, 3),
                         "usd": round(pts * ND.MNQ_PT * mic - COST_USD * mic, 2)})
            open_ev = None
    skipped = [e for e in events if e["action"].startswith("signal skipped")]
    return rows, skipped


def health_text():
    if not os.path.exists(JOURNAL):
        return "## Edge health\nNo paper trades yet."
    j = pd.read_csv(JOURNAL)
    out = ["## Edge health (paper record vs backtest)"]
    for sch, col in (("plain", "R_plain"), ("crowd", "R_crowd")):
        x = j[col].dropna()
        n = len(x)
        if not n:
            continue
        mu, sd = EXPECT[sch]
        exp_sum, band = mu * n, 2 * sd * math.sqrt(n)
        state = "on track" if x.sum() >= exp_sum - band else "BELOW the 2 sigma band: edge may be fading"
        out.append(f"- {sch}: {n} trades, total {x.sum():+.2f} R, expected {exp_sum:+.2f} R "
                   f"(2 sigma floor {exp_sum - band:+.2f} R): {state}")
    out.append(f"- paper dollars so far: {j.usd.sum():+,.0f} USD across {j.date.nunique()} days")
    return "\n".join(out)


def eod_report():
    if not os.path.exists(ND.STATE):
        return
    r = json.load(open(ND.STATE))
    if r.get("date") != str(now_ny().date()) or r.get("open") is None:
        return
    rows, skipped = trades_from_events(r["date"], r.get("events", []))
    if rows:
        j = pd.read_csv(JOURNAL) if os.path.exists(JOURNAL) else pd.DataFrame()
        if j.empty or not (j.date.astype(str) == r["date"]).any():
            pd.DataFrame(rows).to_csv(JOURNAL, mode="a", header=not os.path.exists(JOURNAL), index=False)
    lines = [f"# NQ end of day {r['date']}", "", f"Open {r['open']:.2f}  gap {r['gap_pts']:+.2f}  last {r['last']:.2f}", ""]
    if rows:
        lines.append("## Paper trades")
        for t in rows:
            lines.append(f"- {ND.uk(int(t['entry_time'][:2])*60+int(t['entry_time'][3:]))} UK {'long' if t['side'] > 0 else 'short'} {t['micros']} MNQ "
                         f"{t['entry']:.2f} -> {t['exit']:.2f} at {ND.uk(int(t['exit_time'][:2])*60+int(t['exit_time'][3:]))} UK: {t['pts']:+.2f} pts, "
                         f"{t['R_crowd']:+.2f} R crowd, {t['usd']:+,.0f} USD (crowd score {t['crowd_score']})")
    else:
        lines.append("No trades today: price stayed inside the noise band at every check.")
    for s in skipped:
        lines.append(f"- skipped at {s['time']}: order flow disagreed")
    if os.path.exists(MINE):
        lines += ["", "## Your trades today", pd.read_csv(MINE).query("date == @r['date']").to_string(index=False)]
    lines += ["", health_text()]
    json.dump({"updated": str(now_ny()), "text": health_text()}, open(HEALTH, "w"), indent=1)
    p = os.path.join(HERE, f"report_{now_ny():%Y%m%d}.md")
    open(p, "w").write("\n".join(lines))
    ND.notify("End of day report ready")
    print("\n".join(lines), flush=True)


def main():
    done = {}
    seen = set()
    if os.path.exists(ND.LOG):
        try:
            old = pd.read_csv(ND.LOG)
            seen = set(zip(old.date.astype(str), old.time.astype(str), old.action.astype(str)))
        except Exception:
            pass
    if not os.path.exists(MINE):
        pd.DataFrame(columns=["date", "time_in", "time_out", "side", "micros", "entry", "exit", "note"]).to_csv(MINE, index=False)
    while True:
        t = now_ny(); m = t.hour * 60 + t.minute; day = str(t.date())
        try:
            if t.dayofweek < 5:
                lt = pd.Timestamp.now(tz=ND.UK); lm = lt.hour * 60 + lt.minute
                if (lm >= 870 or m >= 570) and m < 960 and done.get(("brief", day)) is None:
                    morning_brief(); done[("brief", day)] = 1
                if 571 <= m <= 960:
                    r = ND.analyse(ND.fetch())
                    json.dump(r, open(ND.STATE, "w"), indent=1, default=str)
                    if r.get("open") is not None and done.get(("levels", day)) is None:
                        levels_note(r); done[("levels", day)] = 1
                    for e in ND.log_events(r, seen):
                        ND.notify(f"{e.get('uk', e['time'])} UK {e['action']} {e.get('micros', '')} MNQ @ {e['price']:.2f}")
                        print(day, json.dumps(e), flush=True)
                # QQQ 0DTE strangle paper desk (quotes about 15 minutes late, so run 16 minutes after)
                for mm, step in ((916, "entry"), (946, "hedge"), (980, "settle")):
                    if mm <= m < mm + 15 and done.get(("odte_" + step, day)) is None:
                        done[("odte_" + step, day)] = 1
                        try:
                            import odte_desk as OD
                            res = getattr(OD, step)()
                            if step == "entry" and res:
                                ND.notify(f"0DTE paper: sold QQQ {res['legs'][0]['K']:.0f}C / {res['legs'][1]['K']:.0f}P for ${res['credit']:.0f}")
                            if step == "settle" and res:
                                ND.notify(f"0DTE paper result {res['pnl']:+.0f} USD")
                        except Exception as ex:
                            print(day, "odte", step, "error:", repr(ex), flush=True)
                if 970 <= m < 1000 and done.get(("eod", day)) is None:
                    time.sleep(30)
                    r = ND.analyse(ND.fetch())
                    json.dump(r, open(ND.STATE, "w"), indent=1, default=str)
                    ND.log_events(r, seen)
                    eod_report(); done[("eod", day)] = 1
        except SystemExit as ex:
            print(day, "skip:", ex, flush=True)
        except Exception as ex:
            print(day, "error:", repr(ex), flush=True)
        time.sleep(60)


if __name__ == "__main__":
    if "--brief" in sys.argv:
        morning_brief()
    elif "--eod" in sys.argv:
        eod_report()
    else:
        main()
