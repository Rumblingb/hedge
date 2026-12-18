# Company change events as trades: RESULTS (research only, run 28 Sep 2026)

## Method (protocol)
- Abnormal return = stock return minus beta x SPY return over the same window. Beta from the prior 250 trading days (min 150 obs), daily returns, measured at window start. Adjusted closes (yfinance).
- Costs 5bp per side, so 10bp round trip, subtracted from every trade. Short side also pays 10bp.
- t-stat: standard error clustered by calendar month of the event (small sample correction G/(G-1)).
- Two halves: events sorted by date, first half and second half reported separately.
- Placebo: same stocks, same window length and offsets, one random date per event per draw (400 to 1000 draws, 2012 onward). p = share of placebo draws with mean net at least the event mean.
- Edge confidence P = P(mean>0) after halving the mean: Student t cdf of (0.5*mean/se), df = months-1. Must be at least 0.85.
- My survivor rule: P>=0.85 AND both halves positive net AND placebo p<=0.10 AND the window is tradable at closing prices. Otherwise "dead".
- Trade directions were fixed before looking: long into events (run up), short after (reversal, sell the news). Deletions reverse this. About 45 windows tested in total, so one or two false positives at P 0.85 are possible; Bonferroni would kill the marginal one.
- Windows are trading days. "react" = close of announcement day to close of next day. S&P announces after the close, so react includes the after hours jump and is NOT tradable at closing prices. It is descriptive only.

## Data caveats (honest)
- The Wikipedia changes table has moved from List_of_S&P_500_companies to "Historical components of the S&P 500". I parsed that (405 rows since 1976, 322 rows 2012 to 2026).
- Announcement date: taken from the press release date in the citation when it is 2 to 14 calendar days before effective (125 of 258 add events, 54 of 139 delete events). Otherwise ASSUMED as 5 trading days before effective (look ahead risk for those, so runup and react use them only as a robustness check; the "given only" lines are the cleaner ones). Post effective windows do not depend on the announcement date.
- Price coverage: 346 of about 513 tickers. Missing are mostly acquired or delisted names (Yahoo does not carry them), so additions are survivor biased upward and deletions are mostly only the ones that stayed listed (market cap deletions). Old ticker reuse is a small residual risk.
- Splits and GTC are hand picked winners (hindsight). The placebo on the same stock is the guard, but n is small.
- Split announcement dates were checked by search (CMG, LRCX, SMCI, ORLY, NFLX, TSLA 2022, CTAS, IBKR, TSCO, MSTR, DECK); AAPL, NVDA, GOOGL, AMZN, AVGO, WMT, NOW dates are from memory. Many splits were announced with earnings, so reaction is confounded with earnings.
- Split entry is close of D+1 (announcement timing varies: pre market, after close). Reaction D-1 to D+1 is descriptive only.
- Open prices from Yahoo are noisy; open based placebo means are unreliable, though those tests are dead anyway.

