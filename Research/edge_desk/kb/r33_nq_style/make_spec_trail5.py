import json, hashlib
OUT='/Users/brain/data/research/edge_desk_kb/r33_nq_style/'
TR=['BASE','T5','T5C','T5_05R','T5_2']
noise=['BASE_pub']; 
for t in TR:
    noise.append(f'{t}_c0')
    for c in (1,2,3):
        for g in ('chk','fast'): noise.append(f'{t}_c{c}_{g}')
lst=[f'{t}_c{c}' for t in TR for c in (0,1,2,3)]
spec=dict(version=1,
 purpose='5 minute candle trailing stop plus capped re entries after a stop or trail exit, on the profitable intraday NQ rules. Research only.',
 data='NQ 1m from load.py (24h, ET wall time), 5m bars resampled left closed left. Same cost model as spec.json: 0.25 slip and 0.305 commission per side, plus 0.25 extra on stop and touch trail exits. All sims run on 1 minute bars.',
 calendar='common daily calendar = the N2 session list (weekday sessions with 300+ RTH bars, 14 session warm up, roll weeks and BAD dates removed). Trades outside it are dropped for every strategy. Days with no trade count as 0 points.',
 strategies=dict(
  N2='noise area breakout as in STOPS.md rebuild: band = 14 day mean abs move by minute, upper = max(open,pc)*(1+s), lower = min(open,pc)*(1-s), checks 10:00 to 15:30 ET every 30 min, entry at check open, thesis exit at a check if close back inside band or across VWAP, flat 15:55 open. Published stop: 0.5 band width against the entry fill checked on 1m closes, exit at next bar open with 1 extra tick. R = 0.5 band width.',
  C30='same rule as N2 with no protective stop. R for T5_05R = 0.5 band width.',
  ORB15='first 1m close above/below the 09:30 to 09:45 range among bars starting 09:45 to 11:29, entry at that close (needs 12+ range bars), stop = opposite range side (touch, gap fills at open), target 2R (R = entry to stop), flat at close of the 15:54 bar. Rebuilt from the frozen text of algo/nq_orb15.py with this study cost model (published one tick entry and stop slippage equals the study 0.25 slip and 0.25 stop extra).',
  B3_OR5='first old entries from gen_B3(5): failed break of the 09:30 to 09:35 range, stop at the extreme, target the other side of the range, window ends 10:30',
  C2='old entries from gen_C2: trend into the close, stop at the 14:00 to 15:00 extreme, no target, exit 15:55',
  C3='old entries from gen_C3: first pullback in the last hour, stop under the pullback, 2R target, exit 15:55'),
 trail=dict(
  BASE='as published, no trailing',
  T5='from the first COMPLETED 5m bar that starts at or after the entry, the trail level = that bar low (longs) or high (shorts), updated at each completed 5m bar, only tightens, the original stop stays as a floor. Hit on a TOUCH using 1m highs and lows, gap fills at the open, costs as a stop exit (extra tick). New level works from the next 1m bar.',
  T5C='same levels, but the exit happens only on a 1m close beyond the level, at the next bar open, with normal market cost (no extra tick). The original stop stays as published (touch for ORB, B3, C2, C3 and close based for N2).',
  T5_05R='T5 switched on only after the bar high (low) has touched +0.5R from the entry fill. The latest completed 5m level is applied at that moment.',
  T5_2='trail level = the lower of the lows (higher of the highs) of the last two completed 5m bars, both starting at or after entry. Looser. Touch based like T5.'),
 trail_notes='Every variant keeps the strategy own exits active: band or VWAP check, 15:55 flat, targets, windows.',
 reentry=dict(
  definition='A re entry is a new position in the SAME direction after a stop or trail exit. A thesis exit (band, VWAP, time, target, window end) never allows a re entry. An opposite direction or a later fresh signal after a thesis exit is a fresh entry and is not capped (as published for N2 and C30).',
  caps='0,1,2,3 re entries per day (per setup window). BASE_pub for N2 and C30 is the published rule with an unlimited cap at the checks. For ORB, B3, C2 and C3 the published rule is BASE with cap 0 and it is the reference.',
  noise_trigger_chk='re entry at the next 30 minute check at or before 15:30 where the close of the previous minute is still beyond the band in the same direction (same test and fill as a fresh entry).',
  noise_trigger_fast='re entry on the first completed 5m bar, after the exit, whose close is beyond the exited trade best price (above its high for a long, below its low for a short) AND still beyond the band at that minute, entry at the next 1m open, only if that entry time is 15:30 ET or earlier. In fast variants the check route is switched off for same direction re entries.',
  list_trigger='re entry at the close of a completed 5m bar (after the exit bar) that closes beyond the stop out level in the trade direction, with an entry time inside the window: B3 10:25 ET, C2 and C3 15:30 ET, ORB15 11:25 ET (its own signal window end 11:30 minus 5 minutes; the coordinator 10:25 cut is for the B style open setups). The re entry uses the ORIGINAL setup stop as its stop and the original target, and is skipped if the new entry is not above the stop (below for shorts) or inside 0.5 points of it. Entry fill at that close with normal slip.',
  noise_R='re entries recompute R = 0.5 band width at the re entry minute'),
 variants=dict(noise_N2_C30=noise, list_ORB15_B3_C2_C3=lst),
 reference='BASE_pub (noise) and BASE_c0 (list) are the references for every paired diff. BASE caps on C30 are identical to BASE_pub (no stop) and are excluded from Holm.',
 stats=dict(
  daily='daily points = sum of net points of all trades that day, zero on no trade days over the common calendar. Mean per day, Sharpe = mean/sd*sqrt(252). t clustered by Monday week.',
  paired='daily diff vs reference, same calendar days, t clustered by week, two sided normal p, Holm across all variants except the reference (variants with an all zero diff are not counted).',
  splits='design to 2021-12-31, holdout 2022-01-01 on, last 2y from 2024-12-10',
  topstep='3 MNQ = 6 dollars a point on the net points. share of TRADED days with 150 dollars or more (25 points), worst day, worst rolling 10 calendar session sum.',
  reentry_report='trades flagged as re entries reported separately from first entries (n, win rate, mean points).'))
s=json.dumps(spec,indent=1,sort_keys=True)
open(OUT+'spec_trail5.json','w').write(s)
print(hashlib.sha256(s.encode()).hexdigest(), len(noise), len(lst))
