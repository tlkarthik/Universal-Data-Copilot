"""Unit tests for Query Planner Agent."""
import pytest
from app.agents.planner_agent import planner_agent
from app.agents.state import AgentState


class TestPlannerAgent:
    """Test Query Planner Agent."""

    def test_create_plan_single_table(self, initial_state, sample_intent):
        """Test creating plan for single table query."""
        initial_state["intent"] = sample_intent

        result = planner_agent.create_plan(initial_state)

        assert result["query_plan"] is not None
        assert "supplier_master" in result["query_plan"].tables
        assert result["error"] is None

    def test_create_plan_with_filter(self, initial_state, sample_intent):
        """Test creating plan with filters."""
        sample_intent.filters = [{
            "field": "region",
            "operator": "=",
            "value": "APAC"
        }]
        initial_state["intent"] = sample_intent

        result = planner_agent.create_plan(initial_state)

        assert result["query_plan"] is not None
        assert len(result["query_plan"].filters) > 0

    def test_create_plan_with_aggregation(self, initial_state, sample_intent):
        """Test creating plan with aggregation."""
        sample_intent.aggregation = "count"
        sample_intent.dimensions = ["region"]
        initial_state["intent"] = sample_intent

        result = planner_agent.create_plan(initial_state)

        assert result["query_plan"] is not None
        assert len(result["query_plan"].group_by) > 0

    def test_schema_context_populated(self, initial_state, sample_intent):
        """Test that schema context is populated."""
        initial_state["intent"] = sample_intent

        result = planner_agent.create_plan(initial_state)

        assert result["schema_context"] is not None
        assert len(result["schema_context"]) > 0
        assert result["schema_context"][0]["table"] == "supplier_master"

    def test_plan_with_no_intent(self, initial_state):
        """Test error handling when no intent provided."""
        initial_state["intent"] = None

        result = planner_agent.create_plan(initial_state)

        assert result["error"] is not None

    def test_plan_with_error_state(self, initial_state):
        """Test that planner skips if error already exists."""
        initial_state["error"] = "Previous error"

        result = planner_agent.create_plan(initial_state)

        assert result["error"] == "Previous error"


class TestEntityTableMapping:
    """Test entity to table mapping logic."""

    def test_supplier_entity_maps_to_supplier_master(self, initial_state, sample_intent):
        """Test supplier entity maps to supplier_master table."""
        sample_intent.entities = ["supplier"]
        initial_state["intent"] = sample_intent

        result = planner_agent.create_plan(initial_state)

        assert "supplier_master" in result["query_plan"].tables

    def test_employee_entity_maps_to_employee_master(self, initial_state, sample_intent):
        """Test employee entity maps to employee_master table."""
        sample_intent.entities = ["employee"]
        initial_state["intent"] = sample_intent

        result = planner_agent.create_plan(initial_state)

        assert "employee_master" in result["query_plan"].tables

    def test_item_entity_maps_to_item_master(self, initial_state, sample_intent):
        """Test item entity maps to item_master table."""
        sample_intent.entities = ["item"]
        initial_state["intent"] = sample_intent

        result = planner_agent.create_plan(initial_state)

        assert "item_master" in result["query_plan"].tables
