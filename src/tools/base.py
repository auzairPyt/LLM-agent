"""
Base tool interface for agent tools.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict
from src.schemas.tool_schemas import ToolSchema, ToolParameter, ToolCallResult


class BaseTool(ABC):
    """Abstract base class for all agent tools."""

    def __init__(self):
        """Initialize the tool."""
        self._schema = self._build_schema()

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the tool name."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Return the tool description."""
        pass

    @abstractmethod
    def _get_parameters(self) -> Dict[str, ToolParameter]:
        """Return the tool parameters schema."""
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """
        Execute the tool with given arguments.

        Args:
            **kwargs: Tool-specific arguments

        Returns:
            Tool execution result

        Raises:
            ValueError: If arguments are invalid
            Exception: If execution fails
        """
        pass

    def _build_schema(self) -> ToolSchema:
        """Build the tool schema."""
        return ToolSchema(
            name=self.name,
            description=self.description,
            parameters=self._get_parameters()
        )

    @property
    def schema(self) -> ToolSchema:
        """Return the tool schema."""
        return self._schema

    async def call(self, arguments: Dict[str, Any]) -> ToolCallResult:
        """
        Call the tool with validation and error handling.

        Args:
            arguments: Dictionary of tool arguments

        Returns:
            ToolCallResult with execution result or error
        """
        try:
            # Validate required parameters
            required_params = [
                name for name, param in self._get_parameters().items()
                if param.required
            ]
            missing_params = set(required_params) - set(arguments.keys())
            if missing_params:
                raise ValueError(f"Missing required parameters: {missing_params}")

            # Execute the tool
            result = await self.execute(**arguments)

            return ToolCallResult(
                tool_name=self.name,
                success=True,
                result=result,
                error=None
            )
        except Exception as e:
            return ToolCallResult(
                tool_name=self.name,
                success=False,
                result=None,
                error=str(e)
            )

    def to_openai_function(self) -> Dict[str, Any]:
        """
        Convert tool schema to OpenAI function calling format.

        Returns:
            Dictionary in OpenAI function format with 'type' field
        """
        properties = {}
        required = []

        for param_name, param in self._get_parameters().items():
            param_def = {
                "type": param.type,
                "description": param.description
            }
            if param.enum:
                param_def["enum"] = param.enum

            properties[param_name] = param_def

            if param.required:
                required.append(param_name)

        return {
            "type": "function",  # Required by OpenAI API
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }
