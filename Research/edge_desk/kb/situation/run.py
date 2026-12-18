"""Situation room: collectors (code) -> three analysts on free open-weight models (news, positioning, Hermes web researcher)
-> a skeptic that writes one situation report. Context only: it never sizes, signals an order, or touches a broker.
Every structured tag is logged with a timestamp so it can be tested later against what markets did.
Run: python3 run.py   (scheduled weekdays 13:15 and 21:45 UK by com.rajiv.edgedesk.situation)"""
import os, sys, json, time, subprocess, warnings; warnings.filterwarnings("ignore")
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import collect as C, llm as L
UK = ZoneInfo("Europe/London"); OUTD = "/Users/brain/memorybrain/Shared-Brain/Agent-Claude/live"; LOG = os.path.join(HERE, "tags.jsonl")
RULES = "You are a research analyst for a small trading desk. You explain the situation; you never recommend trades, sizes, entries or orders. Use only the data given. If the data does not support a claim, say unknown. Be plain and short."
def news_analyst(news):
    lines = "\n".join(f"{x['id']} [{x['source']}] {x['title']} :: {x.get('snippet','')[:160]}" for x in news)
    return L.ask_json(RULES, "Headlines from the last day and a half:\n" + lines + """
Return: {"dominant_narrative": str, "themes": [{"theme": str, "assets": [str], "direction": "up"|"down"|"mixed", "strength_0_to_1": float, "is_new_this_week": bool, "headline_ids": [str]}],
"scheduled_events_next_5_days": [{"date": str, "event": str, "headline_ids": [str]}], "surprises": [str], "what_would_change_the_story": [str]}""")
def positioning_analyst(cot, crypto, pm, ins):
    return L.ask_json(RULES, "CFTC positioning (latest week). rank_3y_pct: 100 means the MOST LONG (or least short) net reading of the last 3 years, 0 the MOST SHORT. Use the *_reading text, do not reinterpret the rank:\n" + json.dumps(cot) +
        "\n\nCrypto futures (Binance): " + json.dumps(crypto) + "\n\nPrediction markets (Polymarket odds): " + json.dumps(pm) + "\n\nCorporate insider feed (desk file, may be stale):\n" + ins[:1500] + """
Return: {"crowded_positions": [{"market": str, "who": str, "side": "long"|"short", "how_extreme": "normal"|"stretched"|"extreme", "evidence": str}],
"crypto_whales": {"summary": str, "funding": str, "top_traders_vs_crowd": str}, "prediction_markets": str, "squeeze_risks": [str], "positioning_summary": str}""")
def hermes_researcher(timeout=200):
    q = ("You are a market researcher. Use web search. In at most 8 short bullet points: the dominant market narrative today, "
         "the three most important catalysts in the next five trading days with their dates, and one risk most people are missing. Cite a link for each point. Do not recommend trades.")
    t0 = time.time()
    try:
        p = subprocess.run(["hermes", "chat", "-q", q, "-Q", "--max-turns", "10", "--run-budget", str(timeout - 20), "--provider", "nvidia", "-m", "nvidia/nemotron-3-super-120b-a12b"], capture_output=True, text=True, timeout=timeout)
        out = "\n".join(l for l in p.stdout.splitlines() if not l.startswith(("session_id:", "Warning:"))).strip()
        return out or ("Hermes returned nothing: " + p.stderr[-300:]), round(time.time() - t0)
    except Exception as e: return f"Hermes failed: {type(e).__name__}", round(time.time() - t0)
