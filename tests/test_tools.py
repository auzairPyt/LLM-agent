"""
Unit tests for agent tools.
"""
import pytest
from src.tools.math import MathTool
from src.tools.web_search import WebSearchTool
from src.tools.governance import GovernanceNoteTool
from src.storage.in_memory import InMemoryStorage


class TestMathTool:
    """Tests for MathTool."""

    @pytest.fixture
    def math_tool(self):
        """Create MathTool instance."""
        return MathTool()

    @pytest.mark.asyncio
    async def test_basic_arithmetic(self, math_tool):
        """Test basic arithmetic operations."""
        result = await math_tool.execute(expression="2 + 2")
        assert result == 4

        result = await math_tool.execute(expression="10 - 3")
        assert result == 7

        result = await math_tool.execute(expression="5 * 4")
        assert result == 20

        result = await math_tool.execute(expression="15 / 3")
        assert result == 5

    @pytest.mark.asyncio
    async def test_complex_expression(self, math_tool):
        """Test complex mathematical expressions."""
        result = await math_tool.execute(expression="(10 + 5) * 2 - 8")
        assert result == 22

    @pytest.mark.asyncio
    async def test_functions(self, math_tool):
        """Test mathematical functions."""
        result = await math_tool.execute(expression="abs(-5)")
        assert result == 5

        result = await math_tool.execute(expression="max(10, 20, 5)")
        assert result == 20

    @pytest.mark.asyncio
    async def test_division_by_zero(self, math_tool):
        """Test division by zero handling."""
        with pytest.raises(ValueError, match="Division by zero"):
            await math_tool.execute(expression="10 / 0")

    @pytest.mark.asyncio
    async def test_invalid_expression(self, math_tool):
        """Test invalid expression handling."""
        with pytest.raises(ValueError):
            await math_tool.execute(expression="invalid_expression")

    @pytest.mark.asyncio
    async def test_call_method(self, math_tool):
        """Test the call method with validation."""
        result = await math_tool.call({"expression": "2 + 2"})
        assert result.success is True
        assert result.result == 4

        # Test missing parameter
        result = await math_tool.call({})
        assert result.success is False
        assert "Missing required parameters" in result.error


class TestWebSearchTool:
    """Tests for WebSearchTool."""

    @pytest.fixture
    def web_search_tool(self):
        """Create WebSearchTool instance."""
        return WebSearchTool(use_mock=True)

    @pytest.mark.asyncio
    async def test_mock_search(self, web_search_tool):
        """Test mock search functionality."""
        results = await web_search_tool.execute(
            query="Python programming",
            max_results=3
        )

        assert isinstance(results, list)
        assert len(results) == 3

        # Check result structure
        for result in results:
            assert "title" in result
            assert "snippet" in result
            assert "url" in result
            assert "Python programming" in result["title"] or "Python programming" in result["snippet"]

    @pytest.mark.asyncio
    async def test_search_result_limit(self, web_search_tool):
        """Test max_results parameter."""
        results = await web_search_tool.execute(
            query="test",
            max_results=2
        )
        assert len(results) == 2

    @pytest.mark.asyncio
    async def test_tool_schema(self, web_search_tool):
        """Test tool schema generation."""
        schema = web_search_tool.to_openai_function()
        assert schema["name"] == "web_search"
        assert "query" in schema["parameters"]["properties"]


class TestGovernanceNoteTool:
    """Tests for GovernanceNoteTool."""

    @pytest.fixture
    def governance_tool(self):
        """Create GovernanceNoteTool instance."""
        return GovernanceNoteTool()

    @pytest.fixture
    def storage(self):
        """Create fresh storage instance."""
        return InMemoryStorage()

    @pytest.mark.asyncio
    async def test_add_note(self, governance_tool):
        """Test adding governance note."""
        result = await governance_tool.execute(
            proposal_id="TEST-001",
            note="This is a test note"
        )

        assert result["status"] == "success"
        assert result["proposal_id"] == "TEST-001"
        assert result["total_notes"] == 1

    @pytest.mark.asyncio
    async def test_multiple_notes(self, governance_tool, storage):
        """Test adding multiple notes to same proposal."""
        await storage.add_note("TEST-002", "Note 1")
        await storage.add_note("TEST-002", "Note 2")

        notes = await storage.get_notes("TEST-002")
        assert len(notes) == 2
        assert "Note 1" in notes
        assert "Note 2" in notes

    @pytest.mark.asyncio
    async def test_storage_retrieval(self, storage):
        """Test storage retrieval functionality."""
        await storage.add_note("PROP-001", "First note")
        await storage.add_note("PROP-001", "Second note")
        await storage.add_note("PROP-002", "Another note")

        # Get notes for specific proposal
        notes = await storage.get_notes("PROP-001")
        assert len(notes) == 2

        # Get all proposals
        proposals = await storage.get_all_proposals()
        assert len(proposals) == 2
        assert "PROP-001" in proposals
        assert "PROP-002" in proposals

    @pytest.mark.asyncio
    async def test_clear_notes(self, storage):
        """Test clearing notes."""
        await storage.add_note("PROP-003", "Note to clear")
        await storage.clear_notes("PROP-003")

        notes = await storage.get_notes("PROP-003")
        assert len(notes) == 0
