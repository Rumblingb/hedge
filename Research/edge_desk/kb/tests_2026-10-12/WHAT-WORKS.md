# What survived, and where each piece belongs. 12 Oct 2026

Everything here is research and paper. Nothing is live. Each line passed a rule written before the test; the weak spots are listed with it.

## Prop firm account (intraday, trades often)
| Rule | Evidence | Weak spot | Next step |
|---|---|---|---|
| NQ noise breakout, New York session, every signal | 5 years +8,033 points a contract; passes on QQQ too | 2026 is weak; a few days make the year; 1 year results swing with small rule details | Keep on paper; it is the only rule that trades often enough to run a prop account |
| The same rule on payroll Fridays | +0.49R a day against +0.05R; both periods; p 0.007 | 12 days a year; leans on its best 10 days | Never miss that day. Test a larger size forward from 6 Nov |
| NQ dip day as a 1 micro add on | +42 points a trade, 10 of 11 years | 13 trades a year; cannot carry an account alone | Paper it beside the noise rule |

Account handling: about 5 micros on a 50K; add accounts rather than micros; standard payout path; withdraw early; Topstep
and MFFU Pro were the only programmes with a positive median year. If the real edge is half the backtest, the median year
loses the fees at every firm. Copied accounts are one bet.

## Brokerage account (Alpaca first, then options)
| Rule | Evidence | Weak spot | Next step |
|---|---|---|---|
| Dip day on index funds: buy the open after a weak close, sell the close | QQQ +32bp, SPY +21bp, IWM +25bp, DIA +12bp a trade since 2000; all pass | One bet across the four; fading (second half about half the first); worst day -6% to -9% | Paper on Alpaca. This is the cleanest new result |
| Dip buying held a few days (the desk's IBS rule) | 12 of 12 markets; +0.5% a trade over plain holding | No forward trades yet | Already on paper; wait for forward evidence |
| Selling a 1 sd put, about 30 days, on dip days | SPY +0.70% vs +0.42% of strike (t 2.5); QQQ +0.74% vs +0.54% (t 1.9) | Last trade prices, not quotes; short sample (2021 on); a crash month would hurt | Paper it with real quotes before believing the size |
| Vertical spreads on dip days | Positive on both funds, not proven | No edge of their own | Use only as the fixed loss way to hold a dip view |

## Hold book
| Tool | Evidence | Use |
|---|---|---|
| Heat score with a six month rebalance | Drawdown -11% against -59%, on funds it had never seen; half the return | A risk switch, not a return source |
| Heat map (daily) | Shows where money is going; no timing edge | Where to look |

## Dead, so do not spend more time
Stops on the noise rule; faster checks; Asia and London; key levels and waves; every other futures and fund for the noise
rule; skipping after losses; opening range rules; commodity seasons; calendar effects; pairs; weather; far option buying;
event straddles; deep ITM put selling; covered calls and collars; Jev and a trained classifier on price state.

## The honest size of it
One intraday rule, one dip buying edge in three wrappers, and two risk tools. That is enough to start a paper book, not
enough to call a business. The gaps are forward evidence (21 forward trades in all) and a second intraday rule that trades often.
