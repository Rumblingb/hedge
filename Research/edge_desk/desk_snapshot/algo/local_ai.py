"""Local AI helpers for the blackbox. The only AI that runs on the Mac itself is Ollama, and only for news tone, which is context and never a signal or a size.

ollama_healthy() asks the local Ollama server (GET http://localhost:11434/api/tags, 2 second timeout) whether it answers. The news tone step runs only when it does.
Nothing here posts anything, talks to a broker, or leaves the machine except the RSS reads that algo/news.py already makes.
"""
from __future__ import annotations
import contextlib, io, json, urllib.request

OLLAMA_TAGS = "http://localhost:11434/api/tags"


def ollama_healthy(timeout: float = 2.0, opener=None) -> tuple:
    """(True, "n models") when the local server answers with a model list, else (False, why). opener is for tests."""
    try:
        r = (opener or urllib.request.urlopen)(OLLAMA_TAGS, timeout=timeout)
        d = json.loads(r.read()); n = len(d.get("models", []))
        return (n > 0, f"{n} model(s) installed" if n else "Ollama answers but has no model installed")
    except Exception as e: return False, f"Ollama did not answer ({type(e).__name__})"


def news_step(ctx=None, opener=None, run=None) -> str:
    """News tone only if Ollama passes its health check. Never raises: news tone is context, so a problem is reported in the summary and nothing else depends on it."""
    ok, why = ollama_healthy(opener=opener)
    if not ok: return f"skipped: {why}; news tone not scored today (context only)"
    try:
        from algo import news
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): (run or news.main)()
        return "news tone scored: " + (buf.getvalue().strip().splitlines() or ["done"])[0][:160]
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        return f"news tone failed ({type(e).__name__}: {str(e)[:100]}); context only, nothing depends on it"
