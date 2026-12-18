# Jev replay, NQ and ES, 2026-07-27 to 2026-10-09

Shadow and read only. 1206 calls, 0 held (late or failed), 1186 joined to a 60 minute outcome. Median latency 253 ms, 95th percentile 327 ms.
Model reported: ['jev-1.13.0']. Battery sha256 52184c331225b566.

### Whole window: 1186 answers over 55 days

* Realised: {'neutral': np.int64(445), 'up': np.int64(387), 'down': np.int64(354)}. Always saying the most common class is right 37.5% of the time.
* Jev's top answer is right 30.0% of the time, with mean stated confidence 73.2%.
* Brier: Jev 1.004, one third each 0.667, base rates 0.664 (lower is better).
* Jev minus base rates: +0.340 (95% range +0.290 to +0.387, days resampled). Negative would mean Jev adds information.
* Jev minus one third each: +0.337 (95% range +0.291 to +0.383).

| stated confidence | n | hit rate |
|---|---|---|
| 0.0 to 0.4 | 48 | 31% |
| 0.4 to 0.5 | 158 | 30% |
| 0.5 to 0.6 | 123 | 31% |
| 0.6 to 0.7 | 109 | 34% |
| 0.7 to 0.8 | 158 | 32% |
| 0.8 to 0.9 | 289 | 28% |
| 0.9 to 1.0 | 301 | 29% |

Baseline signal: follow the last 30 minutes for the next 60. One R is a normal hourly move. No costs taken off.

| group | n | average R | win rate | t (days as units) |
|---|---|---|---|---|
| all signals | 1176 | -0.011 | 48% | -0.41 |
| Jev gate passes | 1 | -1.257 | 0% | +nan |
| Jev gate fails | 1175 | -0.009 | 48% | -0.37 |
| continuation 0.6 or more | 0 | n/a | n/a | n/a |
| continuation 0.4 or less | 701 | -0.005 | 48% | -0.23 |
| exhaustion 0.75 or more | 0 | n/a | n/a | n/a |

* Continuation question Brier 0.260 (0.250 is a coin flip). Correlation of the answer with the outcome +0.007.
* Directional score (chance of up minus chance of down) against the realised move in R: correlation -0.024.
* How often Jev simply agrees with the last 30 minutes: 50% of signals.

### Before the model release (to 10 Sep): the model could have seen these dates: 736 answers over 34 days

* Realised: {'neutral': np.int64(260), 'up': np.int64(240), 'down': np.int64(236)}. Always saying the most common class is right 35.3% of the time.
* Jev's top answer is right 29.5% of the time, with mean stated confidence 74.0%.
* Brier: Jev 1.022, one third each 0.667, base rates 0.666 (lower is better).
* Jev minus base rates: +0.356 (95% range +0.294 to +0.414, days resampled). Negative would mean Jev adds information.
* Jev minus one third each: +0.356 (95% range +0.292 to +0.414).

| stated confidence | n | hit rate |
|---|---|---|
| 0.0 to 0.4 | 27 | 33% |
| 0.4 to 0.5 | 95 | 25% |
| 0.5 to 0.6 | 72 | 33% |
| 0.6 to 0.7 | 68 | 35% |
| 0.7 to 0.8 | 89 | 30% |
| 0.8 to 0.9 | 178 | 30% |
| 0.9 to 1.0 | 207 | 27% |

Baseline signal: follow the last 30 minutes for the next 60. One R is a normal hourly move. No costs taken off.

| group | n | average R | win rate | t (days as units) |
|---|---|---|---|---|
| all signals | 728 | -0.015 | 48% | -0.49 |
| Jev gate passes | 1 | -1.257 | 0% | +nan |
| Jev gate fails | 727 | -0.013 | 48% | -0.43 |
| continuation 0.6 or more | 0 | n/a | n/a | n/a |
| continuation 0.4 or less | 437 | +0.010 | 49% | +0.30 |
| exhaustion 0.75 or more | 0 | n/a | n/a | n/a |

* Continuation question Brier 0.263 (0.250 is a coin flip). Correlation of the answer with the outcome -0.047.
* Directional score (chance of up minus chance of down) against the realised move in R: correlation -0.082.
* How often Jev simply agrees with the last 30 minutes: 51% of signals.

### After the model release (from 11 Sep): the cleaner test, base rates taken from the earlier window: 450 answers over 21 days

* Realised: {'neutral': np.int64(185), 'up': np.int64(147), 'down': np.int64(118)}. Always saying the most common class is right 41.1% of the time.
* Jev's top answer is right 30.9% of the time, with mean stated confidence 72.0%.
* Brier: Jev 0.973, one third each 0.667, base rates 0.662 (lower is better).
* Jev minus base rates: +0.311 (95% range +0.234 to +0.383, days resampled). Negative would mean Jev adds information.
* Jev minus one third each: +0.307 (95% range +0.233 to +0.375).

| stated confidence | n | hit rate |
|---|---|---|
| 0.0 to 0.4 | 21 | 29% |
| 0.4 to 0.5 | 63 | 37% |
| 0.5 to 0.6 | 51 | 27% |
| 0.6 to 0.7 | 41 | 32% |
| 0.7 to 0.8 | 69 | 33% |
| 0.8 to 0.9 | 111 | 25% |
| 0.9 to 1.0 | 94 | 34% |

