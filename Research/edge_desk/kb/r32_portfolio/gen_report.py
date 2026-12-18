import json, pandas as pd, numpy as np
O = "/Users/brain/data/research/edge_desk_kb/r32_portfolio/"
def md(df, fmt=None):
    cols = list(df.columns); L = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        L.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(L)
pc = lambda x: f"{100*x:.1f}%"
spec_sha = open(O + "spec.sha").read().split()[0]
b = pd.read_csv(O + "p1_books.csv")
t1 = pd.DataFrame({"book": b.book, "from": b.start, "CAGR": b.CAGR.map(pc), "vol": b.vol.map(pc), "Sharpe": b.Sharpe.round(2),
                   "95% CI": [f"{a:.2f} to {c:.2f}" for a, c in zip(b.Sh_lo, b.Sh_hi)], "Sortino": b.Sortino.round(2), "skew": b["skew"].round(1),
                   "max DD": b.maxDD.map(pc), "Calmar": b.Calmar.round(2), "last 2y CAGR": b.CAGR_l2y.map(pc), "last 2y Sharpe": b.Sharpe_l2y.round(2), "DSR": b.DSR.round(2)})
t1b = pd.DataFrame({"book": b.book, "worst day": b.worst_day.map(pc), "worst month": b.worst_month.map(pc), "% up months": (100 * b.pos_months).round(0).astype(int).astype(str) + "%",
                    "Sharpe half 1": b.Sh_half1.round(2), "Sharpe half 2": b.Sh_half2.round(2), "avg sleeve Sharpe": b.avg_sleeve_Sharpe.round(2)})
k = json.load(open(O + "p1_kelly.json"))
kr = []
for lab, v in k.items():
    for n in ("full", "half", "quarter"):
        x = v[n]; kr.append({"Sharpe case": lab, "Kelly": n, "leverage on 10% vol book": round(x["lev"], 2), "annual vol": pc(x["vol"]), "median max DD": pc(x["dd_med"]), "p95 worst max DD": pc(x["dd_p95"]),
                             "median CAGR": pc(x["cagr_med"]), "p5 CAGR": pc(x["cagr_p5"])})
tk = pd.DataFrame(kr)
s = pd.read_csv(O + "p2_single.csv")
cols = ["risk_pct", "contracts", "variant", "p_pass", "med_days_to_pass", "p_blow60", "payouts12", "fees12", "net_month", "p_payout"]
def fmt_s(x):
    y = x[cols].copy(); y["risk_pct"] = (100 * y.risk_pct).round(0).astype(int).astype(str) + "%"
    for c in ("p_pass", "p_blow60", "p_payout"): y[c] = y[c].map(pc)
    for c in ("payouts12", "fees12", "net_month"): y[c] = y[c].round(0).astype(int)
    y["med_days_to_pass"] = y.med_days_to_pass.round(0)
    y.columns = ["risk of MLL", "MNQ", "variant", "P(pass)", "median days", "P(blow in 60d)", "payouts 12m $", "fees 12m $", "net $/month", "P(payout)"]
    return y
best = json.load(open(O + "p2_best.json"))
tb = []
for sz in ("50K", "150K"):
    x = s[(s["size"] == sz) & (s.risk_pct == best[sz]["risk_pct"]) & (s.variant == best[sz]["variant"])]
    for e in ("back", "design", "half", "zero"):
        r = x[x.edge == e].iloc[0]
        tb.append({"account": sz, "edge": e, "P(pass)": pc(r.p_pass), "median days": int(r.med_days_to_pass), "P(blow in 60d)": pc(r.p_blow60), "payouts 12m $": int(r.payouts12), "fees 12m $": int(r.fees12),
                   "net $/month": int(r.net_month), "net p10 12m $": int(r.net_p10), "P(payout)": pc(r.p_payout)})
tb = pd.DataFrame(tb)
cb = []
for sz in ("50K", "150K"):
    for e in ("back", "half"):
        for v in ("base", "a_N7", "b_daily_stop", "a+b"):
            x = s[(s["size"] == sz) & (s.edge == e) & (s.variant == v) & (s.risk_pct == 0.40)].iloc[0]
            y = s[(s["size"] == sz) & (s.edge == e) & (s.variant == v) & (s.risk_pct == 0.10)].iloc[0]
            cb.append({"account": sz, "edge": e, "variant": v, "net $/m at 40%": int(x.net_month), "P(pass) 40%": pc(x.p_pass), "P(blow 60d) 40%": pc(x.p_blow60), "P(payout) 40%": pc(x.p_payout),
                       "net $/m at 10%": int(y.net_month), "P(pass) 10%": pc(y.p_pass), "P(blow 60d) 10%": pc(y.p_blow60), "P(payout) 10%": pc(y.p_payout)})
