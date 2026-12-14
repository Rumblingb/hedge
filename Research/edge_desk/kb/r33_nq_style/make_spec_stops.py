import json, hashlib
OUT='/Users/brain/data/research/edge_desk_kb/r33_nq_style/'
setups=[
 dict(id='A2_k0.75',family='A2',params=dict(k=0.75)),
 dict(id='A3_k0.75_T2R',family='A3',params=dict(k=0.75,T=2),note='best k with a 2R target by mean; T1R variants excluded because +1R arm equals the target'),
 dict(id='B2_OR5',family='B2',params=dict(orm=5)),
 dict(id='B2_OR10',family='B2',params=dict(orm=10)),
 dict(id='B3_OR5',family='B3',params=dict(orm=5)),
 dict(id='B4_OR5',family='B4',params=dict(orm=5)),
 dict(id='B4_OR10',family='B4',params=dict(orm=10)),
 dict(id='C2',family='C2',params={}),
 dict(id='C3',family='C3',params={}),
 dict(id='D_f2_first_2R',family='D',params=dict(fractal=2,mode='first',tgt='2R')),
 dict(id='D_f3_first_2R',family='D',params=dict(fractal=3,mode='first',tgt='2R')),
]
vars_t=[('S0',None,None,'orig'),('BE1','BE',1.0,'orig'),('BE05','BE',0.5,'orig'),
 ('TR_R_T','TR_R',1.0,'orig'),('TR_R_N','TR_R',1.0,'none'),
 ('TR_SW_T','TR_SW',1.0,'orig'),('TR_SW_N','TR_SW',1.0,'none'),
 ('TR_BAR_T','TR_BAR',1.0,'orig'),('TR_BAR_N','TR_BAR',1.0,'none')]
spec=dict(version=1,
 note='Stop management study on the same entries as spec.json (E0 variants). Paired on identical trades. Entry bar close, R = original stop distance. Arm when the bar high (low for shorts) touches the arm level; new stop active from the NEXT bar. Stop vs target same bar: stop first. Costs as spec.json: 0.25 slip + 0.305 comm per side, plus 0.25 on any stop exit (initial, breakeven or trailing). Gap fills at open if worse.',
 costs=dict(slip=0.25,comm=0.305,stop_extra=0.25),
 setups=setups,
 variants=[dict(id=a,kind=b,arm_R=c,target=d) for a,b,c,d in vars_t],
 variant_notes=dict(BE='stop moves to entry price once armed',TR_R='after +1R stop = best price - 1R, only tightens',
   TR_SW='after +1R stop = latest confirmed 5m fractal(2,2) swing low minus 0.25 (shorts: swing high plus 0.25), swings must be after entry, only tightens',
   TR_BAR='after +1R stop = low of last completed 5m bar (shorts: high), only tightens; 5m bars must start after entry',
   T='original target kept',N='no target, runs to stop or window end',
   no_target_setups='C2 has no original target so _T and _N are identical and only _T is reported'),
 N2=dict(desc='noise area breakout, 14 day average abs move by minute, upper=max(open,pc)*(1+s), lower=min(open,pc)*(1-s), checks every 30 min 10:00 to 15:30 ET, exit at check if back inside band or across VWAP, flat 15:55',
   baseline='S0 = 0.5 band width stop checked on 1m closes, exit next open with 1 extra tick (as noise_stop05 H2)',
   R='0.5 band width (band width = s at entry check * session open)',
   variants=['S0','BE1','BE05','TR_R','TR_SW','TR_BAR'],
   arm='close based (stop is close based) +arm*R from entry fill',
   pairing='per session pnl (re-entries after stops differ between variants), clustered by week',
   impl='re-implemented line for line from noise_stop05.simulate (read only, not imported, because import pulls the algo package); S0 checked against the published H2 logic',
   roll_skip='sessions in the 8 calendar days up to the third Friday of Mar/Jun/Sep/Dec, plus dates in BAD from core'),
 stats=dict(t='clustered by Monday week, normal p, Holm across all non S0 variants of all setups including N2',splits='design to 2021-12-31, holdout 2022-01-01+, last2y from 2024-12-10',
   shaken_out='of breakeven stop exits, share where S0 hits its original target (2R if none)'))
s=json.dumps(spec,indent=1,sort_keys=True)
open(OUT+'spec_stops.json','w').write(s)
print(hashlib.sha256(s.encode()).hexdigest())
