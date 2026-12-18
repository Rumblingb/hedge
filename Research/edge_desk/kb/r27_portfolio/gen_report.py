import json
OUT = "/Users/brain/data/research/edge_desk_kb/r27_portfolio"
R = json.load(open(OUT + "/results.json")); E = json.load(open(OUT + "/extras.json")); M = R["M"]
pc = lambda x, d=1: "n/a" if x is None else f"{100 * x:.{d}f}%"
f2 = lambda x: "n/a" if x is None else f"{x:.2f}"
PM = ["P0", "P1", "P2", "P3", "P4", "P5"]
NAMES = {"P0": "P0 equal weight", "P1": "P1 inverse vol", "P2": "P2 risk parity", "P3": "P3 hier. risk parity", "P4": "P4 P2 + Sharpe gate", "P5": "P5 P2 + 10% vol target + governor", "P5x": "P5x (extra: cap 10x)", "SPY": "SPY buy and hold", "60/40": "60/40 SPY/TLT"}
L = []
A = L.append
def table(rows, head):
    A("| " + " | ".join(head) + " |"); A("|" + "|".join(["---"] * len(head)) + "|")
    for r in rows: A("| " + " | ".join(str(x) for x in r) + " |")
    A("")
A("# R27: running several rules together, walk forward")
A("")
A("Research only. No orders, no broker calls. Written 27 Oct 2026 (UK). Spec frozen first, sha256 `" + R["spec_sha"] + "` (file spec.json).")
A("")
A("## The short answer")
A("")
A("- Combining the desk's rules works on paper. The best simple method is **P2, risk parity on a shrunk correlation matrix**: Sharpe 1.28 over 1995 to 2026 against 0.66 for SPY and 0.84 for 60/40, a worst drawdown of 4.1% against 55% for SPY, and 72% of months positive. It held up in both halves (Sharpe 1.29 then 1.28) and in the last two years (Sharpe 1.54).")
A("- The catch is size, not quality. With the rules at unit notional and weights summing to 1, P2 earns only 3.2% a year at 2.5% volatility. To earn a return people care about you must lever the sleeves. The P5 recipe as specified (10% vol target, scale capped at 2x) never reaches 10%: forecast vol of P2 averaged 2.2%, so the cap bound in every month and the drawdown governor never fired (P5 is simply 2 x P2: 6.4% CAGR, 4.9% vol, max drawdown 8.2%). I added P5x, the same with the cap lifted to 10x, which runs at 11.5% vol with Sharpe 1.41 and 16.8% CAGR, but it averages 5.1x sleeve notional, and the marks carry no financing or margin cost for that leverage.")
A("- Most of this is backtest. The rule histories are causal replays of rules whose list was chosen knowing the full history (the kept list, after demotions). Walk forward here protects the weights, not the choice of rules. About 30 forward trades exist, which is far too few to confirm anything. Treat every number below as an upper bound on what live trading will show.")
A("")
A("## Setup")
A("")
A(f"- Rules (12): IBS_MULTI, IBS_QQQ, TURN_OF_MONTH, BTC_TREND, SPY_NEG_GAMMA_5D, SPY_OVERNIGHT_DIP, IWM_OVERNIGHT_DIP, monday_rebound_qqq, GLD_DONCHIAN55, OVERNIGHT_QQQ, tlt_monthend_lastday, NOISE_NQ. FUT_TREND left out: only a card summary exists, no daily series.")
A("- Data: algo/data/book_true_series.parquet. Each rule is a daily return on a constant 1.0 notional, net of the desk's costs and slippage, flat days are zero. NOISE_NQ is the intraday lab trades in return on a 1x NQ notional (already in that file, so trades_C30.csv was not needed). SPY and TLT are adjusted closes from the desk cache; 60/40 is rebalanced daily and starts 31 Jul 2002 when TLT begins.")
A(f"- Walk forward: weights set on the first trading day of each month from data before it, 3 year lookback, 1 year minimum per rule. A rule gets weight only after 252 sessions of history. Evaluation starts {R['ev0']} (three rules eligible) and ends 26 Oct 2026. By the end all 12 are in. Returns use Sharpe with zero risk free rate and 252 days a year.")
A(f"- Covariance: each rule's vol from its own window, correlations from pairwise overlaps, shrunk toward constant correlation with a Ledoit Wolf intensity (average {R['mean_delta']:.2f}), then forced positive definite. Weights are long only and sum to 1. The halves split at {R['mid']}; last 2 years starts {R['last2']}.")
A("")
A("## Table 1. Portfolios as specified (weights sum to 1)")
A("")
rows = []
for m in PM + ["P5x", "SPY", "60/40"]:
    d = M[m]
    to = R["TO"].get(m); en = R["EFFN"].get(m); ds = R["DSR"].get(m)
    rows.append([NAMES[m], pc(d["cagr"]), pc(d["vol"]), f2(d["sharpe"]), f2(d["sortino"]), pc(d["maxdd"]), f2(d["calmar"]), pc(d["worst_day"], 2), pc(d["worst_month"]), pc(d["pos_months"], 0), pc(d["up_days"], 0),
                 f"{to:.2f}" if to == to and to is not None else "n/a", f"{en:.1f}" if en else "n/a", f"{ds[0]:.3f}" if ds else "n/a"])
