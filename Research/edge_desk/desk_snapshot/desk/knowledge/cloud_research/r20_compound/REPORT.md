# R20 Starting from nothing: prop accounts versus simply investing, 24 month plan

Research only. No orders. Run on 8 Oct 2026 from `/home/claude/research/r20_compound/`. Code: `sim.py` (engine), `run.py` (main grid), `sens2.py` (break even), `validate.py` (check against R19), `mkreport.py`. Data: `results.csv`, `sens.csv`, `sens2.csv`, `edgecheck.csv`.

## 1. What was simulated

- Trade stream: the R19 NQ 15 minute ORB, stop at far side of the range, 2R target, 2,161 trades, Dukascopy NQ proxy, 2018 to 7 Oct 2026. Trade by trade points, risk and worst adverse excursion are taken from `r19_orb/trades.pkl`. Prop rules are the R19 rules exactly: combine target $3,000, $2,000 end of day style trailing loss limit (tested intraday on adverse excursion) that locks at the start balance, minimum 2 trading days, $109 per combine, $149 activation on pass, funded account payout after 5 winning days of $150 or more, 50% of the balance paid out, 90% trader split, loss limit stays locked at zero, no daily loss limit.
- Engine check: I ran my engine in R19 mode (one account, 250 days, same paths) and got fees $858 and payouts $1,314 at $300 risk, and fees $2,034 and payouts $3,136 at $500, against R19 values of $861 / $1,314 and $2,042 / $3,136. The engine reproduces R19.
- Horizon: 24 months of 21 trading days (504 days). 5,000 paths, block bootstrap of trading days, block length 5. SPY (and QQQ variant) monthly total returns (adjusted close, yfinance) Feb 2005 to Sep 2026, 260 months, bootstrapped independently of the trade days. The same SPY draws are used for the plan and for B0 on each path, so differences are paired.
- Plan: start with 1 combine in month 1. From month 2 buy combines whenever active accounts (combines plus funded plus passed and waiting for activation) are fewer than 5. Every account copies the same trades. A blown combine or funded account is replaced when cash allows. Each month B arrives at the start. Fees are paid from the month's budget first, then from the fee fund. Whatever is unspent at month end goes to the core portfolio. Activation fees are paid before new combines. A passed combine that cannot yet pay its $149 waits and does not trade.
- Payout routing R1: 40% cash reserve, 20% fee fund, 40% core. R2: 100% to core after month 6 once the fee fund holds at least the fees paid over the previous 6 months (my definition of six months of fees).
- Net worth = cash reserve + fee fund + core. Withdrawable balance still sitting in funded accounts is not counted. Contributions = B times months.
- B0: B invested in SPY at the start of every month, same returns.
- Edge cases: E1 is the real series (unweighted mean net R per trade with micro costs +0.040; the +0.047 in R19 is with mini costs). E0 shifts every trade so the mean net R per trade with micro costs is exactly zero. Eneg shifts it to -0.03R. Shift is applied to points in proportion to the stop, so winners and losers move together. Dollar weighted realised net R after the integer contract rounding is in `edgecheck.csv` (E0: -0.014 at $200, -0.001 at $300, +0.006 at $500, +0.003 at $750).

## 2. Assumptions I changed from R19

1. Sizing: MNQ count = floor(risk dollars / (stop in points x $2)), minimum 1, maximum 50. R19 rounded to nearest and skipped trades where one micro risked more than 1.5 times the target. Here no trade is skipped, so a wide stop day with one micro risks more than the stated dollars (the $200 case most often).
2. Edge shifts are defined on micro cost net R (see above), not mini cost net R as in R19's null run. Zero edge here is slightly more generous than R19's null by about 0.007R.
3. Horizon 24 months and many accounts (up to 5) with all the money flows above. R19 was 250 days and 1 or 3 accounts.
4. Funded accounts are a separate paid step: a passed combine waits for the $149 activation (R19 charged it automatically).
5. Timing: leftover budget and payout core shares are added to core at month end, so they earn from the next month. B0 invests at the start of the month. This slightly favours B0 (about one month of SPY return on unspent budget).
6. Not modelled (same as R19, and generous to the plan): payout caps per request, consistency rules, data or platform fees, reset discounts, taxes, any limit on copying the same trade across 5 accounts, slippage worse than R19 at larger size.

## 3. Net worth at 24 months, routing R1, SPY core

Money is in dollars. Contributions are $3,600 (B=150), $7,200 (B=300), $14,400 (B=600) over 24 months. Median vs B0 is plan median minus B0 median, mean likewise.

