"""
FastAPI request and response models.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class GovernanceNotesResponse(BaseModel):
    """Response for governance notes endpoint."""
    proposal_id: str = Field(..., description="Proposal identifier")
    notes: List[str] = Field(..., description="List of notes for this proposal")
    count: int = Field(..., description="Total number of notes")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
