"""
Core Agent implementation.
"""
import json
from typing import Dict, List, Optional
from src.agent.state import AgentState
from src.llm.base import BaseLLMClient
from src.llm.vercel_client import VercelAIClient
from src.tools.base import BaseTool
from src.schemas.agent_schemas import AgentResult
from src.config.settings import settings


class Agent:
    """
    Core Agent class for executing tasks with LLM and tools.
    """

    def __init__(
        self,
        llm_client: Optional[BaseLLMClient] = None,
        tools: Optional[List[BaseTool]] = None,
        max_steps: int = None
    ):
        """
        Initialize the Agent.

        Args:
            llm_client: LLM client to use (defaults to VercelAIClient)
            tools: List of tools available to the agent
            max_steps: Maximum execution steps (defaults to settings)
        """
        self.llm_client = llm_client or VercelAIClient()
        self.tools: Dict[str, BaseTool] = {}
        self.max_steps = max_steps or settings.max_agent_steps

        if tools:
            for tool in tools:
                self.tools[tool.name] = tool

    def register_tool(self, tool: BaseTool):
        """
        Register a tool with the agent.

        Args:
            tool: Tool to register
        """
        self.tools[tool.name] = tool

    def get_tool_definitions(self) -> List[Dict]:
        """
        Get tool definitions in OpenAI function format.

        Returns:
            List of tool definitions
        """
        return [tool.to_openai_function() for tool in self.tools.values()]

    async def run(
        self,
        goal: str,
        context: Optional[str] = None,
        tool_names: Optional[List[str]] = None
    ) -> AgentResult:
        """
        Run the agent to accomplish a goal.

        Args:
            goal: Task goal
            context: Optional context
            tool_names: Optional list of specific tools to use

        Returns:
            AgentResult with output and execution trace
        """
        # Initialize state
        state = AgentState(goal=goal, context=context)

        # Filter tools if specific ones requested
        available_tools = self._filter_tools(tool_names)

        # Get tool definitions
        tool_definitions = [tool.to_openai_function() for tool in available_tools.values()]

        try:
            # Main execution loop
            for step in range(self.max_steps):
                # Get LLM response
                response = await self.llm_client.generate_response(
                    messages=state.get_messages(),
                    tools=tool_definitions if tool_definitions else None,
                    temperature=0.7
                )

                # Check if LLM wants to call tools
                if response.get("tool_calls"):
                    # Add assistant message with all tool calls FIRST
                    # This is required by OpenAI API format
                    assistant_message = {
                        "role": "assistant",
                        "content": response.get("content") or "",
                        "tool_calls": []
                    }

                    # Build tool_calls for assistant message
                    for tool_call in response["tool_calls"]:
                        assistant_message["tool_calls"].append({
                            "id": tool_call["id"],
                            "type": tool_call["type"],
                            "function": {
                                "name": tool_call["function"]["name"],
                                "arguments": json.dumps(tool_call["function"]["arguments"])
                            }
                        })

                    # Add assistant message with tool calls
                    state.messages.append(assistant_message)

                    # NOW process each tool call
                    for tool_call in response["tool_calls"]:
                        function_name = tool_call["function"]["name"]
                        arguments = tool_call["function"]["arguments"]

                        # Execute tool
                        tool_result = await self._execute_tool(
                            function_name,
                            arguments,
                            available_tools
                        )

                        # Add tool result to state
                        state.add_step(
                            action="tool_call",
                            tool_name=function_name,
                            tool_arguments=arguments,
                            tool_result=tool_result.result if tool_result.success else None,
                            error=tool_result.error if not tool_result.success else None
                        )

                        # Add tool result message
                        result_content = json.dumps(tool_result.result) if tool_result.success else f"Error: {tool_result.error}"
                        state.add_tool_result_message(
                            tool_call_id=tool_call["id"],
                            tool_name=function_name,
                            result=result_content
                        )

                else:
                    # LLM provided final answer
                    final_output = response.get("content", "")

                    # Add final answer to trace
                    state.add_step(
                        action="final_answer",
                        reasoning=final_output
                    )

                    # Add assistant message
                    state.add_message("assistant", final_output)

                    # Return successful result
                    return AgentResult(
                        status="success",
                        output=final_output,
                        trace=state.get_trace(),
                        execution_time=state.get_execution_time()
                    )

            # Max steps reached
            return AgentResult(
                status="partial",
                output="Maximum execution steps reached. Task may be incomplete.",
                trace=state.get_trace(),
                execution_time=state.get_execution_time()
            )

        except Exception as e:
            # Error during execution
            state.add_step(
                action="error",
                error=str(e)
            )

            return AgentResult(
                status="error",
                output=f"Agent execution failed: {str(e)}",
                trace=state.get_trace(),
                execution_time=state.get_execution_time()
            )

    def _filter_tools(self, tool_names: Optional[List[str]]) -> Dict[str, BaseTool]:
        """
        Filter tools based on requested names.

        Args:
            tool_names: Optional list of tool names

        Returns:
            Dictionary of filtered tools
        """
        if not tool_names:
            return self.tools

        filtered = {}
        for name in tool_names:
            if name in self.tools:
                filtered[name] = self.tools[name]

        return filtered

    async def _execute_tool(
        self,
        tool_name: str,
        arguments: Dict,
        available_tools: Dict[str, BaseTool]
    ):
        """
        Execute a tool with given arguments.

        Args:
            tool_name: Tool name
            arguments: Tool arguments
            available_tools: Available tools

        Returns:
            ToolCallResult
        """
        if tool_name not in available_tools:
            from src.schemas.tool_schemas import ToolCallResult
            return ToolCallResult(
                tool_name=tool_name,
                success=False,
                result=None,
                error=f"Tool '{tool_name}' not found"
            )

        tool = available_tools[tool_name]
        return await tool.call(arguments)
