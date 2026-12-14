"""Free open-weight models only. NVIDIA's hosted open models first, local Ollama last. Keys from the environment, never printed."""
import os, json, re, time, urllib.request
NIM = os.environ.get("NVIDIA_NIM_BASE_URL") or "https://integrate.api.nvidia.com/v1"
CHAIN = ["nvidia/nemotron-3-super-120b-a12b", "deepseek-ai/deepseek-v4.1-flash", "moonshotai/kimi-k2.6"]
def _post(url, body, headers, timeout):
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **headers}, method="POST")
    with urllib.request.urlopen(r, timeout=timeout) as x: return json.loads(x.read())
def ask(system, user, models=None, max_tokens=4000, timeout=180):
    """Returns (text, model_used). Tries each model in turn, then Ollama gemma3:12b."""
    key = os.environ.get("NVIDIA_API_KEY") or os.environ.get("NVIDIA_NIM_API_KEY"); errs = []
    for m in (models or CHAIN):
        if not key: break
        try:
            body = {"model": m, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "temperature": 0.2, "max_tokens": max_tokens}
            if "nemotron" in m: body["chat_template_kwargs"] = {"enable_thinking": False}     # reasoning models otherwise spend the whole budget thinking and return no answer
            d = _post(NIM + "/chat/completions", body, {"Authorization": "Bearer " + key}, timeout)
            msg = (d.get("choices") or [{}])[0].get("message", {}); t = msg.get("content") or msg.get("reasoning_content")
            if t: return t, m
            errs.append(f"{m}: empty")
        except Exception as e: errs.append(f"{m}: {type(e).__name__}")
    try:
        d = _post("http://127.0.0.1:11434/api/chat", {"model": "gemma3:12b", "stream": False, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "options": {"temperature": 0.2}}, {}, 300)
        return d["message"]["content"], "ollama/gemma3:12b"
    except Exception as e: errs.append(f"ollama: {type(e).__name__}")
    raise RuntimeError("all models failed: " + "; ".join(errs))
def ask_json(system, user, **kw):
    t, m = ask(system + "\nAnswer with ONE JSON object only. No prose outside it.", user, **kw)
    t = re.sub(r"<think>[\s\S]*?</think>", "", t); s, e = t.find("{"), t.rfind("}")
    try: return json.loads(t[s:e + 1]), m
    except Exception: return {"parse_error": True, "raw": t[:2000]}, m
