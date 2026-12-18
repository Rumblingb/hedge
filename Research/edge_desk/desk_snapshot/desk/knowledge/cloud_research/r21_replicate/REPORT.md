# R21 Out of sample replication of three desk rules on markets never used to find them

Research only. Run 8 Oct 2026. Rules frozen exactly (nothing tuned). Code: `orb.py`, `daily.py`, `stats.py`, `spread.py`, `final.py`, `markets.py`, `dl.py`. Data: Dukascopy 1 minute BID candles (raw files in `data/raw`, zero failed downloads), yfinance daily.

**Verdict rule (set before the results):** REPLICATES = same sign in more than half the markets and pooled t above 2; FAILS = pooled mean not positive or pooled t below 1; otherwise MIXED. Pooled = inverse variance weighted mean of per market means (clustered standard errors). Sign test = one sided binomial against 0.5. Holm across the 3 pooled two sided p values. Original sign is positive for all three rules (r19 NQ ORB15 S1 2R +0.047R; desk IBS_QQQ and TURN_OF_MONTH SPY positive).

## Verdicts

| Rule | Markets | Same sign | Pooled | t (IVW) | Holm p | Verdict |
|---|---|---|---|---|---|---|
| ORB15 S1 2R | 7 | 0 of 7 | -0.118 R | -11.7 | 0.0000 | FAILS |
| IBS (RSI2<10, IBS<0.25) | 12 | 12 of 12 | +0.45% per trade | 8.3 | 0.0000 | REPLICATES |
| Turn of month | 8 | 8 of 8 | +0.22% per trade | 4.1 | 0.0001 | REPLICATES (soft, see caveat) |

SPY_NEG_GAMMA_5D was not tested: the desk defines it from a dealer gamma proxy built from option contract volume (`algo/gamma.py`, LSEG option bars), not from price data alone, so it cannot be replicated from price.

## Spec hashes (sha256 of the frozen spec JSON)

- ORB15_S1_2R: `bb53be2533cecf8cf493c7c3c29165d7930e94bb298b79082a043ee90ef59e98`
- IBS: `02d91d5adf30fcbb5f8dea48446380642b30b5dbfb022156db4624c26c466256`
- TOM: `03d1bfdbc9998765183695b0a4adb08519cd63ab098614f313077b3b5cbeab75`
- r19 master spec (source of ORB rule): `0700f6a0924676722fc0415ac6b58a355153d0c1e4779bdad1c730f58b4adff1`

## 1. ORB15 S1 2R (R units, cost 1 measured spread per side)

| Market | n | Net mean (R) | t | Half 1 | Half 2 | Last 2y (n) | Win % | Same sign | Spread (pts) | Gross | Half spread RT |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DEU | 2154 | -0.018 | -0.65 | -0.018 | -0.017 | -0.038 (493) | 39 | NO | 1.435 | 0.041 | 0.012 |
| GBR | 2079 | -0.078 | -2.87 | -0.047 | -0.110 | -0.115 (472) | 39 | NO | 1.000 | 0.009 | -0.035 |
| JPN | 2040 | -0.104 | -3.92 | -0.160 | -0.049 | -0.035 (464) | 42 | NO | 7.115 | 0.038 | -0.033 |
| US30 | 2127 | -0.019 | -0.78 | -0.018 | -0.021 | -0.006 (484) | 41 | NO | 2.486 | 0.026 | 0.003 |
| EUS | 2170 | -0.415 | -14.53 | -0.476 | -0.354 | -0.283 (498) | 35 | NO | 2.355 | -0.024 | -0.219 |
| XAU | 2147 | -0.252 | -8.77 | -0.352 | -0.153 | -0.078 (490) | 36 | NO | 0.543 | 0.001 | -0.126 |
| USSC | 1966 | -0.017 | -0.67 | -0.012 | -0.022 | -0.020 (485) | 43 | NO | 0.362 | 0.049 | 0.016 |

Same sign 0/7, one sided sign test p 1.0000. Pooled (inverse variance) -0.118 R, se 0.010, t -11.65, two sided p 0.0000, Holm p across 3 rules 0.0000. **Verdict: FAILS**

Pooled all trades, clustered by week across markets (allows for cross market correlation): mean -0.1315 R, t -10.85, n 14683. Pooled with half spread per round trip (more realistic for bid/ask): -0.0505 R, t -5.05.

