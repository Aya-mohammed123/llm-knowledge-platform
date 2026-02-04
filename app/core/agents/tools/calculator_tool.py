# app/core/agents/tools/calculator_tool.py
from __future__ import annotations

from typing import Any, Dict
import math


class CalculatorTool:
    async def __call__(self, args: Dict[str, Any]) -> Dict[str, Any]:
        expr = str(args.get("expression", ""))
        allowed = {"__builtins__": {}}
        safe = {
            "math": math,
            "sqrt": math.sqrt,
            "log": math.log,
            "exp": math.exp,
            "pi": math.pi,
        }
        try:
            val = eval(expr, allowed, safe)
            return {"result": val}
        except Exception as e:
            return {"error": str(e)}
