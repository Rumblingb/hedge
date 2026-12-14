"""Score the Jev replay. Uses the desk's own evaluate() for the headline numbers, then adds stricter checks:
base rate baseline (not just one third each), day clustered bootstrap, split at the model release date, by instrument,
the gated baseline signal with a day clustered t, and a look ahead guard (NQ and ES at the same minute are one bet, not two)."""
import sys, json, math
import numpy as np, pandas as pd
from datetime import datetime, timezone
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/jev")
import run_replay as R
J = R.J; UTC = timezone.utc
B = {i: R.bars(i) for i in ("NQ", "ES")}
ds = J.load_decisions(); cls = ["up", "down", "neutral"]; rows = []
lat = [json.loads(l).get("latency_ms") for l in open(f"{R.HERE}/decisions.jsonl")]
held = sum(1 for l in open(f"{R.HERE}/decisions.jsonl") if json.loads(l).get("hold"))
for d in ds:
    s = d["state"]; ts = datetime.strptime(s["t"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC); fwd = J.outcome_bp(B[d["inst"]], ts)
    if fwd is None or not s.get("atr_bp"): continue
    risk = s["atr_bp"] * math.sqrt(12); thr = 0.25 * risk; y = "up" if fwd > thr else ("down" if fwd < -thr else "neutral")
    a = d["answers"]; p = a["direction_60m"]["probs"]; r30 = s.get("r30") or 0.0; side = "up" if r30 > 0 else ("down" if r30 < 0 else None)
    rows.append({"day": s["t"][:10], "t": s["t"], "inst": d["inst"], "y": y, "fwdR": fwd / risk, **{f"p_{c}": p.get(c, 0.0) for c in cls},
                 "cont": a["continuation_quality"]["p"], "exh": a["exhaustion"]["p"], "sq": a["setup_quality"]["score"], "regime": a["regime"]["label"],
                 "side": side, "momR": (1 if side == "up" else -1) * fwd / risk if side else np.nan, "p_side": p.get(side, np.nan) if side else np.nan,
                 "cont_y": float(fwd * r30 > 0) if side else np.nan})
df = pd.DataFrame(rows); df["post"] = df["day"] > "2026-09-10"; df.to_csv(f"{R.HERE}/joined.csv", index=False)
rng = np.random.default_rng(7)

def brier(x, P=None):
    P = x[[f"p_{c}" for c in cls]].values if P is None else P; Y = np.stack([(x["y"] == c).values.astype(float) for c in cls], 1)
    return ((P - Y) ** 2).sum(1)

def boot_mean(x, col, n=4000):
    """Day clustered bootstrap of a mean: returns mean, 2.5%, 97.5%."""
    g = x.groupby("day")[col].agg(["sum", "count"]); idx = rng.integers(0, len(g), (n, len(g))); m = g["sum"].values[idx].sum(1) / g["count"].values[idx].sum(1)
    return x[col].mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)

