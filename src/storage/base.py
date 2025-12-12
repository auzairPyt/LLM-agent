"""
Base storage interface.
"""
from abc import ABC, abstractmethod
from typing import List


class BaseStorage(ABC):
    """Abstract base class for storage implementations."""

    @abstractmethod
    async def add_note(self, proposal_id: str, note: str) -> bool:
        """
        Add a governance note for a proposal.

        Args:
            proposal_id: Proposal identifier
            note: Note content

        Returns:
            True if successful
        """
        pass

    @abstractmethod
    async def get_notes(self, proposal_id: str) -> List[str]:
        """
        Get all notes for a proposal.

        Args:
            proposal_id: Proposal identifier

        Returns:
            List of notes
        """
        pass

    @abstractmethod
    async def clear_notes(self, proposal_id: str) -> bool:
        """
        Clear all notes for a proposal.

        Args:
            proposal_id: Proposal identifier

        Returns:
            True if successful
        """
        pass

    @abstractmethod
    async def get_all_proposals(self) -> List[str]:
        """
        Get all proposal IDs that have notes.

        Returns:
            List of proposal IDs
        """
        pass
