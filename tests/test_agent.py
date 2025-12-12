"""
Unit tests for agent core functionality.
"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from src.agent.core import Agent
from src.agent.state import AgentState
from src.tools.math import MathTool


class TestAgentState:
    """Tests for AgentState."""

    def test_initialization(self):
        """Test state initialization."""
        state = AgentState(goal="Test goal", context="Test context")

        assert state.goal == "Test goal"
        assert state.context == "Test context"
        assert state.current_step == 0
        assert len(state.steps) == 0
        assert len(state.messages) == 2  # System + user message

    def test_add_step(self):
        """Test adding execution steps."""
        state = AgentState(goal="Test")

        step = state.add_step(
            action="tool_call",
            tool_name="test_tool",
            tool_arguments={"arg": "value"}
        )

        assert step.step_number == 0
        assert step.action == "tool_call"
        assert step.tool_name == "test_tool"
        assert state.current_step == 1

    def test_add_message(self):
        """Test adding messages."""
        state = AgentState(goal="Test")
        initial_count = len(state.messages)

        state.add_message("assistant", "Test response")

        assert len(state.messages) == initial_count + 1
        assert state.messages[-1]["role"] == "assistant"
        assert state.messages[-1]["content"] == "Test response"

    def test_execution_time(self):
        """Test execution time tracking."""
        state = AgentState(goal="Test")
        execution_time = state.get_execution_time()

        assert execution_time >= 0
        assert isinstance(execution_time, float)


class TestAgent:
    """Tests for Agent core."""

    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        client = AsyncMock()
        return client

    @pytest.fixture
    def agent_with_math_tool(self, mock_llm_client):
        """Create agent with math tool."""
        math_tool = MathTool()
        agent = Agent(llm_client=mock_llm_client, tools=[math_tool])
        return agent

    def test_agent_initialization(self):
        """Test agent initialization."""
        agent = Agent()

        assert agent.llm_client is not None
        assert isinstance(agent.tools, dict)
        assert agent.max_steps > 0

    def test_register_tool(self):
        """Test tool registration."""
        agent = Agent()
        math_tool = MathTool()

        agent.register_tool(math_tool)

        assert math_tool.name in agent.tools
        assert agent.tools[math_tool.name] == math_tool

    def test_get_tool_definitions(self):
        """Test tool definition generation."""
        math_tool = MathTool()
        agent = Agent(tools=[math_tool])

        definitions = agent.get_tool_definitions()

        assert isinstance(definitions, list)
        assert len(definitions) == 1
        assert definitions[0]["name"] == "math_eval"

    @pytest.mark.asyncio
    async def test_run_with_final_answer(self, agent_with_math_tool, mock_llm_client):
        """Test agent run with direct answer (no tool calls)."""
        # Mock LLM response with no tool calls
        mock_llm_client.generate_response.return_value = {
            "content": "The answer is 42",
            "tool_calls": [],
            "finish_reason": "stop"
        }

        result = await agent_with_math_tool.run(goal="What is the meaning of life?")

        assert result.status == "success"
        assert result.output == "The answer is 42"
        assert len(result.trace) > 0

    @pytest.mark.asyncio
    async def test_run_with_tool_call(self, agent_with_math_tool, mock_llm_client):
        """Test agent run with tool call."""
        # First call: LLM decides to use tool
        mock_llm_client.generate_response.side_effect = [
            {
                "content": "",
                "tool_calls": [{
                    "id": "call_123",
                    "type": "function",
                    "function": {
                        "name": "math_eval",
                        "arguments": {"expression": "2 + 2"}
                    }
                }],
                "finish_reason": "tool_calls"
            },
            # Second call: LLM provides final answer after tool result
            {
                "content": "The result is 4",
                "tool_calls": [],
                "finish_reason": "stop"
            }
        ]

        result = await agent_with_math_tool.run(goal="Calculate 2 + 2")

        assert result.status == "success"
        assert "4" in result.output
        assert len(result.trace) >= 2  # At least tool call and final answer

    @pytest.mark.asyncio
    async def test_filter_tools(self, agent_with_math_tool):
        """Test tool filtering."""
        # Filter to only math_eval
        filtered = agent_with_math_tool._filter_tools(["math_eval"])
        assert len(filtered) == 1
        assert "math_eval" in filtered

        # No filter - all tools
        all_tools = agent_with_math_tool._filter_tools(None)
        assert all_tools == agent_with_math_tool.tools

    @pytest.mark.asyncio
    async def test_execute_tool_not_found(self, agent_with_math_tool):
        """Test executing non-existent tool."""
        result = await agent_with_math_tool._execute_tool(
            "nonexistent_tool",
            {},
            agent_with_math_tool.tools
        )

        assert result.success is False
        assert "not found" in result.error.lower()

    @pytest.mark.asyncio
    async def test_max_steps_limit(self, agent_with_math_tool, mock_llm_client):
        """Test max steps limit."""
        # Mock LLM to always request tool calls (infinite loop scenario)
        mock_llm_client.generate_response.return_value = {
            "content": "",
            "tool_calls": [{
                "id": "call_123",
                "type": "function",
                "function": {
                    "name": "math_eval",
                    "arguments": {"expression": "1 + 1"}
                }
            }],
            "finish_reason": "tool_calls"
        }

        # Set low max_steps for testing
        agent_with_math_tool.max_steps = 3

        result = await agent_with_math_tool.run(goal="Keep calculating")

        assert result.status == "partial"
        assert len(result.trace) <= 3