cb = pd.DataFrame(cb)
f = pd.read_csv(O + "p2_fleet.csv")
tf = pd.DataFrame({"edge": f.edge, "mode": f["mode"], "month": f.month, "p10 $": f.p10.round(0).astype(int), "median $": f["median"].round(0).astype(int), "p90 $": f.p90.round(0).astype(int),
                   "mean $": f["mean"].round(0).astype(int), "P(net>0)": f.p_pos.map(pc), "accounts alive": f.alive.round(1)})
def p3table(fn):
    p = pd.read_csv(O + fn)
    return pd.DataFrame({"edge": p.edge, "budget $/m": p.budget, "P($100k by 2y)": p.P2.map(pc), "by 3y": p.P3.map(pc), "by 5y": p.P5.map(pc), "median months to $100k": p.med_months_to_100k.round(0),
                         "median wealth y1": p.w_y1.round(0).astype(int), "y2": p.w_y2.round(0).astype(int), "y3": p.w_y3.round(0).astype(int), "y4": p.w_y4.round(0).astype(int), "y5": p.w_y5.round(0).astype(int),
                         "own cash in $": p.own_in.round(0).astype(int), "share contributions": p.sh_contrib.map(pc), "share prop payouts": p.sh_payouts.map(pc), "share broker compounding": p.sh_broker.map(pc)})
p3 = p3table("p3_path.csv"); p3f = p3table("p3_path_fee3x.csv")
pp = pd.read_csv(O + "p3_path.csv")
spy = pd.DataFrame({"budget $/m": pp.budget.unique(), "own cash in $": pp.own_in.unique().astype(int)})
sp = pp[pp.edge == "back"]
spy = pd.DataFrame({"budget $/m": sp.budget, "own cash in $": sp.own_in.astype(int), "SPY P($100k by 2y)": sp.spy_P2.map(pc), "by 3y": sp.spy_P3.map(pc), "by 5y": sp.spy_P5.map(pc),
                    "median wealth y1": sp.spy_w_y1.round(0).astype(int), "y3": sp.spy_w_y3.round(0).astype(int), "y5": sp.spy_w_y5.round(0).astype(int)})
