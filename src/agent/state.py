"""
Agent state management.
"""
from typing import Any, Dict, List, Optional
from datetime import datetime
from src.schemas.agent_schemas import ExecutionStep


class AgentState:
    """Manages agent execution state."""

    def __init__(self, goal: str, context: Optional[str] = None):
        """
        Initialize agent state.

        Args:
            goal: Task goal
            context: Optional additional context
        """
        self.goal = goal
        self.context = context
        self.steps: List[ExecutionStep] = []
        self.current_step = 0
        self.start_time = datetime.utcnow()
        self.messages: List[Dict[str, str]] = []

        # Initialize with system and user messages
        self._initialize_messages()

    def _initialize_messages(self):
        """Initialize the conversation messages."""
        system_prompt = """You are an AI agent that can use tools to accomplish tasks.
You have access to various tools that you can call to help answer questions or complete tasks.
Think step by step and decide which tools to use.
When you have enough information to answer the user's question, provide a final answer."""

        self.messages.append({
            "role": "system",
            "content": system_prompt
        })

        user_message = f"Goal: {self.goal}"
        if self.context:
            user_message += f"\n\nContext: {self.context}"

        self.messages.append({
            "role": "user",
            "content": user_message
        })

    def add_step(
        self,
        action: str,
        tool_name: Optional[str] = None,
        tool_arguments: Optional[Dict[str, Any]] = None,
        tool_result: Optional[Any] = None,
        reasoning: Optional[str] = None,
        error: Optional[str] = None
    ) -> ExecutionStep:
        """
        Add an execution step to the state.

        Args:
            action: Action taken (tool_call, reasoning, final_answer)
            tool_name: Tool name if applicable
            tool_arguments: Tool arguments if applicable
            tool_result: Tool result if applicable
            reasoning: Agent reasoning
            error: Error message if applicable

        Returns:
            The created ExecutionStep
        """
        step = ExecutionStep(
            step_number=self.current_step,
            timestamp=datetime.utcnow(),
            action=action,
            tool_name=tool_name,
            tool_arguments=tool_arguments,
            tool_result=tool_result,
            reasoning=reasoning,
            error=error
        )

        self.steps.append(step)
        self.current_step += 1

        return step

    def add_message(self, role: str, content: str):
        """
        Add a message to the conversation history.

        Args:
            role: Message role (user, assistant, system, tool)
            content: Message content
        """
        self.messages.append({
            "role": role,
            "content": content
        })

    def add_tool_result_message(self, tool_call_id: str, tool_name: str, result: str):
        """
        Add a tool result message to the conversation.

        Args:
            tool_call_id: ID of the tool call
            tool_name: Name of the tool
            result: Tool result as string
        """
        self.messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "name": tool_name,
            "content": result
        })

    def get_execution_time(self) -> float:
        """
        Get total execution time in seconds.

        Returns:
            Execution time in seconds
        """
        return (datetime.utcnow() - self.start_time).total_seconds()

    def get_trace(self) -> List[ExecutionStep]:
        """
        Get the execution trace.

        Returns:
            List of execution steps
        """
        return self.steps

    def get_messages(self) -> List[Dict[str, str]]:
        """
        Get the conversation messages.

        Returns:
            List of messages
        """
        return self.messages
