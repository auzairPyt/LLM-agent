"""
Example: Multi-tool, multi-step usage with the Agent.

This demonstrates the agent using multiple tools in sequence
to accomplish a complex task.
"""
import asyncio
from src.agent.core import Agent
from src.tools.web_search import WebSearchTool
from src.tools.math import MathTool
from src.tools.governance import GovernanceNoteTool
from src.agent.trace import TraceLogger


async def main():
    """Run multi-tool example."""
    print("=" * 80)
    print("EXAMPLE: Multi-Tool, Multi-Step Usage")
    print("=" * 80)
    print()

    # Initialize agent with all tools
    web_search = WebSearchTool(use_mock=True)
    math_tool = MathTool()
    governance_tool = GovernanceNoteTool()

    agent = Agent(tools=[web_search, math_tool, governance_tool])

    # Complex task requiring multiple tools
    goal = """
    Research information about 'AI governance frameworks',
    then calculate how many results were found divided by 2,
    and finally add a governance note to proposal 'PROP-2024-001'
    summarizing the findings.
    """

    print("Goal:")
    print(goal)
    print()
    print("Running agent with multiple tools...")
    print("-" * 80)
    print()

    # Run the agent
    result = await agent.run(
        goal=goal,
        context="This is a research task for the O Ecosystem governance team"
    )

    # Display results
    print(f"\nStatus: {result.status}")
    print(f"Execution Time: {result.execution_time:.2f}s")
    print(f"Steps Taken: {len(result.trace)}")
    print()
    print("Final Output:")
    print(result.output)
    print()
    print("=" * 80)
    print("EXECUTION TRACE")
    print("=" * 80)
    TraceLogger.print_trace(result.trace)

    # Show tools used
    print()
    print("=" * 80)
    print("TOOLS USED")
    print("=" * 80)
    tools_used = set()
    for step in result.trace:
        if step.tool_name:
            tools_used.add(step.tool_name)

    for tool in tools_used:
        print(f"  - {tool}")


if __name__ == "__main__":
    asyncio.run(main())
