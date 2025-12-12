"""
In-memory storage implementation for governance notes.
"""
from typing import Dict, List
from collections import defaultdict
from src.storage.base import BaseStorage


class InMemoryStorage(BaseStorage):
    """In-memory storage for governance notes."""

    def __init__(self):
        """Initialize in-memory storage."""
        self._storage: Dict[str, List[str]] = defaultdict(list)

    async def add_note(self, proposal_id: str, note: str) -> bool:
        """
        Add a governance note for a proposal.

        Args:
            proposal_id: Proposal identifier
            note: Note content

        Returns:
            True if successful
        """
        self._storage[proposal_id].append(note)
        return True

    async def get_notes(self, proposal_id: str) -> List[str]:
        """
        Get all notes for a proposal.

        Args:
            proposal_id: Proposal identifier

        Returns:
            List of notes
        """
        return self._storage.get(proposal_id, [])

    async def clear_notes(self, proposal_id: str) -> bool:
        """
        Clear all notes for a proposal.

        Args:
            proposal_id: Proposal identifier

        Returns:
            True if successful
        """
        if proposal_id in self._storage:
            del self._storage[proposal_id]
        return True

    async def get_all_proposals(self) -> List[str]:
        """
        Get all proposal IDs that have notes.

        Returns:
            List of proposal IDs
        """
        return list(self._storage.keys())


# Global storage instance
governance_storage = InMemoryStorage()
