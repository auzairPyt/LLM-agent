"""
Governance note tool for adding notes to proposals.
"""
from typing import Dict
from src.tools.base import BaseTool
from src.schemas.tool_schemas import ToolParameter
from src.storage.in_memory import governance_storage


class GovernanceNoteTool(BaseTool):
    """Tool for adding governance notes to proposals."""

    @property
    def name(self) -> str:
        return "add_governance_note"

    @property
    def description(self) -> str:
        return "Add a governance note to a specific proposal. This is useful for documenting decisions, concerns, or action items related to a proposal."

    def _get_parameters(self) -> Dict[str, ToolParameter]:
        return {
            "proposal_id": ToolParameter(
                type="string",
                description="The unique identifier of the proposal",
                required=True
            ),
            "note": ToolParameter(
                type="string",
                description="The governance note content to add",
                required=True
            )
        }

    async def execute(self, proposal_id: str, note: str) -> Dict[str, str]:
        """
        Execute governance note addition.

        Args:
            proposal_id: Proposal identifier
            note: Note content

        Returns:
            Confirmation message with proposal_id and note count
        """
        # Add note to storage
        await governance_storage.add_note(proposal_id, note)

        # Get total note count for this proposal
        all_notes = await governance_storage.get_notes(proposal_id)
        note_count = len(all_notes)

        return {
            "status": "success",
            "proposal_id": proposal_id,
            "note_added": note,
            "total_notes": note_count,
            "message": f"Successfully added note to proposal {proposal_id}. Total notes: {note_count}"
        }