def skeptic(mk, news_out, pos_out, hermes_txt, sims):
    return L.ask_json(RULES + " You are also the skeptic: point out where the analysts overreach or disagree.",
        "Markets: " + json.dumps(mk) + "\n\nNews analyst: " + json.dumps(news_out)[:5000] + "\n\nPositioning analyst: " + json.dumps(pos_out)[:4000] + "\n\nHermes web researcher:\n" + hermes_txt[:3500] +
        "\n\nHow the desk's rules did historically in today's conditions (context only):\n" + sims[:2500] + """
Return: {"situation_in_three_sentences": str, "regime": "calm"|"nervous"|"stressed"|"panic", "drivers": [str], "positioning_read": str, "key_dates": [str],
"where_analysts_disagree_or_overreach": [str], "what_to_watch": [str], "relevance_to_our_rules": str, "confidence_0_to_1": float}""", models=["deepseek-ai/deepseek-v4.1-flash", "moonshotai/kimi-k2.6", "nvidia/nemotron-3-super-120b-a12b"])
def main():
    now = datetime.now(UK); t0 = time.time(); stamp = now.strftime("%Y-%m-%d %H:%M")
    mk = C.markets(); nw = C.all_news(); ct = C.cot(); cr = C.crypto(); pm = C.prediction_markets(); ins = C.insiders()
    try: sims = open("/Users/brain/data/research/edge_desk_kb/conditions/regime_sims.csv").read()
    except Exception: sims = ""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex:                                   # the three analysts work at the same time; the skeptic waits for all three
        fn, fp, fh = ex.submit(news_analyst, nw), ex.submit(positioning_analyst, ct, cr, pm, ins), ex.submit(hermes_researcher)
        (na, m1), (pa, m2), (ht, hs) = fn.result(), fp.result(), fh.result()
    sk, m3 = skeptic(mk, na, pa, ht, sims)
    rec = {"ts_uk": stamp, "models": {"news": m1, "positioning": m2, "hermes": "nvidia/nemotron-3-super-120b-a12b via hermes", "skeptic": m3}, "markets": mk, "news_ids": {x["id"]: x["title"] for x in nw},
           "news_analyst": na, "positioning_analyst": pa, "positioning_raw": {"cot": ct, "crypto": cr, "prediction_markets": pm}, "hermes": ht, "skeptic": sk}
    open(LOG, "a").write(json.dumps(rec, default=str) + "\n")
    def bl(xs): return "\n".join(f"* {x}" for x in (xs or [])) or "* none"
    R = [f"# Situation room, {now.strftime('%a %d %b %Y %H:%M')} UK", "", "Context only. Built by free open weight models through code you can read. It never sizes or places a trade.", "",
         f"**Regime:** {sk.get('regime','?')}  ·  **Confidence:** {sk.get('confidence_0_to_1','?')}  ·  Models: news {m1}, positioning {m2}, Hermes (Nemotron), skeptic {m3}  ·  {round(time.time()-t0)}s", "",
         "## The situation", "", sk.get("situation_in_three_sentences", str(sk)[:600]), "", "## Drivers", "", bl(sk.get("drivers")), "", "## Positioning (who is crowded)", "", sk.get("positioning_read", ""), ""]
    for c in (pa.get("crowded_positions") or [])[:8]: R.append(f"* {c.get('market')}: {c.get('who')} {c.get('side')}, {c.get('how_extreme')} ({c.get('evidence')})")
    cw = pa.get("crypto_whales") or {}; R += ["", f"Crypto: {cw.get('summary','')} {cw.get('funding','')} {cw.get('top_traders_vs_crowd','')}", f"Prediction markets: {pa.get('prediction_markets','')}", "",
          "## News themes", ""]
    for th in (na.get("themes") or [])[:8]: R.append(f"* **{th.get('theme')}** ({', '.join(th.get('assets') or [])}; {th.get('direction')}, strength {th.get('strength_0_to_1')}) [{', '.join(th.get('headline_ids') or [])}]")
    R += ["", "## Key dates", "", bl(sk.get("key_dates")), "", "## Where the analysts disagree or overreach", "", bl(sk.get("where_analysts_disagree_or_overreach")), "", "## What to watch", "", bl(sk.get("what_to_watch")), "",
          "## Relevance to our rules", "", sk.get("relevance_to_our_rules", ""), "", "## Hermes web researcher", "", ht, "", "## Headlines used", ""] + [f"* {x['id']} {x['source']}: [{x['title']}]({x['url']})" for x in nw[:40]]
    os.makedirs(OUTD, exist_ok=True); p = os.path.join(OUTD, f"situation-{now.strftime('%Y-%m-%d-%H%M')}.md"); open(p, "w").write("\n".join(R) + "\n"); print(p, round(time.time() - t0), "s")
if __name__ == "__main__": main()
