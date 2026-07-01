"""Unit tests for Intent Extraction Agent."""
import pytest
from app.agents.intent_agent import intent_agent
from app.agents.state import AgentState


class TestIntentAgent:
    """Test Intent Extraction Agent."""

    def test_extract_intent_simple_list(self, initial_state):
        """Test extracting intent from simple list query."""
        initial_state["question"] = "List all suppliers"

        result = intent_agent.extract_intent(initial_state)

        assert result["intent"] is not None
        assert "supplier" in result["intent"].entities
        assert result["error"] is None

    def test_extract_intent_with_filter(self, initial_state):
        """Test extracting intent with filter."""
        initial_state["question"] = "Show suppliers in APAC region"

        result = intent_agent.extract_intent(initial_state)

        assert result["intent"] is not None
        assert "supplier" in result["intent"].entities
        assert len(result["intent"].filters) > 0
        # Check if region filter exists
        region_filter = next((f for f in result["intent"].filters if f.get("field") == "region"), None)
        assert region_filter is not None

    def test_extract_intent_with_aggregation(self, initial_state):
        """Test extracting intent with aggregation."""
        initial_state["question"] = "Count employees by department"

        result = intent_agent.extract_intent(initial_state)

        assert result["intent"] is not None
        assert result["intent"].aggregation in ["count", "COUNT"]
        assert "department" in result["intent"].dimensions

    def test_extract_intent_with_limit(self, initial_state):
        """Test extracting intent with limit."""
        initial_state["question"] = "Show top 10 suppliers by region"

        result = intent_agent.extract_intent(initial_state)

        assert result["intent"] is not None
        assert result["intent"].limit == 10
        assert result["intent"].sort_order == "desc"

    def test_extract_intent_complex_query(self, initial_state):
        """Test extracting intent from complex query."""
        initial_state["question"] = "Show top 5 suppliers in APAC with risk score above 70"

        result = intent_agent.extract_intent(initial_state)

        assert result["intent"] is not None
        assert "supplier" in result["intent"].entities
        assert result["intent"].limit == 5
        assert len(result["intent"].filters) >= 2  # region and risk_score

    def test_confidence_score_set(self, initial_state):
        """Test that confidence score is set."""
        result = intent_agent.extract_intent(initial_state)

        assert "confidence" in result
        assert result["confidence"] > 0
        assert result["confidence"] <= 1.0


@pytest.mark.asyncio
class TestIntentAgentAsync:
    """Test Intent Agent with async operations."""

    async def test_extract_intent_async(self, initial_state):
        """Test intent extraction works in async context."""
        result = intent_agent.extract_intent(initial_state)

        assert result["intent"] is not None
        assert result["error"] is None
