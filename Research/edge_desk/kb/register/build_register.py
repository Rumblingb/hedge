"""Build one register of everything researched on the trading side: what was tested, the verdict, and where the proof lives.
Read only on every source. Writes only into this folder. Rerun any time: python3 build_register.py"""
import os, re, json, glob, time, collections
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
DESK = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
VAULT = "/Users/brain/memorybrain"; MEM = "/Users/brain/.claude/projects/-Users-brain/memory"; KB = "/Users/brain/data/research/edge_desk_kb"
rd = lambda p: open(p, errors="ignore").read() if os.path.exists(p) else ""
mt = lambda p: time.strftime("%d %b %Y", time.localtime(os.path.getmtime(p))) if os.path.exists(p) else "missing"
rows = []
def add(idea, family, status, numbers, source, date="", lane="Edge Desk"): rows.append(dict(idea=idea.strip(), family=family, status=status, numbers=numbers.strip(), source=source, date=date, lane=lane))

# 1. tracked edges: ladder + test ledger + proof tracker
L = json.load(open(f"{DESK}/algo/data/ladder.json"))["edges"]
T = pd.read_csv(f"{DESK}/algo/data/tests_ledger.csv"); last = T.sort_values("run_uk").groupby("edge").tail(1).set_index("edge"); runs = T.groupby("edge").size()
proof = {}
for ln in rd(f"{DESK}/desk/PROOF.md").splitlines():
    c = [x.strip() for x in ln.split("|")]
    if len(c) > 10 and c[2] in ("PAPER", "WATCH"): proof[c[1]] = dict(fwd_n=c[3], fwd_mean=c[4], need=c[7], date=c[10])
K = rd(f"{DESK}/desk/KNOWLEDGE.md"); kdead = K[K.find("### Dead"):K.find("## 6.")].lower()
DEAD_HINT = {"bk_connors_rsi2": "connors rsi2", "bk_connors_cumrsi": "cumrsi", "bk_connors_double7": "double7", "OVERNIGHT_SPY": "overnight spy", "OVERNIGHT_QQQ": "overnight spy", "EARNINGS_GAP_CONT": "earnings as a multi day trade", "tlt_monthend_lastday": "tlt last day rule has disintegrated", "ORB_LONG_1R_NQ": "opening range 1r"}
edges = sorted(set(L) | set(last.index)); board = []
for e in edges:
    st = L.get(e, {}).get("stage", "not on ladder"); g = last.loc[e] if e in last.index else None; p = proof.get(e, {})
    gate = "no card under this name" if g is None else ("pass" if bool(g.gate_pass) else "fail")
    num = "" if g is None else f"n {int(g.n)}, mean {g.mean_bp:+.1f}bp, t {g.t_clustered:.1f}, placebo p {g.placebo_p:.3f}, runs {int(runs[e])}"
    hint = DEAD_HINT.get(e); conflict = ""
    if hint and (hint in kdead or hint in K.lower()): conflict = "KNOWLEDGE.md calls this dead or decayed, but the gate passed and it is still on the ladder"
    if st in ("PAPER",) and gate == "fail": conflict = "PAPER stage but its latest gate run failed"
    if st == "PAPER" and p.get("fwd_n", "0") in ("0", ""): conflict = (conflict + "; " if conflict else "") + "PAPER with zero forward trades"
    board.append(dict(edge=e, stage=st, gate=gate, backtest=num, forward_trades=p.get("fwd_n", ""), forward_mean=p.get("fwd_mean", ""), trades_needed=p.get("need", ""), proof_date=p.get("date", ""), conflict=conflict))
    add(e, "tracked edge", st if st != "TESTED" else ("TESTED, gate " + gate), num + (f"; forward n {p['fwd_n']}" if p else ""), "algo/data/ladder.json, tests_ledger.csv, desk/PROOF.md", str(last.loc[e].run_uk)[:10] if e in last.index else "")
B = pd.DataFrame(board)

# 2. dead ends, verbatim bullets
sec, cur = "", None; dead = []
for ln in rd(f"{DESK}/desk/DEAD-ENDS.md").splitlines():
    if ln.startswith("## "): sec = ln[3:].strip(); cur = None
    elif ln.startswith(("- ", "* ")): cur = [sec, ln[2:].strip()]; dead.append(cur)
    elif cur is not None and ln.startswith("  ") and ln.strip(): cur[1] += " " + ln.strip()
    else: cur = None
