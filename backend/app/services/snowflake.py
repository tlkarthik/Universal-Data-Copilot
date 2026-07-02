"""Snowflake connection and query execution service."""
import logging
from typing import Any, Dict, List, Optional
import snowflake.connector
from snowflake.connector import DictCursor
from app.core.config import settings

logger = logging.getLogger(__name__)


class SnowflakeService:
    """Service for interacting with Snowflake database."""

    def __init__(self):
        """Initialize Snowflake service."""
        self._connection: Optional[snowflake.connector.SnowflakeConnection] = None

    def connect(self) -> snowflake.connector.SnowflakeConnection:
        """Establish connection to Snowflake."""
        if self._connection is None or self._connection.is_closed():
            try:
                logger.info(f"Connecting to Snowflake account: {settings.snowflake_account}")
                self._connection = snowflake.connector.connect(
                    **settings.snowflake_connection_params
                )
                logger.info("Successfully connected to Snowflake")
            except Exception as e:
                logger.error(f"Failed to connect to Snowflake: {e}")
                raise

        return self._connection

    def execute_query(
        self,
        query: str,
        params: Optional[Dict[str, Any]] = None,
        fetch_size: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        Execute a SELECT query and return results.

        Args:
            query: SQL query to execute (SELECT only for safety)
            params: Optional query parameters
            fetch_size: Maximum number of rows to fetch

        Returns:
            List of dictionaries containing query results
        """
        # Security: Only allow SELECT statements
        if not query.strip().upper().startswith("SELECT"):
            raise ValueError("Only SELECT queries are allowed for safety")

        # Add LIMIT if not present
        if "LIMIT" not in query.upper():
            query = f"{query} LIMIT {fetch_size}"

        try:
            conn = self.connect()
            cursor = conn.cursor(DictCursor)

            logger.info(f"Executing query: {query[:100]}...")
            cursor.execute(query, params or {})

            results = cursor.fetchall()
            logger.info(f"Query returned {len(results)} rows")

            cursor.close()
            return results

        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise

    def get_schema_info(self) -> List[Dict[str, Any]]:
        """
        Retrieve schema information for all tables in the configured schema.

        Returns:
            List of dictionaries with table and column metadata
        """
        query = f"""
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable,
            column_default
        FROM {settings.snowflake_database}.INFORMATION_SCHEMA.COLUMNS
        WHERE table_schema = '{settings.snowflake_schema}'
        ORDER BY table_name, ordinal_position
        """

        return self.execute_query(query)

    def test_connection(self) -> bool:
        """Test Snowflake connection."""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute("SELECT CURRENT_VERSION()")
            version = cursor.fetchone()
            logger.info(f"Snowflake version: {version[0]}")
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False

    def close(self):
        """Close Snowflake connection."""
        if self._connection and not self._connection.is_closed():
            self._connection.close()
            logger.info("Snowflake connection closed")


# Global instance
snowflake_service = SnowflakeService()
