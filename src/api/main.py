"""
FastAPI application for Agent service.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.agent.core import Agent
from src.tools.web_search import WebSearchTool
from src.tools.math import MathTool
from src.tools.governance import GovernanceNoteTool
from src.schemas.agent_schemas import RunTaskRequest, RunTaskResponse
from src.api.models import GovernanceNotesResponse, HealthResponse
from src.storage.in_memory import governance_storage
from src.config.settings import settings

# Initialize FastAPI app
app = FastAPI(
    title="Agent Execution Core API",
    description="LLM Agent service for the O Ecosystem",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize tools
web_search_tool = WebSearchTool(use_mock=True)
math_tool = MathTool()
governance_tool = GovernanceNoteTool()

# Initialize agent
agent = Agent(tools=[web_search_tool, math_tool, governance_tool])


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return HealthResponse(
        status="healthy",
        version="1.0.0"
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0"
    )


@app.post("/run-task", response_model=RunTaskResponse)
async def run_task(request: RunTaskRequest):
    """
    Execute an agent task.

    Args:
        request: Task request with goal, context, and optional tools

    Returns:
        Agent execution result with trace

    Raises:
        HTTPException: If task execution fails
    """
    try:
        # Run the agent
        result = await agent.run(
            goal=request.goal,
            context=request.context,
            tool_names=request.tools
        )

        return RunTaskResponse(result=result)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Task execution failed: {str(e)}"
        )


@app.get("/governance-notes/{proposal_id}", response_model=GovernanceNotesResponse)
async def get_governance_notes(proposal_id: str):
    """
    Get all governance notes for a proposal.

    Args:
        proposal_id: Proposal identifier

    Returns:
        All notes for the proposal

    Raises:
        HTTPException: If retrieval fails
    """
    try:
        notes = await governance_storage.get_notes(proposal_id)

        return GovernanceNotesResponse(
            proposal_id=proposal_id,
            notes=notes,
            count=len(notes)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve notes: {str(e)}"
        )


@app.get("/governance-notes")
async def list_all_proposals():
    """
    List all proposals that have governance notes.

    Returns:
        List of proposal IDs
    """
    try:
        proposals = await governance_storage.get_all_proposals()
        return {
            "proposals": proposals,
            "count": len(proposals)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve proposals: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port
    )
