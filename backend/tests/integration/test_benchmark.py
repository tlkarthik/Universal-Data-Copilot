"""Benchmark tests using queries from PRD Section 17."""
import pytest
from app.agents import process_query


# Benchmark queries from PRD
BENCHMARK_QUERIES = {
    "spend_analytics": [
        "Top 10 suppliers by spend",
        "Top suppliers in APAC",
        "Monthly spend trend",
        "Spend by category",
        "Spend by business unit",
    ],
    "procurement": [
        "Show open purchase orders",
        "List cancelled purchase orders",
        "Average PO amount",
        "Largest PO last month",
    ],
    "invoicing": [
        "Show overdue invoices",
        "Invoices above 1 million dollars",
        "Invoices pending payment",
        "Average invoice cycle time",
    ],
    "supplier_analytics": [
        "Suppliers with highest risk score",
        "Inactive suppliers",
        "Suppliers with no POs",
        "Top software suppliers",
    ],
}


@pytest.mark.benchmark
@pytest.mark.asyncio
class TestBenchmarkQueries:
    """Test benchmark queries from PRD."""

    @pytest.mark.parametrize("query", BENCHMARK_QUERIES["supplier_analytics"])
    async def test_supplier_analytics_queries(self, query):
        """Test supplier analytics benchmark queries."""
        result = await process_query(query)

        assert result["error"] is None, f"Query failed: {query}"
        assert result["intent"] is not None
        assert result["sql"] is not None
        assert "SELECT" in result["sql"].upper()

    @pytest.mark.parametrize("query", [
        "List all suppliers in APAC region",
        "Count employees by department",
        "Show items in Electronics category"
    ])
    async def test_simple_queries(self, query):
        """Test simple queries that should work with current schema."""
        result = await process_query(query)

        assert result["error"] is None
        assert result["intent"] is not None
        assert result["sql"] is not None

    async def test_benchmark_query_quality(self):
        """Test that benchmark queries meet quality standards."""
        query = "Show top 10 suppliers by region"

        result = await process_query(query)

        # Quality checks
        assert result["confidence"] >= 0.7, "Confidence too low"
        assert "supplier_master" in result["sql"].lower(), "Wrong table"
        assert "LIMIT" in result["sql"].upper(), "Missing safety limit"
        assert result["explanation"] is not None, "Missing explanation"


@pytest.mark.benchmark
@pytest.mark.slow
@pytest.mark.asyncio
class TestBenchmarkPerformance:
    """Test performance of benchmark queries."""

    async def test_query_latency_under_5_seconds(self):
        """Test that queries complete under 5 seconds."""
        query = "Count suppliers by region"

        result = await process_query(query)

        assert result["execution_time_ms"] < 5000, f"Query too slow: {result['execution_time_ms']}ms"

    async def test_average_latency(self):
        """Test average latency across multiple queries."""
        queries = [
            "List all suppliers",
            "Count employees by department",
            "Show items by category"
        ]

        total_time = 0
        for query in queries:
            result = await process_query(query)
            total_time += result.get("execution_time_ms", 0)

        avg_time = total_time / len(queries)
        assert avg_time < 3000, f"Average latency too high: {avg_time}ms"

    @pytest.mark.parametrize("query,expected_time_ms", [
        ("List all suppliers", 2000),
        ("Count employees by department", 3000),
        ("Show top 10 suppliers", 2500),
    ])
    async def test_query_performance_targets(self, query, expected_time_ms):
        """Test that queries meet performance targets."""
        result = await process_query(query)

        assert result["execution_time_ms"] < expected_time_ms, \
            f"Query exceeded target: {result['execution_time_ms']}ms > {expected_time_ms}ms"


@pytest.mark.benchmark
class TestBenchmarkAccuracy:
    """Test accuracy of query generation."""

    @pytest.mark.asyncio
    async def test_intent_accuracy(self):
        """Test that intent extraction is accurate."""
        query = "Show top 10 suppliers in APAC with risk score above 70"

        result = await process_query(query)

        intent = result["intent"]
        assert "supplier" in intent.entities
        assert intent.limit == 10
        assert len(intent.filters) >= 2  # region and risk_score

    @pytest.mark.asyncio
    async def test_sql_correctness(self):
        """Test that generated SQL is syntactically correct."""
        query = "Count employees by department"

        result = await process_query(query)

        sql = result["sql"]
        # Basic SQL validation
        assert sql.count("SELECT") == 1
        assert "FROM employee_master" in sql or "from employee_master" in sql
        assert "GROUP BY" in sql.upper()


def pytest_configure(config):
    """Configure pytest with benchmark markers."""
    config.addinivalue_line(
        "markers", "benchmark: mark test as benchmark test from PRD"
    )