| B | Edge | Risk | p10 | Median | p90 | Mean | P(below contrib.) | P(>2x contrib.) | Fees paid | Payouts | Median vs B0 | Mean vs B0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 150 | B0 (SPY) | none | $3,433 | $4,048 | | $4,073 | 18% | | | | | |
| 150 | E1 | $200 | $1,328 | $3,820 | $15,923 | $6,580 | 48% | 30% | $2,992 | $5,645 | -$228 | $2,507 |
| 150 | E1 | $300 | $1,449 | $4,785 | $18,656 | $7,786 | 39% | 35% | $3,713 | $7,522 | $737 | $3,713 |
| 150 | E1 | $500 | $1,655 | $4,616 | $16,107 | $7,535 | 39% | 30% | $4,244 | $7,777 | $568 | $3,462 |
| 150 | E1 | $750 | $1,039 | $3,759 | $13,585 | $6,682 | 48% | 25% | $4,132 | $6,840 | -$289 | $2,608 |
| 150 | E0 | $200 | $1,119 | $2,057 | $8,670 | $3,785 | 71% | 13% | $2,826 | $2,784 | -$1,991 | -$288 |
| 150 | E0 | $300 | $1,110 | $2,644 | $9,860 | $4,438 | 63% | 17% | $3,325 | $3,910 | -$1,404 | $364 |
| 150 | E0 | $500 | $1,204 | $3,053 | $9,109 | $4,681 | 58% | 15% | $3,668 | $4,473 | -$996 | $608 |
| 150 | E0 | $750 | $944 | $2,807 | $8,710 | $4,342 | 62% | 14% | $3,619 | $4,091 | -$1,241 | $269 |
| 150 | Eneg | $200 | $1,044 | $1,538 | $5,190 | $2,595 | 84% | 6% | $2,736 | $1,550 | -$2,510 | -$1,478 |
| 150 | Eneg | $300 | $1,030 | $1,858 | $6,282 | $3,019 | 77% | 8% | $3,096 | $2,323 | -$2,190 | -$1,054 |
| 150 | Eneg | $500 | $1,055 | $2,358 | $6,422 | $3,407 | 72% | 8% | $3,359 | $2,948 | -$1,690 | -$666 |
| 150 | Eneg | $750 | $910 | $2,245 | $6,663 | $3,383 | 71% | 9% | $3,372 | $2,930 | -$1,803 | -$690 |
| 300 | B0 (SPY) | none | $6,865 | $8,096 | | $8,146 | 18% | | | | | |
| 300 | E1 | $200 | $4,140 | $8,594 | $22,769 | $11,469 | 42% | 27% | $3,848 | $7,408 | $498 | $3,323 |
| 300 | E1 | $300 | $3,713 | $10,494 | $28,464 | $13,735 | 33% | 35% | $5,430 | $11,220 | $2,397 | $5,589 |
| 300 | E1 | $500 | $3,247 | $9,858 | $34,162 | $14,926 | 37% | 34% | $8,170 | $15,124 | $1,762 | $6,779 |
| 300 | E1 | $750 | $2,136 | $7,911 | $31,595 | $13,671 | 46% | 28% | $8,413 | $14,140 | -$185 | $5,525 |
| 300 | E0 | $200 | $3,495 | $5,455 | $15,089 | $7,768 | 65% | 11% | $3,905 | $3,910 | -$2,642 | -$379 |
| 300 | E0 | $300 | $2,873 | $6,019 | $18,414 | $8,757 | 58% | 17% | $5,307 | $6,320 | -$2,077 | $611 |
| 300 | E0 | $500 | $2,374 | $6,113 | $20,138 | $9,310 | 57% | 17% | $7,309 | $8,883 | -$1,983 | $1,163 |
| 300 | E0 | $750 | $1,906 | $5,624 | $19,272 | $8,962 | 61% | 16% | $7,455 | $8,673 | -$2,472 | $816 |
| 300 | Eneg | $200 | $3,118 | $4,560 | $10,839 | $6,017 | 79% | 5% | $3,996 | $2,325 | -$3,537 | -$2,130 |
| 300 | Eneg | $300 | $2,562 | $4,265 | $13,162 | $6,368 | 73% | 8% | $5,225 | $3,946 | -$3,832 | -$1,779 |
| 300 | Eneg | $500 | $2,110 | $4,544 | $13,995 | $6,835 | 72% | 10% | $6,791 | $5,993 | -$3,552 | -$1,311 |
| 300 | Eneg | $750 | $1,835 | $4,420 | $14,000 | $6,830 | 71% | 10% | $6,927 | $6,109 | -$3,677 | -$1,316 |
| 600 | B0 (SPY) | none | $13,731 | $16,193 | | $16,293 | 18% | | | | | |
| 600 | E1 | $200 | $11,149 | $17,158 | $32,448 | $19,909 | 35% | 16% | $4,226 | $8,213 | $965 | $3,616 |
| 600 | E1 | $300 | $10,453 | $20,022 | $38,286 | $22,715 | 27% | 25% | $6,296 | $13,097 | $3,829 | $6,422 |
| 600 | E1 | $500 | $7,046 | $22,698 | $54,533 | $27,490 | 30% | 39% | $13,684 | $25,370 | $6,506 | $11,197 |
| 600 | E1 | $750 | $3,806 | $17,785 | $65,078 | $27,438 | 42% | 34% | $17,514 | $29,174 | $1,592 | $11,145 |
| 600 | E0 | $200 | $10,051 | $13,592 | $24,419 | $15,799 | 57% | 5% | $4,458 | $4,505 | -$2,601 | -$494 |
| 600 | E0 | $300 | $8,639 | $14,443 | $28,587 | $17,028 | 50% | 10% | $6,572 | $7,933 | -$1,749 | $736 |
| 600 | E0 | $500 | $4,267 | $13,751 | $38,549 | $18,223 | 52% | 19% | $13,689 | $16,506 | -$2,442 | $1,930 |
| 600 | E0 | $750 | $2,416 | $11,481 | $42,630 | $18,118 | 59% | 19% | $16,376 | $19,120 | -$4,712 | $1,825 |
| 600 | Eneg | $200 | $9,308 | $12,227 | $19,850 | $13,650 | 72% | 2% | $4,748 | $2,746 | -$3,965 | -$2,643 |
| 600 | Eneg | $300 | $7,692 | $11,646 | $22,659 | $13,862 | 67% | 5% | $6,877 | $5,221 | -$4,546 | -$2,431 |
| 600 | Eneg | $500 | $3,198 | $9,910 | $28,801 | $13,452 | 66% | 10% | $13,589 | $11,851 | -$6,282 | -$2,841 |
| 600 | Eneg | $750 | $1,746 | $8,432 | $31,117 | $13,482 | 69% | 11% | $15,658 | $13,975 | -$7,761 | -$2,811 |

