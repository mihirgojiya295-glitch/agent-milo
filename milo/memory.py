"""Persistent JSON memory: facts + recent conversation turns."""
from __future__ import annotations
import json
from pathlib import Path

class Memory:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else None
        self.facts: dict = {}
        self.history: list = []
        if self.path and self.path.is_file():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                self.facts, self.history = data.get("facts", {}), data.get("history", [])
            except (ValueError, OSError):
                pass
    def remember(self, key: str, value: str):
        self.facts[key.strip().lower()] = value.strip(); self._save()
    def recall(self, key: str): return self.facts.get(key.strip().lower())
    def add_turn(self, role: str, text: str):
        self.history = (self.history + [{"role": role, "text": text}])[-50:]; self._save()
    def _save(self):
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps({"facts": self.facts, "history": self.history}, indent=2), encoding="utf-8")