Baseline signal: follow the last 30 minutes for the next 60. One R is a normal hourly move. No costs taken off.

| group | n | average R | win rate | t (days as units) |
|---|---|---|---|---|
| all signals | 448 | -0.004 | 48% | -0.08 |
| Jev gate passes | 0 | n/a | n/a | n/a |
| Jev gate fails | 448 | -0.004 | 48% | -0.08 |
| continuation 0.6 or more | 0 | n/a | n/a | n/a |
| continuation 0.4 or less | 264 | -0.030 | 45% | -0.84 |
| exhaustion 0.75 or more | 0 | n/a | n/a | n/a |

* Continuation question Brier 0.255 (0.250 is a coin flip). Correlation of the answer with the outcome +0.096.
* Directional score (chance of up minus chance of down) against the realised move in R: correlation +0.054.
* How often Jev simply agrees with the last 30 minutes: 48% of signals.

### NQ only: 593 answers over 55 days

* Realised: {'neutral': np.int64(220), 'up': np.int64(197), 'down': np.int64(176)}. Always saying the most common class is right 37.1% of the time.
* Jev's top answer is right 30.0% of the time, with mean stated confidence 72.9%.
* Brier: Jev 1.006, one third each 0.667, base rates 0.664 (lower is better).
* Jev minus base rates: +0.342 (95% range +0.283 to +0.397, days resampled). Negative would mean Jev adds information.
* Jev minus one third each: +0.339 (95% range +0.285 to +0.394).

| stated confidence | n | hit rate |
|---|---|---|
| 0.0 to 0.4 | 24 | 42% |
| 0.4 to 0.5 | 84 | 30% |
| 0.5 to 0.6 | 71 | 27% |
| 0.6 to 0.7 | 42 | 40% |
| 0.7 to 0.8 | 75 | 33% |
| 0.8 to 0.9 | 149 | 27% |
| 0.9 to 1.0 | 148 | 28% |

Baseline signal: follow the last 30 minutes for the next 60. One R is a normal hourly move. No costs taken off.

| group | n | average R | win rate | t (days as units) |
|---|---|---|---|---|
| all signals | 592 | -0.012 | 47% | -0.41 |
| Jev gate passes | 1 | -1.257 | 0% | +nan |
| Jev gate fails | 591 | -0.010 | 47% | -0.33 |
| continuation 0.6 or more | 0 | n/a | n/a | n/a |
| continuation 0.4 or less | 367 | -0.009 | 46% | -0.31 |
| exhaustion 0.75 or more | 0 | n/a | n/a | n/a |

* Continuation question Brier 0.257 (0.250 is a coin flip). Correlation of the answer with the outcome +0.021.
* Directional score (chance of up minus chance of down) against the realised move in R: correlation -0.035.
* How often Jev simply agrees with the last 30 minutes: 49% of signals.

### ES only: 593 answers over 55 days

* Realised: {'neutral': np.int64(225), 'up': np.int64(190), 'down': np.int64(178)}. Always saying the most common class is right 37.9% of the time.
* Jev's top answer is right 30.0% of the time, with mean stated confidence 73.6%.
* Brier: Jev 1.002, one third each 0.667, base rates 0.663 (lower is better).
* Jev minus base rates: +0.339 (95% range +0.289 to +0.389, days resampled). Negative would mean Jev adds information.
* Jev minus one third each: +0.335 (95% range +0.287 to +0.381).

| stated confidence | n | hit rate |
|---|---|---|
| 0.0 to 0.4 | 24 | 21% |
| 0.4 to 0.5 | 74 | 30% |
| 0.5 to 0.6 | 52 | 37% |
| 0.6 to 0.7 | 67 | 30% |
| 0.7 to 0.8 | 83 | 30% |
| 0.8 to 0.9 | 140 | 29% |
| 0.9 to 1.0 | 153 | 30% |

Baseline signal: follow the last 30 minutes for the next 60. One R is a normal hourly move. No costs taken off.

| group | n | average R | win rate | t (days as units) |
|---|---|---|---|---|
| all signals | 584 | -0.009 | 49% | -0.35 |
| Jev gate passes | 0 | n/a | n/a | n/a |
| Jev gate fails | 584 | -0.009 | 49% | -0.35 |
| continuation 0.6 or more | 0 | n/a | n/a | n/a |
| continuation 0.4 or less | 334 | -0.001 | 49% | -0.05 |
| exhaustion 0.75 or more | 0 | n/a | n/a | n/a |

* Continuation question Brier 0.263 (0.250 is a coin flip). Correlation of the answer with the outcome -0.012.
* Directional score (chance of up minus chance of down) against the realised move in R: correlation -0.014.
* How often Jev simply agrees with the last 30 minutes: 51% of signals.

## Regime answers

| regime | n | average size of next hour move in R | follow the last 30 minutes, average R |
|---|---|---|---|
| high_vol | 75 | 0.56 | -0.149 |
| mean_reverting | 158 | 0.43 | -0.043 |
| quiet | 12 | 0.47 | +0.143 |
| trending | 941 | 0.44 | +0.004 |
