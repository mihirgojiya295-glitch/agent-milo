"""Code writing (tested templates + scaffold) and code explanation (AST)."""
from __future__ import annotations
import ast

TEMPLATES = {
 "fibonacci": ('''def fibonacci(n):
    """Return the first n Fibonacci numbers."""
    a, b, out = 0, 1, []
    for _ in range(n):
        out.append(a)
        a, b = b, a + b
    return out

print(fibonacci(10))  # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]''',
   "Iterative Fibonacci: keep the last two numbers, append, shift. O(n) time, O(n) output."),
 "factorial": ('''def factorial(n):
    """n! computed iteratively (no recursion limit issues)."""
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

print(factorial(5))  # 120''',
   "Multiply 2..n into an accumulator. O(n)."),
 "prime": ('''def is_prime(n):
    """True if n is prime; only test divisors up to sqrt(n)."""
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True

print([n for n in range(20) if is_prime(n)])''',
   "Trial division up to sqrt(n): if a factor existed above sqrt(n), its pair would be below it. O(sqrt(n))."),
 "palindrome": ('''def is_palindrome(text):
    """Case-insensitive palindrome check, ignoring non-alphanumerics."""
    cleaned = "".join(c.lower() for c in text if c.isalnum())
    return cleaned == cleaned[::-1]

print(is_palindrome("Racecar"))  # True''',
   "Normalise the string, then compare with its reverse."),
 "reverse string": ('''def reverse_string(text):
    return text[::-1]

print(reverse_string("milo"))  # olim''',
   "Python slicing [::-1] walks the string backwards."),
 "bubble sort": ('''def bubble_sort(items):
    """Sort a copy of items; swap neighbours until no swaps remain."""
    arr = list(items)
    for end in range(len(arr) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if arr[i] > arr[i + 1]:
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
                swapped = True
        if not swapped:
            break
    return arr

print(bubble_sort([5, 2, 9, 1]))  # [1, 2, 5, 9]''',
   "Each pass bubbles the largest remaining value to the end. Early exit when sorted. O(n^2) worst case."),
 "binary search": ('''def binary_search(sorted_items, target):
    """Return index of target in a sorted list, or -1."""
    lo, hi = 0, len(sorted_items) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_items[mid] == target:
            return mid
        if sorted_items[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

print(binary_search([1, 3, 5, 7, 9], 7))  # 3''',
   "Halve the search range each step. Requires sorted input. O(log n)."),
 "read csv": ('''import csv

def read_csv(path):
    """Read a CSV file into a list of dicts (header row = keys)."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

rows = read_csv("data.csv")
print(rows[:3])''',
   "csv.DictReader maps each row to a dict using the header row. Standard library only."),
 "http server": ('''from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"message": "Hello from Milo"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()''',
   "A zero-dependency JSON API server using only http.server."),
 "todo": ('''import json, sys
from pathlib import Path

FILE = Path("todos.json")

def load():
    return json.loads(FILE.read_text()) if FILE.exists() else []

def save(todos):
    FILE.write_text(json.dumps(todos, indent=2))

if __name__ == "__main__":
    todos = load()
    if len(sys.argv) > 1 and sys.argv[1] == "add":
        todos.append(" ".join(sys.argv[2:])); save(todos); print("Added.")
    else:
        for i, t in enumerate(todos, 1):
            print(i, t)''',
   "Tiny persistent todo CLI: JSON file storage, add/list commands."),
 "word count": ('''from collections import Counter
import re

def word_count(text):
    """Most common words, lowercased, punctuation ignored."""
    return Counter(re.findall(r"[a-z]+", text.lower())).most_common()

print(word_count("Milo is smart. Milo codes."))''',
   "Regex tokenisation + Counter.most_common()."),
 "fizzbuzz": ('''def fizzbuzz(n=15):
    out = []
    for i in range(1, n + 1):
        if i % 15 == 0: out.append("FizzBuzz")
        elif i % 3 == 0: out.append("Fizz")
        elif i % 5 == 0: out.append("Buzz")
        else: out.append(str(i))
    return out

print(fizzbuzz())''',
   "Check divisibility by 15 first, then 3, then 5."),
}
ALIASES = {"reverse": "reverse string", "sort": "bubble sort", "search": "binary search",
           "csv": "read csv", "server": "http server", "api": "http server",
           "words": "word count", "prime number": "prime"}

def write_code(request: str) -> dict:
    text = request.lower()
    for key in sorted(TEMPLATES, key=len, reverse=True):
        if key in text:
            code, why = TEMPLATES[key]
            return {"topic": key, "code": code, "explanation": why, "tested_template": True}
    for alias, key in ALIASES.items():
        if alias in text:
            code, why = TEMPLATES[key]
            return {"topic": key, "code": code, "explanation": why, "tested_template": True}
    topic = request.strip()[:60] or "your task"
    code = f'''def solve(data):
    """TODO: implement {topic}.

    Steps:
    1. Validate the input.
    2. Apply the core logic.
    3. Return the result (do not print inside the function).
    """
    if data is None:
        raise ValueError("data is required")
    result = data  # replace with your logic
    return result


if __name__ == "__main__":
    print(solve("example"))'''
    return {"topic": topic, "code": code, "tested_template": False,
            "explanation": ("No tested template matches this yet, so here is a clean scaffold. "
                            "Tell me the input/output example and I will fill in the logic. "
                            "With an LLM key set (see README), Milo writes full custom code instead.")}

def explain_code(code: str) -> str:
    try: tree = ast.parse(code)
    except SyntaxError as e: return f"This code has a syntax error at line {e.lineno}: {e.msg}."
    lines = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = ", ".join(a.arg for a in node.args.args)
            doc = ast.get_docstring(node)
            lines.append(f"- Function `{node.name}({args})` (line {node.lineno})" + (f": {doc}" if doc else ""))
        elif isinstance(node, ast.ClassDef):
            methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
            lines.append(f"- Class `{node.name}` (line {node.lineno}) with methods: {', '.join(methods) or 'none'}")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            lines.append(f"- Import (line {node.lineno}): {ast.unparse(node)}")
        elif isinstance(node, ast.For):
            lines.append(f"- For loop (line {node.lineno}) over `{ast.unparse(node.iter)}`")
        elif isinstance(node, ast.While):
            lines.append(f"- While loop (line {node.lineno}) while `{ast.unparse(node.test)}`")
        elif isinstance(node, ast.If):
            lines.append(f"- If/else branch (line {node.lineno}) on `{ast.unparse(node.test)}`")
        elif isinstance(node, ast.Assign):
            lines.append(f"- Assignment (line {node.lineno}): `{ast.unparse(node)[:70]}`")
        elif isinstance(node, ast.Expr):
            lines.append(f"- Statement (line {node.lineno}): `{ast.unparse(node)[:70]}`")
    total = len([n for n in ast.walk(tree) if isinstance(n, ast.stmt)])
    header = f"This Python code has {total} statements. Structure:"
    return header + "\n" + ("\n".join(lines) if lines else "- (empty)")
