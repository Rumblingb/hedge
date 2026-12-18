# Jev (TypeSafe System One) backtest, 12 Oct 2026

Verdict: NO EDGE as a direction judge on NQ and ES. Keep it in shadow. Do not gate any rule on it.

## What was done
* The Jev key is now in `~/.zshenv` as `TYPESAFE_API_KEY`. `typesafe-sdk` 0.7.4 is installed. The key works.
* The desk's battery (version jev_battery_v1, five questions) was asked on 1,206 past states: NQ and ES, every half hour from
  10:00 to 15:00 New York, 27 Jul to 9 Oct 2026, 55 trading days. Bars came from the local cache, so no vault budget was used.
* Each state used only bars that had closed. Each answer was scored against the real move over the next 60 minutes.
* Cost about 2 cents. Nothing was held: median reply 253 ms, 95% under 327 ms, so the 500 ms live deadline is safe.

## What it showed
* Direction (up, down, flat): Jev's top answer was right 30% of the time. Always saying "flat" was right 37.5% of the time.
* Jev was badly overconfident. It said about 73% sure on average. When it said 90% or more it was right 29% of the time.
* Brier score 1.004 against 0.664 for plain base rates (lower is better). The gap is +0.34, with a 95% range of +0.29 to +0.39
  when whole days are resampled. So it is clearly worse than knowing nothing, not just unproven.
* The cleaner window after the model's release (11 Sep on, 21 days, 450 answers) says the same: right 31%, Brier gap +0.31.
* Continuation question: Brier 0.260 against 0.250 for a coin flip. It never answered above 0.6.
* Exhaustion question: never reached the 0.75 veto level, so that policy line never fires.
* The policy gate (setup quality 2 or more and over 60% for the rule's side) passed 1 state out of 1,176. It cannot be judged.
* One small thing worth a later look: states it called "high_vol" had bigger moves in the next hour (0.56 R against 0.44 R,
  75 states). That is a volatility read, not a direction read, and it is not tested for significance here.

## Limits
* One battery, one state design, 55 days. NQ and ES at the same minute are nearly the same bet, so days are the real sample.
* The state is a short list of numbers. A different state or question set may do better; that would be a new, pre registered test.
* The follow the last 30 minutes baseline itself has no edge here (average R about zero), so there was nothing for a gate to improve.

## Files here
`run_replay.py`, `analyse.py`, `decisions.jsonl` (every answer), `joined.csv`, `REPORT_numbers.md` (all tables),
`jev_battery_sdk_fix.patch` (a small fix the desk code needs before its own `ask()` works with the real SDK).