def section(x, name, base):
    out = [f"### {name}: {len(x)} answers over {x['day'].nunique()} days", ""]
    x = x.copy(); x["b_model"] = brier(x); x["b_third"] = brier(x, np.full((len(x), 3), 1 / 3)); x["b_base"] = brier(x, np.tile(base, (len(x), 1)))
    x["d_base"] = x["b_model"] - x["b_base"]; x["d_third"] = x["b_model"] - x["b_third"]
    m, lo, hi = boot_mean(x, "d_base"); m3, lo3, hi3 = boot_mean(x, "d_third")
    top = x[[f"p_{c}" for c in cls]].values.argmax(1); x["hit"] = (np.array(cls)[top] == x["y"].values).astype(float); x["conf"] = x[[f"p_{c}" for c in cls]].values.max(1)
    out += [f"* Realised: {dict(x['y'].value_counts())}. Always saying the most common class is right {x['y'].value_counts(normalize=True).max()*100:.1f}% of the time.",
            f"* Jev's top answer is right {x['hit'].mean()*100:.1f}% of the time, with mean stated confidence {x['conf'].mean()*100:.1f}%.",
            f"* Brier: Jev {x['b_model'].mean():.3f}, one third each {x['b_third'].mean():.3f}, base rates {x['b_base'].mean():.3f} (lower is better).",
            f"* Jev minus base rates: {m:+.3f} (95% range {lo:+.3f} to {hi:+.3f}, days resampled). Negative would mean Jev adds information.",
            f"* Jev minus one third each: {m3:+.3f} (95% range {lo3:+.3f} to {hi3:+.3f}).", "", "| stated confidence | n | hit rate |", "|---|---|---|"]
    for lo_, hi_ in ((0, .4), (.4, .5), (.5, .6), (.6, .7), (.7, .8), (.8, .9), (.9, 1.01)):
        k = x[(x["conf"] >= lo_) & (x["conf"] < hi_)]
        if len(k): out.append(f"| {lo_:.1f} to {min(hi_,1):.1f} | {len(k)} | {k['hit'].mean()*100:.0f}% |")
    s = x.dropna(subset=["momR"]).copy()
    def tday(v):
        g = v.groupby("day")["momR"].sum(); return (g.mean() / (g.std(ddof=1) / math.sqrt(len(g)))) if len(g) > 2 and g.std() > 0 else float("nan")
    gate = s[(s["sq"] >= J.MIN_SETUP_SCORE) & (s["p_side"] > J.MIN_CONF)]; rest = s.drop(gate.index)
    veto = s[s["exh"] >= J.MAX_EXHAUSTION]; hi_c = s[s["cont"] >= 0.6]; lo_c = s[s["cont"] <= 0.4]
    out += ["", "Baseline signal: follow the last 30 minutes for the next 60. One R is a normal hourly move. No costs taken off.", "",
            "| group | n | average R | win rate | t (days as units) |", "|---|---|---|---|---|"]
    for nm, v in (("all signals", s), ("Jev gate passes", gate), ("Jev gate fails", rest), ("continuation 0.6 or more", hi_c), ("continuation 0.4 or less", lo_c), ("exhaustion 0.75 or more", veto)):
        out.append(f"| {nm} | {len(v)} | {v['momR'].mean():+.3f} | {(v['momR']>0).mean()*100:.0f}% | {tday(v):+.2f} |" if len(v) else f"| {nm} | 0 | n/a | n/a | n/a |")
    c = s.dropna(subset=["cont_y"]); out += ["", f"* Continuation question Brier {((c['cont']-c['cont_y'])**2).mean():.3f} (0.250 is a coin flip). Correlation of the answer with the outcome {np.corrcoef(c['cont'], c['cont_y'])[0,1]:+.3f}.",
            f"* Directional score (chance of up minus chance of down) against the realised move in R: correlation {np.corrcoef(x['p_up']-x['p_down'], x['fwdR'])[0,1]:+.3f}.",
            f"* How often Jev simply agrees with the last 30 minutes: {((s['p_side'] > 0.5)).mean()*100:.0f}% of signals."]
    return out

pre, post = df[~df["post"]], df[df["post"]]
base_all = np.array([(df["y"] == c).mean() for c in cls]); base_pre = np.array([(pre["y"] == c).mean() for c in cls]) if len(pre) else base_all
L = [f"# Jev replay, NQ and ES, {df['day'].min()} to {df['day'].max()}", "",
     f"Shadow and read only. {len(lat)} calls, {held} held (late or failed), {len(df)} joined to a 60 minute outcome. Median latency {np.nanmedian([x for x in lat if x]):.0f} ms, 95th percentile {np.nanpercentile([x for x in lat if x],95):.0f} ms.",
     f"Model reported: {sorted({str(d.get('model_reported')) for d in ds})}. Battery sha256 {J.battery_hash()[:16]}.", ""]
L += section(df, "Whole window", base_all) + [""]
if len(post) and len(pre):
    L += section(pre, "Before the model release (to 10 Sep): the model could have seen these dates", base_pre) + [""]
    L += section(post, "After the model release (from 11 Sep): the cleaner test, base rates taken from the earlier window", base_pre) + [""]
for i in ("NQ", "ES"): L += section(df[df["inst"] == i], f"{i} only", base_all) + [""]
L += ["## Regime answers", "", "| regime | n | average size of next hour move in R | follow the last 30 minutes, average R |", "|---|---|---|---|"]
for r, v in df.groupby("regime"): L.append(f"| {r} | {len(v)} | {v['fwdR'].abs().mean():.2f} | {v['momR'].mean():+.3f} |")
open(f"{R.HERE}/REPORT_numbers.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
