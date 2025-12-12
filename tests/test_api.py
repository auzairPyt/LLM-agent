"""
Unit tests for FastAPI endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from src.api.main import app
from src.schemas.agent_schemas import AgentResult, ExecutionStep


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestHealthEndpoints:
    """Tests for health check endpoints."""

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestRunTaskEndpoint:
    """Tests for /run-task endpoint."""

    @patch("src.api.main.agent")
    def test_run_task_success(self, mock_agent, client):
        """Test successful task execution."""
        # Mock agent response
        mock_result = AgentResult(
            status="success",
            output="Task completed successfully",
            trace=[],
            execution_time=1.5
        )
        mock_agent.run = AsyncMock(return_value=mock_result)

        # Make request
        response = client.post(
            "/run-task",
            json={
                "goal": "Test task",
                "context": "Test context"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["result"]["status"] == "success"
        assert data["result"]["output"] == "Task completed successfully"

    def test_run_task_missing_goal(self, client):
        """Test request with missing goal."""
        response = client.post(
            "/run-task",
            json={}
        )

        assert response.status_code == 422  # Validation error

    @patch("src.api.main.agent")
    def test_run_task_with_specific_tools(self, mock_agent, client):
        """Test task with specific tools."""
        mock_result = AgentResult(
            status="success",
            output="Math result: 4",
            trace=[],
            execution_time=0.5
        )
        mock_agent.run = AsyncMock(return_value=mock_result)

        response = client.post(
            "/run-task",
            json={
                "goal": "Calculate 2 + 2",
                "tools": ["math_eval"]
            }
        )

        assert response.status_code == 200
        # Verify agent.run was called with tool_names
        mock_agent.run.assert_called_once()
        call_kwargs = mock_agent.run.call_args.kwargs
        assert call_kwargs["tool_names"] == ["math_eval"]


class TestGovernanceEndpoints:
    """Tests for governance note endpoints."""

    def test_get_governance_notes_empty(self, client):
        """Test getting notes for proposal with no notes."""
        response = client.get("/governance-notes/EMPTY-PROPOSAL")
        assert response.status_code == 200
        data = response.json()
        assert data["proposal_id"] == "EMPTY-PROPOSAL"
        assert data["notes"] == []
        assert data["count"] == 0

    @pytest.mark.asyncio
    async def test_get_governance_notes_with_data(self, client):
        """Test getting notes after adding some."""
        from src.storage.in_memory import governance_storage

        # Add test notes
        await governance_storage.add_note("TEST-PROP", "Note 1")
        await governance_storage.add_note("TEST-PROP", "Note 2")

        response = client.get("/governance-notes/TEST-PROP")
        assert response.status_code == 200
        data = response.json()
        assert data["proposal_id"] == "TEST-PROP"
        assert len(data["notes"]) == 2
        assert data["count"] == 2

        # Cleanup
        await governance_storage.clear_notes("TEST-PROP")

    @pytest.mark.asyncio
    async def test_list_all_proposals(self, client):
        """Test listing all proposals."""
        from src.storage.in_memory import governance_storage

        # Add notes to multiple proposals
        await governance_storage.add_note("PROP-A", "Note A")
        await governance_storage.add_note("PROP-B", "Note B")

        response = client.get("/governance-notes")
        assert response.status_code == 200
        data = response.json()
        assert "proposals" in data
        assert "count" in data
        assert "PROP-A" in data["proposals"]
        assert "PROP-B" in data["proposals"]

        # Cleanup
        await governance_storage.clear_notes("PROP-A")
        await governance_storage.clear_notes("PROP-B")
