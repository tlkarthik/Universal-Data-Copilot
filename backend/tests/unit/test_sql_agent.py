"""Unit tests for SQL Generator Agent."""
import pytest
from app.agents.sql_agent import sql_agent
from app.agents.state import AgentState


class TestSQLAgent:
    """Test SQL Generator Agent."""

    def test_generate_sql_simple_query(self, initial_state, sample_intent, sample_query_plan):
        """Test generating SQL for simple query."""
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = [{
            "table": "supplier_master",
            "metadata": {
                "columns": ["supplier_id", "supplier_name", "region"],
                "primary_key": "supplier_id"
            }
        }]

        result = sql_agent.generate_sql(initial_state)

        assert result["sql"] is not None
        assert "SELECT" in result["sql"].upper()
        assert "supplier_master" in result["sql"].lower()
        assert result["error"] is None

    def test_sql_includes_limit(self, initial_state, sample_intent, sample_query_plan):
        """Test that generated SQL includes LIMIT clause."""
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = []

        result = sql_agent.generate_sql(initial_state)

        assert "LIMIT" in result["sql"].upper()

    def test_explanation_generated(self, initial_state, sample_intent, sample_query_plan):
        """Test that explanation is generated."""
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = []

        result = sql_agent.generate_sql(initial_state)

        assert result["explanation"] is not None
        assert len(result["explanation"]) > 0

    def test_sql_with_no_query_plan(self, initial_state):
        """Test error handling when no query plan provided."""
        initial_state["query_plan"] = None

        result = sql_agent.generate_sql(initial_state)

        assert result["error"] is not None

    def test_sql_with_error_state(self, initial_state):
        """Test that SQL agent skips if error already exists."""
        initial_state["error"] = "Previous error"

        result = sql_agent.generate_sql(initial_state)

        assert result["error"] == "Previous error"


class TestSQLValidation:
    """Test SQL validation and safety."""

    def test_sql_is_select_only(self, initial_state, sample_intent, sample_query_plan):
        """Test that generated SQL is SELECT only (no DML)."""
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = []

        result = sql_agent.generate_sql(initial_state)

        sql_upper = result["sql"].upper()
        assert "SELECT" in sql_upper
        assert "DELETE" not in sql_upper
        assert "UPDATE" not in sql_upper
        assert "INSERT" not in sql_upper
        assert "DROP" not in sql_upper

    def test_sql_has_safety_limit(self, initial_state, sample_intent, sample_query_plan):
        """Test that SQL has safety LIMIT even if not in plan."""
        sample_query_plan.limit = None
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = []

        result = sql_agent.generate_sql(initial_state)

        assert "LIMIT" in result["sql"].upper()

    def test_sql_max_limit_is_1000(self, initial_state, sample_intent, sample_query_plan):
        """Test that default LIMIT is 1000."""
        sample_query_plan.limit = None
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = []

        result = sql_agent.generate_sql(initial_state)

        assert "LIMIT 1000" in result["sql"] or "limit 1000" in result["sql"].lower()


class TestExplanationGeneration:
    """Test query explanation generation."""

    def test_explanation_mentions_entities(self, initial_state, sample_intent, sample_query_plan):
        """Test that explanation mentions queried entities."""
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = []

        result = sql_agent.generate_sql(initial_state)

        assert "supplier" in result["explanation"].lower()

    def test_explanation_mentions_filters(self, initial_state, sample_intent, sample_query_plan):
        """Test that explanation mentions filters."""
        sample_intent.filters = [{"field": "region", "operator": "=", "value": "APAC"}]
        initial_state["intent"] = sample_intent
        initial_state["query_plan"] = sample_query_plan
        initial_state["schema_context"] = []

        result = sql_agent.generate_sql(initial_state)

        assert "filter" in result["explanation"].lower() or "region" in result["explanation"].lower()
