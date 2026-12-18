"""Local knowledge base: TF-IDF retrieval over markdown files (pure Python)."""
from __future__ import annotations
import math, re
from collections import Counter
from pathlib import Path

STOP = set("a an the is are was were what how why when where which who do does did can i you it to of in on for and or with me my please tell explain".split())
def tokens(text: str): return [t for t in re.findall(r"[a-z0-9+#]+", text.lower()) if t not in STOP and len(t) > 1]

class KnowledgeBase:
    def __init__(self, folder: str | Path):
        self.chunks = []  # {doc, heading, text, tf}
        for path in sorted(Path(folder).glob("*.md")):
            heading, buf = path.stem, []
            for line in path.read_text(encoding="utf-8").splitlines() + ["## END"]:
                if line.startswith("## "):
                    if buf: self._add(path.name, heading, "\n".join(buf).strip())
                    heading, buf = line[3:].strip(), []
                elif not line.startswith("# "):
                    buf.append(line)
        df = Counter()
        for c in self.chunks: df.update(set(c["tf"]))
        n = max(len(self.chunks), 1)
        self.idf = {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}
        for c in self.chunks:
            c["vec"] = {t: f * self.idf.get(t, 1) for t, f in c["tf"].items()}
            c["norm"] = math.sqrt(sum(v*v for v in c["vec"].values())) or 1

    def _add(self, doc, heading, text):
        if len(text) < 30: return
        self.chunks.append({"doc": doc, "heading": heading, "text": text,
                            "tf": Counter(tokens(heading + " " + heading + " " + text))})

    def search(self, query: str, top_k: int = 3):
        q = Counter(tokens(query))
        qv = {t: f * self.idf.get(t, 1.5) for t, f in q.items()}
        qn = math.sqrt(sum(v*v for v in qv.values())) or 1
        scored = []
        for c in self.chunks:
            score = sum(qv.get(t, 0) * v for t, v in c["vec"].items()) / (qn * c["norm"])
            if score > 0: scored.append((score, c))
        scored.sort(key=lambda x: -x[0])
        return [{"score": round(s, 4), "doc": c["doc"], "heading": c["heading"], "text": c["text"]}
                for s, c in scored[:top_k]]
