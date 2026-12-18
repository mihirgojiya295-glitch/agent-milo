"""Optional OpenAI-compatible LLM client (stdlib urllib, env-configured)."""
from __future__ import annotations
import json, os, urllib.request

def llm_available() -> bool:
    return bool(os.environ.get("MILO_LLM_API_KEY") or os.environ.get("OPENAI_API_KEY"))

def llm_chat(messages, timeout=60) -> str | None:
    key = os.environ.get("MILO_LLM_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not key: return None
    base = os.environ.get("MILO_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("MILO_LLM_MODEL", "gpt-4o-mini")
    req = urllib.request.Request(f"{base}/chat/completions",
        data=json.dumps({"model": model, "messages": messages}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read())["choices"][0]["message"]["content"]
    except Exception:
        return None