table(rows, ["method", "CAGR", "vol", "Sharpe", "Sortino", "max DD", "Calmar", "worst day", "worst month", "months up", "days up", "turnover a year (one way)", "effective bets", "deflated Sharpe (6 trials)"])
A(f"Notes. Average correlation between the rules that each method holds (time average of the daily correlation among rules with more than 0.5% weight): P0 {R['AVGC']['P0']:.2f}, P1 {R['AVGC']['P1']:.2f}, P2 {R['AVGC']['P2']:.2f}, P3 {R['AVGC']['P3']:.2f}, P4 {R['AVGC']['P4']:.2f}. Full history average over all 66 rule pairs: {R['avg_c_full']:.2f}. Effective bets is 1 divided by the sum of squared risk contributions, averaged over months, out of up to 12 rules (P5 shares P2's). Turnover is the average yearly one way change in monthly target weights; P5 includes the scale. P5x is not one of the six methods. For 60/40 and SPY the DSR and effective bets are not applicable.")
A("")
A(f"Deflated Sharpe: with 6 trials the six methods have almost the same Sharpe (variance across them is tiny), so the bar (SR0) is only {R['DSR']['P2'][1]:.2f} a year and every method scores about 1.000. That is not strong evidence, because it only counts method choices and ignores how the 12 rules were picked. A harsher stress that counts 50 trials with the spread of Sharpe across the single rules sets SR0 at {R['DSR50']['P2'][1]:.2f}: DSR is still {R['DSR50']['P2'][0]:.3f} for P2 ({R['DSR50']['P3'][0]:.3f} for P3). With 500 trials, SR0 is {E['dsr500']['P2'][1]:.2f} and P2 scores {E['dsr500']['P2'][0]:.3f}, P3 {E['dsr500']['P3'][0]:.3f}. The 32 year length does most of the work. It still assumes returns are independent; the lag one autocorrelation is about -0.06, so that is a fair simplification here. Block bootstrap 5th to 95th percentile of Sharpe: P0 {E['boot_sharpe_5_50_95']['P0'][0]:.2f} to {E['boot_sharpe_5_50_95']['P0'][2]:.2f}, P2 {E['boot_sharpe_5_50_95']['P2'][0]:.2f} to {E['boot_sharpe_5_50_95']['P2'][2]:.2f}, P5x {E['boot_sharpe_5_50_95']['P5x'][0]:.2f} to {E['boot_sharpe_5_50_95']['P5x'][2]:.2f}. The differences between P0, P1, P2 and P5x sit inside those intervals, so do not read much into which of them is first.")
A("")
A("## Table 2. Two halves and the last 2 years")
A("")
rows = []
for m in PM + ["P5x", "SPY", "60/40"]:
    d = M[m]; h1, h2, l2 = d["h1"], d["h2"], d["l2"]
    rows.append([NAMES[m], f"{pc(h1['cagr']) if h1 else 'n/a'} / {f2(h1['sharpe']) if h1 else 'n/a'}", f"{pc(h2['cagr'])} / {f2(h2['sharpe'])}", f"{pc(l2['cagr'])} / {f2(l2['sharpe'])} / {pc(l2['maxdd'])}"])