## 4. Net worth at 12 months, routing R1, SPY core

Contributions are $1,800, $3,600, $7,200.

| B | Edge | Risk | p10 | Median | p90 | Mean | P(below contrib.) | P(>2x contrib.) | Fees paid | Payouts | Median vs B0 | Mean vs B0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 150 | B0 (SPY) | none | $1,700 | $1,920 | | $1,922 | 25% | | | | | |
| 150 | E1 | $200 | $491 | $879 | $5,589 | $2,179 | 71% | 16% | $1,427 | $1,756 | -$1,041 | $257 |
| 150 | E1 | $300 | $483 | $1,294 | $6,986 | $2,797 | 60% | 21% | $1,683 | $2,618 | -$627 | $875 |
| 150 | E1 | $500 | $463 | $1,615 | $6,140 | $3,023 | 54% | 22% | $1,940 | $3,085 | -$306 | $1,101 |
| 150 | E1 | $750 | $401 | $1,334 | $6,052 | $2,877 | 61% | 20% | $1,937 | $2,930 | -$586 | $955 |
| 150 | E0 | $200 | $478 | $652 | $2,887 | $1,360 | 84% | 7% | $1,367 | $888 | -$1,269 | -$561 |
| 150 | E0 | $300 | $469 | $715 | $3,812 | $1,700 | 76% | 11% | $1,553 | $1,406 | -$1,205 | -$222 |
| 150 | E0 | $500 | $448 | $1,128 | $4,079 | $1,987 | 68% | 12% | $1,737 | $1,867 | -$792 | $65 |
| 150 | E0 | $750 | $400 | $898 | $4,221 | $1,944 | 69% | 13% | $1,748 | $1,830 | -$1,022 | $23 |
| 150 | Eneg | $200 | $471 | $574 | $1,735 | $999 | 90% | 4% | $1,341 | $505 | -$1,347 | -$922 |
| 150 | Eneg | $300 | $464 | $571 | $2,454 | $1,212 | 85% | 6% | $1,475 | $849 | -$1,349 | -$710 |
| 150 | Eneg | $500 | $442 | $825 | $3,041 | $1,492 | 77% | 7% | $1,617 | $1,262 | -$1,096 | -$430 |
| 150 | Eneg | $750 | $400 | $544 | $3,304 | $1,526 | 76% | 9% | $1,646 | $1,320 | -$1,376 | -$395 |
| 300 | B0 (SPY) | none | $3,399 | $3,841 | | $3,844 | 25% | | | | | |
| 300 | E1 | $200 | $1,572 | $2,508 | $10,027 | $4,398 | 67% | 16% | $1,936 | $2,603 | -$1,333 | $554 |
| 300 | E1 | $300 | $1,255 | $2,917 | $12,855 | $5,392 | 57% | 24% | $2,593 | $4,246 | -$923 | $1,548 |
| 300 | E1 | $500 | $976 | $3,215 | $14,172 | $6,080 | 54% | 24% | $3,728 | $6,058 | -$626 | $2,236 |
| 300 | E1 | $750 | $815 | $2,647 | $13,759 | $5,872 | 60% | 22% | $3,909 | $6,018 | -$1,194 | $2,028 |
| 300 | E0 | $200 | $1,392 | $2,102 | $6,086 | $3,114 | 82% | 8% | $1,965 | $1,366 | -$1,738 | -$730 |
| 300 | E0 | $300 | $1,151 | $1,909 | $8,331 | $3,553 | 73% | 12% | $2,542 | $2,386 | -$1,931 | -$291 |
| 300 | E0 | $500 | $930 | $2,134 | $8,656 | $3,974 | 69% | 13% | $3,421 | $3,684 | -$1,706 | $131 |
| 300 | E0 | $750 | $811 | $1,797 | $9,043 | $3,998 | 69% | 14% | $3,561 | $3,837 | -$2,043 | $154 |
| 300 | Eneg | $200 | $1,307 | $1,905 | $3,981 | $2,514 | 89% | 4% | $2,006 | $818 | -$1,936 | -$1,330 |
| 300 | Eneg | $300 | $1,092 | $1,595 | $5,606 | $2,675 | 83% | 7% | $2,517 | $1,499 | -$2,245 | -$1,168 |
| 300 | Eneg | $500 | $911 | $1,613 | $6,261 | $2,993 | 78% | 8% | $3,233 | $2,530 | -$2,228 | -$851 |
| 300 | Eneg | $750 | $809 | $1,121 | $6,875 | $3,104 | 76% | 9% | $3,358 | $2,758 | -$2,720 | -$740 |
| 600 | B0 (SPY) | none | $6,798 | $7,681 | | $7,687 | 25% | | | | | |
| 600 | E1 | $200 | $4,707 | $6,290 | $15,310 | $8,379 | 63% | 11% | $2,218 | $3,077 | -$1,392 | $691 |
| 600 | E1 | $300 | $3,969 | $6,958 | $18,914 | $9,675 | 52% | 19% | $3,194 | $5,352 | -$723 | $1,988 |
| 600 | E1 | $500 | $1,707 | $7,594 | $27,644 | $11,651 | 48% | 28% | $6,511 | $10,674 | -$87 | $3,963 |
| 600 | E1 | $750 | $794 | $5,559 | $32,276 | $11,781 | 57% | 26% | $8,061 | $12,348 | -$2,122 | $4,094 |
| 600 | E0 | $200 | $4,331 | $5,694 | $11,144 | $6,832 | 78% | 5% | $2,331 | $1,668 | -$1,987 | -$856 |
| 600 | E0 | $300 | $3,455 | $5,331 | $14,391 | $7,378 | 69% | 10% | $3,322 | $3,226 | -$2,350 | -$310 |
| 600 | E0 | $500 | $1,222 | $4,642 | $18,945 | $7,910 | 64% | 16% | $6,495 | $6,988 | -$3,039 | $223 |
| 600 | E0 | $750 | $745 | $3,629 | $21,302 | $7,995 | 68% | 16% | $7,694 | $8,272 | -$4,052 | $307 |
| 600 | Eneg | $200 | $4,095 | $5,321 | $8,427 | $6,041 | 86% | 3% | $2,474 | $1,037 | -$2,360 | -$1,647 |
| 600 | Eneg | $300 | $3,144 | $4,744 | $11,137 | $6,100 | 79% | 5% | $3,475 | $2,128 | -$2,938 | -$1,587 |
| 600 | Eneg | $500 | $1,066 | $3,239 | $14,295 | $5,953 | 74% | 10% | $6,471 | $5,042 | -$4,442 | -$1,735 |
| 600 | Eneg | $750 | $704 | $2,354 | $15,750 | $6,108 | 76% | 11% | $7,439 | $6,169 | -$5,328 | -$1,579 |

