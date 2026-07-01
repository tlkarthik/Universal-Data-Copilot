"""
Universal Data Copilot Python SDK

Simple client for querying procurement data using natural language.

Example:
    from data_copilot import DataCopilot

    copilot = DataCopilot()
    result = copilot.query("Show top 10 suppliers by region")
    print(f"Found {result['row_count']} rows")
    print(result['sql'])
"""

import requests
from typing import Dict, List, Any, Optional


class DataCopilot:
    """Client for Universal Data Copilot API"""

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        api_key: Optional[str] = None
    ):
        """
        Initialize Data Copilot client

        Args:
            base_url: Base URL of the API (default: http://localhost:8000)
            api_key: Optional API key for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()

        if api_key:
            self.session.headers.update({"Authorization": f"Bearer {api_key}"})

    def query(self, question: str) -> Dict[str, Any]:
        """
        Execute a natural language query

        Args:
            question: Natural language question (e.g., "Show top suppliers")

        Returns:
            Dict with keys: question, intent, sql, results, row_count, execution_time_ms

        Raises:
            requests.HTTPError: If the API request fails
        """
        response = self.session.post(
            f"{self.base_url}/api/query/",
            json={"question": question}
        )
        response.raise_for_status()
        return response.json()

    def get_results(self, question: str) -> List[Dict[str, Any]]:
        """
        Get just the results from a query

        Args:
            question: Natural language question

        Returns:
            List of result dictionaries
        """
        result = self.query(question)
        return result.get("results", [])

    def get_sql(self, question: str) -> str:
        """
        Get the generated SQL for a question

        Args:
            question: Natural language question

        Returns:
            Generated SQL string
        """
        result = self.query(question)
        return result.get("sql", "")

    def health(self) -> Dict[str, str]:
        """
        Check API health

        Returns:
            Health status dictionary
        """
        response = self.session.get(f"{self.base_url}/api/query/health")
        response.raise_for_status()
        return response.json()


# Example usage
if __name__ == "__main__":
    copilot = DataCopilot()

    # Test health
    print("Health:", copilot.health())

    # Run a query
    result = copilot.query("Show top 10 suppliers by region")
    print(f"\nFound {result['row_count']} rows")
    print(f"SQL: {result['sql']}")
    print(f"Results (first 3): {result['results'][:3]}")
