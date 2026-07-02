"""Schema Service - Dynamic schema ingestion from Snowflake INFORMATION_SCHEMA."""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
from app.core.config import settings

logger = logging.getLogger(__name__)


class SchemaService:
    """Service to dynamically retrieve and cache database schema metadata."""

    def __init__(self):
        """Initialize schema service with in-memory cache."""
        self._schema_cache: Optional[Dict[str, Any]] = None
        self._cache_timestamp: Optional[datetime] = None
        self._cache_ttl = timedelta(hours=1)  # Refresh schema every hour

    def get_schema_metadata(self, snowflake_service) -> Dict[str, Any]:
        """
        Get complete schema metadata from Snowflake INFORMATION_SCHEMA.
        Uses in-memory cache with 1-hour TTL.

        Args:
            snowflake_service: SnowflakeService instance for database connection

        Returns:
            Dict with tables, columns, relationships, and sample values
        """
        # Check cache
        if self._is_cache_valid():
            logger.info("Schema Service: Returning cached schema metadata")
            return self._schema_cache

        logger.info("Schema Service: Fetching fresh schema metadata from Snowflake")

        try:
            # Fetch tables
            tables = self._fetch_tables(snowflake_service)

            # Fetch columns for each table
            columns = self._fetch_columns(snowflake_service)

            # Fetch primary/foreign keys
            relationships = self._fetch_relationships(snowflake_service)

            # Fetch sample values
            sample_values = self._fetch_sample_values(snowflake_service, tables)

            # Build comprehensive metadata
            metadata = {
                "database": settings.snowflake_database,
                "schema": settings.snowflake_schema,
                "fetched_at": datetime.now().isoformat(),
                "tables": self._build_table_metadata(tables, columns, relationships, sample_values)
            }

            # Update cache
            self._schema_cache = metadata
            self._cache_timestamp = datetime.now()

            logger.info(f"Schema Service: Cached metadata for {len(metadata['tables'])} tables")
            return metadata

        except Exception as e:
            logger.error(f"Schema Service: Error fetching schema metadata: {e}")
            # Return cached data if available, even if stale
            if self._schema_cache:
                logger.warning("Schema Service: Returning stale cache due to error")
                return self._schema_cache
            raise

    def _is_cache_valid(self) -> bool:
        """Check if cached schema is still valid."""
        if self._schema_cache is None or self._cache_timestamp is None:
            return False
        return datetime.now() - self._cache_timestamp < self._cache_ttl

    def invalidate_cache(self):
        """Force cache refresh on next request."""
        self._schema_cache = None
        self._cache_timestamp = None
        logger.info("Schema Service: Cache invalidated")

    def _fetch_tables(self, snowflake_service) -> List[Dict[str, Any]]:
        """Fetch all tables from INFORMATION_SCHEMA."""
        query = f"""
        SELECT
            table_name,
            table_type,
            comment,
            row_count,
            created
        FROM {settings.snowflake_database}.INFORMATION_SCHEMA.TABLES
        WHERE table_schema = '{settings.snowflake_schema}'
          AND table_type = 'BASE TABLE'
        ORDER BY table_name
        """

        results = snowflake_service.execute_query(query)

        tables = []
        for row in results:
            tables.append({
                "table_name": row["TABLE_NAME"],
                "table_type": row["TABLE_TYPE"],
                "comment": row["COMMENT"],
                "row_count": row["ROW_COUNT"],
                "created": str(row["CREATED"]) if row["CREATED"] else None
            })

        return tables

    def _fetch_columns(self, snowflake_service) -> Dict[str, List[Dict[str, Any]]]:
        """Fetch all columns for all tables from INFORMATION_SCHEMA."""
        query = f"""
        SELECT
            table_name,
            column_name,
            ordinal_position,
            data_type,
            character_maximum_length,
            numeric_precision,
            numeric_scale,
            is_nullable,
            column_default,
            comment
        FROM {settings.snowflake_database}.INFORMATION_SCHEMA.COLUMNS
        WHERE table_schema = '{settings.snowflake_schema}'
        ORDER BY table_name, ordinal_position
        """

        results = snowflake_service.execute_query(query)

        columns_by_table = {}
        for row in results:
            table_name = row["TABLE_NAME"]

            if table_name not in columns_by_table:
                columns_by_table[table_name] = []

            columns_by_table[table_name].append({
                "column_name": row["COLUMN_NAME"],
                "ordinal_position": row["ORDINAL_POSITION"],
                "data_type": row["DATA_TYPE"],
                "character_maximum_length": row["CHARACTER_MAXIMUM_LENGTH"],
                "numeric_precision": row["NUMERIC_PRECISION"],
                "numeric_scale": row["NUMERIC_SCALE"],
                "is_nullable": row["IS_NULLABLE"] == 'YES',
                "column_default": row["COLUMN_DEFAULT"],
                "comment": row["COMMENT"]
            })

        return columns_by_table

    def _fetch_relationships(self, snowflake_service) -> List[Dict[str, Any]]:
        """Fetch foreign key relationships from INFORMATION_SCHEMA."""
        # Note: Snowflake INFORMATION_SCHEMA may not have FK info if not defined
        # This is a best-effort query
        query = f"""
        SELECT
            fk.table_name as from_table,
            fk.column_name as from_column,
            pk.table_name as to_table,
            pk.column_name as to_column
        FROM {settings.snowflake_database}.INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
        JOIN {settings.snowflake_database}.INFORMATION_SCHEMA.KEY_COLUMN_USAGE fk
            ON tc.constraint_name = fk.constraint_name
            AND tc.table_schema = fk.table_schema
        JOIN {settings.snowflake_database}.INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS rc
            ON tc.constraint_name = rc.constraint_name
            AND tc.table_schema = rc.constraint_schema
        JOIN {settings.snowflake_database}.INFORMATION_SCHEMA.KEY_COLUMN_USAGE pk
            ON rc.unique_constraint_name = pk.constraint_name
            AND rc.unique_constraint_schema = pk.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = '{settings.snowflake_schema}'
        """

        try:
            results = snowflake_service.execute_query(query)

            relationships = []
            for row in results:
                relationships.append({
                    "from_table": row["FROM_TABLE"],
                    "from_column": row["FROM_COLUMN"],
                    "to_table": row["TO_TABLE"],
                    "to_column": row["TO_COLUMN"]
                })

            return relationships
        except Exception as e:
            logger.warning(f"Schema Service: Could not fetch relationships: {e}")
            return []

    def _fetch_sample_values(self, snowflake_service, tables: List[Dict[str, Any]],
                            sample_size: int = 5) -> Dict[str, Dict[str, List[Any]]]:
        """Fetch sample values for each column in each table."""
        sample_values = {}

        for table in tables:
            table_name = table["table_name"]

            try:
                # Get distinct sample values for each column
                query = f"""
                SELECT *
                FROM {settings.snowflake_database}.{settings.snowflake_schema}.{table_name}
                LIMIT {sample_size}
                """

                results = snowflake_service.execute_query(query)

                if results:
                    # Get column names from first row (DictCursor returns dicts)
                    column_names = list(results[0].keys()) if results else []

                    # Transpose results to get samples per column
                    samples_by_column = {}
                    for col_name in column_names:
                        samples = [row[col_name] for row in results if row.get(col_name) is not None]
                        samples_by_column[col_name] = samples[:sample_size]

                    sample_values[table_name] = samples_by_column

            except Exception as e:
                logger.warning(f"Schema Service: Could not fetch samples for {table_name}: {e}")
                sample_values[table_name] = {}

        return sample_values

    def _build_table_metadata(self, tables: List[Dict[str, Any]],
                             columns: Dict[str, List[Dict[str, Any]]],
                             relationships: List[Dict[str, Any]],
                             sample_values: Dict[str, Dict[str, List[Any]]]) -> Dict[str, Any]:
        """Build comprehensive table metadata."""
        table_metadata = {}

        for table in tables:
            table_name = table["table_name"]

            # Get foreign keys for this table
            fks = [r for r in relationships if r["from_table"] == table_name]

            table_metadata[table_name] = {
                "description": table.get("comment") or f"{table_name.replace('_', ' ').title()} table",
                "row_count": table.get("row_count", 0),
                "created": table.get("created"),
                "columns": columns.get(table_name, []),
                "foreign_keys": fks,
                "sample_values": sample_values.get(table_name, {})
            }

        return table_metadata

    def get_table_info(self, table_name: str, snowflake_service) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific table."""
        metadata = self.get_schema_metadata(snowflake_service)
        return metadata["tables"].get(table_name)

    def get_column_info(self, table_name: str, column_name: str, snowflake_service) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific column."""
        table_info = self.get_table_info(table_name, snowflake_service)
        if not table_info:
            return None

        for col in table_info["columns"]:
            if col["column_name"].lower() == column_name.lower():
                return col

        return None

    def format_schema_for_llm(self, snowflake_service) -> str:
        """
        Format schema metadata as a string for LLM prompts.
        Returns a concise, readable representation of all tables and columns.
        """
        metadata = self.get_schema_metadata(snowflake_service)

        lines = []
        lines.append(f"Database: {metadata['database']}")
        lines.append(f"Schema: {metadata['schema']}")
        lines.append(f"Last Updated: {metadata['fetched_at']}")
        lines.append("")
        lines.append("Available Tables:")
        lines.append("")

        for table_name, table_info in metadata["tables"].items():
            lines.append(f"Table: {table_name}")
            lines.append(f"  Description: {table_info['description']}")
            lines.append(f"  Rows: {table_info['row_count']:,}")
            lines.append(f"  Columns: {', '.join([col['column_name'] for col in table_info['columns']])}")

            # Show sample values for key columns (first 3)
            if table_info["sample_values"]:
                key_columns = list(table_info["sample_values"].keys())[:3]
                for col_name in key_columns:
                    samples = table_info["sample_values"][col_name]
                    if samples:
                        samples_str = ", ".join([str(s) for s in samples[:3]])
                        lines.append(f"    {col_name} examples: {samples_str}")

            # Show foreign keys
            if table_info["foreign_keys"]:
                for fk in table_info["foreign_keys"]:
                    lines.append(f"    FK: {fk['from_column']} → {fk['to_table']}.{fk['to_column']}")

            lines.append("")

        return "\n".join(lines)


# Global instance
schema_service = SchemaService()
