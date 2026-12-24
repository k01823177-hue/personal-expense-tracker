"""A safe calculator: only numbers, + - * / and brackets. It never uses eval()."""

import ast
import math
import operator


OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def calculate(text: str) -> float:
    """Work out a sum such as '120+45*2'. Raises ValueError with a clear message."""
    text = text.replace("×", "*").replace("÷", "/").replace("−", "-").replace(",", "").strip()
    if not text:
        raise ValueError("Type a sum first.")
    if len(text) > 60:
        raise ValueError("That sum is too long.")
    try:
        result = _value(ast.parse(text, mode="eval").body)
    except ZeroDivisionError:
        raise ValueError("You cannot divide by zero.")
    except (SyntaxError, OverflowError):
        raise ValueError("That sum is not complete.")
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Invalid expression: {e}")
    if not math.isfinite(result):
        raise ValueError("That number is too big.")
    return round(result, 2)


def _value(node) -> float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        left = _value(node.left)
        right = _value(node.right)
        if type(node.op) is ast.Div and right == 0:
            raise ZeroDivisionError("division by zero")
        return OPERATIONS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_value(node.operand)
    raise ValueError("Use only numbers, + - × ÷ and brackets.")