## 1. S&P 500 changes
```

## add: 258 events with price data of 322 in table (2012+). ann given=125 assumed(eff-5 trading days)=133
add:react dir=L n=218 grossAR=+107bp net=+97bp t=3.45 P=0.96 hit=49% | H1 +17bp/t0.7/n109 H2 +177bp/t3.6/n109 | placebo mean=-9bp p=0.000 => SURVIVES
add:runup dir=L n=214 grossAR=+16bp net=+6bp t=0.19 P=0.54 hit=49% | H1 -46bp/t-1.5/n107 H2 +58bp/t1.1/n107 | placebo mean=-7bp p=0.300 => dead
add:post20 dir=S n=215 grossAR=-115bp net=+105bp t=1.50 P=0.77 hit=50% | H1 +18bp/t0.3/n107 H2 +192bp/t1.5/n108 | placebo mean=-40bp p=0.007 => dead
add:post60 dir=S n=213 grossAR=-86bp net=+76bp t=0.53 P=0.60 hit=51% | H1 +150bp/t1.2/n106 H2 +4bp/t0.0/n107 | placebo mean=-133bp p=0.028 => dead
add:react[given-ann-only] dir=L n=105 grossAR=+157bp net=+147bp t=2.65 P=0.90 hit=50% | H1 -13bp/t-0.3/n52 H2 +304bp/t3.2/n53 => dead
add:runup[given-ann-only] dir=L n=101 grossAR=-25bp net=-35bp t=-0.78 P=0.35 hit=50% | H1 -131bp/t-3.0/n50 H2 +61bp/t0.8/n51 => dead

## rem: 139 events with price data of 322 in table (2012+). ann given=54 assumed(eff-5 trading days)=85
rem:react dir=S n=102 grossAR=+14bp net=-24bp t=-0.82 P=0.34 hit=42% | H1 -15bp/t-0.3/n51 H2 -33bp/t-0.9/n51 | placebo mean=-8bp p=0.728 => dead
rem:runup dir=S n=102 grossAR=-88bp net=+78bp t=1.23 P=0.73 hit=61% | H1 +102bp/t1.0/n51 H2 +54bp/t0.7/n51 | placebo mean=+1bp p=0.050 => dead
rem:post20 dir=L n=99 grossAR=-16bp net=-26bp t=-0.13 P=0.47 hit=41% | H1 +177bp/t0.5/n49 H2 -224bp/t-1.2/n50 | placebo mean=-40bp p=0.425 => dead
rem:post60 dir=L n=99 grossAR=-7bp net=-17bp t=-0.05 P=0.49 hit=40% | H1 +383bp/t0.6/n49 H2 -410bp/t-1.5/n50 | placebo mean=-69bp p=0.375 => dead
rem:react[given-ann-only] dir=S n=38 grossAR=-13bp net=+3bp t=0.07 P=0.51 hit=50% | H1 -5bp/t-0.2/n19 H2 +12bp/t0.1/n19 => dead
rem:runup[given-ann-only] dir=S n=38 grossAR=-52bp net=+42bp t=0.53 P=0.60 hit=47% | H1 +135bp/t1.1/n19 H2 -51bp/t-0.5/n19 => dead
```
Open based (tradable) versions for the run up:
```
add:open_day1[given] dir=L n=101 grossAR=-8bp net=-18bp t=-0.66 P=0.37 hit=43% | H1 -60bp/t-2.0/n50 H2 +24bp/t0.5/n51 | placebo mean=-10bp p=0.670 => dead
add:open_to_eff-1[given] dir=L n=101 grossAR=-32bp net=-42bp t=-0.78 P=0.35 hit=44% | H1 -182bp/t-3.5/n50 H2 +95bp/t1.0/n51 | placebo mean=-6bp p=0.830 => dead
add:open_day1[all] dir=L n=218 grossAR=+6bp net=-4bp t=-0.27 P=0.45 hit=44% | H1 -36bp/t-2.1/n109 H2 +27bp/t0.9/n109 | placebo mean=+144bp p=0.540 => dead
add:open_to_eff-1[all] dir=L n=218 grossAR=+24bp net=+14bp t=0.36 P=0.57 hit=44% | H1 -74bp/t-2.2/n109 H2 +101bp/t1.5/n109 | placebo mean=+143bp p=0.383 => dead
rem:open_day1[given] dir=S n=38 grossAR=+5bp net=-15bp t=-0.31 P=0.44 hit=42% | H1 -31bp/t-0.5/n19 H2 +1bp/t0.0/n19 | placebo mean=-3bp p=0.645 => dead
rem:open_to_eff-1[given] dir=S n=38 grossAR=-49bp net=+39bp t=0.45 P=0.59 hit=47% | H1 +118bp/t0.9/n19 H2 -41bp/t-0.3/n19 | placebo mean=+12bp p=0.405 => dead
rem:open_day1[all] dir=S n=102 grossAR=+13bp net=-23bp t=-0.95 P=0.32 hit=39% | H1 -17bp/t-0.4/n51 H2 -28bp/t-1.0/n51 | placebo mean=-168bp p=0.585 => dead
rem:open_to_eff-1[all] dir=S n=102 grossAR=-76bp net=+66bp t=1.05 P=0.70 hit=56% | H1 +95bp/t0.9/n51 H2 +37bp/t0.5/n51 | placebo mean=-151bp p=0.092 => dead
```

