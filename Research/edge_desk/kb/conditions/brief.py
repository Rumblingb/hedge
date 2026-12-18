"""Daily conditions brief: markets now, how our rules did historically in the matching conditions, and the live paper
book's state. Read only, no orders. Writes vault Shared-Brain/Agent-Claude/live/conditions-YYYY-MM-DD-HHMM.md.
Run: python3 brief.py   (scheduled weekdays 13:30 and 21:35 UK by com.rajiv.edgedesk.brief)"""
import os, sys, json, warnings, subprocess; warnings.filterwarnings("ignore")
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__)); UK = ZoneInfo("Europe/London"); OUTD = "/Users/brain/memorybrain/Shared-Brain/Agent-Claude/live"
T = {"^VIX": "VIX", "^VIX9D": "VIX 9 day", "^KS11": "KOSPI", "^N225": "Nikkei", "^HSI": "Hang Seng", "^GDAXI": "DAX", "^FTSE": "FTSE 100", "BZ=F": "Brent", "CL=F": "WTI", "GC=F": "Gold",
     "NQ=F": "Nasdaq futures", "ES=F": "S&P futures", "^TNX": "US 10 year yield", "DX-Y.NYB": "Dollar index", "BTC-USD": "Bitcoin", "QQQ": "QQQ", "SPY": "SPY", "IWM": "IWM", "SMH": "Semis (SMH)"}
def main():
    now = datetime.now(UK); d = yf.download(list(T), period="1y", auto_adjust=False, progress=False)["Close"]; rows = []
    for k, n in T.items():
        s = d[k].dropna()
        if len(s) < 30: continue
        rows.append((n, s.iloc[-1], str(s.index[-1].date()), (s.iloc[-1] / s.iloc[-2] - 1) * 100, (s.iloc[-1] / s.iloc[-6] - 1) * 100, (s.iloc[-1] / s.iloc[-22] - 1) * 100, (s <= s.iloc[-1]).mean() * 100))
    v = d["^VIX"].dropna(); vprev, vnow = v.iloc[-2], v.iloc[-1]; asia = min((d["^KS11"].dropna().pct_change().iloc[-1]), (d["^N225"].dropna().pct_change().iloc[-1])); wk = d["QQQ"].dropna().pct_change(5).iloc[-1]
    tags = []
    if vnow >= 20: tags.append("VIX 20 or more")
    if vnow / vprev - 1 >= 0.15: tags.append("VIX jumped 15% or more")
    if asia <= -0.03: tags.append("Korea or Japan down 3% or more")
    if asia <= -0.05: tags.append("Korea or Japan down 5% or more")
    if wk <= -0.04: tags.append("QQQ down 4% or more over 5 days")
    if now.weekday() == 4: tags.append("Friday")
    sims = pd.read_csv(os.path.join(HERE, "regime_sims.csv")) if os.path.exists(os.path.join(HERE, "regime_sims.csv")) else None
    L = [f"# Conditions brief, {now.strftime('%a %d %b %Y %H:%M')} UK", "", "Research and paper only. The historical slices below are context, not rules: they were not pre registered, and none of them changes a size.", "",
         "## Markets", "", "| Market | Last | Date | Day % | 5 days % | 1 month % | Rank in its last year |", "|---|---|---|---|---|---|---|"]
    L += [f"| {n} | {x:,.2f} | {dt} | {a:+.2f} | {b:+.2f} | {c:+.2f} | {r:.0f}% |" for n, x, dt, a, b, c, r in rows]
    L += ["", "## Conditions that match today", "", ("* " + "\n* ".join(tags)) if tags else "* None of the stress conditions.", ""]
    if sims is not None:
        want = {"VIX 20 or more": "VIX 20 or more (prior close)", "VIX jumped 15% or more": "VIX jumped 15% or more the day before", "Korea or Japan down 3% or more": "Korea or Japan down 3% or more that morning",
                "Korea or Japan down 5% or more": "Korea or Japan down 5% or more that morning", "QQQ down 4% or more over 5 days": "QQQ down 4% or more over the prior 5 days", "Friday": "Friday"}
        keys = ["all days"] + [want[t] for t in tags if t in want]
        L += ["## How our rules did in those conditions (history)", "", "| Rule | Condition | Days | Average | Winning days |", "|---|---|---|---|---|"]
        for r in sims[sims.condition.isin(keys)].itertuples(): L.append(f"| {r.rule} | {r.condition} | {r.days} | {r.mean:+.2f} | {r.hit_days_pct:.0f}% |")
    try:
        st = subprocess.run(["/opt/homebrew/bin/python3", "/Users/brain/data/research/edge_desk_kb/live/dipday.py", "status"], capture_output=True, text=True, timeout=90).stdout.strip()
    except Exception as e: st = f"status unavailable: {type(e).__name__}"
    L += ["", "## Live paper book (DIPDAY on Alpaca paper)", "", "```", st, "```", "", "Desk proof tracker: desk/PROOF.md. Hedge lane: Agent-Hermes/daily (orders blocked there)."]
    os.makedirs(OUTD, exist_ok=True); p = os.path.join(OUTD, f"conditions-{now.strftime('%Y-%m-%d-%H%M')}.md"); open(p, "w").write("\n".join(L) + "\n"); print(p)
if __name__ == "__main__": main()
