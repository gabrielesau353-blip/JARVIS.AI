
"""JARVIS AI - Secure Mathematical Calculation Engine."""

import ast
import math
import operator


class CalculatorEngine:
    """Safely evaluates mathematical expressions."""

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    UNARY_OPERATORS = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    FUNCTIONS = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "log10": math.log10,
        "abs": abs,
        "round": round,
        "floor": math.floor,
        "ceil": math.ceil,
    }

    CONSTANTS = {
        "pi": math.pi,
        "e": math.e,
    }

    MAX_EXPRESSION_LENGTH = 300
    MAX_RESULT_MAGNITUDE = 1e100

    def calculate(self, expression: str) -> dict:
        """Evaluate a mathematical expression."""

        if not isinstance(expression, str):
            raise TypeError("Expression must be a string.")

        expression = expression.strip()

        if not expression:
            raise ValueError("Expression cannot be empty.")

        if len(expression) > self.MAX_EXPRESSION_LENGTH:
            raise ValueError("Expression is too long.")

        try:
            tree = ast.parse(expression, mode="eval")
            result = self._evaluate(tree.body)

            if isinstance(result, bool) or not isinstance(
                result, (int, float)
            ):
                raise ValueError("Invalid numerical result.")

            if not math.isfinite(result):
                raise ValueError("Result is not finite.")

            if abs(result) > self.MAX_RESULT_MAGNITUDE:
                raise ValueError("Result exceeds allowed magnitude.")

            return {
                "success": True,
                "expression": expression,
                "result": result,
                "formatted_result": f"{result:,.12g}"
            }

        except (
            SyntaxError,
            ZeroDivisionError,
            OverflowError,
            ValueError,
            TypeError
        ) as error:
            raise ValueError(
                f"Calculation failed: {error}"
            ) from error

    def _evaluate(self, node):
        """Evaluate only permitted mathematical syntax."""

        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(
                node.value, (int, float)
            ):
                raise ValueError("Only numbers are allowed.")

            if abs(node.value) > self.MAX_RESULT_MAGNITUDE:
                raise ValueError("Number exceeds allowed magnitude.")

            return node.value

        if isinstance(node, ast.Name):
            if node.id not in self.CONSTANTS:
                raise ValueError(f"Unknown constant: {node.id}")

            return self.CONSTANTS[node.id]

        if isinstance(node, ast.BinOp):
            operation = self.OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator.")

            left = self._evaluate(node.left)
            right = self._evaluate(node.right)

            if isinstance(node.op, ast.Pow):
                if abs(right) > 100:
                    raise ValueError("Exponent exceeds the limit.")

            return operation(left, right)

        if isinstance(node, ast.UnaryOp):
            operation = self.UNARY_OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported unary operator.")

            return operation(self._evaluate(node.operand))

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function call.")

            function = self.FUNCTIONS.get(node.func.id)

            if function is None:
                raise ValueError("Function is not permitted.")

            if node.keywords:
                raise ValueError("Keyword arguments are not allowed.")

            arguments = [
                self._evaluate(argument)
                for argument in node.args
            ]

            if len(arguments) > 2:
                raise ValueError("Too many arguments.")

            return function(*arguments)

        raise ValueError("Unsupported expression.")
          