wl = json.load(open(O + "p1_weights.json")); corr = open(O + "p1_corr.txt").read().split("ETF12")[0]
R = f"""# r32 portfolio: books, prop accounts and the path from nothing to six figures

Research only. No orders, no broker calls, no desk file edited except one dated block appended to desk/HANDOFF.md. Date 9 November 2026 (London).
Frozen spec: spec.json, sha256 {spec_sha}. Seeds 3201 (Part 1), 3202 (Part 2 single account), 3203 (fleet and Part 3). Code: p1_books.py, engine.py, p2_prop.py, p3_path.py.

## Read this first: three cautions

1. **The prop payout engine is generous and drives Part 3.** I reused the desk's Topstep mechanics (mf/topstep.py, public rules of 24 Sep 2026). In that engine a payout takes up to half the balance out as cash, resets the floor to zero, and the account can then only lose what is left. That makes a prop account behave like a cheap option. The proof is that even the zero edge series (mean removed from every trade) shows positive net cash at 40 percent risk. So the absolute dollar figures in Parts 2 and 3 describe the rules as coded, not what you will bank. Not modelled: monthly subscription fees (Topstep bills a combine by the month; I used one fee per attempt, 95 and 200 from run_legends_prop3.py), activation fees, the intraday tick path (breach is tested after each trade close only), slippage on stop outs, payout approval delays, firm discretion, and any rule change. I also did not check the rules myself against Topstep. Treat Part 3 numbers as an upper bound and use the stage gates at the end to find out how much is real.
2. **Prop results are driven by the R-multiple conversion.** N2 points are not stationary: the median band width was 12 points in 2016 and 108 points over the last two years. I therefore converted every trade to R (net points divided by 0.5 band width) and re-priced at the current band median, **{108:.0f} points** (last two years; the all history median is 54). One MNQ with a 0.5 band stop is then about $107 of risk, so 10 percent of a 50K max loss limit ($200) is 2 contracts and 40 percent ($800) is 7. In R terms the design period is not weak (mean R per trade 0.13 in 2016 to 2021, 0.18 in 2022 to 2026), which is why "design only" lands close to "backtest" below. The weak design period in the futures report is a points effect.
3. **Combining does not beat N2 on Sharpe.** On the same window (2021 on) N2 alone has Sharpe 1.64, B_ALL 1.29. The book gains are lower drawdown and a smoother path, not a higher Sharpe than the best sleeve. N2 can only be run on a prop account or a futures broker; ETF and option sleeves cannot replace it.

## Part 1: books

Every sleeve is scaled to 10 percent annual volatility using only past data (expanding volatility, one day lag). Weights are refitted monthly on the past 756 days (minimum 252). Books are compared as sleeve mixes, so volatility differs (see the vol column). N2 and its variants are converted to a fraction of NQ notional (points divided by the day's entry price), so the Sharpe of 1.44 here differs from the 1.32 in points per unit in the futures report. Options history starts 2020, so options and B_ALL start in late 2020 and 2021 (first year of data is needed for weights). The B_ETF 12 rule book is the r27 P2 list including NOISE_NQ.

{md(t1)}

DSR is the deflated Sharpe probability with {len(b)} book variants as the number of trials. Second table:

{md(t1b)}

Weights (mean over time): B_ALL ERC {wl['ERC_mean']}; HRP {wl['HRP_mean']}. Latest ERC {wl['ERC_last']}. Latest ETF 3 rule risk parity {wl['ETF3_last']}.

### Correlations (daily, normalised sleeves)

```
{corr}```

O4 (the IBS put spread) is 0.66 correlated with the ETF IBS rules and 0.55 with T3, because all three use the same IBS signal. B_ALL looks like five sleeves but behaves like about three. N2 is the only sleeve with low correlation to everything (0.01 to 0.27).

### What the tables say

* **N2 alone is the best book on every ratio** (Sharpe 1.44, Calmar 1.37). N5 volatility sizing and N6 event sizing do not help in the Sharpe or Calmar sense once converted to percent terms (N2+N5 1.33, N2+N5+N6 1.39). Keep plain N2.
* **B_FUT (N2 plus T3)** Sharpe 1.06 against 0.90 for the average sleeve: combining gains 0.17 Sharpe over the average but loses to N2 alone, because T3 (Sharpe 0.57) is much weaker.
* **B_OPT** has a Sharpe of 0.90 but the 95 percent interval runs from 0.02 to 1.70 and DSR is 0.69, so it is not proven. The first half Sharpe was 0.21 and the second 1.47.
* **Tail hedge: it only costs return.** Calmar falls from 0.67 to 0.55 at 0.25 notional hedge and 0.41 at 0.5, and max drawdown does not improve (8.9 percent to 9.4 and 10.4). The 2020 to 2026 window has no crash large enough to repay it.
* **B_ETF:** the 3 rule book is Sharpe 0.81 over 25 years, the 12 rule book 1.30 with an 5.4 percent max drawdown. Diversification across the 12 is real (average sleeve Sharpe 0.55, book 1.30).
* **B_ALL:** ERC beats HRP (1.29 against 1.13, Calmar 1.27 against 1.07). Adding the 10 percent vol target and drawdown governor takes CAGR from 7.9 to 14.0 percent at 11.4 percent vol, Sharpe 1.21, max drawdown 14.3 percent. The governor did not help here (Calmar 0.98 with, 1.00 without), because the sample had no deep drawdown to protect against. Keep it as insurance, not as an edge.

### Kelly sizing for B_ALL (from 1,000 block bootstrap paths of 5 years)

Leverage is a multiple of the 10 percent vol B_ALL book (no financing cost modelled).

{md(tk)}

Full Kelly on the backtest Sharpe is about 10.8 times the book (107 percent vol) and would have a median 88 percent drawdown. That is a statistic of a short sample with Sharpe 1.2, not a plan. Under the half Sharpe case, quarter Kelly is 1.4 times (14 percent vol, median drawdown 22 percent) which is close to the 12 percent vol cap used in Part 3 (1.2 times).

## Part 2: prop accounts (5,000 paths, 5 day blocks, 312 trading days, money counted over 12 months = 252 days)

Rules used (from mf/topstep.py): combine target $3,000 (50K) or $9,000 (150K); trailing end of day maximum loss $2,000 or $4,500 that locks at zero; daily loss limit $1,000 or $3,000 applied as a cap on the daily loss; 55 percent consistency (target rises to best day divided by 0.55); funded account standard path needs 5 winning days of $150 or more and positive net, payout is the smaller of the cap ($4,000 or $10,000), half the balance, and balance minus half the max loss; minimum $125; split 90/10; floor $0 after a payout; no trading for the rest of that week after a payout. Fees per combine attempt $95 and $200 (assumption from run_legends_prop3.py; no activation fee). A failed account is replaced at once with a new combine, all at your cost, for 12 months. Breach test uses the lowest point after any trade close. Edge cases: backtest, design period only (2016 to 2021 trades), zero edge (mean R removed from every trade), half edge (half the mean R removed). Variants: base N2; (a) N7 trade list (stop after 2 losing trades); (b) daily stop at half the daily loss limit, applied after each trade close; (a)+(b). The grid is risk per trade 10, 15, 25, 40 percent of the max loss limit. The full grid (128 cells) is in p2_single.csv.

"Best setting" means the highest expected net cash per account per month under the half edge case (the planning case). Both sizes choose **40 percent risk, base N2, no circuit breaker**, the edge of the grid, so even higher risk might pay more in this model. The survival best setting is the opposite end (10 percent risk), as the half edge table below shows.

### Best setting by account size

{md(tb)}

(50K: 7 MNQ per trade, $800 risk. 150K: 17 MNQ, $1,800 risk.) The profile is a lottery: only about a third of combines pass, about three quarters of funded accounts are blown inside 60 days, and the 12 month chance of at least one payout is 66 to 77 percent at the half edge. This is the cheap option shape described in caution 1.

### The circuit breaker question

Averaged over the grid, both circuit breakers lower net cash and do not raise survival. Selected cells (full set in the CSV):

{md(cb)}

**Answer: no.** The stop after 2 losing trades (a) cuts net cash by roughly a quarter to a third at 40 percent risk and lowers P(pass) and P(payout). It does not reduce the chance of blowing a funded account (it rises slightly, 76 to 80 percent for the 50K at half edge). The daily stop at half the daily loss limit (b) is neutral at 10 percent risk and very damaging at 40 percent (net falls from $861 to $204 a month for the 50K, half edge) because it cuts the days that start with a loss and then recover, which is exactly where N2 makes money (the same reason N7 loses 2.16 points a day in the futures study). A low risk setting is the only thing that helps survival, and it costs most of the cash. Note the desk fleet policy currently carries a daily stop at 50 percent of the daily loss limit and a maximum of 2 losses a day (fleet.py DEFAULT_POLICY "sizing"). This study says both lower net cash for N2. I did not change anything.

### Fleet (up to 5 accounts copied, 3,000 paths, half edge best settings for 50K and 150K)

Rules: start with one combine paid from own money; own money pays only four combine purchases in total (the first plus three restarts, only when nothing is alive); payouts go 100 percent to the fee fund until it holds 2 fees, then 20 percent; a new combine is bought when the fund holds 2 fees. "Switch" means combines bought after the third payout are 150K. Net cash = payouts after the 90/10 split minus all fees. All accounts trade the same days, so failures cluster.

{md(tf)}

The median is always minus $380 (four combines, no payout): 55 to 76 percent of paths end with negative net cash (the four own money attempts produce no payout). Everything positive comes from the tail. Switching to 150K raises the mean and p90 in all three edge cases and costs more in fees. The mean and p90 figures carry caution 1.

## Part 3: from $0 to $100,000 (3,000 paths, monthly steps, 5 years)

Stage rules as specified: prop fleet is the fleet above (50K, switching to 150K after 3 payouts; best settings from Part 2). Payouts go to the fee fund until it holds 2 combine fees, then 20 percent to the fee fund and 80 percent to the broker account. Budget $0 means a one off $500 pays fees; $300 and $1,000 a month pay fees when the fund cannot, and anything above 2 fees at each month end goes into the broker account. The broker account runs B_ALL (base book, 10 percent vol, monthly returns from 3 month block bootstrap of its 69 months). Planning case: Sharpe haircut to half, half Kelly of that is far above the cap, so the 12 percent vol cap binds (1.2 times the base book, within an assumed 1.5 times limit from futures margin, fractional sizing, no financing cost). The drawdown governor runs on the broker index. The edge factor (backtest, half, zero) multiplies the mean of both the prop returns and the B_ALL returns. Wealth = broker account + fee fund + any unspent wallet. Shares are the ratio of mean components to mean final wealth: contributions = own cash in minus fees it paid, prop payouts = payouts after the split minus fees the fund paid, broker compounding = the rest.

{md(p3)}

SPY benchmark: the same cash flows into SPY, monthly bootstrap of 1995 to 2026 (budget $0 invests the $500 once). SPY never reaches $100,000 except $1,000 a month in about 15 percent of paths by year 5; its median wealth is shown below and is the realistic comparison.

{md(spy)}

Sensitivity, combine fees three times higher (a rough stand in for monthly subscriptions):

{md(p3f)}

Charts: books_cumulative.png (books from January 2020, log scale), path_fans_300.png (p10 to p90 fans for the three edge cases at $300 a month; path_fans_300_fee3x.png is the fee sensitivity).

### Reading Part 3

* With no income budget the plan is a coin flip at best: the $500 pays about five combines, and in the backtest case 48 percent of paths reach $100,000 in five years, half edge 33 percent, zero edge 19 percent. Most of the rest end with about $25 left.
* With $300 a month the model says 86 percent (backtest), 67 percent (half) and 43 percent (zero) reach $100,000 inside three years. Those are the engine's numbers. The fee three times sensitivity cuts the half edge three year figure from 67 to 46 percent and the zero edge from 43 to 24 percent, so the answer is not robust to the cost of the combines.
* Prop payouts supply 70 to 100 percent of final wealth in every case. Broker compounding is 11 to 26 percent in the backtest and half cases and zero by construction in the zero edge case. The broker account is a place to park money, not the source of six figures, at least for five years.
* Contributions are a small share of wealth (under 15 percent) even at $1,000 a month ($60,000 in), because the prop engine dwarfs them. SPY at $1,000 a month reaches a median $80,000 after five years on $60,000 paid in, which is the honest, boring benchmark.

## The recommended system (one page)

**Principle:** one proven sleeve (N2) carries the prop fleet; broker money is run as B_ALL at a modest size; nothing is sized by Kelly beyond quarter Kelly of the half Sharpe case; nothing here is live until the stage gates are passed.

| where | what | size | risk rules |
|---|---|---|---|
| Topstep 50K combines and funded accounts | N2 only, on MNQ, flat by 15:55 ET | model best is 40 percent of the max loss limit ($800, about 7 MNQ at the 107 point band). Start at 25 percent ($500, 5 MNQ) until the first payout. | no stop after 2 losers, no half DLL daily stop (both lower cash); keep the platform's daily loss limit; payout as soon as eligible; do not trade the rest of the week after a payout request (in the engine) |
| Topstep 150K | same N2, from the 4th payout only | 40 percent ($1,800, 17 MNQ) | same |
| Fleet | up to 5 copied accounts, bought only from the fee fund (2 fees at hand) | own money for the first combine and at most three restarts | pause after 2 failures in 30 days (desk policy) |
| Broker, futures | N2 and T3 at equal risk (B_FUT) | T3 stays small: Sharpe 0.57 | N2 here is the broker version of the same rule |
| Broker, shares | IBS_MULTI, IBS_QQQ, TURN_OF_MONTH first, then the 12 rule risk parity book | risk parity (latest weights above) | desk drawdown governor 10 to 25 percent |
| Broker, options | O4 and O5 only after the shares book is live; no O7 tail hedge | 1 percent risk per trade | O4 lost to shares in the paired test and is 0.66 correlated with the IBS rules; treat as optional |
| Broker, total | B_ALL ERC with a 10 percent vol target, up to 12 percent | 1.0 to 1.2 times the base book. Never above quarter Kelly of the half Sharpe case (1.4 times) | governor: cut from 10 percent drawdown to 0.25 times at 25 percent |

**Stage gates**
1. Gate 0 (now): confirm in writing with Topstep the copy trading, MNQ automation and payout rules (the desk already has TOPSTEP-QUESTIONS-20261002.md). Re-check the combine fee structure (monthly or per attempt), since the results above depend on it. No money before this.
2. Gate 1: one 50K combine at 25 percent risk. Pass test: 40 sessions of live fills with mean R per trade above zero and fills within one point of the replay. Expected pass chance per combine is only 30 to 40 percent; budget for 4 attempts ($380).
3. Gate 2: first payout received and matched to the engine. Only then raise to 40 percent and add accounts, to a maximum of 3 until two payouts have cleared. Compare every payout with the model; if payouts come in below half of the half edge column, stop adding accounts.
4. Gate 3: fee fund holds 2 fees. From then 20 percent of each payout stays in the fund and 80 percent goes to the broker account. The broker book starts with shares sleeves only.
5. Gate 4: switch new combines to 150K after the third payout, add futures and options sleeves to the broker only when the account passes about $10,000, and add the volatility target after that.
6. Kill rules: stop new combines if two combines in a row fail within 10 days, or if cumulative fees exceed twice cumulative payouts after 6 months.

Open items for you: (1) verify the Topstep fee structure and payout rules, which move every dollar figure here; (2) decide whether to review the desk fleet policy daily stop and 2 loss rule; (3) the options sleeves have only 6 years and the paired test says O4 does not beat shares.
"""
open(O + "REPORT.md", "w").write(R)
print(len(R))