## 2. IBS rule (return per trade, cost 2bp per side)

| Market | n | Net mean  | t | Half 1 | Half 2 | Last 2y (n) | Win % | Same sign |
|---|---|---|---|---|---|---|---|---|
| SPY | 194 | 0.00668 | 3.86 | 0.00688 | 0.00648 | 0.00982 (20) | 76 | yes |
| IWM | 219 | 0.00641 | 3.42 | 0.00942 | 0.00343 | 0.01494 (21) | 75 | yes |
| DIA | 191 | 0.00495 | 3.30 | 0.00447 | 0.00543 | 0.00558 (21) | 74 | yes |
| EFA | 164 | 0.00218 | 1.16 | 0.00407 | 0.00029 | 0.00702 (14) | 66 | yes |
| EWJ | 171 | 0.00608 | 3.54 | 0.00659 | 0.00557 | 0.01578 (16) | 79 | yes |
| EWG | 169 | 0.00249 | 0.98 | 0.00515 | -0.00014 | 0.00861 (15) | 68 | yes |
| EWU | 158 | 0.00388 | 1.72 | 0.00607 | 0.00170 | 0.00867 (16) | 68 | yes |
| EEM | 192 | 0.00838 | 3.34 | 0.01299 | 0.00377 | 0.01333 (14) | 72 | yes |
| ^GDAXI | 201 | 0.00210 | 1.04 | 0.00201 | 0.00220 | 0.00343 (17) | 70 | yes |
| ^FTSE | 226 | 0.00257 | 1.69 | 0.00527 | -0.00014 | -0.00336 (17) | 69 | yes |
| ^N225 | 205 | 0.00392 | 2.13 | 0.00191 | 0.00592 | 0.00872 (16) | 66 | yes |
| ^STOXX50E | 203 | 0.00440 | 2.09 | 0.00716 | 0.00167 | 0.00279 (17) | 72 | yes |

Same sign 12/12, one sided sign test p 0.0002. Pooled (inverse variance) 0.00448 per trade, se 0.00054, t 8.25, two sided p 0.0000, Holm p across 3 rules 0.0000. **Verdict: REPLICATES**

Pooled all trades clustered by calendar month across markets (allows for cross market correlation): mean 0.00453, t 3.76, n 2293.

## 3. Turn of month (return per trade, cost 1bp per side as in the desk card)

| Market | n | Net mean  | t | Half 1 | Half 2 | Last 2y (n) | Win % | Same sign |
|---|---|---|---|---|---|---|---|---|
| ^GDAXI | 185 | 0.00155 | 1.06 | 0.00034 | 0.00275 | 0.00537 (23) | 61 | yes |
| ^FTSE | 177 | 0.00285 | 2.31 | 0.00341 | 0.00230 | 0.00241 (23) | 64 | yes |
| ^N225 | 164 | 0.00031 | 0.14 | 0.00144 | -0.00081 | 0.00304 (20) | 54 | yes |
| ^STOXX50E | 134 | 0.00170 | 1.07 | 0.00108 | 0.00232 | 0.00242 (20) | 62 | yes |
| ^HSI | 147 | 0.00368 | 1.90 | 0.00323 | 0.00413 | 0.00484 (18) | 56 | yes |
| EWJ | 169 | 0.00199 | 1.21 | 0.00169 | 0.00229 | 0.00784 (22) | 54 | yes |
| EFA | 179 | 0.00247 | 1.82 | 0.00178 | 0.00314 | 0.00601 (22) | 59 | yes |
| IWM | 179 | 0.00252 | 1.51 | 0.00236 | 0.00268 | 0.01141 (20) | 56 | yes |

Same sign 8/8, one sided sign test p 0.0039. Pooled (inverse variance) 0.00224 per trade, se 0.00055, t 4.05, two sided p 0.0001, Holm p across 3 rules 0.0001. **Verdict: REPLICATES**

Pooled all trades clustered by calendar month across markets: mean 0.00213, t 1.67, n 1334.

Sensitivity at 2bp per side: pooled 0.00204, t 3.68, same sign 8/8.

TOM context, mean of all 3 day forward returns (no rule): ^GDAXI 0.121%, ^FTSE 0.059%, ^N225 0.133%, ^STOXX50E 0.050%, ^HSI 0.063%, EWJ 0.086%, EFA 0.094%, IWM 0.129%

