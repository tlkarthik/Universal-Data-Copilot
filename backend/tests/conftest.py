"""Pytest configuration and fixtures."""
import pytest
from app.agents.state import AgentState
from app.models import Intent, QueryPlan


@pytest.fixture
def sample_question():
    """Sample natural language question."""
    return "Show top 10 suppliers by region"


@pytest.fixture
def sample_intent():
    """Sample extracted intent."""
    return Intent(
        entities=["supplier"],
        metric=None,
        aggregation="count",
        dimensions=["region"],
        filters=[],
        time_period=None,
        limit=10,
        sort_order="desc"
    )


@pytest.fixture
def sample_query_plan():
    """Sample query execution plan."""
    return QueryPlan(
        tables=["supplier_master"],
        joins=[],
        columns=["supplier_master.region", "COUNT(*) as count"],
        filters=[],
        group_by=["supplier_master.region"],
        order_by="count DESC",
        limit=10
    )


@pytest.fixture
def initial_state(sample_question):
    """Initial agent state."""
    return AgentState(
        question=sample_question,
        intent=None,
        query_plan=None,
        schema_context=None,
        sql=None,
        explanation=None,
        results=None,
        error=None,
        confidence=0.0,
        execution_time_ms=0.0
    )
