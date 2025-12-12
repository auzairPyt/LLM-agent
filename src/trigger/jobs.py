"""
Trigger.dev job definitions for agent execution.
"""
from typing import Optional
from src.agent.core import Agent
from src.tools.web_search import WebSearchTool
from src.tools.math import MathTool
from src.tools.governance import GovernanceNoteTool


async def run_agent_task(
    goal: str,
    context: Optional[str] = None,
    tool_names: Optional[list] = None
) -> dict:
    """
    Trigger.dev job for running agent tasks.

    This function can be scheduled or triggered via Trigger.dev.

    Args:
        goal: Task goal
        context: Optional context
        tool_names: Optional list of tools to use

    Returns:
        Dictionary with execution result

    Example usage in trigger_config.py:
        @trigger.schedule(cron="0 * * * *")
        async def scheduled_agent_task():
            return await run_agent_task(
                goal="Check governance proposals and summarize",
                context="Focus on recent proposals"
            )
    """
    # Initialize tools
    tools = [
        WebSearchTool(use_mock=True),
        MathTool(),
        GovernanceNoteTool()
    ]

    # Initialize and run agent
    agent = Agent(tools=tools)
    result = await agent.run(
        goal=goal,
        context=context,
        tool_names=tool_names
    )

    # Convert to dict for serialization
    return {
        "status": result.status,
        "output": result.output,
        "execution_time": result.execution_time,
        "trace": [step.model_dump() for step in result.trace]
    }


async def scheduled_governance_check() -> dict:
    """
    Example scheduled job for governance checks.

    This demonstrates how the agent could be used for periodic
    automated tasks in an AI-led organization.

    Returns:
        Execution result
    """
    return await run_agent_task(
        goal="Review recent governance proposals and add summary notes",
        context="Focus on proposals from the last 24 hours"
    )


async def automated_research_task(topic: str) -> dict:
    """
    Automated research task using web search and summarization.

    Args:
        topic: Research topic

    Returns:
        Research results
    """
    return await run_agent_task(
        goal=f"Research '{topic}' and provide a comprehensive summary",
        tool_names=["web_search"]
    )