for s, txt in dead:
    d = re.match(r"(\d{4}-\d{2}-\d{2})", txt); scr = re.findall(r"[\w/\-]+\.(?:py|md)", txt)
    add(txt[:400], s, "DEAD", "", "desk/DEAD-ENDS.md" + (" -> " + ", ".join(scr[:3]) if scr else ""), d.group(1) if d else "")

# 3. cloud research rounds (Cowork cloud sessions)
for ln in K[K.find("## 10."):K.find("## 11.")].splitlines():
    c = [x.strip() for x in ln.split("|")]
    if len(c) >= 4 and c[1] and c[1] not in ("Folder", "---"): add(c[2], "cloud research round " + c[1], "DEAD" if "dead" in c[3].lower() or "0 of" in c[3] else "MIXED", c[3], f"desk/knowledge/cloud_research/{c[1].split(',')[0]}", "", "Cowork cloud")
for f, idea, verdict in (("r22_combo.md", "Combined intraday signal (15 weightings incl. Kakushadze and Yu)", "NO EDGE, all 15 dead; best -0.017R net"),):
    add(idea, "cloud research round r22", "DEAD", verdict, f"{KB}/{f}", "2026-10-12", "Cowork cloud")

# 4. earlier fund lane research (June to September), from Claude's memory notes
for f in sorted(glob.glob(f"{MEM}/project_*.md")):
    s = rd(f); d = re.search(r"description: (.*)", s); nm = os.path.basename(f)[8:-3]
    if not d or nm in ("dual_lane", "lenovo_openclaw_setup", "obsidian_mirror", "estate_audit_2026-07-25"): continue
    dm = re.search(r"(20\d\d-\d\d-\d\d)", nm); add(d.group(1)[:400], "earlier research note: " + nm, "VERDICT NOTE", "", f"~/.claude/.../memory/{os.path.basename(f)}", dm.group(1) if dm else "", "Claude Code")

