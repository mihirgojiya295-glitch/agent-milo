# Agent Milo 🤖

A multilingual AI agent that **answers questions, writes & explains code,
calculates, searches a local knowledge base, remembers facts, and creates
images/videos** — pure Python standard library, zero dependencies.
Built by [Mihir Gojiya](https://github.com/mihirgojiya295-glitch).

> **Honest scope:** Offline, Milo is a tool-routing agent + TF-IDF knowledge
> base + tested code templates + procedural placeholder media. It is *not*
> a large language model by itself. Plug in any OpenAI-compatible LLM /
> image / video provider via environment variables and Milo upgrades to
> full generative answers, custom code, and real AI image/video generation.

## Languages 🌍

Milo detects your language and replies in it:

- **Full localised replies:** English, Hindi (हिन्दी), Hinglish (Roman Hindi),
  Gujarati (ગુજરાતી), Roman Gujarati
- **Script detection for 20+ languages:** Bengali, Tamil, Telugu, Kannada,
  Malayalam, Punjabi, Odia, Urdu, Russian, Greek, Hebrew, Thai, Korean,
  Japanese, Chinese, Armenian, Georgian, Amharic, Burmese, Khmer, Lao, Sinhala
- **Roman-script detection:** Spanish, French, German, Portuguese, Indonesian
- With an LLM key set, Milo instructs the model to answer fully in the
  detected language. Offline, KB source text is English with a localised
  intro (labelled as such).

```bash
python3 main.py "machine learning kya hai bhai samjhao"
python3 main.py "kem cho, mane fibonacci no code banavo"
python3 main.py "मशीन लर्निंग क्या है"
```

## What Milo can do

| Tool | Example |
|---|---|
| 💬 Q&A (local KB, cited, abstains if unsure) | `What is overfitting?` |
| 💻 Write code (12 tested templates + scaffold / LLM) | `write python code for binary search` |
| 🔍 Explain code (AST analysis) | paste a ```python block |
| 🧮 Calculator (safe AST, no `eval`) | `calculate 128 * 46` |
| 🔁 Unit conversion | `convert 10 km to miles` |
| 📄 Read files (sandboxed) | `read file notes.txt` |
| 🧠 Memory (persistent JSON) | `My name is Mihir` → `What is my name?` |
| 🖼️ Create image | `make an image of a robot in space` |
| 🎬 Create video | `make a video of a sunset` |
| 🔗 Multi-step ReAct loop | `calculate 6*7 and then write code for factorial` |

Every reply includes the detected language, tools used, sources, and a
ReAct trace (`--trace`).

## Quick start

```bash
git clone https://github.com/mihirgojiya295-glitch/agent-milo
cd agent-milo
python3 main.py "What is RAG?"        # one-shot
python3 main.py                        # interactive chat
python3 main.py --serve 8765           # HTTP API
curl -X POST localhost:8765/chat -H 'Content-Type: application/json' \
     -d '{"message": "bhai overfitting kya hai?"}'
python3 -m unittest discover -s tests  # 14 tests
python3 benchmark.py                   # writes results.json
```

## Upgrade with real AI providers (optional)

```bash
# LLM: any OpenAI-compatible chat API (OpenAI, Groq, OpenRouter, local…)
export MILO_LLM_API_KEY=...            # or OPENAI_API_KEY
export MILO_LLM_BASE_URL=https://api.openai.com/v1
export MILO_LLM_MODEL=gpt-4o-mini

# Image: OpenAI-compatible /images/generations
export MILO_IMAGE_API_KEY=...
export MILO_IMAGE_MODEL=gpt-image-1

# Video: pluggable HTTP provider — POST {"prompt","model"},
# expects {"url": "..."} or a video/* response. Vendor APIs differ,
# so adapt milo/media.py:create_video for your provider if needed.
export MILO_VIDEO_API_KEY=...
export MILO_VIDEO_BASE_URL=https://your-video-provider.example/generate
```

**Without keys:** image = procedurally-drawn PNG poster, video = animated
GIF preview, both clearly labelled `local-placeholder` in the reply.
Milo never claims placeholder media is AI-generated. If a provider call
fails, Milo falls back to the placeholder and reports the API error.

## Results (real, from `benchmark.py`)

| Metric | Result |
|---|---|
| Tool-routing accuracy (14 cases) | **14/14 = 1.00** |
| Language detection (7 cases: Hinglish/Hindi/Gujarati/Roman-Gujarati/English/Japanese/Russian) | **7/7 = 1.00** |
| Code templates compile | **12/12** |
| KB chunks indexed | 29 (5 docs: Python, ML, AI/LLM, Web/Git, Career) |
| Unit tests | **14 passing** |
| Dependencies | **0** (stdlib only) |

Small hand-written benchmark — it measures routing/detection correctness,
not open-ended answer quality. That needs the LLM provider + a bigger eval set.

## Architecture

```
main.py            CLI (one-shot / interactive / --serve)
milo/agent.py      ReAct loop: detect language → route → tool → answer
milo/lang.py       language detection + localised phrases
milo/kb.py         TF-IDF knowledge-base retrieval with citations
milo/codegen.py    code templates + AST code explainer
milo/media.py      image/video creation (provider API or local placeholder)
milo/tools.py      safe calculator, sandboxed file read, conversions
milo/memory.py     persistent JSON facts + history
milo/llm.py        optional OpenAI-compatible LLM client
milo/server.py     stdlib HTTP API (/health, /tools, /chat)
knowledge/*.md     local knowledge base (add your own docs!)
tests/             14 unit tests
```

Add your own knowledge: drop `.md` files with `## Heading` sections into
`knowledge/` and Milo can answer from them with citations.

## License

MIT
