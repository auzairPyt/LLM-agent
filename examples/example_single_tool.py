"""
Example: Single tool usage with the Agent.

This demonstrates using the agent with just one tool (MathTool).
"""
import asyncio
from src.agent.core import Agent
from src.tools.math import MathTool
from src.agent.trace import TraceLogger


async def main():
    """Run single tool example."""
    print("=" * 80)
    print("EXAMPLE: Single Tool Usage (MathTool)")
    print("=" * 80)
    print()

    # Initialize agent with only MathTool
    math_tool = MathTool()
    agent = Agent(tools=[math_tool])

    # Example task
    goal = "Calculate the result of (15 + 25) * 3 - 10"

    print(f"Goal: {goal}")
    print()
    print("Running agent...")
    print("-" * 80)
    print()

    # Run the agent
    result = await agent.run(goal=goal)

    # Display results
    print(f"\nStatus: {result.status}")
    print(f"Execution Time: {result.execution_time:.2f}s")
    print()
    print("Final Output:")
    print(result.output)
    print()
    print("=" * 80)
    print("EXECUTION TRACE")
    print("=" * 80)
    TraceLogger.print_trace(result.trace)


if __name__ == "__main__":
    asyncio.run(main())