# 5. today
for idea, st, num, src in (
    ("Jev (TypeSafe System One) as a 60 minute direction judge on NQ and ES, battery v1, 1,206 states", "DEAD", "right 30% vs 37.5% for always flat; Brier 1.004 vs 0.664", f"{KB}/jev/REPORT.md"),
    ("Noise breakout check interval 5, 10, 15 minutes instead of 30", "DEAD", "holdout net 2.8 to 4.8 points a trade vs 8.1", f"{KB}/noise_checks/REPORT.md"),
    ("Noise breakout protective stop 0.5 band widths (lead H2), pre registered", "DEAD", "resting stop, 2 points slippage: -1,275 points over all years; gain only in 2022 to 2026", f"{KB}/noise_exits/REPORT.md"),
    ("Noise breakout on ES, gold, silver futures with and without stops", "DEAD", "ES +0.24 points a trade, gold -0.45", f"{KB}/noise_exits/REPORT.md"),
    ("Noise breakout on QQQ (Alpaca), 5 minute bars 2021 to 2026", "PASS, same bet as NQ", "+3.3bp a trade, Holm p 0.011, last year Sharpe 0.28", f"{KB}/noise_exits/REPORT.md"),
    ("Noise breakout on SPY, NVDA, AAPL, AMZN, AVGO, GOOGL, META, MSFT", "DEAD", "all fail the gate", f"{KB}/noise_exits/REPORT.md"),
    ("Noise breakout on 12 Alpaca ETFs standing in for the Topstep list (IWM, DIA, TLT, IEF, GLD, SLV, USO, UNG, FXE, EEM, XLE, XLF), pre registered", "DEAD", "0 of 12 pass; net -0.6 to -6.1bp a trade", f"{KB}/noise_exits/REPORT.md"),
    ("Alpaca data against LSE data, QQQ 5 minute bars", "CHECK", "prices match; drop early close days on Alpaca (after hours prints)", f"{KB}/noise_exits/REPORT.md"),
    ("Heat score from weekly then daily candles, 35 assets 2007 to 2026, 1 month / 6 month / 3 year holds, pre registered", "MAP, not an edge", "HOT beats rest +0.24% next month (t 0.86); portfolio Sharpe 0.62 vs 0.71 hold; drawdown -10% vs -38%", f"{KB}/brain/REPORT.md"),
    ("Asia and London sessions: noise breakout, 15 minute opening range, London trading the Asia range, New York running the London high or low (Cowork, 12 Oct)", "DEAD", "Asia -3.3 points, London -4.5; only New York +4.5", "Cowork chat 'Multi-market scaling program' (cse_015aXcVQGqBorvuetyp7tPBy)"),
    ("Key levels (prior day, overnight, prior week, round 100s, VWAP) as reversal points (Cowork, 12 Oct)", "DEAD", "reverse first 44.0% vs 44.4% at random levels", "Cowork chat 'Multi-market scaling program'"),
    ("Swing structure and wave entries: buy higher lows, sell lower highs; fade failed breaks (Cowork, 12 Oct)", "DEAD", "-0.01R to -0.09R after costs; failed break fade -0.17R", "Cowork chat 'Multi-market scaling program'"),
    ("Selling deep ITM QQQ puts (0.80 to 0.90 delta) on an up bias, 2 to 3 session hold, pre registered", "DEAD", "+$256 a trade but $24 worse than the same delta in shares (t -2.7); up bias made it $37 worse; 7 contracts behind each price", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Dip buying (IBS rule) held 1 month, 6 months, 3 years, nine ETFs 2006 to 2026, pre registered", "DEAD beyond the short exit", "rule exit +0.52% (t 2.7); 1 month +0.36% (t 0.9); 6 months t 0.2; 3 years t 0.4", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("NQ noise rule on payroll (NFP) days, pre registered, 2016 to Jul 2026", "PASS (candidate, tail dependent)", "+0.49R a day vs +0.05 on other days; 2016-21 +0.39, 2022+ +0.61; p 0.007; 25% of profit on 4.6% of days", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("NQ noise rule on CPI days and on big gap days, pre registered", "DEAD", "CPI: negative in 2016-21; gap: t 1.8, no gap in 2022+", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Skipping noise rule trades after losses (three skip rules), pre registered", "DEAD", "skipped trades averaged +0.19R vs +0.06R kept; take every signal", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Topstep payout policy and account size (standard vs consistency path, buffer, 50K/100K/150K)", "FINDING", "standard path, withdraw early; bigger accounts only if micros scale; half edge world median year loses", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("NQ_ORB15_2R on real NQ futures 1 minute bars 2016 to Oct 2026 (first desk replay), pre registered", "DEAD (stays WATCH on the ladder until demoted)", "+0.026R a trade, t 1.15; 2016-21 +0.003R", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Different rules per prop account vs copies (noise, PDH break, ORB15), three Topstep 50K accounts", "FINDING", "no payout years 28% -> 2 to 4%; median gain unproven; account dollar figures are upper bounds (activation fee not modelled)", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Dip buying (RSI2 and IBS) in NQ futures, next day cash session only, no overnight hold, pre registered", "PASS (candidate second prop rule, tail dependent)", "+42 points a trade, t 2.3, both halves, 136 trades; +37bp vs +0.8bp on other days; gone without best 10 days", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Dip buying in NQ and ES futures held to the rule exit (overnight)", "PASS", "NQ +108 points t 3.3; ES +26 points t 2.8", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Dip buying in ES futures, day session only", "DEAD", "+9 points, t 1.6", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Commodity seasons: UNG Sep-Nov, UGA Feb-May, GLD Jan/Aug/Sep, CORN Oct-Jun", "DEAD", "t 0.0 to 1.7, none pass Holm", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Calendar claims on shares: sell in May, Santa window, January small cap effect, September", "DEAD", "September -1.6% t -2.1 but Holm p 0.18; others t under 1.4", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Mean reversion map by variance ratio, 35 assets", "MAP", "shares 0.83, property 0.75 revert at 5 days; commodities 0.98, crypto 1.04 do not", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Heat score with a 6 month rebalance on 29 fresh country and industry funds, pre registered", "PASS as a risk tool", "Sharpe 0.53 vs 0.42 hold, both halves higher; drawdown -11% vs -59%; return 3.9% vs 7.4%", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Seven prop firm 50K programmes on the noise rule trades, real fee models (mf/firms.py)", "FINDING", "Topstep +$833 median year at 5 micros, MFFU Pro +$777 at 10; Tradeify Growth negative; zero edge loses everywhere", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Twelve more pairs with the Chan rule (KO/PEP, XOM/CVX, GLD/SLV, SPY/IWM, QQQ/SPY, XLE/XOP, EWG/EWQ, V/MA, HD/LOW, GS/MS, UPS/FDX, EWU/EWL)", "DEAD", "none pass Holm; V/MA t 2.35 but p_holm 0.24", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Trained classifier (logistic, boosted trees) as a 60 minute direction judge on the Jev state, NQ 2016 to 2026", "DEAD (no usable skill)", "top call right 37.1% vs 36.4% base; Brier gap -0.003", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("QQQ put selling 1 sd OTM about 30 days on dip days vs other days, daily option data 2021 to 2026, pre registered", "NOT PROVEN (lean)", "+0.74% of strike vs +0.54%; t 1.9; Holm p 0.34", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("QQQ vertical spreads on dip days: call debit spread and put credit spread, pre registered", "NOT PROVEN", "+16% and +4.8% of max loss; t 1.1 and 1.4", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("QQQ covered call (1 sd, monthly) and collar vs holding, 2021 to 2026", "DEAD (QQQ pass did not repeat on SPY)", "QQQ Sharpe 0.92 vs 0.86; SPY second half 1.24 vs 1.27; collar worse on both", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Buying 2 sd QQQ call and put on volatility squeeze days with a 3x exit, pre registered", "DEAD", "-39% of premium, t -3.6, worse than other days", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("QQQ at the money call and put the day before CPI, payrolls and Fed, cheap vs costly, pre registered", "DEAD", "cheap -2% (t -0.2), costly +4% (t 0.5)", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Weather: NOAA heating degree day anomaly against next week natural gas (UNG), 16 winters, pre registered", "DEAD (same week link real, next week nothing)", "same week t 2.1; next week correlation +0.004, t 0.07", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Dip day (buy next open, sell close) on QQQ, SPY, IWM, DIA since 2000, pre registered", "PASS (all four, one bet)", "QQQ +32bp t 3.8; SPY +21bp t 3.6; IWM +25bp t 3.1; DIA +12bp t 2.1; other days about 0", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Topstep account layouts with noise plus NQ dip day, monthly fees", "FINDING", "dip day alone loses fees (13 trades a year); 1 micro add on lifts median +$756 to +$873", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("SPY replication of the five options tests (put selling on dips, verticals, covered call, far options, event wings)", "Put selling on dips REPLICATES (candidate); rest dead or unproven", "SPY dip put selling +0.70% vs +0.42% of strike, t 2.5, Holm p 0.077", f"{KB}/tests_2026-10-12/REPORT.md"),
    ("Topstep 50K: one account at many micros vs several copied accounts at 5", "FINDING", "about 5 micros an account is best; at half the edge the median year loses the fees", f"{KB}/noise_exits/REPORT.md"),
    ("1 year and 5 year backtests, second engine (backtesting.py) agrees trade for trade", "CHECK", "NQ 5y +8,033 points; 1y +869 (fragile)", f"{KB}/backtests/REPORT.md")):
    add(idea, "12 Oct 2026 session", st, num, src, "2026-10-12", "Claude Code")
R = pd.DataFrame(rows); R.to_csv(f"{HERE}/REGISTER.csv", index=False); B.to_csv(f"{HERE}/edge_board.csv", index=False)

# source map
def count(p, pat="*.md"): return len(glob.glob(os.path.join(p, "**", pat), recursive=True))
herm = collections.Counter(re.sub(r"[-_]?\d{4}-\d{2}-\d{2}.*", "", os.path.basename(f)[:-3]).lower()[:40] for f in glob.glob(f"{VAULT}/Agent-Hermes/*.md"))
SRC = [("Edge Desk (Claude Code and Codex)", DESK + "/desk", f"KNOWLEDGE.md ({mt(DESK+'/desk/KNOWLEDGE.md')}), DEAD-ENDS.md ({len(dead)} rejected ideas), BOOK.md, PROOF.md, SCOREBOARD.md, HANDOFF.md, STATUS.md"),
       ("Test ledger and ladder", DESK + "/algo/data", f"{len(T)} gate runs on {T.edge.nunique()} rules, {len(L)} edges on the ladder"),
       ("Cowork cloud sessions", DESK + "/desk/knowledge/cloud_research", f"rounds r10 to r21, {count(DESK+'/desk/knowledge/cloud_research', '*')} files; r22 and later staged in {KB}"),
       ("Staging outside the desk", KB, "jev, noise_checks, noise_exits, backtests, register (this folder)"),
       ("Claude Code memory", MEM, f"{len(glob.glob(MEM+'/*.md'))-1} notes, fund research from June 2026 on"),
       ("ChatGPT app (Codex) hedge threads", "~/.codex/sessions and ~/Documents/Codex/2026-10-02/hedge-chat-review", "12 kept chats, 723 archived automation runs; review and repair notes of 2, 3 and 9 Oct"),
       ("Obsidian vault, Claude lane", VAULT + "/Agent-Claude and Shared-Brain/Agent-Claude", f"{count(VAULT+'/Agent-Claude')} + {count(VAULT+'/Shared-Brain/Agent-Claude')} notes"),
       ("Obsidian vault, Hermes and Bill lane (read only, walled)", VAULT + "/Agent-Hermes, Trading, Research-Catalog", f"{count(VAULT+'/Agent-Hermes')} + {count(VAULT+'/Trading')} + {count(VAULT+'/Research-Catalog')} notes; biggest families: " + ", ".join(f"{k} ({v})" for k, v in herm.most_common(6))),
       ("Seagate drive", "/Volumes/Seagate Expansion Drive", "lse-options (ETF ticks, option caches), Agent-Claude research data, hedge-data (walled)")]

st_count = R.status.str.split(",").str[0].value_counts()
M = ["# Research register: everything tested on the trading side", "", f"Built {time.strftime('%a %d %b %Y %H:%M')} UK by build_register.py. Research and paper only. This file is a map built from the sources below; each source stays the owner of its own numbers.", "",
     "## The goal (set by Rajiv, 12 Oct 2026)", "", "One place that says what was tested, what was tried, and what the verdict was, across the hedge chats, Claude Code, Cowork and Obsidian. Then test what is still open, apply what survives, and connect the accounts and data.", "",
     "## Count", "", f"* {len(R)} entries in REGISTER.csv: " + ", ".join(f"{k} {v}" for k, v in st_count.items()) + ".",
     f"* {len(T)} recorded gate runs on {T.edge.nunique()} rules; {int((last.gate_pass == True).sum())} rules pass the gate on their latest run, {int((last.gate_pass != True).sum())} fail.",
     f"* {len(L)} edges on the ladder: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(v['stage'] for v in L.values()).items()) + ". None is at SMALL_LIVE.",
     f"* Forward evidence (PROOF.md, 11 Oct): {sum(1 for v in proof.values() if v['fwd_n'] not in ('0',''))} edges have any forward trade, {sum(int(v['fwd_n']) for v in proof.values() if v['fwd_n'].isdigit())} forward trades in all.", "",
     "## Where research lives", "", "| Place | Path | What is there |", "|---|---|---|"] + [f"| {a} | `{b}` | {c} |" for a, b, c in SRC]
M += ["", "## Every tracked edge", "", "| Edge | Ladder stage | Gate | Backtest (latest run) | Forward trades | Trades needed for proof | Conflict to resolve |", "|---|---|---|---|---|---|---|"]
order = {"PAPER": 0, "WATCH": 1, "TESTED": 2, "OFF": 3, "not on ladder": 4}
for r in B.sort_values("stage", key=lambda s: s.map(order)).itertuples(): M.append(f"| {r.edge} | {r.stage} | {r.gate} | {r.backtest} | {r.forward_trades or '0'} | {r.trades_needed} | {r.conflict} |")
M += ["", "## Conflicts between sources", ""] + [f"* **{r.edge}**: {r.conflict}." for r in B[B.conflict != ""].itertuples()]
M += open(f"{HERE}/manual_conflicts.md").read().splitlines() if os.path.exists(f"{HERE}/manual_conflicts.md") else []
M += ["", "## Tested today (12 Oct 2026)", ""] + [f"* **{r.status}**: {r.idea}. {r.numbers}. `{r.source}`" for r in R[R.family == "12 Oct 2026 session"].itertuples()]
M += ["", "## Cowork cloud research rounds", "", "| Round | Topic | Verdict |", "|---|---|---|"] + [f"| {r.family.replace('cloud research round ', '')} | {r.idea} | {r.numbers} |" for r in R[R.family.str.startswith("cloud research round")].itertuples()]
M += ["", "## Earlier research verdicts (Claude Code memory, June to September)", ""] + [f"* {r.date}: {r.idea} (`{os.path.basename(r.source)}`)" for r in R[R.family.str.startswith("earlier research note")].itertuples()]
M += open(f"{HERE}/manual_open.md").read().splitlines() if os.path.exists(f"{HERE}/manual_open.md") else []
M += ["", f"## Every rejected idea ({len(dead)}, copied from desk/DEAD-ENDS.md)", ""]
for s in dict.fromkeys(x[0] for x in dead): M += [f"### {s}", ""] + [f"* {t}" for ss, t in dead if ss == s] + [""]
open(f"{HERE}/RESEARCH-REGISTER.md", "w").write("\n".join(M) + "\n"); print(len(R), "rows;", len(dead), "dead ends;", len(B), "edges;", int((B.conflict != '').sum()), "conflicts;", len(M), "lines")
print(B[B.conflict != ""][["edge", "stage", "gate", "conflict"]].to_string(index=False))
