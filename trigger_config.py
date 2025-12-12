"""
Trigger.dev configuration and job registration.

This file demonstrates how to integrate the Agent Execution Core
with Trigger.dev for scheduled and event-driven tasks.

Setup:
1. Install trigger: pip install trigger
2. Set TRIGGER_API_KEY in .env
3. Run: trigger dev (for development)
4. Deploy: trigger deploy (for production)

Documentation: https://trigger.dev/docs
"""

# Example Trigger.dev setup (commented out as it requires actual Trigger.dev account)

"""
from trigger import Trigger
from src.trigger.jobs import run_agent_task, scheduled_governance_check
from src.config.settings import settings

# Initialize Trigger.dev client
trigger = Trigger(
    api_key=settings.trigger_api_key,
    api_url=settings.trigger_api_url
)


# Example 1: HTTP-triggered agent task
@trigger.http("agent-task")
async def http_agent_task(payload: dict):
    '''
    HTTP endpoint for triggering agent tasks.

    POST to: https://api.trigger.dev/api/v1/runs/agent-task
    Body: {
        "goal": "Your task goal",
        "context": "Optional context",
        "tools": ["web_search", "math_eval"]
    }
    '''
    return await run_agent_task(
        goal=payload.get("goal"),
        context=payload.get("context"),
        tool_names=payload.get("tools")
    )


# Example 2: Scheduled governance check (runs hourly)
@trigger.schedule("0 * * * *")  # Every hour
async def hourly_governance_check():
    '''
    Scheduled job that runs every hour to check governance proposals.
    '''
    return await scheduled_governance_check()


# Example 3: Event-driven agent task
@trigger.on("proposal.created")
async def on_proposal_created(event: dict):
    '''
    Triggered when a new proposal is created.

    Event payload: {
        "proposal_id": "prop-123",
        "title": "New Proposal",
        "description": "..."
    }
    '''
    proposal_id = event.get("proposal_id")
    title = event.get("title")

    return await run_agent_task(
        goal=f"Analyze proposal '{title}' and add governance notes",
        context=f"Proposal ID: {proposal_id}",
        tool_names=["web_search", "add_governance_note"]
    )


# Example 4: Webhook-triggered research
@trigger.webhook("research-request")
async def webhook_research(payload: dict):
    '''
    Webhook endpoint for research requests.

    POST to webhook URL with:
    {
        "topic": "Research topic",
        "depth": "basic|comprehensive"
    }
    '''
    topic = payload.get("topic")
    depth = payload.get("depth", "basic")

    goal = f"Research '{topic}' and provide a {depth} summary"

    return await run_agent_task(
        goal=goal,
        tool_names=["web_search", "math_eval"]
    )


# Example 5: Delayed/scheduled task
@trigger.delay("agent-task-delayed")
async def delayed_agent_task(payload: dict, delay_seconds: int = 0):
    '''
    Run an agent task with a delay.

    Usage:
        await trigger.send("agent-task-delayed", {
            "goal": "Your task",
            "delay_seconds": 300  # 5 minutes
        })
    '''
    return await run_agent_task(
        goal=payload.get("goal"),
        context=payload.get("context"),
        tool_names=payload.get("tools")
    )
"""

# Placeholder main function for demonstration
if __name__ == "__main__":
    print("Trigger.dev configuration template")
    print("Uncomment and configure the examples above to use Trigger.dev")
    print("\nSteps to integrate:")
    print("1. Sign up at https://trigger.dev")
    print("2. Get your API key")
    print("3. Add TRIGGER_API_KEY to .env")
    print("4. Uncomment the job definitions above")
    print("5. Run: trigger dev")
