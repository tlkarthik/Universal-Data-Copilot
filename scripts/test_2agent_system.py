"""Test the 2-agent system with sample queries."""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.agents.workflow_v2 import process_query_v2


# Test queries
TEST_QUERIES = [
    "Show top 10 suppliers by region",
    "List all suppliers in APAC region",
    "Count employees by department",
    "Show suppliers with high risk score",
    "List items in Electronics category",
]


async def test_query(question: str):
    """Test a single query."""
    print("=" * 80)
    print(f"Question: {question}")
    print("=" * 80)

    try:
        result = await process_query_v2(question)

        if result.get("error"):
            print(f"\n❌ Error: {result['error']}")
            return False

        print(f"\n✅ Success!")

        # Intent
        print(f"\n📊 Intent:")
        if result.get("intent"):
            print(f"   Entities: {result['intent'].entities}")
            print(f"   Metric: {result['intent'].metric}")
            print(f"   Aggregation: {result['intent'].aggregation}")
            print(f"   Dimensions: {result['intent'].dimensions}")
            print(f"   Filters: {result['intent'].filters}")
            print(f"   Limit: {result['intent'].limit}")

        # SQL
        print(f"\n💻 Generated SQL:")
        print(result.get("sql", "No SQL generated"))

        # Explanation
        print(f"\n📝 Explanation:")
        print(result.get("explanation", "No explanation"))

        # Results
        print(f"\n📈 Results: {len(result.get('results', []))} rows")
        if result.get("results"):
            print(f"   Sample (first 3):")
            for i, row in enumerate(result["results"][:3]):
                print(f"   {i+1}. {row}")

        # Performance
        print(f"\n⏱️  Performance:")
        print(f"   Execution Time: {result.get('execution_time_ms', 0):.2f}ms")
        print(f"   Confidence: {result.get('confidence', 0):.2f}")

        return True

    except Exception as e:
        print(f"\n❌ Exception: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("TESTING 2-AGENT SYSTEM")
    print("=" * 80 + "\n")

    results = []
    for query in TEST_QUERIES:
        success = await test_query(query)
        results.append((query, success))
        print("\n")
        await asyncio.sleep(1)  # Small delay between queries

    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for query, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {query}")

    print(f"\nTotal: {passed}/{total} passed ({passed/total*100:.1f}%)")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
