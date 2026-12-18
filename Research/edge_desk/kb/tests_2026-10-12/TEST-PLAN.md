# Everything to test. Master list, started 12 Oct 2026

Standing goal (Rajiv): do not stop until every line here has a verdict. One pre registered test at a time. Every verdict
goes into the register (RESEARCH-REGISTER.md). A dead idea is a good result if it is true.

State: DONE (verdict in the register) · READY (data on hand) · DATA (needs a data source) · HERMES (needs the transcript
pull first) · RAJIV (needs a decision or login).

## A. Prop firm intraday (the income engine)
| # | Test | State | Note |
|---|---|---|---|
| A1 | NQ noise breakout, New York | DONE: works, weak in 2026 | the one passing intraday rule |
| A2 | Check interval, stops, other sessions, key levels, waves, VWAP setups, opening ranges, 18 famous trader rules | DONE: all dead | register |
| A3 | Noise rule on days known before the open: CPI, payroll, big gap | DONE 12 Oct: payroll days pass (+0.49R a day vs +0.05, both periods, p 0.007); CPI and gap fail | never miss payroll Friday; size tilt is a new forward test (A3b) |
| A3b | Larger size on payroll days, forward on paper from 6 Nov 2026 | READY (forward only) | 12 events a year, slow proof |
| A4 | Take every signal vs skipping after losses | DONE 12 Oct: take every signal; skipped trades were better (+0.19R vs +0.06R) | skipping gives up over half the profit |
| A5 | A second and third prop rule: NQ_ORB15_2R and NQ_PDH_PDL_BREAK | DONE 12 Oct: ORB15 fails on real futures (+0.026R, t 1.2); PDH stays WATCH (+6.7 points, t 2.6, family p 0.066) | both 0.4 to 0.6 correlated with noise; ES_QUIET_ORB not rerun |
| A6 | Dip buying (IBS) in MNQ and MES | DONE 12 Oct: NQ passes both overnight (+108 points, t 3.3) and day session only (+42 points, t 2.3); ES passes overnight only | best second prop rule so far; tail dependent; 13 trades a year |
| A6b | NQ dip day forward on paper next to the noise rule | READY (forward only) | |
| A6c | Dip day (open to close) on QQQ, SPY, IWM, DIA | DONE 12 Oct: all four pass (QQQ +32bp t 3.8, SPY +21bp, IWM +25bp, DIA +12bp), both halves, last 5 years | one bet, about 16 days a year; the brokerage rule |
| B2c | Prop account layouts with noise plus dip day | DONE 12 Oct: dip day alone cannot run a prop account (too few trades); as a 1 micro add on it helps slightly | |
| A7 | Gold and oil session rules on real futures bars | DATA (confirmed 12 Oct: the vault has only ES, NQ, GC, SI for the US; the rest are Eurex) | needs another vendor |
| A8 | What paid prop traders actually did (rule, size, accounts, time to payout) | HERMES | brief written |
| A9 | Each rule Hermes extracts that is specific enough to code | HERMES | one test card each |

## B. Prop account mechanics (how the money is actually made)
| # | Test | State | Note |
|---|---|---|---|
| B1 | Best size per account | DONE: about 5 micros | add accounts, not micros |
| B2 | Copies vs different rules per account | DONE 12 Oct: mixing cuts no payout years from 28% to 2 to 4%; the median gain depends on unproven rules | dollar figures are upper bounds (activation fee missing) |
| B2b | Account sims with full fees | DONE 12 Oct inside B5: monthly fees modelled; Topstep 50K median +$833 | activation fee path still unconfirmed with Rajiv |
| B3 | Payout policy | DONE 12 Oct: standard path, withdraw early (buffer $0 to $1,500); week pause does not matter | consistency path is clearly worse |
| B4 | 50K vs 100K vs 150K | DONE 12 Oct: bigger only helps if micros scale with it (150K at 15 micros best); fees assumed | straight to funded not modelled |
| B5 | Seven prop programmes on the same trades, real fee models | DONE 12 Oct: Topstep 50K (+$833 median) and MFFU Pro best; Tradeify Growth loses; all lose at half edge on the median | Apex and Lucid not in the rule file |
| B6 | Edge needed for prop to beat simply investing the fees | DONE: about 0.07R a trade | r20 |
| B7 | Topstep base rates | DONE: 16.8% pass, 33.3% of funded get a payout, 0.71% reach live | their 2025 disclosure |

## C. Options (the brokerage stage)
| # | Test | State | Note |
|---|---|---|---|
| C1 | 0DTE condors and premium selling | DONE: costs and tails eat it | |
| C2 | Earnings straddle selling | DONE: loses | |
| C3 | OTM lottery buying, 330 rules | DONE: none pass | a 100x happens 1 to 2 times a year |
| C4 | Deep ITM options as a vehicle (buying) | DONE: nearly free wrapper, too thin | |
| C5 | Selling deep ITM puts on an up bias | DONE today: fails, shares do better | tests_2026-10-12 |
| C6 | Calendar spreads around CPI, payrolls, FOMC, earnings | DATA | needs option quotes, prints as a first pass |
| C7 | Vertical spreads on dip days (call debit, put credit) | DONE 12 Oct: +16% and +4.8% of risk, neither proven (t 1.1, 1.4); a fair fixed loss vehicle, no edge of its own | QQQ only; last trade prices |
| C8 | OTM buys on a volatility squeeze with a 3x exit | DONE 12 Oct: DEAD, -39% of premium (t -3.6) | worse than buying on other days |
| C9 | Cash settled index options (XSP, SPX) | DATA (confirmed 12 Oct: none in the vault) | needs another vendor |
| C10 | Put selling on dips, about 30 days | DONE 12 Oct: candidate. SPY +0.70% vs +0.42% of strike (t 2.5, passes the family bar); QQQ same sign (t 1.9) | last trade prices; paper with real quotes next |
| C11 | Covered calls and collars | DONE 12 Oct: DEAD. QQQ result did not repeat on SPY; collar worse on both | |
| C12 | VIX term structure and vol timing (VVIX, VIX9D) | DONE: weak, about 4 trades a year | watch only |

