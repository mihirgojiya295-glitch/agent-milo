"""Agent Milo core: ReAct-style routing over tools, KB, code, media, memory.

Loop per message: detect language -> plan (route) -> act (tool) ->
observe -> answer in the user's language. Multi-step requests joined by
"and then" / ";" run sequentially, each step traced.
"""
from __future__ import annotations
import re
from pathlib import Path
from . import lang as langmod
from .codegen import write_code, explain_code
from .kb import KnowledgeBase
from .llm import llm_available, llm_chat
from .media import create_image, create_video
from .memory import Memory
from .tools import calculator, convert, file_read, now

ROOT = Path(__file__).resolve().parent.parent
GREET = re.compile(r"^(hi|hello|hey|namaste|namaskar|kem cho|hola|bonjour|hallo|ola)\b", re.I)
MATH = re.compile(r"(?:calculate|compute|what is|kitna hota hai|ganatari)?\s*([0-9][0-9\s\.\+\-\*/%\(\)\^]*[0-9\)])\s*\??$", re.I)
CONVERT = re.compile(r"(-?\d+(?:\.\d+)?)\s*(km|miles|kg|lb|m|ft|gb|mb|c|f)\s+(?:to|in|me)\s+(km|miles|kg|lb|m|ft|gb|mb|c|f)", re.I)

class Milo:
    def __init__(self, memory_path=None, kb_dir=None, out_dir="outputs", file_root=None):
        self.kb = KnowledgeBase(kb_dir or ROOT / "knowledge")
        self.memory = Memory(memory_path)
        self.out_dir, self.file_root = out_dir, file_root

    # -- public ---------------------------------------------------------
    def chat(self, message: str) -> dict:
        language = langmod.detect(message)
        steps = [s.strip() for s in re.split(r"\s+and then\s+|;", message) if s.strip()] or [message]
        trace, tools, answers, sources = [], [], [], []
        for step in steps[:5]:
            ans, tool, src = self._step(step, language)
            trace.append({"thought": f"route '{step[:60]}' -> {tool}", "action": tool,
                          "observation": ans[:160]})
            tools.append(tool); answers.append(ans); sources.extend(src)
        answer = "\n\n".join(answers)
        self.memory.add_turn("user", message); self.memory.add_turn("milo", answer)
        return {"answer": answer, "language": language, "tools_used": tools,
                "trace": trace, "sources": sources}

    # -- one ReAct step ---------------------------------------------------
    def _step(self, text, language):
        code, low = language["code"], text.lower().strip()
        norm = langmod.normalise_query(text) or low

        if GREET.match(low) and len(low.split()) <= 4:
            return langmod.phrase(code, "greet"), "greeting", []
        if any(k in low for k in ["who are you", "your name", "tum kaun", "tame kon", "aap kaun"]):
            return langmod.phrase(code, "identity"), "identity", []
        if any(k in low for k in ["what time", "today's date", "aaj ki date", "samay"]):
            return now(), "datetime", []

        m = re.search(r"(?:my name is|mera naam|maru naam)\s+([A-Za-z]+)", text, re.I)
        if m:
            self.memory.remember("name", m.group(1))
            return f"Noted — I'll remember your name is {m.group(1)}.", "memory_write", []
        m = re.search(r"remember (?:that )?(.+?) is (.+)", text, re.I)
        if m:
            self.memory.remember(m.group(1), m.group(2))
            return f"Remembered: {m.group(1).strip()} = {m.group(2).strip()}", "memory_write", []
        if any(k in low for k in ["what is my name", "mera naam kya", "maru naam shu"]):
            name = self.memory.recall("name")
            return (f"Your name is {name}." if name else "You haven't told me your name yet."), "memory_read", []

        m = CONVERT.search(low)
        if m:
            try: return convert(float(m.group(1)), m.group(2), m.group(3)), "unit_convert", []
            except ValueError as e: return str(e), "unit_convert", []

        # media creation (before code: "make an image of code" is an image)
        if re.search(r"\b(image|photo|picture|poster|tasveer|chitra)\b", low) and \
           re.search(r"\b(make|create|generate|draw|banao|banavo|bana)\b", low):
            prompt = re.sub(r".*?\b(?:of|for)\b", "", text, flags=re.I).strip() or text
            r = create_image(prompt, self.out_dir)
            note = ("\n" + langmod.phrase(code, "placeholder")) if r["placeholder"] else ""
            return f"{langmod.phrase(code, 'image')}: {r['path']} (provider: {r['provider']}){note}", "image_create", []
        if re.search(r"\b(video|clip|reel|film)\b", low) and \
           re.search(r"\b(make|create|generate|banao|banavo|bana)\b", low):
            prompt = re.sub(r".*?\b(?:of|for)\b", "", text, flags=re.I).strip() or text
            r = create_video(prompt, self.out_dir)
            note = ("\n" + langmod.phrase(code, "placeholder")) if r["placeholder"] else ""
            return f"{langmod.phrase(code, 'video')}: {r['path']} (provider: {r['provider']}){note}", "video_create", []

        # code explanation: explicit request or pasted code block
        code_block = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
        if code_block or low.startswith(("explain this code", "explain code", "ye code samjhao")):
            snippet = code_block.group(1) if code_block else text.split(":", 1)[-1]
            return explain_code(snippet), "code_explain", []

        # code writing
        if re.search(r"\b(write|make|create|banao|banavo|likho|lakho|code|program|function)\b", norm) and \
           re.search(r"\b(code|program|function|script|python)\b", norm):
            r = write_code(norm)
            if not r["tested_template"] and llm_available():
                llm = self._llm(text, language, "Write complete, runnable Python code with a short explanation.")
                if llm: return llm, "code_write_llm", []
            return (f"Here's Python code for **{r['topic']}**:\n\n```python\n{r['code']}\n```\n\n"
                    f"**How it works:** {r['explanation']}"), "code_write", []

        m = re.search(r"(?:read|open|padho|vancho)\s+(?:file\s+)?([\w./-]+\.\w+)", low)
        if m:
            try:
                content = file_read(m.group(1), root=self.file_root)
                return f"Contents of {m.group(1)}:\n\n```\n{content[:3000]}\n```", "file_read", []
            except (OSError, ValueError) as e:
                return f"Could not read that file: {e}", "file_read", []

        m = MATH.search(low)
        if m and any(op in m.group(1) for op in "+-*/%^"):
            try: return calculator(m.group(1)), "calculator", []
            except (ValueError, ZeroDivisionError, SyntaxError) as e:
                return f"Calculation error: {e}", "calculator", []

        # knowledge-base Q&A (grounded, cited, abstains when weak)
        hits = self.kb.search(norm, top_k=3)
        if hits and hits[0]["score"] >= 0.18:
            top = hits[0]
            sources = [{"doc": h["doc"], "heading": h["heading"], "score": h["score"]} for h in hits]
            if llm_available() and code not in ("en",):
                llm = self._llm(text, language,
                                f"Answer using only this source, in the user's language:\n{top['text']}")
                if llm: return llm, "kb_search_llm", sources
            intro = langmod.phrase(code, "source_intro")
            return (f"{intro} — **{top['heading']}** [{top['doc']}]:\n\n{top['text']}"), "kb_search", sources

        if llm_available():
            llm = self._llm(text, language, "You are Agent Milo, a helpful AI agent.")
            if llm: return llm, "llm", []
        return langmod.phrase(code, "unknown"), "fallback", []

    def _llm(self, text, language, system):
        return llm_chat([
            {"role": "system", "content": f"{system} Reply in {language['name']} (the user's language)."},
            {"role": "user", "content": text}])
