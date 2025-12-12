"""
Math tool for safe arithmetic expression evaluation.
"""
import ast
import operator
from typing import Any, Dict, Union
from src.tools.base import BaseTool
from src.schemas.tool_schemas import ToolParameter


class MathTool(BaseTool):
    """Tool for evaluating safe arithmetic expressions."""

    # Supported operators
    OPERATORS = {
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

    # Supported functions
    FUNCTIONS = {
        'abs': abs,
        'round': round,
        'min': min,
        'max': max,
    }

    @property
    def name(self) -> str:
        return "math_eval"

    @property
    def description(self) -> str:
        return "Safely evaluate arithmetic expressions. Supports basic operations (+, -, *, /, //, %, **) and functions (abs, round, min, max). Example: '2 + 2 * 3' or 'abs(-5) + max(10, 20)'."

    def _get_parameters(self) -> Dict[str, ToolParameter]:
        return {
            "expression": ToolParameter(
                type="string",
                description="The arithmetic expression to evaluate (e.g., '2 + 2 * 3', 'abs(-5)')",
                required=True
            )
        }

    async def execute(self, expression: str) -> Union[int, float]:
        """
        Execute safe math evaluation.

        Args:
            expression: Arithmetic expression to evaluate

        Returns:
            Evaluation result

        Raises:
            ValueError: If expression is invalid or contains unsafe operations
        """
        try:
            # Parse the expression
            tree = ast.parse(expression, mode='eval')

            # Validate and evaluate
            result = self._eval_node(tree.body)

            # Ensure result is numeric
            if not isinstance(result, (int, float)):
                raise ValueError(f"Result must be numeric, got {type(result)}")

            return result

        except SyntaxError as e:
            raise ValueError(f"Invalid expression syntax: {str(e)}")
        except Exception as e:
            raise ValueError(f"Failed to evaluate expression: {str(e)}")

    def _eval_node(self, node: ast.AST) -> Union[int, float]:
        """
        Recursively evaluate an AST node.

        Args:
            node: AST node to evaluate

        Returns:
            Evaluation result

        Raises:
            ValueError: If node contains unsafe operations
        """
        if isinstance(node, ast.Constant):
            # Numeric constant
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError(f"Unsupported constant type: {type(node.value)}")

        elif isinstance(node, ast.Num):
            # Numeric literal (older Python versions)
            return node.n

        elif isinstance(node, ast.BinOp):
            # Binary operation (e.g., 2 + 3)
            op_type = type(node.op)
            if op_type not in self.OPERATORS:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")

            left = self._eval_node(node.left)
            right = self._eval_node(node.right)

            # Check for division by zero
            if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
                raise ValueError("Division by zero")

            return self.OPERATORS[op_type](left, right)

        elif isinstance(node, ast.UnaryOp):
            # Unary operation (e.g., -5)
            op_type = type(node.op)
            if op_type not in self.OPERATORS:
                raise ValueError(f"Unsupported unary operator: {op_type.__name__}")

            operand = self._eval_node(node.operand)
            return self.OPERATORS[op_type](operand)

        elif isinstance(node, ast.Call):
            # Function call (e.g., abs(-5))
            if not isinstance(node.func, ast.Name):
                raise ValueError("Only simple function calls are supported")

            func_name = node.func.id
            if func_name not in self.FUNCTIONS:
                raise ValueError(f"Unsupported function: {func_name}")

            # Evaluate arguments
            args = [self._eval_node(arg) for arg in node.args]

            # Call the function
            return self.FUNCTIONS[func_name](*args)

        else:
            raise ValueError(f"Unsupported expression type: {type(node).__name__}")