## 2 to 4. Apple, NVDA GTC, semis, splits
Windows: pre = close(t-11) to close(t-1) long; eventday = close(t-1) to close(t) short; post = close(t) to close(t+20) short. (AAPL iPhone events are 10:00 PT = 18:00 UK; keynote is intraday so eventday is enterable at the prior close.)
```

## AAPL iPhone Sept (n dates=15)
AAPL iPhone Sept:pre-10..-1 dir=L n=15 grossAR=-6bp net=-16bp t=-0.23 P=0.45 hit=47% | H1 -28bp/t-0.3/n7 H2 -4bp/t-0.0/n8 | placebo mean=+29bp p=0.663 => dead
AAPL iPhone Sept:eventday dir=S n=15 grossAR=-55bp net=+45bp t=1.54 P=0.77 hit=67% | H1 +43bp/t0.8/n7 H2 +46bp/t1.4/n8 | placebo mean=-13bp p=0.044 => dead
AAPL iPhone Sept:post+1..+20 dir=S n=14 grossAR=+59bp net=-69bp t=-0.63 P=0.38 hit=50% | H1 +56bp/t0.4/n7 H2 -194bp/t-1.3/n7 | placebo mean=-78bp p=0.477 => dead

## AAPL WWDC (n dates=15)
AAPL WWDC:pre-10..-1 dir=L n=15 grossAR=+90bp net=+80bp t=0.94 P=0.68 hit=53% | H1 +90bp/t0.9/n7 H2 +72bp/t0.5/n8 | placebo mean=+29bp p=0.306 => dead
AAPL WWDC:eventday dir=S n=15 grossAR=-52bp net=+42bp t=1.63 P=0.79 hit=67% | H1 +36bp/t2.1/n7 H2 +48bp/t1.0/n8 | placebo mean=-13bp p=0.051 => dead
AAPL WWDC:post+1..+20 dir=S n=15 grossAR=+192bp net=-202bp t=-1.39 P=0.25 hit=40% | H1 +161bp/t1.1/n7 H2 -519bp/t-2.9/n8 | placebo mean=-78bp p=0.772 => dead

## AAPL both (n dates=30)
AAPL both:pre-10..-1 dir=L n=30 grossAR=+42bp net=+32bp t=0.60 P=0.62 hit=50% | H1 +18bp/t0.3/n15 H2 +47bp/t0.5/n15 | placebo mean=+29bp p=0.487 => dead
AAPL both:eventday dir=S n=30 grossAR=-53bp net=+43bp t=2.27 P=0.87 hit=67% | H1 +40bp/t1.6/n15 H2 +47bp/t1.5/n15 | placebo mean=-13bp p=0.010 => SURVIVES
AAPL both:post+1..+20 dir=S n=29 grossAR=+128bp net=-138bp t=-1.51 P=0.23 hit=45% | H1 +109bp/t1.1/n14 H2 -367bp/t-3.0/n15 | placebo mean=-83bp p=0.684 => dead

## NVDA GTC keynotes (n dates=19)
NVDA GTC keynotes:pre-10..-1 dir=L n=19 grossAR=+665bp net=+655bp t=3.87 P=0.97 hit=79% | H1 +403bp/t2.7/n9 H2 +882bp/t3.1/n10 | placebo mean=+111bp p=0.000 => SURVIVES
NVDA GTC keynotes:eventday dir=S n=19 grossAR=+116bp net=-126bp t=-1.19 P=0.28 hit=47% | H1 -178bp/t-0.9/n9 H2 -79bp/t-0.9/n10 | placebo mean=-24bp p=0.977 => dead
NVDA GTC keynotes:post+1..+20 dir=S n=19 grossAR=-18bp net=+8bp t=0.04 P=0.51 hit=53% | H1 -262bp/t-0.7/n9 H2 +251bp/t1.1/n10 | placebo mean=-254bp p=0.112 => dead

## Semis peers basket (AMD AVGO MU TSM) around GTC (n dates=19)
Semis peers basket (AMD AVGO MU TSM) around GTC:pre-10..-1 dir=L n=19 grossAR=+104bp net=+94bp t=0.90 P=0.67 hit=47% | H1 -103bp/t-1.6/n9 H2 +272bp/t1.5/n10 => dead
Semis peers basket (AMD AVGO MU TSM) around GTC:eventday dir=S n=19 grossAR=+0bp net=-10bp t=-0.41 P=0.42 hit=53% | H1 -27bp/t-0.7/n9 H2 +5bp/t0.1/n10 => dead
Semis peers basket (AMD AVGO MU TSM) around GTC:post+1..+20 dir=S n=19 grossAR=-96bp net=+86bp t=0.59 P=0.61 hit=58% | H1 -2bp/t-0.0/n9 H2 +165bp/t0.7/n10 => dead

## Large cap splits (n=21)
splits:react(D-1..D+1, descriptive) dir=L n=21 grossAR=+376bp net=+366bp t=2.23 P=0.86 hit=81% | H1 +497bp/t4.3/n10 H2 +247bp/t0.7/n11 | placebo mean=+1bp p=0.000 => SURVIVES
splits:post20 (D+1..D+21) dir=L n=21 grossAR=+149bp net=+139bp t=0.51 P=0.60 hit=62% | H1 +646bp/t2.5/n10 H2 -321bp/t-0.8/n11 | placebo mean=+98bp p=0.407 => dead
  per event post20 AR bp: AAPL14-04:+714, AAPL20-07:+943, NVDA21-05:+1903, NVDA24-05:+596, TSLA20-08:+2068, TSLA22-06:+720, GOOGL22-02:-340, AMZN22-03:+21, AVGO24-06:-517, WMT24-01:+470, CMG24-03:+328, LRCX24-05:+338, SMCI24-08:-3831, ORLY25-03:+651, NFLX25-10:-223, NOW25-10:-1377, CTAS24-05:-271, IBKR25-04:+1334, TSCO24-12:-261, DECK24-05:-955, MSTR24-07:+821
splits:post60 (D+1..D+61) dir=L n=21 grossAR=-148bp net=-158bp t=-0.27 P=0.45 hit=62% | H1 +894bp/t2.0/n10 H2 -1115bp/t-1.2/n11 | placebo mean=+346bp p=0.876 => dead
```

