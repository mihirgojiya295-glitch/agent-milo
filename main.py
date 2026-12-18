#!/usr/bin/env python3
"""Agent Milo CLI.

  python3 main.py "machine learning kya hai?"     one-shot question
  python3 main.py --trace "calculate 12*8 and then write code for fibonacci"
  python3 main.py                                  interactive chat
  python3 main.py --serve 8765                     HTTP API
"""
import argparse, json, sys
from milo import Milo
from milo.server import serve

def main():
    p = argparse.ArgumentParser(description="Agent Milo")
    p.add_argument("message", nargs="*", help="question / task")
    p.add_argument("--trace", action="store_true", help="show ReAct trace + language")
    p.add_argument("--serve", type=int, metavar="PORT", help="run HTTP API")
    p.add_argument("--memory", default="milo-memory.json")
    args = p.parse_args()
    if args.serve:
        serve(port=args.serve); return
    milo = Milo(memory_path=args.memory)
    if args.message:
        result = milo.chat(" ".join(args.message))
        print(result["answer"])
        if args.trace:
            print("\n--- language:", result["language"], "\n--- trace:")
            print(json.dumps(result["trace"], indent=2, ensure_ascii=False))
        return
    print("Agent Milo — type 'exit' to quit. Hindi/English/Hinglish/Gujarati sab chalega.")
    while True:
        try: text = input("you> ").strip()
        except (EOFError, KeyboardInterrupt): break
        if text.lower() in ("exit", "quit"): break
        if text: print("milo>", milo.chat(text)["answer"], "\n")

if __name__ == "__main__":
    main()