## 5. Best risk level per edge (24 months, R1, SPY core)

| B | Edge | Risk maximising median | Median | Risk maximising mean | Mean | Best median minus B0 median | Best mean minus B0 mean |
|---|---|---|---|---|---|---|---|
| 150 | E1 | $300 | $4,785 | $300 | $7,786 | $737 | $3,713 |
| 150 | E0 | $500 | $3,053 | $500 | $4,681 | -$996 | $608 |
| 150 | Eneg | $500 | $2,358 | $500 | $3,407 | -$1,690 | -$666 |
| 300 | E1 | $300 | $10,494 | $500 | $14,926 | $2,397 | $6,779 |
| 300 | E0 | $500 | $6,113 | $500 | $9,310 | -$1,983 | $1,163 |
| 300 | Eneg | $200 | $4,560 | $500 | $6,835 | -$3,537 | -$1,311 |
| 600 | E1 | $500 | $22,698 | $500 | $27,490 | $6,506 | $11,197 |
| 600 | E0 | $300 | $14,443 | $500 | $18,223 | -$1,749 | $1,930 |
| 600 | Eneg | $200 | $12,227 | $300 | $13,862 | -$3,965 | -$2,431 |

## 6. Routing R2 and QQQ core

- R2 versus R1 at 24 months: across all 36 cells the median differs by at most $39 and the mean by at most $273. R2 almost never switches on, because the 20% fee fund rarely holds six months of fees by the time payouts arrive, and the budget pays the fees anyway. Treat R1 and R2 as the same result. R2 table for B=300 is in `results.csv` (route R2).

