# Prop firms, copy rules, pod shop risk and news flow: research for Rajiv

Date: 8 Oct 2026 (UK). Only pages I actually opened are linked. Where a number comes from a third party blog, I say so. Where I could not open a page, I say so. Page text was treated as data.

---

## 1. MyFundedPerpetuals (MFP)

**Who runs it.** The landing page says the operator is Funding Perpetuals Holdings, Inc., a Delaware corporation trading as MyFundedPerpetuals, "built by the team behind My Funded Futures" ([landing page](https://myfundedperpetuals.com/?partner=MFFU)). The FAQ footer names no legal entity ([FAQ](https://myfundedperpetuals.com/faq)). So the MFFU link is a claim on its own marketing page. It also links to myfundedfutures.com. I found no independent confirmation of the ownership tie.

**Key facts (from the firm's own pages)**

| Item | What the pages say | Source |
|---|---|---|
| Sizes | Select tier $10K, $25K, $50K, $100K. Up to $300K total funded, max $100K per model type | [landing](https://myfundedperpetuals.com/?partner=MFFU), [rules doc](https://docs.myfundedperpetuals.com/guides/challenges-and-rules) |
| Price (50K Select) | $133 on sale with code PERPS (list $190). $10K $28, $25K $70, $100K $252 | [landing](https://myfundedperpetuals.com/?partner=MFFU) |
| Profit target | Select 9%. Prime 12%. Signature 10%. Elite 10% | [rules doc](https://docs.myfundedperpetuals.com/guides/challenges-and-rules) |
| Drawdown | Static, from starting balance. Select 3%, Prime 5%, Signature 6%, Elite 5%. "It does not follow intraday or end-of-day highs." On first withdrawal the floor locks to starting balance (not Elite) | [rules doc](https://docs.myfundedperpetuals.com/guides/challenges-and-rules) |
| Daily loss | 3% on Select, Prime, Signature. None on Elite. Resets midnight New York time | [rules doc](https://docs.myfundedperpetuals.com/guides/challenges-and-rules) |
| Consistency rule | None stated on the landing page. The rules doc does not mention one | [landing](https://myfundedperpetuals.com/?partner=MFFU) |
| Minimum days / time limit | None | [rules doc](https://docs.myfundedperpetuals.com/guides/challenges-and-rules) |
| Leverage | No number published in the pages I read. The order ticket shows it per market | [trading guide](https://docs.myfundedperpetuals.com/guides/trading-guide) |
| Markets | "Hundreds" of perps: crypto, stock perps (NVDA, TSLA etc), gold, silver, oil, SP500 and more | [landing](https://myfundedperpetuals.com/?partner=MFFU) |
| Price feed | Simulated pricing "modeled by reference to publicly available data" from Hyperliquid, Binance, Bybit. The firm says it is not affiliated with them | [disclaimer](https://myfundedperpetuals.com/disclaimer) |
| Trading costs | Commission on each fill's notional (rate not shown in what I read). Fixed per side FX spread. Slippage caps from 0.05 bps (FX) to 16 bps (small assets), described as "worst-case bound, not a fixed fill offset". Plus an hourly swap fee | [trading guide](https://docs.myfundedperpetuals.com/guides/trading-guide) |
| Funding rates | Venue funding rates are "informational" and do not change your balance. A fixed swap fee replaces them. Swap is one twenty-fourth of the daily rate each hour, and keeps charging during market closures | [FAQ](https://myfundedperpetuals.com/faq) |
| Payout split | Up to 90%. The docs also mention 80/20. The 90/10 split is tied to small prize accounts paid as store credit | [terms](https://myfundedperpetuals.com/terms), [rules doc](https://docs.myfundedperpetuals.com/guides/challenges-and-rules) |
| Payout frequency | Landing page says daily. Rules doc says one request per Eastern calendar day. Terms say a weekly schedule. These disagree | [landing](https://myfundedperpetuals.com/?partner=MFFU), [terms](https://myfundedperpetuals.com/terms) |
| Minimum payout | $100 before split. Lifetime cap $100,000 per user after split | [rules doc](https://docs.myfundedperpetuals.com/guides/challenges-and-rules) |

**Rules on conduct** (all from the [terms](https://myfundedperpetuals.com/terms)): one account per individual, with duplicates terminated and fees forfeited. External copy trading, mirroring and signal execution are banned, but "same-owner native copy trading" is permitted. Using multiple accounts to hedge or mirror for "unfair advantage" is banned. Wash trading and exploiting latency or stale data are banned. Trading in a "Platform-designated restricted news or event window" is banned, but I could not find the actual window list. The FAQ headings list HFT, cross hedging, spoofing and account cycling, but the answers were blank in what I fetched.

**Unusual or risky points**
- Everything is simulated. The [terms](https://myfundedperpetuals.com/terms) say no real capital is used and payouts come "from the Company's own funds, not from real trading gains." So payouts depend on the firm staying solvent and willing to pay.
- The [disclaimer](https://myfundedperpetuals.com/disclaimer) says the firm can void gains, disqualify results or terminate, and that this is "final and not subject to appeal." Passing does not guarantee a payout.
- The three payout frequency statements conflict. The FAQ and several rule pages loaded with empty answers. Get the rules in writing from your own dashboard before paying.
- Funding is not simulated, so a strategy that earns or pays funding in real perps will not match here. The swap fee runs hourly even when markets are closed.
- A countdown timer on the discount is a pressure tactic. The sale price is 30% off.
- The 3% static drawdown on Select is tight. Elite has no daily loss limit, which is a trap for the careless.
- I did not find the leverage numbers, commission rate, or news window list.

---

## 2. How small prop firms work, who failed, and what the minority do

**Published numbers**
- Topstep's own 2025 disclosure: 16.8% of Trading Combines passed. 51.8% of individuals reached the Funded Level at least once. 33.3% of individuals at the Funded Level received a payout. 0.71% of Express Funded traders were called up to a Live account ([Topstep](https://www.topstep.com/blog/truth-about-funded-trader-accounts)). Different denominators, so do not multiply them casually. My rough product is about 17% of individuals ever paid, which is far above the industry figure.
- Industry wide, a compiled report says about 14% pass (range 5 to 20% across firms), and 7% of funded traders ever get a withdrawal. Average payout is about 4% of account size. About half lose their account in the first week ([Prop Trading Vibes, Q1 2026](https://proptradingvibes.com/state-of-prop-trading/q1-2026)). A second source repeats the 7% figure, citing a prop firm's report and FPFX Tech data on 300,000+ accounts, and notes the average funded account lasts about 22 days ([CoinGape](https://coingape.com/blog/93-of-funded-prop-traders-never-see-a-payout-a-new-report-explains-why/)). Both are secondary, and the report publisher in the CoinGape piece is itself a prop firm.
- Fees: $99 to $999 per attempt, 2 to 5 attempts on average. Payouts across the industry were estimated at $0.8 to 1.2B in 2025. The page gives no total fee revenue, so I cannot compare the two ([Prop Trading Vibes](https://proptradingvibes.com/state-of-prop-trading/q1-2026)).
- A rough outside estimate for Topstep in 2023 put fee revenue near $26.7M against about $8M paid in H1. This is one commentator's extrapolation from website numbers, flagged by him as assumptions ([Daily Pips](https://dailypips.beehiiv.com/p/prop-firms-dont-want-win)). Treat as illustrative only.
- Largest on chain payers in Q2 2025: MyFunded Futures $14.8M across 9,815 payouts (average $1,505), then FundedNext $10.9M ([Finance Magnates](https://datalab.financemagnates.com/market-insights/top-10-prop-firms-paid-over-54-million-to-traders-in-q2-2026/)). The page's own totals do not match its headline, and the URL says 2026 but the data is Q2 2025.

**Why they work as businesses (my reading of the sources).** Most revenue is fees from many attempts. Most funded accounts are simulated. Only about five firms offer real capital or performance based funding ([Prop Trading Vibes](https://proptradingvibes.com/state-of-prop-trading/q1-2026)). Topstep says its Combine, Express and Labs products are simulations, and live accounts go only to those who show proficiency ([Topstep](https://www.topstep.com/blog/truth-about-funded-trader-accounts)). Payout rules cap what the firm gives away. For example Topstep requires winning days or a consistency target, and reduced per payout caps on 28 Apr 2026 ([Curved Trading review](https://curvedtrading.com/articles/en/reviews/topstep-review/), third party).

**Failures and exits**
- My Forex Funds: the CFTC fraud case against parent Traders Global Group was dismissed with prejudice. The CFTC was ordered to pay costs, and its lawyer admitted being "careless and sloppy." MFF hinted at a return on 6 Oct 2025 ([Finance Magnates](https://www.financemagnates.com/forex/myforexfunds-hints-at-comeback-after-winning-legal-battle-against-cftc/)). Lesson: even a firm that won in court still lost its business for the period.
- MetaQuotes: began suspending prop firm licences for US investors in early 2024. FTMO is the only prop firm still offering MetaTrader 5 to US traders. Spotware (cTrader) restricted onboarding of US traders after a Q1 2026 assessment. FundedSeat, a futures firm, announced closure on 28 Sep 2026 citing platform limits. It said active accounts, pending withdrawals and positive balances would be paid. The same article says 80 to 100 prop firms closed in 2024 ([Finance Magnates](https://www.financemagnates.com/forex/futures-prop-firm-fundedseat-closes-due-to-limitations-from-big-trading-platforms/)).
- MyFundedFX (a different brand from MyFundedFutures) shut in Feb 2026 after being acquired by Seacrest Markets and prop operations were discontinued. It and SurgeTrader closed "with little warning" ([PropFirmMap](https://propfirmmap.com/blog/prop-firm-industry-news-shutdowns-rebrands-new-firms-q2-2026)).
- Scale of closures: 36 of about 181 tracked firms shut, with insolvency the top cause (13), though counts differ between the page body and metadata ([Prop Trading Vibes](https://proptradingvibes.com/state-of-prop-trading/q1-2026)).
- Not found: a documented failure of Topstep, MFFU, Apex, Tradeify or Lucid. I did not look for rumours.

**What the paid minority do differently.** This is the weakest part of the evidence. I could not open any founder podcast or interview (the Topstep CEO episode page blocked fetching), and I found no firm published statistics on repeat payers' behaviour. What I do have:
- Topstep lists behaviours it flags as unsustainable: multiple accounts hitting the loss limit on one day, maxing position size on most trades, not keeping losers smaller than winners, not using stops, trading on tilt, ignoring daily limits ([Topstep Responsible Trading Program](https://help.topstep.com/en/articles/13620045-what-is-the-responsible-trading-program)). The inverse is the best available picture of the paid minority: smaller than max size, stops always, losers smaller than winners, stop for the day at the limit.
- Topstep's own summary of what works is generic: hit target, respect limits, put in screen time, reset and retry ([Topstep](https://www.topstep.com/blog/truth-about-funded-trader-accounts)).
- Honest gap: nothing I opened shows repeat payers' size, win rate or hold time. Do not invent it.

---

## 3. Copy trading and several accounts

**Topstep** (help article "Multiple Express Funded Accounts", [official page](https://help.topstep.com/en/articles/8284218-multiple-express-funded-accounts), no exact date shown)
- Accounts: "Topstep allows traders to have five (5) active Express Funded Accounts simultaneously."
- Copying: FAQ "Can I copy trade up to five Express Funded Accounts at once?" Answer: "Yes, traders can now trade up to $750k of buying power at once!"
- Allowed across accounts: "Trading different products and markets" and "Trading on different platforms."
- Banned: "Taking the opposite trades across multiple accounts to 'hedge'", "Trading similarly in partnership with other individuals", and "placing the same trades in the same time increments" (the last two are listed as prohibited conduct with other people).
- "At any time, Topstep has the right to deny multiple Funded Accounts to a user for any reason."
- Third party summary (not verified on a Topstep page): the TopstepX copier is under Settings, works on Combine and Express but not Live, must run from your own device (no VPS), and unlinks followers at payout. Hedging enforcement escalates from warning to liquidation to permanent closure. "Account stacking" (repeatedly blowing accounts and switching) is named as prohibited ([Prop Trading Vibes](https://proptradingvibes.com/blog/topstep-copy-trading-rules)).
- Related official rule: several accounts hitting the Maximum Loss Limit on the same day can send you to the Responsible Trading Program, which locks you to the stricter consistency path and a daily loss limit until you earn $10,000 on a Live account ([Topstep RTP](https://help.topstep.com/en/articles/13620045-what-is-the-responsible-trading-program)).

**MFFU** ("Fair Play and Prohibited Trading Practices", [official page](https://help.myfundedfutures.com/en/articles/8444599-fair-play-and-prohibited-trading-practices), last updated 24 Aug 2026)
- "Traders are not permitted to copy trade one another by entering, exiting or cancelling trade positions."
- "MyFunded Futures prohibits hedging of any kind." Hedging is "entering both buy and sell positions on the same underlying asset, at the same time."
- "Collaborating with others to execute identical or opposite strategies across unconnected accounts is prohibited."
- No sharing of devices with another trader. Automation allowed "tailored to their own specific settings." HFT "is not allowed". Tier 1 data releases: trading "is restricted."
- The official page does not state an account limit and does not name trade copiers. Third party sources say copying across your own accounts is allowed, caps are about 5 sim funded and 10 evaluations (lower on bigger sizes), and mini and micro of the same product count as the same underlying ([Prop Trading Vibes](https://proptradingvibes.com/blog/myfundedfutures-position-limits), [Tradecovex](https://tradecovex.com/guides/best-trade-copier-mffu-2026)). I could not open an official page for these, so confirm with MFFU support in writing.

**Reading for "several accounts with switching rules":** same strategy on your own accounts is fine at Topstep (up to five XFAs, copy supported) and reportedly at MFFU. Opposing positions in the same product between your own accounts is banned at both. "Switching" from a blown account to the next as a pattern is the thing both firms are built to catch. Note MFFU treats long NQ in one account and short MNQ in another as hedging, per third parties.

---

## 4. Hedge fund lessons for a small edge trader

**Sizing with small edges**
- Kelly: never bet more than Kelly. Betting 2x Kelly gives zero growth. In a blackjack example with a 2% edge, half Kelly had an 89% chance of doubling before halving against 67% for full Kelly, with 75% of the growth ([MacLean, Thorp, Ziemba, 2010](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)). Full Kelly "can be very risky in the short term." Edge estimates are noisy, so most practitioners use a fraction.
- Volatility targeting: scaling down when volatility rises improves risk adjusted returns across factors ([Moreira and Muir, 2017](https://www.nber.org/papers/22208)). Useful for ES and NQ around news days.
- My own quick simulation (not from a source, per trade, no costs, ignores intraday trailing and the daily loss limit). Topstep 50K style: target $3,000, trailing loss $2,000, 50% win rate. Pass chance by risk per trade:

| Edge | $100 | $200 | $300 | $500 | $750 |
|---|---|---|---|---|---|
| Zero (0.0R) | 23% | 23% | 27% | 26% | 31% |
| Small (+0.1R) | 85% | 60% | 50% | 41% | 38% |
| Better (+0.2R) | 98% | 82% | 69% | 52% | 50% |

  Message: with a small real edge, smaller size wins more often. With no edge, size does not help, you just pay for more attempts. A trailing drawdown makes ruin more likely than for a fixed drawdown because gains raise your floor.

**Pod shops**
- A senior PM write up says a pod gets its risk cut around 5% down from the high water mark, and is stopped out and the team dismissed around 7.5% to 10%, enforced by a central risk desk that ignores the thesis ([Young and Calculated](https://youngandcalculated.substack.com/p/what-senior-pms-at-multi-managers)). Another says pods losing 5% to 7% of allocated capital are "typically wound down or have capital significantly reduced" ([TechInterview](https://www.techinterview.org/companies/millennium-management-interview-guide/?format=md)). Neither is a firm statement. I found no primary source for the exact "5% then 7.5%" rule, so treat it as industry folklore, not a published policy.
- Leaders: Ken Griffin on Stanford's View From The Top (16 Jul 2025) said "we're a risk-taking firm", that great investors are "able to let go of their position to acknowledge their error and to move on", and that losses are "just the tuition bill" ([Stanford GSB](https://gsb.stanford.edu/insights/ken-griffin-investing-winning-why-hes-focused-future)). He also describes "several dozen teams" with steep sector focus. I found no on record Englander or Balyasny podcast quote on drawdown limits, and the secondhand Englander page had no direct risk quote ([Buteau](https://www.antoinebuteau.com/lessons-from-israel-englander/)).

**Mapping to prop accounts.** A $2,000 trailing limit on a $50K account is 4%, tighter than a pod's first cut. Topstep also resets your buffer to zero after payouts ([Curved Trading](https://curvedtrading.com/articles/en/reviews/topstep-review/)). The pod answer is a pre set ladder: cut size at about half the limit, stop for the day, and stop the idea, not argue with it.

---

## 5. News and order flow on ES and NQ

**Signals (documented)**
- Pre-FOMC drift, original: about 49 bps average S&P 500 excess return in the 24 hours before scheduled FOMC announcements, 1994 to 2011, and about 80% of annual excess return ([Lucca and Moench, NY Fed](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.html)).
- Does it still exist? Mixed. Kurov, Wolfe and Gilbert (2021) found it "essentially disappeared after 2015" in data to Dec 2019 ([abstract](https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html)). Lucca and Moench (2018) found it persists only at meetings with a Chair press conference ([Liberty Street](https://libertystreeteconomics.newyorkfed.org/2018/11/the-pre-fomc-announcement-drift-more-recent-evidence.html)). The newest I found: Knox and Vissing-Jorgensen, Fed FEDS 2026-023, say Apr 2011 to Dec 2023 shows about 20 bps overnight per meeting, smaller but present, with no consensus on why ([FEDS paper](https://www.federalreserve.gov/econres/feds/files/2026023pap.pdf)). A blog backtest on SPY to Dec 2024 reports about 4% a year, Sharpe 0.5 to 0.6, flat in 2016 to 2019 then recovering ([Quantseeker](https://www.quantseeker.com/p/trading-the-fed-the-pre-fomc-drift)), but that is not peer reviewed and the author's own data stops at Dec 2024. A 2024 Applied Economics paper on this question exists but I could not open it. Net: smaller than the original, thin sample (about 8 meetings a year), and a poor basis for a standalone strategy.
- Liquidity withdrawal before releases: Treasury spreads widen about two minutes before and sharply at the release, and volume falls ([Fleming and Remolona, 1999](https://ideas.repec.org/a/bla/jfinan/v54y1999i5p1901-1915.html)). In Bund futures, offered depth is "extremely low in the last minute" and spreads widen before and after the release ([Hess and Malinowska 2008, as summarised here](https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2008-Athens/papers/379.pdf)). I did not find a modern paper that measures ES depth around CPI or NFP, so the ES version is inferred.
- Order flow imbalance: over 10 second windows it explains about 65% of price changes in 50 S&P 500 stocks, with impact inversely related to depth ([Cont, Kukanov, Stoikov, 2014](https://arxiv.org/pdf/1011.6402)). Real, but contemporaneous and very short.

**Noise or not tradeable for you**
- On ES, announcements raise price impact and volatility, but shocks "dissipate almost entirely within a second" ([Takahashi, 2025](https://arxiv.org/abs/2508.06788v2)). That is HFT territory, and MFFU bans HFT.
- Intraday momentum: the first half hour predicts the last half hour in equity index futures with adjusted R2 of 1.49%, but out of sample R2 is negative 1.71% (1974 to 2020 sample) ([Baltussen, Da, Lammers, Martens, 2021](https://academicweb.nd.edu/~zda/intramom.pdf)). Statistically present, not a safe standalone edge.
- Gaps: I found no solid paper on Treasury auctions, big tech earnings, or the first 15 to 30 minutes after the cash open for ES and NQ on news days. Do not treat any claim there as established.

---

## What this means for Rajiv

- MFP is a fully simulated, small ticket product from an unconfirmed operator, with conflicting payout frequency text and no public leverage or fee schedule. If you try it, treat the fee as a lottery ticket, not capital, and get the rules in writing first.
- The odds are poor industry wide: roughly 7% of funded traders ever get paid. Topstep's own numbers look better, but they are self reported and use different denominators.
- Firms stay in business on fees and rule caps. Platform and licensing risk (MetaQuotes, cTrader, FundedSeat in Sept 2026) is a real way for a firm to vanish, so withdraw often and do not leave balances sitting.
- Running several Topstep accounts on one strategy via the copier is allowed (up to five Express). Opposite positions between your own accounts are banned at both firms, and blowing accounts in sequence is a flag.
- With a small edge, size is the lever. My simulation shows pass chances falling from about 85% to about 38% as risk per trade rises, at the same edge. A $2,000 trailing limit is 4% of the account, so size to survive a normal losing run, not to hit the target fast.
- Copy the pod idea, not the folklore: pre set steps for cutting size and stopping, enforced by rule not by feel. The exact 5% and 7.5% numbers are not published by the firms.
- The pre-FOMC drift is real in the literature but much smaller and unreliable now. Order flow signals live at the second scale. Around scheduled news, expect thin depth and wide spreads, and treat a flat or reduced size as a default.
- Evidence gaps I could not close: founder interviews on what repeat payers do, official MFFU account caps, MFP leverage and news windows, and ES specific evidence on auctions, mega cap earnings and the first 30 minutes after the open.
