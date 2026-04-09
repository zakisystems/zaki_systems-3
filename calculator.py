#!/usr/bin/env python3

import math
import cmath
import re
import os
import sys
from typing import Union

class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    CYAN    = "\033[96m"
    YELLOW  = "\033[93m"
    GREEN   = "\033[92m"
    RED     = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    WHITE   = "\033[97m"
    GRAY    = "\033[90m"

def c(color: str, text: str) -> str:
    return f"{color}{text}{Color.RESET}"

history: list[tuple[str, str]] = []
memory: float = 0.0
last_result: Union[float, complex, None] = None

def safe_eval(expr: str) -> Union[float, complex]:
    replacements = {
        "^": "**",
        "×": "*",
        "÷": "/",
        "π": "math.pi",
    }

    for old, new in replacements.items():
        expr = expr.replace(old, new)

    expr = re.sub(r"\bpi\b", "math.pi", expr)
    expr = re.sub(r"\be\b", "math.e", expr)
    expr = re.sub(r"\bans\b", str(last_result) if last_result is not None else "0", expr)
    expr = re.sub(r"\bmem\b", str(memory), expr)

    func_map = {
        r"\bsin\b": "math.sin",
        r"\bcos\b": "math.cos",
        r"\btan\b": "math.tan",
        r"\basin\b": "math.asin",
        r"\bacos\b": "math.acos",
        r"\batan\b": "math.atan",
        r"\bsinh\b": "math.sinh",
        r"\bcosh\b": "math.cosh",
        r"\btanh\b": "math.tanh",
        r"\bsqrt\b": "cmath.sqrt",
        r"\blog\b": "math.log10",
        r"\bln\b": "math.log",
        r"\bfloor\b": "math.floor",
        r"\bceil\b": "math.ceil",
        r"\bround\b": "round",
        r"\bfact\b": "math.factorial",
        r"\bdeg\b": "math.degrees",
        r"\brad\b": "math.radians",
        r"\bgcd\b": "math.gcd",
        r"\blcm\b": "math.lcm",
        r"\bcomb\b": "math.comb",
        r"\bperm\b": "math.perm",
        r"\babs\b": "abs",
        r"\bmin\b": "min",
        r"\bmax\b": "max",
        r"\bsum\b": "sum",
        r"\bpow\b": "pow",
    }

    for pattern, replacement in func_map.items():
        expr = re.sub(pattern, replacement, expr)

    allowed = set("0123456789+-*/().,%_ abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    clean = expr.replace("math.", "").replace("cmath.", "")
    if not all(ch in allowed for ch in clean):
        raise ValueError("تعبير غير مسموح")

    allowed_names = {
        "math": math,
        "cmath": cmath,
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "sum": sum,
        "pow": pow,
    }

    return eval(expr, {"__builtins__": {}}, allowed_names)

def fmt(value: Union[float, complex]) -> str:
    if isinstance(value, complex):
        r, i = value.real, value.imag
        sign = "+" if i >= 0 else "-"
        return f"{r:.10g} {sign} {abs(i):.10g}i"
    if isinstance(value, float):
        if abs(value - int(value)) < 1e-10:
            return str(int(value))
        return f"{value:.10g}"
    return str(value)

def memory_store(val: float) -> None:
    global memory
    memory = val
    print(c(Color.GREEN, f"  ✔ {fmt(val)}"))

def memory_recall() -> float:
    print(c(Color.CYAN, f"  {fmt(memory)}"))
    return memory

def memory_clear() -> None:
    global memory
    memory = 0.0
    print(c(Color.GRAY, "  ✔"))

def memory_add(val: float) -> None:
    global memory
    memory += val
    print(c(Color.GREEN, f"  ✔ {fmt(memory)}"))

CONVERSIONS = {
    "c2f": lambda x: x * 9/5 + 32,
    "f2c": lambda x: (x - 32) * 5/9,
    "km2mi": lambda x: x * 0.621371,
    "mi2km": lambda x: x * 1.60934,
    "kg2lb": lambda x: x * 2.20462,
    "lb2kg": lambda x: x / 2.20462,
}

def do_conversion(cmd: str) -> None:
    parts = cmd.split()
    if len(parts) != 2:
        print(c(Color.RED, "خطأ"))
        return
    key, val = parts
    if key not in CONVERSIONS:
        print(c(Color.RED, "خطأ"))
        return
    try:
        result = CONVERSIONS[key](float(val))
        print(c(Color.YELLOW, fmt(result)))
    except:
        print(c(Color.RED, "خطأ"))

def show_history() -> None:
    for expr, res in history[-20:]:
        print(f"{expr} = {res}")

def main() -> None:
    global last_result

    while True:
        try:
            raw = input(">> ").strip()
        except (EOFError, KeyboardInterrupt):
            sys.exit(0)

        if not raw:
            continue

        cmd = raw.lower()

        if cmd in ("exit", "quit"):
            break

        if cmd == "hist":
            show_history()
            continue

        if cmd == "clear":
            os.system("cls" if os.name == "nt" else "clear")
            continue

        if cmd == "mc":
            memory_clear()
            continue

        if cmd == "mr":
            memory_recall()
            continue

        if cmd == "m+":
            if last_result is not None:
                memory_add(float(last_result.real if isinstance(last_result, complex) else last_result))
            continue

        if cmd.startswith("ms "):
            try:
                val = float(safe_eval(cmd[3:]))
                memory_store(val)
            except:
                print(c(Color.RED, "خطأ"))
            continue

        if cmd.split()[0] in CONVERSIONS:
            do_conversion(cmd)
            continue

        try:
            result = safe_eval(raw)
            last_result = result
            result_str = fmt(result)
            history.append((raw, result_str))
            print(result_str)
        except ZeroDivisionError:
            print(c(Color.RED, "قسمة على صفر"))
        except:
            print(c(Color.RED, "خطأ"))

if __name__ == "__main__":
    main()