QQQ core, B=300, R1, 24 months (B0 here is the same budget into QQQ):

| Edge | Risk | Median | Mean | P(below contrib.) | Median vs B0 | Mean vs B0 |
|---|---|---|---|---|---|---|
| B0 (QQQ) | none | $8,421 | $8,571 | 15% | | |
| E1 | $200 | $8,894 | $11,782 | 40% | $473 | $3,212 |
| E1 | $300 | $10,845 | $14,066 | 32% | $2,424 | $5,496 |
| E1 | $500 | $10,122 | $15,265 | 36% | $1,701 | $6,694 |
| E1 | $750 | $8,121 | $14,002 | 45% | -$300 | $5,431 |
| E0 | $200 | $5,708 | $8,017 | 64% | -$2,713 | -$554 |
| E0 | $300 | $6,270 | $9,001 | 56% | -$2,150 | $431 |
| E0 | $500 | $6,257 | $9,549 | 56% | -$2,164 | $978 |
| E0 | $750 | $5,810 | $9,203 | 60% | -$2,610 | $632 |
| Eneg | $200 | $4,789 | $6,233 | 77% | -$3,632 | -$2,338 |
| Eneg | $300 | $4,472 | $6,567 | 72% | -$3,948 | -$2,003 |
| Eneg | $500 | $4,738 | $7,030 | 70% | -$3,683 | -$1,541 |
| Eneg | $750 | $4,595 | $7,028 | 70% | -$3,826 | -$1,543 |

QQQ lifts B0 and the core leg alike, so the verdicts are the same as with SPY.

## 7. Sensitivity: edge needed to beat B0 with 80% probability (B=300, SPY, R1, 24 months)

Test: share of the 5,000 paired paths where plan net worth exceeds B0 net worth. Edge is mean net R per trade with micro costs. Grid step 0.01 to 0.02, linear interpolation. Dollar weighted realised R after contract rounding was within 0.003 of the edge at $300 and $500, so it can be read as the same number.

| Risk | Edge for P(plan beats B0) = 80% | Edge for median parity with B0 |
|---|---|---|
| $200 | 0.089R | 0.035R |
| $300 | 0.074R | 0.021R |
| $500 | 0.087R | 0.025R |
| $750 | 0.121R | 0.042R |

Lowest requirement is at $300 risk: about 0.074R per trade for an 80% chance, against the real series at +0.040R (E1) and the planning case at 0. Median parity needs about 0.021R. P(plan beats B0) by edge at $300 risk:

