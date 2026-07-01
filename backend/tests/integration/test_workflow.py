"""Integration tests for end-to-end workflow."""
import pytest
from app.agents import process_query


@pytest.mark.integration
@pytest.mark.asyncio
class TestWorkflowIntegration:
    """Test complete workflow from question to results."""

    async def test_end_to_end_simple_query(self):
        """Test complete workflow with simple query."""
        question = "Show top 10 suppliers by region"

        result = await process_query(question)

        assert result["error"] is None
        assert result["intent"] is not None
        assert result["query_plan"] is not None
        assert result["sql"] is not None
        assert result["explanation"] is not None
        # Note: results may be None if Snowflake not available in test env

    async def test_end_to_end_with_filter(self):
        """Test workflow with filtered query."""
        question = "List suppliers in APAC region"

        result = await process_query(question)

        assert result["error"] is None
        assert result["intent"] is not None
        assert "supplier" in result["intent"].entities

    async def test_end_to_end_aggregation(self):
        """Test workflow with aggregation."""
        question = "Count employees by department"

        result = await process_query(question)

        assert result["error"] is None
        assert result["intent"] is not None
        assert result["sql"] is not None
        assert "GROUP BY" in result["sql"].upper() or "group by" in result["sql"].lower()

    async def test_workflow_sets_confidence(self):
        """Test that workflow sets confidence score."""
        question = "Show top 10 suppliers"

        result = await process_query(question)

        assert "confidence" in result
        assert result["confidence"] >= 0.0
        assert result["confidence"] <= 1.0

    async def test_workflow_measures_execution_time(self):
        """Test that execution time is measured."""
        question = "List all suppliers"

        result = await process_query(question)

        assert "execution_time_ms" in result
        # Execution time should be >= 0
        assert result["execution_time_ms"] >= 0


@pytest.mark.integration
@pytest.mark.slow
@pytest.mark.asyncio
class TestWorkflowWithSnowflake:
    """Test workflow with actual Snowflake execution."""

    @pytest.mark.skipif(
        not pytest.config.getoption("--snowflake"),
        reason="Requires --snowflake flag and Snowflake connection"
    )
    async def test_query_returns_results(self):
        """Test that query returns actual results from Snowflake."""
        question = "Show top 10 suppliers by region"

        result = await process_query(question)

        assert result["error"] is None
        assert result["results"] is not None
        assert len(result["results"]) > 0

    @pytest.mark.skipif(
        not pytest.config.getoption("--snowflake"),
        reason="Requires --snowflake flag"
    )
    async def test_results_match_query(self):
        """Test that results match the query intent."""
        question = "List suppliers in APAC region"

        result = await process_query(question)

        assert result["results"] is not None
        # Check that all results have region=APAC
        for row in result["results"]:
            assert row.get("REGION") == "APAC" or row.get("region") == "APAC"


def pytest_addoption(parser):
    """Add custom pytest options."""
    parser.addoption(
        "--snowflake",
        action="store_true",
        default=False,
        help="Run tests that require Snowflake connection"
    )


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
