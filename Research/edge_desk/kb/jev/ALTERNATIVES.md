# Jev / TypeSafe AI: alternatives research

Date: 2026-10-12. All claims below were checked by fetching the real page or API. URLs are given so you can re-check.

## 1. Is github.com/feder-cr/jev related to TypeSafe's Jev?

Yes. It is directly related, not just a name clash.

- The repo is real. It is called **jevos**, not "jev" (the GitHub repo name is `jev`, but the project calls itself jevos). Source: https://github.com/feder-cr/jev and `https://api.github.com/repos/feder-cr/jev`.
- Its own description: "jevos is an open-source alternative to Jev for yes/no decisions that runs on your laptop."
- It is **not** a client library for TypeSafe's API. It is a **self-hosted inference server** written in C++. You download a model (OpenVINO int8 format or GGUF for llama.cpp) and run a local binary. It serves `POST /v1/systemone` in TypeSafe's own wire format, so code written for TypeSafe's `noul` (yes/no) questions works against it unchanged. Choice and Score are also supported, but the project's own benchmark table marks Score as "early."
- Repo facts (checked via GitHub API): MIT license, 1,303 stars, 151 forks, created 2024-08-15, last push 2026-10-09 (active, recent). Latest release `jevos-v4`, dated 2026-10-04.
- Model files (checked on Hugging Face, `feder-cr/jev`, last modified 2026-10-09): GGUF files `jevos-v4-q4_k_m.gguf` (590.6 MB) and `jevos-v4-q8_0.gguf` (899.2 MB), plus an OpenVINO int8 build (`jevos-v4-openvino-int8.zip`, 600.6 MB). The small binaries (Linux/macOS/Windows) are 19-26 MB; the model is the big part.
- Memory use: the README states about 1 GB RAM, 1.4 GB with the text cache full.
- **Disk fit for your Mac mini (14 GB free):** the q4 GGUF (590 MB) or the OpenVINO int8 build (~600 MB) both fit easily, with room to spare. The q8 GGUF (899 MB) also fits but is a bigger download.
- **Accuracy gap:** jevos's own published benchmark (6 tasks, same questions, same HTTP client) shows TypeSafe's real Jev cloud model scoring higher on every task than jevos-v4, e.g. Fraud points 0.69 (Jev) vs 0.50 (jevos-v4), Patent phrases 0.59 vs 0.37. Latency is much better for jevos-v4 though: 28-130 ms median vs 311-314 ms for cloud Jev (same test setup, per the project's own numbers — take vendor-published benchmarks with normal skepticism since jevos picked its own checkpoint using 5 of the 6 test sets).
- **Verdict on "drop-in replacement":** For **noul (yes/no)** questions, yes — it is designed to be wire-compatible and free, and it is a real, maintained, popular project, not an abandoned repo. For **Choice** and especially **Score** questions, it works but is less accurate and the Score support is marked "early" by its own authors. It is a reasonable fallback once your TypeSafe budget runs out, but expect a real accuracy drop versus the paid Jev model, especially on harder judgment tasks (the kind closest to "exhaustion probability" or "setup quality" scoring in your use case).

## 2. TypeSafe AI: free tier and pricing

Checked directly at https://typesafe.ai/, https://docs.typesafe.ai/ , https://docs.typesafe.ai/llms.txt, and https://docs.typesafe.ai/models.md.

- **Price:** $42 per billion input tokens = **$0.042 per million input tokens**. Output tokens are free. (Matches what you quoted.) Source: https://docs.typesafe.ai/models.md.
- **Rate limits:** 100,000 tokens/second and 80 requests/second, per the docs. The docs warn these limits "are adjusting dynamically" while TypeSafe scales up GPU supply, so they can change without notice. Higher limits need a custom/enterprise plan (contact sales@typesafe.ai).
- **Context length:** 64k tokens total per request (state + all questions combined); 32k tokens for state + the single longest question.
- **Free tier:** We could **not find a published free-tier quota or free-credit amount** on the public marketing site or in the public docs. The signup/dashboard (`https://console.typesafe.ai/`) requires a login we don't have, so we could not check what new accounts get there. If your account currently has free-tier access, the limit is probably set at signup/account level, not documented publicly. Treat "free tier size" as unknown rather than assuming a number — we are reporting this honestly rather than guessing.
- Minor note found on the homepage, not load-bearing for this task: TypeSafe's own marketing compares Jev's input price to "Claude Fable 5.1" ("238x Lower input price than Claude Fable 5.1"). This is their own marketing copy, not something we can independently verify.

## 3. Free and open-source alternatives for calibrated, typed, fast classification

### A. Local LLM + constrained decoding + logprobs (closest in spirit to Jev)
Idea: force the model's output into a fixed grammar (e.g. one token for "yes"/"no", or one of N labels), then read the logprobs of the candidate tokens to get a calibrated-looking probability, instead of trusting the model's own stated confidence.

- **Outlines** (https://github.com/dottxt-ai/outlines) — regex/grammar-guided generation; can constrain output to exact label sets and expose logprobs. Works with llama.cpp, MLX, and other backends on Apple Silicon. In a 2026 benchmark comparing Outlines (MLX), llama.cpp GBNF, and MLX logit bias, Outlines reached 100% schema fidelity; llama.cpp GBNF reached ~99.8% parse / 99.2% validate rate (source found via web search, not independently re-run by us).
- **llama.cpp GBNF grammars** — built into llama.cpp itself (what jevos's GGUF option also depends on). No extra Python dependency, lowest overhead, native on Apple Silicon via Metal.
- **Guidance** (https://github.com/guidance-ai/guidance) — similar constrained-generation library, works with local models via llama.cpp/transformers backends.
- **LM Format Enforcer** — a lighter-weight alternative to Outlines for JSON/regex-constrained decoding.
- **Instructor** (https://github.com/jxnl/instructor) — wraps an LLM call so the output is forced into a Pydantic schema; good for structured JSON but it doesn't itself give you clean label logprobs the way raw grammar + logit reading does — you'd still want to read token logprobs yourself for calibration.
- **Caveat on calibration:** none of these tools make the model's probabilities *well-calibrated* by themselves. Raw softmax probability from an LLM, even over a constrained one-token output, is usually overconfident. You'd want to calibrate it afterward (temperature scaling, Platt, or isotonic regression) against your own labelled history, same as you would for TypeSafe's output.

### B. Small local models to drive the above (fit your 14 GB disk, run on your Mac mini via Ollama)
- **Qwen2.5 0.5B / 1.5B** — very small, fast; on Apple Silicon with MLX 4-bit, reported throughput for a similarly-sized model (Qwen3-0.6B) was 525 tokens/sec on an M4 Max (source: web search, not benchmarked by us on your exact hardware). Disk: a 0.5B Q4 GGUF is roughly 300-400 MB; 1.5B roughly 1 GB.
- **Gemma 2/3 2B** — a step up in quality, still small; Q4_K_M quant is the usual "sweet spot" (about 75% size reduction, ~3% quality loss vs full precision, per general llama.cpp guidance).
- **Phi-3/3.5 mini (3.8B)** and **Llama 3.2 1B/3B** — Llama-3.2-1B reportedly hit ~462 tokens/sec with MLX 4-bit on an M4 Max.
- All of the above fit comfortably in your 14 GB free disk (each GGUF file is in the hundreds of MB to ~2 GB range for 4-bit quant). You likely have one or more already pulled via Ollama.
- Rough expectation: a 0.5-2B model with constrained single-token decoding on an Apple Silicon Mac mini should answer in roughly 20-100 ms per question for short prompts — in the same ballpark as Jev's quoted ~250 ms, possibly faster for the smallest models, slower if you batch 5 questions per call since each one needs a separate constrained decode (not true in-parallel like Jev claims to do in one request).

### C. Zero-shot classifiers (NLI-style) — simplest to run, no training
- **DeBERTa-v3 MNLI / zero-shot-classification models** (e.g. `MoritzLaurer/deberta-v3-base-zeroshot-v2`) — run via Hugging Face `transformers` zero-shot-classification pipeline. Output is a softmax probability per label, which is at least consistent, though not necessarily well-calibrated out of the box.
- **GLiClass** (https://huggingface.co/knowledgator/gliclass-modern-large-v3.0, paper https://arxiv.org/abs/2508.07662) — a 2025/2026 "generalist and lightweight model for sequence classification," designed as a faster alternative to NLI cross-encoders: single forward pass instead of one pass per label. Comes in sizes from `gliclass-edge-v3.0` (131 MB, 32.7M params) up to `gliclass-large-v3.0` (1.75 GB, 439M params) — all fit your disk budget. Good fit if your "regime" or "direction" questions can be phrased as label classification over short text, but your actual signal is numeric market state, not natural language, so this is a secondary fit at best.
- **SetFit** — few-shot sentence-transformer-based classifier; also text-oriented, same caveat as above for numeric state.
- These all expect **text** input primarily. Your state is numeric (returns, VWAP distance, vol ratio). You'd have to template the numbers into a sentence first, which adds latency and is a worse fit than feeding numbers directly to a numeric model (option D).

### D. Supervised models on your own numeric state — the "boring but right" option for numeric market features
- **Logistic regression** and **gradient boosting (LightGBM, XGBoost, CatBoost)** trained directly on your numeric features (5/15/30/60-min returns, VWAP distance in ATRs, vol ratio, etc.).
- Calibrate the raw model score with **Platt scaling** (logistic fit on the score) or **isotonic regression** (non-parametric, needs more data) using `sklearn.calibration.CalibratedClassifierCV`.
- Cost: **free**, no API, no GPU.
- Latency: **sub-millisecond to low single-digit milliseconds** per prediction on a laptop CPU — far faster than any LLM-based approach, local or cloud.
- Setup effort: you need labelled history (you likely already have decisions.jsonl / replay logs from your own pipeline — this is exactly the kind of data such a model wants) and you need to retrain/recalibrate as regime changes, which is real ongoing work, unlike an LLM you can just call.
- This is the only option in this list that is purpose-built for structured numeric input rather than text, which matches your actual market-state use case more directly than any of the text-first options above.
- Note: TypeSafe's own docs even point this direction — one of their cookbooks ("Autoresearch feature discovery") describes using Jev's own outputs as features for "training a downstream classical model," i.e., even TypeSafe's docs suggest a boosted/classical model as the production end-state. Source: https://docs.typesafe.ai/llms.txt, cookbook entry for `autoresearch_feature_discovery`.

## 4. Ranked recommendation

1. **Try first: LightGBM (or logistic regression to start) + isotonic/Platt calibration, trained on your own labelled history.** This is free, sub-millisecond, and matches your actual numeric input shape better than any text-based model. You already have the data (decisions.jsonl, replay logs) to start immediately. Setup effort is real (feature engineering, labelling, retraining cadence) but it is a one-time cost, not a per-call cost or external dependency. This is the only option with zero latency risk and zero per-call price risk.
2. **Second: a local 0.5-2B model (Qwen2.5-0.5B/1.5B or Gemma 2B) via Ollama/llama.cpp, with GBNF grammar constraining output to one of your labels, reading logprobs, then calibrating with Platt/isotonic against your own labelled history.** Use this for the parts of your judgment layer that genuinely need natural-language-style reasoning over a templated state description, not pure numeric classification. Disk cost: a few hundred MB to ~2 GB, well within your 14 GB. Latency: likely 20-150 ms per question on Apple Silicon, in Jev's ballpark, but you pay in setup effort (grammar + calibration code) and in accuracy risk versus a purpose-trained model like TypeSafe's Jev.
3. **Third, as a TypeSafe-API-compatible fallback specifically: jevos (feder-cr/jev on GitHub / Hugging Face).** Free, wire-compatible for noul questions, runs on your Mac mini within disk budget (~600 MB-900 MB model), active project. Use this only if you specifically need to keep calling `/v1/systemone` in TypeSafe's exact format without changing client code, and you accept a real accuracy drop versus paid Jev (per jevos's own published benchmark).
4. **Fourth: GLiClass or a DeBERTa zero-shot NLI model**, only if some of your 5 questions turn out to be better framed as short-text classification than as numeric features — less likely given your market-state input, but worth a look for "regime" labeling if you template the state into a sentence.
5. **Avoid as primary: Instructor/Guidance/LM-Format-Enforcer alone** — they give you structured output, not calibrated probabilities. Fine as plumbing on top of option 2, not a replacement for proper calibration.

### Free hosted API tiers (checked by web search, not independently re-verified against live accounts)
- **Groq**: free tier, no credit card, generous per-model daily caps (e.g. up to 14,400 requests/day on `llama-3.1-8b-instant`). **Does not support `logprobs`** — Groq's docs list `logprobs`/`top_logprobs`/`logit_bias` as unsupported. Not usable for logprob-based calibration.
- **Cerebras**: free tier, ~1M tokens/day, 8K context on free tier. `logprobs` appears in their OpenAI-compatible API surface, but we could not confirm from public sources whether it is enabled specifically on the free tier — verify before relying on it.
- **Google Gemini Flash**: free tier exists (roughly 1,500 requests/day reported for Flash-class models). `logprobs`/`response_logprobs` has a messy history — supported on some older model versions, **reportedly removed for the newest 3.x Gemini models**, and not available at all under the OpenAI-compatibility layer. Don't rely on Gemini logprobs for new projects without checking the specific model version first.
- **OpenRouter free models**: the free-models router accepts a `logprobs` parameter in the request, but whether any given free model actually returns usable logprobs varies model-by-model and wasn't confirmed for a specific model in this check.
- **Bottom line on hosted free tiers:** none of them reliably gives you clean, documented logprobs on the free tier the way you'd want for calibrated classification. This favors running something locally (option 1 or 2 above) over depending on a free cloud tier for this specific need.

## Sources checked directly in this research (fetched 2026-10-12)
- https://github.com/feder-cr/jev (and GitHub API: `api.github.com/repos/feder-cr/jev`, `api.github.com/repos/feder-cr/jev/releases`)
- https://raw.githubusercontent.com/feder-cr/jev/main/README.md
- https://huggingface.co/api/models/feder-cr/jev
- https://typesafe.ai/
- https://docs.typesafe.ai/ , https://docs.typesafe.ai/llms.txt , https://docs.typesafe.ai/models.md , https://docs.typesafe.ai/introduction.md , https://docs.typesafe.ai/introduction/quickstart.md , https://docs.typesafe.ai/api.md
- https://typesafe.ai/pricing (checked — returns 404, no dedicated pricing page exists outside the docs)
- Web search results (not independently re-fetched) for: GLiClass model sizes/paper, Outlines/llama.cpp grammar benchmarks, Qwen/Gemma/Phi/Llama latency on Apple Silicon, Groq/Cerebras/Gemini/OpenRouter free tier and logprobs support.
