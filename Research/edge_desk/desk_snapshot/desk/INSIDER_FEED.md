# Insider feed (INSIDER_BUY_100K)

Written Wed 09 Dec 2026 21:46 UK by python3 -m algo.insider_feed. Paper and shadow only, no orders.

ERROR: the feed did not complete, see below. Nothing else in the desk was stopped. INSIDER_FEED ERROR: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261208.idx

Frozen spec sha256 798df554df966f92aa896d5dc63bfba0e8f8c02ea2447bb1111716ca36d88330

## Errors

* FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261208.idx

## Forward evidence

Settled forward trades 42 of about 120 needed for the kill test. Mean gross -73.6 bp, net at 10 bp a side -93.6 bp, net at the 23 bp a side penalty -119.6 bp.
Kill rule: at 120 trades a mean net under 10 bp demotes the rule.