table(rows, [f"method", f"first half to {R['mid']} (CAGR / Sharpe)", f"second half (CAGR / Sharpe)", f"last 2 years (CAGR / Sharpe / max DD)"])
A("60/40 has no first half before 2002 so its first half covers 2002 to 2010. ")
A("")
A("## Table 3. Fair comparison: everything scaled to 10% volatility")
A("")
A("The raw table mixes sizes. Here every series is multiplied by one constant so its full history vol is 10% (hindsight scaling, for comparison only, not tradable as is). Single rules are measured from their own start inside the window.")
A("")
rows = []
for n, d in R["VM"].items():
    lab = NAMES.get(n, n.replace("rule:", "rule "))
    rows.append([lab, d["start"], pc(d["cagr"]), f2(d["sharpe"]), pc(d["maxdd"]), f2(d["calmar"]), pc(d["worst_day"], 2), pc(d["worst_month"])])
table(rows, ["series", "from", "CAGR at 10% vol", "Sharpe", "max DD", "Calmar", "worst day", "worst month"])
A("## Table 4. Single rules as they stand (unit notional, raw)")
A("")
rows = []
for n, d in M.items():
    if not n.startswith("rule:"): continue
    h1, h2, l2 = d["h1"], d["h2"], d["l2"]
    rows.append([n[5:], d["start"], pc(d["cagr"]), pc(d["vol"]), f2(d["sharpe"]), pc(d["maxdd"]), pc(d["worst_day"]), f"{E['active_share'][n[5:]] * 100:.0f}%", f2(h1["sharpe"]) if h1 else "n/a", f2(h2["sharpe"]) if h2 else "n/a", f"{f2(l2['sharpe'])} ({pc(l2['cagr'])})"])
table(rows, ["rule", "from", "CAGR", "vol", "Sharpe", "max DD", "worst day", "days in the market", "Sharpe first half", "Sharpe second half", "last 2y Sharpe (CAGR)"])
A("Months up for a rule that sits flat most of the time is low by construction, so the portfolio's months up column in Table 1 is the better win rate figure.")
A("")
A("## Rolling 1 year correlation with SPY")
A("")
rows = []
for m in PM + ["60/40"]:
    r = R["RC"][m]
    rows.append([NAMES[m], f"{r['full']:.2f}", f"{r['mean']:.2f}", f"{r['mn']:.2f}", f"{r['mx']:.2f}", f"{r['latest']:.2f}"])
table(rows, ["series", "full history", "mean of rolling", "lowest", "highest", "latest (26 Oct 2026)"])
c = E["capm"]
A(f"The portfolio is not market neutral. P2 moves with SPY about half the time (correlation about 0.55, ranging from 0.27 to 0.76), though its beta is only {c['P2']['beta']:.2f} because it is so small. Regressing P2 on SPY leaves alpha of {c['P2']['alpha_ann'] * 100:.1f}% a year (t {c['P2']['alpha_t']:.1f}); for P5x beta is {c['P5x']['beta']:.2f}, alpha {c['P5x']['alpha_ann'] * 100:.1f}% a year (t {c['P5x']['alpha_t']:.1f}). The desk's own SPY_NEG_GAMMA_5D has a 0.89 correlation with SPY, OVERNIGHT_QQQ 0.52 and IBS_MULTI 0.51: the equity dip rules are long beta in disguise. The drawdown protection is real in the history: in 2000 to 2002 SPY lost 33% while P2 gained {pc(E['stress']['dotcom 2000-03 to 2002-10']['P2'])}; in 2008 SPY lost 37% and P2 gained {pc(E['stress']['2008']['P2'])}; in 2022 SPY lost 18% and P2 lost {pc(E['stress']['2022']['P2'])}. The risk is a regime where the dip rules and BTC trend all fail at once: the worst day in the 12 rule history for any rule was -18.7% (BTC_TREND, unit notional).")
A("")
A("## Why combining helps, in plain words")
A("")
A(f"A portfolio's risk falls when its parts do not move together. The 12 rules have an average daily correlation of only {R['avg_c_full']:.2f}, and 56 of the 66 pairs sit below 0.2 and the median pair is 0.04 (see the heatmap). With low correlation, their good and bad days do not line up, so volatility adds up much more slowly than return. Textbook arithmetic: 12 equal risk rules each at Sharpe 0.6 with correlation 0.1 would combine to a Sharpe above 1.2. We see P2 at 1.28 while the median single rule is about 0.6, so the result is in line with the correlations.")
A(f"Two honest cautions. First, the low correlation is partly mechanical: most rules are flat most days (IBS_QQQ is in the market 16% of days, monday_rebound_qqq 10%, tlt_monthend_lastday 10%), so on any day most pairs have nothing in common. On days when both rules of a pair are on, the average correlation is {E['both_active_corr_mean']:.2f}. Second, correlations rise in stress, and the equity cluster (IBS_MULTI, IBS_QQQ, SPY_NEG_GAMMA_5D, OVERNIGHT_QQQ, and the two overnight dip rules) at 0.3 to 0.6 internally is where a bad week will hurt together. That cluster is six of twelve rules.")
A("")
A("Which rules add the most diversification, two measures. (a) Average correlation with the other 11, lower is better. (b) What happens to P2's Sharpe when the rule is removed and everything is re run walk forward (window 2003 onward, so every version has at least 3 rules; base P2 Sharpe " + f"{R['loo_base']['sharpe']:.2f}, effective bets {R['effN_base']:.1f}). A negative change means the rule was helping.")
A("")
rows = []
for n in sorted(R["avg_other"], key=lambda k: R["avg_other"][k]):
    l = R["loo"][n]
    rows.append([n, f"{R['avg_other'][n]:.3f}", f"{R['corr_spy'][n]:.2f}", f"{l['d_sharpe']:+.3f}", f"{l['effN']:.1f}", f"{E['p2_weight_last'][n] * 100:.1f}%"])
