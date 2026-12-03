import ast
import operator
import re


OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def normalize_expression(expression):
    """Convert supported natural-language calculations into arithmetic."""

    text = str(expression).strip().lower()

    # Remove common question prefixes
    text = re.sub(
        r"^(what is|what's|calculate|calc|compute)\s+",
        "",
        text,
    )

    # Remove trailing question marks
    text = text.rstrip(" ?!")

    # Convert natural-language operations
    patterns = [
        (r"^add\s+(-?\d+(?:\.\d+)?)\s+and\s+(-?\d+(?:\.\d+)?)$",
         r"\1 + \2"),
        (r"^subtract\s+(-?\d+(?:\.\d+)?)\s+from\s+(-?\d+(?:\.\d+)?)$",
         r"\2 - \1"),
        (r"^multiply\s+(-?\d+(?:\.\d+)?)\s+by\s+(-?\d+(?:\.\d+)?)$",
         r"\1 * \2"),
        (r"^divide\s+(-?\d+(?:\.\d+)?)\s+by\s+(-?\d+(?:\.\d+)?)$",
         r"\1 / \2"),
    ]

    for pattern, replacement in patterns:
        match = re.fullmatch(pattern, text)
        if match:
            text = re.sub(pattern, replacement, text)
            break

    return text


def calculate(expression):
    expression = normalize_expression(expression)

    if not expression or len(expression) > 100:
        raise ValueError("Enter a short arithmetic expression.")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)

        if (
            isinstance(node, ast.Constant)
            and type(node.value) in (int, float)
        ):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left = visit(node.left)
            right = visit(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent is too large.")

            return OPS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](visit(node.operand))

        raise ValueError("Only basic arithmetic is supported.")

    try:
        return visit(ast.parse(expression, mode="eval"))

    except ZeroDivisionError:
        raise ValueError("Division by zero is not allowed.")

    except SyntaxError:
        raise ValueError("Invalid arithmetic expression.")
