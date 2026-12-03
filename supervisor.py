import ast
import re

from tools.calculator import normalize_expression


class SupervisorAgent:
    """Routes user requests to the appropriate agent."""

    def route(self, message):
        text = str(message).strip().lower()

        expression = normalize_expression(text)

        # Recognize arithmetic expressions containing numbers
        has_operator = bool(
            re.search(r"[+\-*/%]", expression)
            or re.search(r"\b(?:add|subtract|multiply|divide)\b", text)
        )

        if not has_operator:
            return "reasoning"

        try:
            # Confirm that the expression is syntactically valid
            ast.parse(expression, mode="eval")
            return "calculator"

        except SyntaxError:
            return "reasoning"
