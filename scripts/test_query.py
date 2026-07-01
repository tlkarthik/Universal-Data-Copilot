"""Test the query endpoint with sample questions."""
import requests
import json
import sys

API_URL = "http://localhost:8000"

# Test queries
TEST_QUERIES = [
    "Show top 10 suppliers by region",
    "List all suppliers in APAC region",
    "Count employees by department",
    "Show suppliers with high risk score",
    "List all items in Electronics category"
]


def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    print()


def test_query(question: str):
    """Test a single query."""
    print("=" * 80)
    print(f"Question: {question}")
    print("=" * 80)

    try:
        response = requests.post(
            f"{API_URL}/api/query/",
            json={"question": question},
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()

            print(f"\n✓ Success!")
            print(f"\nIntent:")
            print(f"  Entities: {result['intent']['entities']}")
            print(f"  Metric: {result['intent']['metric']}")
            print(f"  Aggregation: {result['intent']['aggregation']}")

            print(f"\nGenerated SQL:")
            print(result['sql'])

            print(f"\nExplanation:")
            print(result['explanation'])

            print(f"\nResults: {result['row_count']} rows")
            if result['results']:
                print(f"\nSample (first 3 rows):")
                for i, row in enumerate(result['results'][:3]):
                    print(f"  {i+1}. {row}")

            print(f"\nExecution Time: {result['execution_time_ms']:.2f}ms")
            print(f"Confidence: {result['confidence']:.2f}")

        else:
            print(f"\n✗ Error: {response.status_code}")
            print(response.json())

    except Exception as e:
        print(f"\n✗ Exception: {e}")

    print()


def main():
    """Run tests."""
    print("\n" + "=" * 80)
    print("UNIVERSAL DATA COPILOT - QUERY API TESTS")
    print("=" * 80 + "\n")

    # Test health
    try:
        test_health()
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        print("Make sure the backend is running: uvicorn app.main:app --reload")
        sys.exit(1)

    # Test queries
    for query in TEST_QUERIES:
        test_query(query)
        input("Press Enter to continue to next query...")

    print("=" * 80)
    print("All tests complete!")
    print("=" * 80)


if __name__ == "__main__":
    main()