## D. Swing and daily (holds of days to weeks)
| # | Test | State | Note |
|---|---|---|---|
| D1 | Dip buying, IBS and RSI2 | DONE: strongest edge, on paper | |
| D2 | Dip buying held 1 month, 6 months, 3 years | DONE today: only the short exit pays | |
| D3 | Turn of month | DONE: real but soft; forward test starts 30 Oct | |
| D4 | Overnight holds, Monday rebound, gamma, gold breakout | DONE: watch list | |
| D5 | Momentum, long short, 12 to 1 | DONE: dead or weak | |
| D6 | Heat with a 6 month rebalance, 29 fresh funds | DONE 12 Oct: passes as a risk tool (drawdown -11% vs -59%, Sharpe slightly higher in both halves, half the return) | sensitive to rebalance length |
| D7 | Twelve more pairs | DONE 12 Oct: none pass | V/MA nearest, fails the family count |
| D8 | Mean reversion map | DONE 12 Oct: share indexes and sectors revert at 5 days; commodities, currencies, crypto do not | |
| D9 | Earnings gap and post earnings drift, short side | DATA | needs delisted stocks |
| D10 | Insider buying | DONE: weak, about zero since 2020 | |

## E. One off and asymmetric (fixed loss, large payoff)
| # | Test | State | Note |
|---|---|---|---|
| E1 | Crypto 10x and 100x picker | DONE: a regime event, picker fails | |
| E2 | BTC trend, BTC drop then bounce, BTC shock follow | DONE: paper and watch | |
| E3 | VIX above 40 panic buy playbook | DONE: candidate, rare | |
| E4 | Event wings before CPI, payrolls, Fed | DONE 12 Oct: DEAD (cheap -2%, costly +4%, no t above 0.6) | |
| E5 | Small cap value and "mispriced" screen | DATA | needs delisted stocks |
| E6 | Forced flow one offs: index additions, lock up ends, spin offs, tax loss bounce | DATA | needs dated event lists; the January small cap effect itself is dead (F3) |
| E7 | Prediction markets (Kalshi, Polymarket) | DATA | Hermes has zero tokens mapped |
| E8 | Kelly on account plus refill reserve (aggressive while small) | DONE: works on paper, 2x Kelly is ruin | |

## F. Seasonal
| # | Test | State | Note |
|---|---|---|---|
| F1 | Turn of month, month end, OPEX week, pre FOMC | DONE: only turn of month survives | |
| F2 | Commodity seasons (gas, gasoline, gold, corn) | DONE 12 Oct: none pass | gasoline and gold lean right, t 1.6 to 1.7 |
| F3 | Sell in May, Santa, January effect, September | DONE 12 Oct: none pass | September -1.6% (t -2.1) is a risk note only |
| F4 | Day of week and time of day by asset | partly DONE | Monday rebound only |
| F5 | Treasury auction and month end bond flows | DONE: decaying | |

## G. Other data
| # | Test | State | Note |
|---|---|---|---|
| G1 | Weather (NOAA heating degree days) against natural gas | DONE 12 Oct: same week link is real (t 2.1); next week nothing (t 0.07). Not tradable from past weather | rainfall against grains not run |
| G2 | Satellite: crop health (NDVI), oil storage, shipping counts | DATA | most is paid; NASA and USDA crop indices are free |
| G3 | News sentiment history against next day and next week returns | DATA | needs a scored archive; local model does not load |
| G4 | Positioning: COT, 13F, dark pools | DONE: dead | |
| G5 | Options flow and dealer gamma | DONE: only a weak filter | |
| G6 | Trained classifier as the free judge on the same state | DONE 12 Oct: no usable skill (top call 37.1% vs 36.4%) | the price state holds no direction information; a judge needs other inputs |

## H. The hold book (Buffett method)
| # | Test | State | Note |
|---|---|---|---|
| H1 | Written rules: quality, price, hold, when to sell | RAJIV + READY | no backtest can prove judgment; paper it |
| H2 | Quality and value factors on a point in time universe | DATA | fundamentals beat nothing in the S&P test |
| H3 | Plain index hold as the bar every other book must beat | DONE: SPY 11.1% a year since 2007, worst drawdown -55% | |
| H4 | Heat as a risk switch on the hold book | DONE today: cuts drawdown, costs return | |

## I. The system
| # | Test | State | Note |
|---|---|---|---|
| I1 | One stable id per rule across ledger, ladder and register | RAJIV (desk code, agent edits refused in this mode) | 15 conflicts open |
| I2 | Forward evidence gate fix (Codex finding) | RAJIV (desk code, needs a desk session) | |
| I3 | Decay rule: when a paper rule falls below its floor it is replaced from this list | built | runs daily |
| I4 | Costs corrected to Topstep's $1.22 in the old scripts | RAJIV (desk code, needs a desk session) | |

Count on 12 Oct 2026, 18:15 UK: 70 lines. DONE 52. READY 2. DATA 10. HERMES 2. RAJIV 4. The READY lines left are forward only (A3b, A6b).