## NVDA GTC extra checks (pre window, per event AR bp)
12-05:+720 13-03:-320 14-03:+296 15-03:+387 16-04:+474 17-05:-215 18-03:+662 19-03:+700 20-05:+1008 20-10:+582 21-04:+696 21-11:+2820 22-03:+1053 22-09:-67 23-03:+1493 24-03:+734 25-03:+1294 25-10:-451 26-03:+771
- 15 of 19 positive, median +696bp, drop the top 3 events and the mean is still +439bp. Spring keynotes (n15) +650bp, fall (n4) +721bp. Net of cost mean +655bp, std per event 718bp, worst -461bp, best +2809bp.
- Neighbouring windows do not show it: (-41,-31) +192bp t1.0, (-31,-21) +126bp, (-21,-11) -49bp, event day +116bp t1.0, post +10 -25bp, post +20 -18bp. So it is a run up into the keynote with no reversal after.
- Sector check: AMD, AVGO, MU, TSM basket over the same windows gives +94bp t0.9 (dead). The effect is NVDA specific (hype into its own event), not a semis effect. Raw NVDA move in the window +641bp vs SPY -8bp.
- Sensitivity (not the primary rule): window (-6,-1) mean +428bp t4.1.

## 5. Ranking of survivors
1. NVDA GTC run up. Rule: buy NVDA at close 11 trading days before a GTC keynote, sell at close the day before it. n=19, net +655bp per trade, t=3.87, halves +403bp (t2.7, n9) and +882bp (t3.1, n10), P(edge>0 at 50% haircut)=0.97, placebo p<0.001, hold 10 trading days, about 1 to 2 trades a year. Risks: n small, NVDA is a hindsight winner (placebo mean on random 10 day windows is +111bp), NVDA specific.
2. AAPL event day, MARGINAL. Rule: short AAPL at close before an iPhone September event or WWDC keynote, cover at that day's close. n=30, net +43bp, t=2.27, halves +40bp and +47bp, P=0.87, placebo p=0.010, hold 1 day, 2 trades a year. iPhone alone (P=0.77) and WWDC alone (P=0.79) are each under 0.85; pooling passes only just and would fail a multiple testing correction. Treat as unproven.
DEAD (plainly): S&P add run up (announcement to effective), S&P add post effective reversal at +20 and +60 days, all S&P deletion windows, Apple pre event buy the rumour (both events, both halves flip sign), Apple post event +20, NVDA event day and post event, split post announcement drift at +20 and +60 days (n=21, single stock outliers such as SMCI -3831bp, TSLA +2068bp), semis basket.
NOT TRADABLE but real as description: index add reaction (close to close next day: +107bp gross, +157bp on given date only, mostly the second half) and split reaction (+376bp). These are captured only with after hours or open fills; the open to close and open to effective minus one versions are dead.

## 6. Upcoming dated events, next 6 weeks (to 9 Nov 2026), UK dates
- S&P 500 quarterly rebalance: announcement Fri 4 Dec 2026 (after US close, about 21:15 UK), effective Mon 21 Dec 2026. Both outside the 6 weeks. The last one (BE, P, ILMN in; TAP, TTD, BLDR out) took effect Mon 21 Sep 2026. Ad hoc M&A driven changes can come any week, undated. No index rule survived anyway.
- Apple: September event already happened Wed 9 Sep 2026 (18:00 UK). A second fall event (Macs, iPads) in October or November is rumoured, no date confirmed. The AAPL event day rule was only tested on iPhone and WWDC.
- NVDA: GTC Berlin 20 to 22 Oct 2026 (keynote date not confirmed, and it is not the kind of keynote in the sample, so treat as untested). GTC Washington DC 30 Nov to 3 Dec 2026, keynote date not confirmed, outside the window. If the keynote were Mon 30 Nov, the rule would buy the close of Thu 12 Nov and sell the close of Fri 27 Nov (US markets shut Thu 26 Nov). Check the keynote date first.
- Split announcements cannot be dated in advance; they cluster around earnings (mostly late Oct to early Nov). No split rule survived.

## Files
/home/claude/research/changes: lib.py, p1.py, p1b.py, p234.py, gtc_check.py, sp_changes.csv (parsed table), px.pkl (prices), p*_out.txt.