## Data caveats

- **ORB prices are CFD bid candles.** Dukascopy index CFDs track futures or cash; the bid series is used for every fill. Entries and exits are not separately modelled for ask. Cost is charged as one measured spread per side (median ask close minus bid close in session, 57 to 59 sample days from 2024 to 2026 per market, from Dukascopy ASK candles), so two spreads per round trip. That is a harsh convention: a real round trip crosses the spread about once. The column "Half spread RT" shows one spread per round trip. Dukascopy candle spreads are often near constant, so they may be indicative rather than traded.
- **Spreads in points:** DEU 1.435, GBR 1.0, JPN 7.115, US30 2.486, EUS 2.355, XAU 0.543, USSC 0.362. The 2024 to 2026 spread is applied to all years (older spreads were probably wider, which would make the older years worse).
- **Time zones and sessions:** each market uses its own cash hours in local time with daylight saving (DEU and EUS 09:00 to 17:30 Berlin, GBR 08:00 to 16:30 London, JPN 09:00 to 15:00 Tokyo, 15:30 from 5 Nov 2024, US30 and USSC 09:30 to 16:00 New York, gold 08:20 to 13:30 New York). Flat at the close of the bar 6 minutes before the close (as r19). Holidays and early close days removed using exchange_calendars (Xetra, London, Tokyo, NYSE, Xetra and Paris together for Euro Stoxx). Gold uses the NYSE calendar as a proxy for COMEX holidays. Japan lunch break bars are absent and gap filled flat. The first 15 minutes of the CFD may reflect futures prices before the cash open.
- **USSC (US small cap 2000)** is available from 8 Aug 2018 (2018 has 92 trades); 150 session days had no file or were empty and were skipped. US2000 failed to download and was not used.
- **Daily rules:** ETFs use auto adjusted prices (dividends included). `^GDAXI` is a total return (performance) index, so it includes dividends; `^FTSE`, `^N225`, `^STOXX50E`, `^HSI` are price indices without dividends, which understates their returns by roughly the dividend yield on days held. ^STOXX50E starts in 2007. Data from 2005. Daily index data is not tradable directly; the 1 to 2bp cost is an assumption. TOM was run at the card cost of 1bp per side (2bp shown as sensitivity).
- **Independence:** markets share the same calendar. This is out of market, not out of time. Cross market correlation makes the IVW pooled t too high. The clustered pooled lines (cluster by week or month across all markets) are the safer numbers.
- IBS here is the desk's edges.py version (RSI2 with ewm alpha 0.5, adjust default; one position; open trade at the end dropped), not the QQQ only data.

## Key findings

1. **ORB15 S1 2R fails everywhere after costs.** Zero of 7 markets are positive net of a full spread per side. Gross of costs, 5 of 7 are slightly positive (DEU +0.041R, USSC +0.049R, JPN +0.038R, US30 +0.026R, GBR +0.009R; EUS -0.024R, gold +0.001R), about the same size as the NQ +0.047R, so the tiny directional signal is probably real but the CFD spread eats it. Even with one spread per round trip the pool is -0.05R (t -5). The NQ edge looks like a cost story, not a market story.
2. **IBS replicates cleanly.** 12 of 12 positive, net of 2bp per side, both halves positive in 10 of 12 (EWG and ^FTSE are flat in the second half), pooled +0.45% per trade, month clustered pooled t 3.8. Weakest in Germany and Europe ex UK (t about 1 to 1.2 for ^GDAXI, EFA, EWG). Last 2 years positive in 11 of 12.
3. **Turn of month: right sign in 8 of 8 but modest.** IVW t 4.1, but when trades are clustered by calendar month across markets the pooled t is only 1.7, because month ends line up across markets. Only ^FTSE (t 2.3) is above 2 alone; ^N225 is about zero. The rule beats the unconditional 3 day mean in 7 of 8 markets (not ^N225), by about 0.03% to 0.3%, so this is soft support, not strong.
4. **Holm adjustment changes nothing** (all three Holm p below 0.001 on IVW), so the weakness in TOM is the correlation, not the multiple testing. Caveat for all: sample is the same era as the original discovery, so this is out of market evidence, not forward evidence.

