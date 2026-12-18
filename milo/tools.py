"""Safe tools for Agent Milo: calculator, file read, datetime, unit conversion."""
from __future__ import annotations
import ast, math, operator, os
from datetime import datetime, timezone
from pathlib import Path

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg,
        ast.UAdd: operator.pos}
_FUNCS = {"sqrt": math.sqrt, "abs": abs, "round": round, "min": min, "max": max,
          "sin": math.sin, "cos": math.cos, "tan": math.tan, "log": math.log,
          "log10": math.log10, "exp": math.exp, "floor": math.floor, "ceil": math.ceil}
_CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}

def _eval(node):
    if isinstance(node, ast.Expression): return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTS: return _CONSTS[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000: raise ValueError("exponent too large")
        return _OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS: return _OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS:
        return _FUNCS[node.func.id](*[_eval(a) for a in node.args])
    raise ValueError(f"unsupported expression: {ast.dump(node)[:80]}")

def calculator(expression: str) -> str:
    """Evaluate arithmetic safely via AST (no eval, no names/calls beyond whitelist)."""
    expr = expression.strip().replace("^", "**").replace(",", "")
    result = _eval(ast.parse(expr, mode="eval"))
    if isinstance(result, float) and result.is_integer(): result = int(result)
    return f"{expr} = {result}"

def file_read(path: str, root: str | Path | None = None, max_bytes: int = 20000) -> str:
    """Read a text file sandboxed under root (default: cwd). Blocks path escape."""
    base = Path(root or os.getcwd()).resolve()
    target = (base / path).resolve()
    if base not in target.parents and target != base:
        raise ValueError("path escapes the allowed folder")
    if not target.is_file(): raise FileNotFoundError(f"no such file: {path}")
    data = target.read_bytes()[:max_bytes]
    return data.decode("utf-8", errors="replace")

def now() -> str:
    return datetime.now(timezone.utc).astimezone().strftime("%A, %d %B %Y, %I:%M %p %Z")

_UNITS = {("km","miles"):0.621371, ("miles","km"):1.60934, ("kg","lb"):2.20462,
          ("lb","kg"):0.453592, ("m","ft"):3.28084, ("ft","m"):0.3048,
          ("gb","mb"):1024, ("mb","gb"):1/1024}
def convert(value: float, src: str, dst: str) -> str:
    src, dst = src.lower(), dst.lower()
    if (src, dst) == ("c", "f"): return f"{value}°C = {value*9/5+32:.2f}°F"
    if (src, dst) == ("f", "c"): return f"{value}°F = {(value-32)*5/9:.2f}°C"
    if (src, dst) in _UNITS: return f"{value} {src} = {value*_UNITS[(src,dst)]:.4g} {dst}"
    raise ValueError(f"cannot convert {src} to {dst}")
