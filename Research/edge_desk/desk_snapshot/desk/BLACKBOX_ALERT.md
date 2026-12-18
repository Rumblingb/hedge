# Blackbox alert

Written Wed 09 Dec 2026 21:25 UK.

STATUS: ALERT, 4 open.

## close 2026-12-09 (raised 2026-12-09T21:25 UK, id close_2026-12-09)

* FAILED health: RuntimeError: HEALTH FAILED: 4 problems over 8 trading days. insider feed run of 2026-12-09T21:26 did not complete: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261208.idx; blackbox alert open: close 2026-12-08, failed health; blackbox alert open: preopen 2026-12-09, failed 

What it means: no step was blocked, but a step or the health check failed. Fix the cause, then run: python3 -m algo.blackbox run --phase close (a failed phase may be retried, three attempts a day). To close it by hand after checking: python3 -m algo.blackbox ack close_2026-12-09

## preopen 2026-12-09 (raised 2026-12-09T14:20 UK, id preopen_2026-12-09)

* FAILED health: RuntimeError: HEALTH FAILED: 2 problems over 8 trading days. insider feed run of 2026-12-08T21:46 did not complete: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261207.idx; blackbox alert open: close 2026-12-08, failed health

What it means: no step was blocked, but a step or the health check failed. Fix the cause, then run: python3 -m algo.blackbox run --phase preopen (a failed phase may be retried, three attempts a day). To close it by hand after checking: python3 -m algo.blackbox ack preopen_2026-12-09

## preopen 2026-12-09 (raised 2026-12-09T14:05 UK, id preopen_2026-12-09)

* FAILED health: RuntimeError: HEALTH FAILED: 2 problems over 8 trading days. insider feed run of 2026-12-08T21:46 did not complete: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261207.idx; blackbox alert open: close 2026-12-08, failed health

What it means: no step was blocked, but a step or the health check failed. Fix the cause, then run: python3 -m algo.blackbox run --phase preopen (a failed phase may be retried, three attempts a day). To close it by hand after checking: python3 -m algo.blackbox ack preopen_2026-12-09

## close 2026-12-08 (raised 2026-12-08T21:25 UK, id close_2026-12-08)

* FAILED health: RuntimeError: HEALTH FAILED: 1 problems over 8 trading days. insider feed run of 2026-12-08T21:26 did not complete: FeedError: HTTP 403 https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261207.idx

What it means: no step was blocked, but a step or the health check failed. Fix the cause, then run: python3 -m algo.blackbox run --phase close (a failed phase may be retried, three attempts a day). To close it by hand after checking: python3 -m algo.blackbox ack close_2026-12-08


Paper and shadow only. Nothing here sends an order.
