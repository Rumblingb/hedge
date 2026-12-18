# Situation room (built 17 Oct 2026)

An agent system that explains the market each weekday. Context only: it never sizes, signals an order, or touches a broker.

* **Collectors (plain code):** markets (Yahoo), news (CNBC, MarketWatch, Investing.com, Fed and CoinDesk feeds plus local
  SearXNG search, filtered to finance), positioning (CFTC weekly: hedge funds and asset managers in Nasdaq, S&P, 10 year
  notes, VIX; managed money and producers in oil and gold), crypto "whales" (Binance futures funding, open interest, top
  trader against crowd long/short), prediction markets (Polymarket Fed odds), desk insider feed.
* **Analysts (free open weight models):** news analyst and positioning analyst on NVIDIA's hosted Nemotron 3 Super 120B
  (thinking off), Hermes as a web researcher (Hermes CLI with the same free model, run per call; Hermes's own default
  model, Solar Pro 4 free, has expired and was left untouched), and a skeptic that writes the report and lists where the
  others overreach. Fallbacks: DeepSeek V4.1 Flash, Kimi K2.6, then local Ollama Gemma 3 12B.
* **Output:** vault Shared-Brain/Agent-Claude/live/situation-YYYY-MM-DD-HHMM.md; every structured tag in tags.jsonl with a
  timestamp, so the tags can later be tested against what markets did. Until that test passes, the tags are not signals.
* **Schedule:** com.rajiv.edgedesk.situation, weekdays 13:15 and 21:45 UK, about 5 minutes a run.
  Stop: launchctl bootout gui/$(id -u)/com.rajiv.edgedesk.situation. Run by hand: python3 run.py
* Files: collect.py, llm.py, run.py.
