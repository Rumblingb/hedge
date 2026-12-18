"""News tone from free RSS headlines, scored locally by Ollama (gemma3:12b). No paid APIs.

Output: algo/data/news_YYYYMMDD_HHMM.json (every headline with its score) and one row per run
appended to algo/data/news_tone.csv (average tone per asset). The CSV is the history we need
before news tone can be TESTED as a signal; until then it is context only.

Run: python3 -m algo.news
"""
from __future__ import annotations
import json, os, re, time, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
from algo.log import step

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data")
UK = ZoneInfo("Europe/London")
OLLAMA = "http://localhost:11434/api/generate"
MODEL = "gemma3:12b"
ASSETS = ["equities", "bonds", "oil", "gold", "crypto", "dollar"]

GN = "https://news.google.com/rss/search?hl=en-US&gl=US&ceid=US:en&q="
FEEDS = {
    "yahoo_top": "https://finance.yahoo.com/news/rssindex",
    "cnbc_markets": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069",
    "mw_top": "https://feeds.content.dowjones.io/public/rss/mw_topstories",
    "gn_stocks": GN + urllib.parse.quote("stock market when:1d"),
    "gn_bonds": GN + urllib.parse.quote("Treasury yields when:1d"),
    "gn_oil": GN + urllib.parse.quote("oil prices when:1d"),
    "gn_fed": GN + urllib.parse.quote("Federal Reserve when:1d"),
    "gn_crypto": GN + urllib.parse.quote("bitcoin when:1d"),
}


def fetch():
    items, seen = [], set()
    for name, url in FEEDS.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 EdgeDesk research"})
            root = ET.fromstring(urllib.request.urlopen(req, timeout=10).read())
            for it in root.iter("item"):
                t = (it.findtext("title") or "").strip()
                k = re.sub(r"\W+", " ", t.lower())[:80]
                if t and k not in seen:
                    seen.add(k); items.append({"feed": name, "title": t, "pub": it.findtext("pubDate")})
        except Exception as e:
            items.append({"feed": name, "error": str(e)[:100]})
    return items


MAX_HEADLINES = 120


def _ask(prompt, timeout=240, tries=2):
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "format": "json",
                       "keep_alive": "10m", "options": {"temperature": 0, "num_ctx": 4096}}).encode()
    last = None
    for _ in range(tries):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(OLLAMA, data=body), timeout=timeout).read())
            return r["response"]
        except Exception as e:
            last = e; time.sleep(5)
    raise last


def _rows(parsed):
    """Accept a list, or a dict holding a list, or a dict keyed by index."""
    if isinstance(parsed, list): return parsed
    if isinstance(parsed, dict):
        for v in parsed.values():
            if isinstance(v, list): return v
        if all(str(k).isdigit() for k in parsed):
            return [{"i": int(k), **(v if isinstance(v, dict) else {})} for k, v in parsed.items()]
        if {"asset", "score"} <= set(parsed): return [parsed]
    return []


def score(headlines, batch=12):
    out = []
    for i in range(0, len(headlines), batch):
        chunk = headlines[i:i + batch]
        lines = "\n".join(f"{j}. {h}" for j, h in enumerate(chunk))
        prompt = ("You are a markets analyst. For each numbered headline, pick the ONE asset it matters most for from "
                  f"{ASSETS} or 'none', and a price impact score: -2 very bearish, -1 bearish, 0 neutral, 1 bullish, 2 very bullish "
                  "for that asset. Reply ONLY with JSON of the form {\"items\": [{\"i\": 0, \"asset\": \"oil\", \"score\": -1}, ...]} "
                  "with one object per headline.\n\n" + lines)
        try:
            raw = _ask(prompt)
            got = 0
            for p in _rows(json.loads(raw)):
                j = int(p.get("i", p.get("index", -1)))
                if 0 <= j < len(chunk) and "score" in p:
                    out.append({"title": chunk[j], "asset": str(p.get("asset", "none")).lower(),
                                "score": max(-2.0, min(2.0, float(p["score"])))}); got += 1
            if got == 0: out.append({"error": "unparsed", "batch": i, "raw": raw[:200]})
        except Exception as e:
            out.append({"error": str(e)[:120], "batch": i})
    return out


def main():
    with step("news.run") as S:
        items = fetch()
        # newest first, capped so the local model finishes in a few minutes
        from email.utils import parsedate_to_datetime
        def _t(x):
            try: return parsedate_to_datetime(x.get("pub")).timestamp()
            except Exception: return 0
        good = sorted([x for x in items if "title" in x], key=_t, reverse=True)[:MAX_HEADLINES]
        heads = [x["title"] for x in good]
        S["fetched"] = sum(1 for x in items if "title" in x)
        # health check: if the local model cannot answer a tiny prompt in 120 s (memory pressure on the Mac),
        # skip scoring; the raw headlines are still saved and can be scored later.
        t0 = time.time()
        try:
            _ask("Reply with JSON {\"ok\": true}", timeout=120, tries=1); healthy = True
        except Exception as e:
            healthy = False; S["llm_unhealthy"] = str(e)[:80]
        scored = score(heads) if healthy else [{"error": "model unavailable, headlines saved unscored"}]
        S["llm_s"] = round(time.time() - t0, 1)
        now = datetime.now(UK)
        json.dump({"uk": f"{now:%Y-%m-%d %H:%M}", "items": items, "scored": scored},
                  open(os.path.join(DATA, f"news_{now:%Y%m%d_%H%M}.json"), "w"), indent=1)
        df = pd.DataFrame([x for x in scored if "score" in x])
        row = {"uk": f"{now:%Y-%m-%d %H:%M}", "headlines": len(heads)}
        for a in ASSETS:
            s = df[df.asset == a].score if len(df) else pd.Series(dtype=float)
            row[f"{a}_n"] = len(s); row[f"{a}_tone"] = round(s.mean(), 3) if len(s) else None
        p = os.path.join(DATA, "news_tone.csv")
        if len(df) >= 0.5 * len(heads):          # only keep runs where most headlines were scored
            pd.DataFrame([row]).to_csv(p, mode="a", header=not os.path.exists(p) or os.path.getsize(p) < 10, index=False)
        else:
            S["skipped_history_row"] = True
        S.update({"headlines": len(heads), "scored": len(df), "errors": sum(1 for x in items if "error" in x)})
    print(f"{len(heads)} headlines from {len(FEEDS)} feeds, scored {len(df)} in {S['llm_s']}s")
    print(pd.Series(row).to_string())
    if len(df):
        for a in ASSETS:
            d = df[df.asset == a].sort_values("score")
            if len(d): print(f"\n{a}: most bearish: {d.iloc[0].title[:90]} | most bullish: {d.iloc[-1].title[:90]}")


if __name__ == "__main__":
    main()
