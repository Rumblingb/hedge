import json
OUT='/Users/brain/data/research/edge_desk_kb/r33_nq_style/'
V=[]
def add(id,fam,exit='E0',**p):
    V.append(dict(id=id,family=fam,exit=exit,params=p))
for k in (0.5,0.75,1.0):
    for e in ('E0','E1'): add(f'A2_k{k}_{e}','A2',e,k=k)
for e in ('E2_3','E2_6'): add(f'A2_k0.75_{e}','A2',e,k=0.75)
for k in (0.75,1.0):
    for T in (1,2): add(f'A3_k{k}_T{T}R','A3','E0',k=k,T=T)
for m in (5,10):
    for e in ('E0','E1'): add(f'B2_OR{m}_{e}','B2',e,orm=m)
for m in (5,10): add(f'B3_OR{m}','B3','E0',orm=m)
for m in (5,10):
    for e in ('E0','E1'): add(f'B4_OR{m}_{e}','B4',e,orm=m)
add('C2','C2','E0')
for e in ('E0','E1','E2_3','E2_6'): add(f'C3_{e}','C3',e)
for e in ('E0','E1','E2_3','E2_6'): add(f'D_f2_first_2R_{e}','D',e,fractal=2,mode='first',tgt='2R')
add('D_f2_first_runner','D','E1',fractal=2,mode='first',tgt='runner')
add('D_f2_every_2R_E0','D','E0',fractal=2,mode='every',tgt='2R')
add('D_f3_first_2R_E0','D','E0',fractal=3,mode='first',tgt='2R')
spec=dict(
 version=1,
 data='NQ 1m: NQ.F_1m_full + ext + ext2, concat, dedupe by ts keep last, converted to America/New_York wall time. 5m bars resample left closed left from 1m. Within window only; sessions flagged as roll (Asia evening 18:00-21:00 ET 1m open vs prior close jump >12 pts and >0.04% of price) are dropped.',
 costs=dict(slip=0.25,comm=0.305,stop_extra=0.25,note='per side slip + commission, stop exits get extra tick; entry at signal bar close; same bar stop and target both hit = stop first; stop gaps fill at bar open if worse'),
 splits=dict(design_end='2021-12-31',holdout_start='2022-01-01',last2y_start='2024-12-10'),
 stats='per trade net points; t clustered by Monday week of trade date; p two sided normal; Holm across all variants in this file; EDGE gates: mean>0 and t>2, Holm p<0.05, mean>0 in design, holdout, last2y',
 robustness='latency +1 bar on entry (levels unchanged, trade skipped if levels already breached); costs x2',
 placebo='500 draws, each trade direction random sign, same entry bar, same stop distance R, target distance and invalidation distance mirrored, same exit mode',
 min_risk_points=dict(B2=5,B3=3,B4=3,C3=3,A3=3,D=3,A2=1,C2=1),
 defs=dict(
  asia='session start 18:00 ET date D, end 03:00 D+1, Sun to Thu starts. open = open of 18:00 5m bar. E = mean over previous 14 valid sessions of max(high-open, open-low). Need >=90% of 108 bars, first bar at 18:00-18:10, last bar >=02:45.',
  A2='after session extreme excursion on one side >= k*E (running), on a 5m bar that makes a lower high (bar high < prior bar high) AND is bearish (close<open) AND close still above Asia open, short (mirror for down stretch: higher low, bullish bar, close below open). Target = Asia open. Stop = session extreme +/- 0.25*E. Exit at close of last bar (03:00). One trade per session, first signal. E1 exit: first 5m close beyond max close of session so far at entry (short) / min close (long). E2_N: exit at close of bar N after entry if +0.5R not touched.',
  A3='after running excursion >= k*E on side S (first side reached), first pullback bar = bar with high below prior high (mirror for down). Entry long at close of first later bar whose close > prior bar high. Stop = lowest low from pullback start to entry bar. Target T*R. Exit 03:00. One trade per session.',
  B2='opening range from 1m bars 09:30 to 09:30+orm minutes. First 1m close beyond the range (from range end to 10:24 bar) = entry at that close. Stop = other side of range. Target 2R. Flat at 10:30 (close of 10:29 bar). Min R 5 pts. One trade per day. E1: exit at first 5m aligned close back inside the range (long: close < range high).',
  B3='first 1m close beyond range = break. First later 1m close back inside range = fade entry (against break) before 10:25. Stop = extreme of break incl entry bar. Target = other side of range. Flat 10:30. If price closes beyond opposite side before failing, no trade. Min R 3.',
  B4='5m bars. first 5m close beyond OR (OR5 = bar 09:30, OR10 = 09:30 and 09:35) = break. Then first pullback = one or more red bars (close<open for long) that hold above range high (low>range high else setup dead). Entry on first green bar after pullback at its close. Stop = min(pullback lows, entry bar low). Target 2R. Flat 10:30 (close of 10:25 bar). Min R 3. E1: exit on 5m close back below range high (mirror for short).',
  C2='at 15:00 (entry at close of 14:55 5m bar): if price > 09:30 open and > midpoint of 14:00-15:00 range, long (mirror short). Stop = 14:00-15:00 low (high for short). No target. Exit close of 15:50 bar (15:55).',
  C3='same as B4 with reference range = 15:00-15:15 (3 bars), break from 15:15, flat at close of 15:50 bar (15:55). Min R 3. E1 as B4.',
  D='5m bars, windows Asia 18:00-03:00, 09:30-10:30, 15:00-16:00 (state reset per window). Fractal f bars each side (strictly higher than neighbours), confirmed f bars later. Downtrend active when last two swing highs are lower and the lowest low since the earlier swing high is below the lowest low from window start to that swing high. Leg = last swing high L. Pullback reached when bar high >= legLow + 0.5*(L - legLow) with high < L (a bar high >= L kills the leg). Entry short at close of a bar after pullback reached whose close < prior bar low. Stop = L + 0.25. Min R 3. Target 2R or none (runner). Invalidation E1 = close above highest high from leg low to entry bar. Exit at window end close. first = one entry per leg; every = re-entry allowed on new pullback after exit; no overlapping trades (blocking uses stop/target/window exit). Longs are the mirror. Runner exits only on E1, stop or window end.'
 ),
 variants=V)
json.dump(spec,open(OUT+'spec.json','w'),indent=1)
print(len(V))
