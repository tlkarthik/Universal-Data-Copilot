"""
Metadata Enrichment Service
3-tier enrichment: Auto (Snowflake stats) + AI (GPT-4o descriptions) + Manual (admin overrides)
"""

import logging
from typing import Dict, List, Any, Optional
import json
import time
from openai import AsyncOpenAI
from app.core.config import settings
from app.services.snowflake import snowflake_service
from app.services.metadata import metadata_service

logger = logging.getLogger(__name__)


class MetadataEnrichmentService:
    """Service for enriching database schema metadata with statistics and AI descriptions."""

    def __init__(self):
        """Initialize enrichment service."""
        self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.enriched_metadata = None

    async def enrich_full_schema(self, mode: str = "full") -> Dict[str, Any]:
        """
        Complete enrichment pipeline.

        Args:
            mode: "full" (all tables) or "incremental" (new tables only)

        Returns:
            {
                "tables_enriched": 10,
                "columns_enriched": 118,
                "cost_usd": 0.21,
                "duration_seconds": 2700
            }
        """
        start_time = time.time()

        logger.info(f"🔄 Starting schema enrichment (mode={mode})")

        # Step 1: Fetch tables from Snowflake INFORMATION_SCHEMA
        tables = self._fetch_snowflake_tables()
        logger.info(f"   Found {len(tables)} tables in Snowflake")

        total_columns = 0
        total_cost = 0.0
        enriched_tables = {}

        for table in tables:
            table_name = table["table_name"]
            logger.info(f"   Processing table: {table_name}")

            # Step 2: Fetch columns for this table
            columns = self._fetch_snowflake_columns(table_name)

            # Step 3: Enrich each column
            enriched_columns = []
            for column in columns:
                # TIER 1: Auto-enrich (statistics from Snowflake)
                try:
                    auto_enriched = self._auto_enrich_column(table_name, column)
                except Exception as e:
                    logger.warning(f"   Auto-enrichment failed for {table_name}.{column['column_name']}: {e}")
                    auto_enriched = column

                # TIER 2: AI-enrich (descriptions via GPT-4o)
                try:
                    ai_enriched = await self._ai_enrich_column(table_name, auto_enriched)
                    total_cost += 0.00175  # GPT-4o cost per column (~$0.0015-0.002)
                except Exception as e:
                    logger.warning(f"   AI-enrichment failed for {table_name}.{column['column_name']}: {e}")
                    ai_enriched = {
                        "description": f"{column['column_name'].replace('_', ' ').title()}",
                        "business_name": column['column_name'].replace('_', ' ').title(),
                        "data_domain": "Unknown",
                        "synonyms": [],
                        "common_queries": []
                    }

                # Merge enrichments
                fully_enriched = {**auto_enriched, **ai_enriched}
                enriched_columns.append(fully_enriched)
                total_columns += 1

            # Store enriched table
            enriched_tables[table_name] = {
                **table,
                "columns": enriched_columns
            }

            # SAVE TO DATABASE
            try:
                table_id = metadata_service.store_table(table)
                for col in enriched_columns:
                    metadata_service.store_column(table_id, col)
                logger.info(f"   ✅ {table_name}: {len(columns)} columns enriched and saved to DB")
            except Exception as e:
                logger.error(f"   Failed to save {table_name} to database: {e}")
                logger.info(f"   ✅ {table_name}: {len(columns)} columns enriched (DB save failed)")

        # Step 4: Extract relationships (best-effort, may not exist in Snowflake)
        relationships = self._extract_relationships()

        duration = time.time() - start_time

        result = {
            "tables_enriched": len(tables),
            "columns_enriched": total_columns,
            "relationships_found": len(relationships),
            "cost_usd": round(total_cost, 2),
            "duration_seconds": int(duration),
            "enriched_metadata": {
                "database": settings.snowflake_database,
                "schema": settings.snowflake_schema,
                "tables": enriched_tables,
                "relationships": relationships
            }
        }

        # Cache enriched metadata
        self.enriched_metadata = result["enriched_metadata"]

        logger.info(f"✅ Enrichment complete: {result}")
        return result

    def _fetch_snowflake_tables(self) -> List[Dict]:
        """Fetch all tables from Snowflake INFORMATION_SCHEMA."""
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

        return [
            {
                "table_name": row["TABLE_NAME"],
                "table_type": row["TABLE_TYPE"],
                "description": row["COMMENT"] or f"{row['TABLE_NAME'].replace('_', ' ').title()} table",
                "row_count": row["ROW_COUNT"] or 0,
                "created": str(row["CREATED"]) if row["CREATED"] else None
            }
            for row in results
        ]

    def _fetch_snowflake_columns(self, table_name: str) -> List[Dict]:
        """Fetch all columns for a table."""
        query = f"""
        SELECT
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
          AND table_name = '{table_name}'
        ORDER BY ordinal_position
        """

        results = snowflake_service.execute_query(query)

        return [
            {
                "column_name": row["COLUMN_NAME"],
                "ordinal_position": row["ORDINAL_POSITION"],
                "data_type": row["DATA_TYPE"],
                "character_maximum_length": row["CHARACTER_MAXIMUM_LENGTH"],
                "numeric_precision": row["NUMERIC_PRECISION"],
                "numeric_scale": row["NUMERIC_SCALE"],
                "is_nullable": row["IS_NULLABLE"] == 'YES',
                "column_default": row["COLUMN_DEFAULT"],
                "comment": row["COMMENT"]
            }
            for row in results
        ]

    def _auto_enrich_column(self, table_name: str, column: Dict) -> Dict:
        """TIER 1: Auto-enrich with statistics from Snowflake."""
        column_name = column['column_name']
        enriched = {**column}

        try:
            # 1. Sample values (top 5 distinct)
            enriched['sample_values'] = self._get_sample_values(table_name, column_name)

            # 2. Cardinality (distinct count)
            enriched['cardinality'] = self._get_cardinality(table_name, column_name)

            # 3. Null percentage
            enriched['null_percentage'] = self._get_null_percentage(table_name, column_name)

        except Exception as e:
            logger.warning(f"   Statistics collection failed for {table_name}.{column_name}: {e}")
            enriched['sample_values'] = []
            enriched['cardinality'] = 0
            enriched['null_percentage'] = 0.0

        return enriched

    def _get_sample_values(self, table_name: str, column_name: str) -> List[str]:
        """Get 5 distinct sample values."""
        query = f"""
        SELECT DISTINCT {column_name}
        FROM {settings.snowflake_database}.{settings.snowflake_schema}.{table_name}
        WHERE {column_name} IS NOT NULL
        LIMIT 5
        """
        try:
            results = snowflake_service.execute_query(query)
            return [str(row[column_name]) for row in results if row.get(column_name) is not None][:5]
        except Exception as e:
            logger.warning(f"Sample values query failed for {table_name}.{column_name}: {e}")
            return []

    def _get_cardinality(self, table_name: str, column_name: str) -> int:
        """Get count of distinct values."""
        query = f"""
        SELECT COUNT(DISTINCT {column_name}) as cardinality
        FROM {settings.snowflake_database}.{settings.snowflake_schema}.{table_name}
        """
        try:
            result = snowflake_service.execute_query(query)
            return int(result[0]["CARDINALITY"] or 0)
        except Exception as e:
            logger.warning(f"Cardinality query failed for {table_name}.{column_name}: {e}")
            return 0

    def _get_null_percentage(self, table_name: str, column_name: str) -> float:
        """Get percentage of NULL values."""
        query = f"""
        SELECT
            COUNT(*) as total_rows,
            COUNT({column_name}) as non_null_rows
        FROM {settings.snowflake_database}.{settings.snowflake_schema}.{table_name}
        """
        try:
            result = snowflake_service.execute_query(query)
            total = result[0]["TOTAL_ROWS"]
            non_null = result[0]["NON_NULL_ROWS"]
            if total == 0:
                return 0.0
            null_count = total - non_null
            return round((null_count / total) * 100, 2)
        except Exception as e:
            logger.warning(f"Null percentage query failed for {table_name}.{column_name}: {e}")
            return 0.0

    async def _ai_enrich_column(self, table_name: str, column_data: Dict) -> Dict:
        """TIER 2: AI-enrich with GPT-4o."""

        # Build context for GPT-4o
        samples_text = ", ".join([f"'{s}'" for s in column_data.get('sample_values', [])[:5]])

        prompt = f"""Generate business-friendly metadata for this database column.

Table: {table_name}
Column: {column_data['column_name']}
Data Type: {column_data['data_type']}
Nullable: {column_data['is_nullable']}
Sample Values: [{samples_text}]
Cardinality: {column_data.get('cardinality', 'unknown')} unique values
Null %: {column_data.get('null_percentage', 0)}%

Generate ONLY valid JSON with these exact fields (no other text):
{{
    "description": "Clear 1-2 sentence description in business terms",
    "business_name": "User-friendly name (e.g., 'Supplier Operating Region' not 'region')",
    "data_domain": "One of: Geography, Finance, Product, Time, Identifier, Status, Metric, Text, Other",
    "synonyms": ["5-10 alternative terms users might use"],
    "common_queries": ["3 example questions using this column"]
}}

Return ONLY the JSON."""

        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=500
            )

            return json.loads(response.choices[0].message.content)

        except Exception as e:
            logger.error(f"AI enrichment failed for {table_name}.{column_data['column_name']}: {e}")
            return {
                "description": f"{column_data['column_name'].replace('_', ' ').title()}",
                "business_name": column_data['column_name'].replace('_', ' ').title(),
                "data_domain": "Unknown",
                "synonyms": [],
                "common_queries": []
            }

    def _extract_relationships(self) -> List[Dict]:
        """Extract foreign key relationships from Snowflake (best-effort)."""
        # Note: Snowflake may not have FK metadata if constraints weren't defined
        # This is a best-effort query
        relationships = []

        # For now, return empty list - relationships can be manually added later
        # In production, you'd query INFORMATION_SCHEMA for FKs or infer from naming patterns
        logger.info("   Relationship extraction: Using manual/inferred relationships")

        return relationships

    def get_enriched_metadata(self) -> Optional[Dict]:
        """Get cached enriched metadata."""
        return self.enriched_metadata


# Global instance
enrichment_service = MetadataEnrichmentService()