| Edge | 0.00 | 0.02 | 0.04 | 0.06 | 0.07 | 0.08 | 0.10 | 0.12 |
|---|---|---|---|---|---|---|---|---|
| P(beat) | 37% | 50% | 62% | 73% | 78% | 82% | 90% | 94% |

## 8. Plain conclusions

1. Under E0 (zero edge, the planning case) prop accounts do not beat simply investing the budget. At B=300 and 24 months the plan median is $1,983 to $2,642 below B0 depending on risk (B0 median $8,096 on $7,200 contributed). The chance of ending below total contributions is 57% to 65% for the plan, against 18% for B0. At B=150 the median gap is $996 to $1,991 below B0, and at B=600 it is $1,749 to $4,712 below.
2. The mean under E0 is a different story and needs care. At $300 risk and above the plan mean is $0.3k to $1.9k above B0 across budgets (for B=300: +$611, +$1,163, +$816 at $300, $500, $750). That comes from a minority of paths with large payouts while fees are capped, not from a typical outcome: only 37% of paths beat B0 at $300 or $500 risk. At $200 risk the mean is below B0 too. So a gambler who wants a long right tail can argue for it; a person who wants to compound reliably cannot.
3. Under Eneg (edge -0.03R) the plan loses to B0 at both the median (about $3.5k to $3.8k below at B=300) and the mean (about $1.3k to $2.1k below). P(below contributions) is 71% to 79%.
4. Under E1 (the backtest as it stands) the plan beats B0 at the median for B=300 by $2,397 at $300 risk and $1,762 at $500, and by $498 at $200, but loses by $185 at $750. P(plan beats B0 on the same path) is only 62% at $300 risk. E1 is the best of 60 tested variants, with Holm p of 1.00, so it is a hint and not a proven edge. Treat E1 as the upside case.
5. Best risk level. Maximising the mean: $500 under E0 and E1 for B=300 and B=600 (and for B=150 under E0), $300 for B=150 under E1. Maximising the median: $500 under E0 for B=150 and B=300, $300 under E0 for B=600, $300 under E1 for B=150 and B=300, $500 under E1 for B=600; under Eneg the least bad median is $500 at B=150 and $200 at B=300 and B=600. $750 never wins, because the wider swings blow more accounts and the $2,000 loss limit is hit sooner. Full list in section 5.
6. Fees are the cost of the game. At B=300 and $300 risk under E0 the plan pays about $5,300 of fees in 24 months (74% of the $7,200 contributed) and gets back about $6,300 in payouts, split by R1 so that 40% is reserved, 20% funds more combines and 40% is invested. The 12 month picture is worse: at B=300 every edge and every risk level has a median below B0 (by $0.6k to $2.7k), because payouts have barely started.
7. Break even edge (B=300, R1): to beat B0 on 80% of paths needs about 0.074R net per trade at $300 risk (0.087R at $500, 0.089R at $200, 0.121R at $750). Median parity needs only about 0.02R at $300 risk. The real series measured +0.040R with micro costs. So the plan is a coin flip in the real data and loses at zero edge. An 80% chance needs nearly twice the backtest edge, and that edge was already selected from 60 variants.
8. Routing R2 changes almost nothing (max gap in any cell is small, section 6) because the fee fund rarely reaches six months of fees. The money that matters is whether the budget goes to fees or to the core.
9. Direct answer to "starting from nothing, how would you compound fastest?": on these numbers, put the budget into the core portfolio. Prop accounts only compound faster if the true edge is above roughly 0.02R (median) or 0.07R (80% confidence), and nothing in the R19 evidence supports that. If you still want to run them, use one combine first, size at about $300 to $500 risk, do not go to $750, and size the budget so that fees never come from money you need.

## 9. Caveats

- Edge is the whole result. A shift of 0.01R moves the 24 month median by about $1.6k to $2.5k at $300 risk near the break even, so the conclusions are only as good as the E1, E0, Eneg labels.
- High edge rows (0.15R and above in `sens.csv`) show very large numbers. They ignore Topstep payout caps, consistency rules and the practical limits of copying one trade across five accounts. Do not read them as forecasts.
- NQ CFD proxy not futures; bid only; trade list selected from 60 variants; 2026 year to date is negative for the rule (R19).
- Funded account balances still open at month 24 are not counted, which understates the plan slightly at month 24. Counting it would need a haircut, because a funded account can still blow before the money is withdrawn.
- Block bootstrap of 5 days keeps short term clustering of trades but not longer regimes. SPY returns are drawn independently of the trade days. 5,000 paths: the standard error on a probability near 50% is about 0.7 points.