table(rows, ["rule (ordered by average correlation)", "avg corr with other rules", "corr with SPY", "change in P2 Sharpe if removed", "effective bets without it", "P2 weight now"])
A("Reading it. The biggest diversifiers are tlt_monthend_lastday, GLD_DONCHIAN55, NOISE_NQ and BTC_TREND: near zero correlation with everything else. Removing NOISE_NQ, BTC_TREND, monday_rebound_qqq, GLD_DONCHIAN55 or tlt_monthend_lastday each cuts the Sharpe by 0.09 to 0.11, which is the clearest evidence that they earn their place. NOISE_NQ and BTC_TREND have standalone Sharpes above 1 as well (1.07 and 1.23), so they help both ways; the others (GLD, tlt) help mainly by being uncorrelated. Removing OVERNIGHT_QQQ, IWM_OVERNIGHT_DIP or SPY_OVERNIGHT_DIP would have raised Sharpe slightly (+0.08, +0.04, +0.03): they overlap heavily with the equity cluster and are the weakest standalone (Sharpe 0.27, 0.43, 0.51). The desk's own shadow book already gives OVERNIGHT_QQQ zero weight, which agrees. Caveat: NOISE_NQ exists only since July 2016, BTC_TREND since 2015, SPY_NEG_GAMMA_5D since 2020, so their effect is averaged over short spans.")
A("")
A("## What each method did")
A("")
A("- P0 equal weight: looks fine on Sharpe (1.22) but is not diversified in risk terms. BTC_TREND has 50% vol against 3 to 5% for most rules, so it dominates (effective bets only 3.5 of 12). Its 2017 return of 31.6% is almost all BTC. Fragile to one rule.")
A("- P1 inverse vol: Sharpe 1.21, risk spread much better (7.9 bets), low turnover (0.16 a year).")
A("- P2 risk parity: best Sharpe (1.28), best Calmar of the five unlevered methods (0.77), 8.4 effective bets, turnover 0.18 a year. Its weights lean on the quiet rules: tlt_monthend_lastday (23%), monday_rebound_qqq (18%) and TURN_OF_MONTH (11%) now; BTC_TREND gets 1.7%. That is the method working as designed, but it also means the portfolio's return rests on small, quiet sleeves with few trades (tlt_monthend_lastday is in the market 10% of days, and its last two year Sharpe is -0.95).")
A("- P3 hierarchical risk parity: Sharpe 1.13, worst of the six. The clustering concentrates on a few big branches (4.9 bets). Its low drawdown (3.7%) just reflects low vol.")
A("- P4 Sharpe gate: Sharpe 1.15 and turnover 0.89 a year, five times P2's. Chasing the trailing 3 year Sharpe means weights flip on noise, and when BTC_TREND passes the gate it dominates (return skew 4.1, kurtosis 149). The quality gate hurt. Do not use it.")
A(f"- P5 (P2 + 10% vol target, cap 2x, governor): the cap bound in {R['cap_share'] * 100:.0f}% of months, so it equals 2 x P2. The governor never engaged because the worst drawdown was 8.2%, under the 10% trigger. Calmar 0.79. The method as specified is therefore untested on the governor side. Run honestly it shows only that doubling a low risk portfolio doubles return and risk.")
A(f"- P5x (extra, cap 10x): average scale {E['p5x_scale_mean']:.1f}x on weights that sum to 1, reaching the 10x cap in some months; realised vol 11.5% (a bit over the 10% target, probably because 3 year forecasts understate stress vol), Sharpe 1.41, max drawdown 13.9%, Calmar 1.21, last 2 years 18.3% CAGR with a 7.9% max drawdown. Volatility scaling and the governor together lift Sharpe from 1.28 to 1.41, but the bootstrap bands overlap, so call it plausible, not proven.")
A("")
A("Calendar years worst for P2: 2022 (-0.6%) and 2002/2001 near flat. P2 has had one negative calendar year in 32. P5x: negative in 2001 (0.0%), 2002 (-0.2%), 2022 (-2.6%).")
A("")
A("## Charts")
A("")
A("- cum_return_P0_P5.png: left, growth of 1 as specified (SPY wins on raw growth because the portfolios are unlevered and small); right, all scaled to 10% vol (ex post), where P5 and P2 sit far above SPY and 60/40.")
A("- rule_corr_heatmap.png: the correlation heatmap of the 12 rules. The three clusters stand out: the equity dip group, the two overnight dip rules at 0.59 with each other, and a block of near zero rules (BTC, GLD, tlt, NOISE).")
A("")
A("## Honest limits")
A("")
A("1. Backtests. Almost all the history is replay, not live. Only about 30 forward trades exist, nowhere near enough to confirm any rule, let alone the blend.")
A("2. Selection bias. The 12 rules are the ones the desk kept after seeing their full histories (and some were demoted on the same data). Walk forward fixes weight choice only. A portfolio of survivors always looks better than a portfolio of everything the desk ever tried.")
A("3. Costs and leverage. Rule marks include card costs and slippage. They do not include financing, margin, borrow or the cost of running up to 5x sleeve notional (P5x). NOISE_NQ and BTC trend are in futures or spot with real capacity limits.")
A("4. Few trades behind the quiet rules. tlt_monthend_lastday, monday_rebound_qqq, TURN_OF_MONTH and GLD_DONCHIAN55 trade rarely; risk parity gives them the biggest weights precisely because they look calm, and calm is not safe when the sample holds few events.")
A("5. Correlation breaks. The matrix is estimated from calm and busy days alike. In a crash day (Aug 2024, Feb 2018 type) several rules lost together in the desk's own stress study.")
A("6. Rule start dates differ, so early results come from 3 to 7 rules and the later ones from all 12. Halves are not like for like in rule count.")
A("7. Win rate. The portfolio is up on 53% of days and 72% of months. That is a good, not extreme, hit rate; the Sharpe comes mainly from low volatility and low correlation, not from a high daily win rate.")
A("")
A("## Recommended allocation method")
A("")
A("Use **P2 (equal risk contribution on a shrunk covariance, rebuilt monthly, 3 year lookback)** as the weighting method. It had the best or equal best Sharpe among the six, spreads risk best (8.4 effective bets), has low turnover, and was stable across halves and the last two years. Then set the overall size separately, from the drawdown you can stand, not from a Sharpe target: use a vol target (as in P5) but with the cap and the leverage you can actually finance, and keep the desk governor (it did not trigger in any unlevered run, so it is untested). Do not use P4 (turnover, spikes) or P0 (one rule dominates). P1 is a fine fallback if P2's quiet rule weights worry you. Before any live use, consider capping any single rule's weight (tlt_monthend_lastday is 23% in P2 now) and dropping or down weighting OVERNIGHT_QQQ, which only adds equity beta.")
A("")
A("## Files")
A("")
A("In /Users/brain/data/research/edge_desk_kb/r27_portfolio/: spec.json, r27.py (the run), gen_report.py, REPORT.md, results.json, extras.json, daily_returns.csv, rolling_corr_spy_1y_every5d.csv, rule_corr.csv, weights_P2.csv, weights_P3.csv, weights_P5.csv, monthly_diagnostics.csv, cum_return_P0_P5.png, rule_corr_heatmap.png, run.log.")
open(OUT + "/REPORT.md", "w").write("\n".join(L) + "\n")
print("ok", len(L))
