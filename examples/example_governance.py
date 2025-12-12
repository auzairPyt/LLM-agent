"""
Example: Governance note tool usage.

This demonstrates using the GovernanceNoteTool to add notes
to proposals and retrieve them via the storage system.
"""
import asyncio
from src.agent.core import Agent
from src.tools.governance import GovernanceNoteTool
from src.storage.in_memory import governance_storage
from src.agent.trace import TraceLogger


async def main():
    """Run governance example."""
    print("=" * 80)
    print("EXAMPLE: Governance Note Tool")
    print("=" * 80)
    print()

    # Initialize agent with governance tool
    governance_tool = GovernanceNoteTool()
    agent = Agent(tools=[governance_tool])

    # Example 1: Add first note
    print("Task 1: Adding first governance note")
    print("-" * 80)

    result1 = await agent.run(
        goal="Add a governance note to proposal PROP-2024-001 saying 'Initial review: proposal looks promising'",
    )

    print(f"Status: {result1.status}")
    print(f"Output: {result1.output}")
    print()

    # Example 2: Add second note to same proposal
    print("Task 2: Adding second governance note")
    print("-" * 80)

    result2 = await agent.run(
        goal="Add a governance note to proposal PROP-2024-001 saying 'Technical review completed. Approved by engineering team.'",
    )

    print(f"Status: {result2.status}")
    print(f"Output: {result2.output}")
    print()

    # Example 3: Add note to different proposal
    print("Task 3: Adding note to different proposal")
    print("-" * 80)

    result3 = await agent.run(
        goal="Add a governance note to proposal PROP-2024-002 saying 'Requires further discussion in next meeting'",
    )

    print(f"Status: {result3.status}")
    print(f"Output: {result3.output}")
    print()

    # Display all stored notes
    print("=" * 80)
    print("STORED GOVERNANCE NOTES")
    print("=" * 80)
    print()

    all_proposals = await governance_storage.get_all_proposals()

    for proposal_id in all_proposals:
        notes = await governance_storage.get_notes(proposal_id)
        print(f"Proposal: {proposal_id}")
        print(f"Notes ({len(notes)}):")
        for i, note in enumerate(notes, 1):
            print(f"  {i}. {note}")
        print()

    # Show execution trace for last task
    print("=" * 80)
    print("EXECUTION TRACE (Last Task)")
    print("=" * 80)
    TraceLogger.print_trace(result3.trace)


if __name__ == "__main__":
    asyncio.run(main())
