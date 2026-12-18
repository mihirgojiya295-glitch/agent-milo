#!/usr/bin/env python3
"""Benchmark Milo: routing, KB answers, code templates, languages, media."""
import json, os, tempfile, time
from milo import Milo
from milo.codegen import TEMPLATES

CASES = [
    ("What is overfitting?", "kb_search"), ("Explain RAG", "kb_search"),
    ("What is a neural network?", "kb_search"), ("machine learning kya hai samjhao", "kb_search"),
    ("calculate 128 * 46", "calculator"), ("what is 999 / 3", "calculator"),
    ("convert 10 km to miles", "unit_convert"),
    ("write python code for fibonacci", "code_write"),
    ("write code for binary search", "code_write"),
    ("make an image of a robot", "image_create"),
    ("make a video of a sunset", "video_create"),
    ("kem cho", "greeting"), ("who are you", "identity"),
    ("What is the capital of planet Zorblax?", "fallback"),
]
LANG_CASES = [("machine learning kya hai bhai", "hinglish"), ("मशीन लर्निंग क्या है", "hi"),
              ("મશીન લર્નિંગ શું છે", "gu"), ("kem cho bhai mane samjavo", "gu-roman"),
              ("What is Python?", "en"), ("こんにちは", "ja"), ("привет мир", "ru")]

def main():
    from milo.lang import detect
    with tempfile.TemporaryDirectory() as tmp:
        milo = Milo(memory_path=os.path.join(tmp, "m.json"), out_dir=tmp, file_root=tmp)
        t0 = time.time(); correct = 0; details = []
        for msg, expected in CASES:
            got = milo.chat(msg)["tools_used"][0]
            ok = got == expected; correct += ok
            details.append({"input": msg, "expected": expected, "got": got, "ok": ok})
        lang_ok = sum(detect(t)["code"] == c for t, c in LANG_CASES)
        # every code template must at least compile
        compiled = 0
        for name, (code, _) in TEMPLATES.items():
            compile(code, name, "exec"); compiled += 1
        result = {"routing_cases": len(CASES), "routing_correct": correct,
                  "routing_accuracy": round(correct / len(CASES), 4),
                  "language_cases": len(LANG_CASES), "language_correct": lang_ok,
                  "language_accuracy": round(lang_ok / len(LANG_CASES), 4),
                  "code_templates": len(TEMPLATES), "templates_compile": compiled,
                  "kb_chunks": len(milo.kb.chunks),
                  "seconds": round(time.time() - t0, 2), "details": details}
    with open("results.json", "w") as f: json.dump(result, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: v for k, v in result.items() if k != "details"}, indent=2))

if __name__ == "__main__":
    main()
