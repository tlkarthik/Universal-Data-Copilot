"""
Enhanced SQL Generator Agent - Dynamic Schema Version
Uses enriched metadata and schema retrieval service (NO hardcoded schema)
"""

import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.agents.state import AgentState
from app.services.retrieval import retrieval_service
from app.services.validation import validation_service

logger = logging.getLogger(__name__)


class EnhancedSQLAgentDynamic:
    """Generate SQL using dynamically retrieved schema metadata (NO hardcoded schema)."""

    def __init__(self):
        """Initialize the Enhanced SQL Agent Dynamic."""
        self.default_api_key = settings.openai_api_key

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert SQL generator for Snowflake databases.

Generate clean, efficient, and ACCURATE SQL queries from user intent and DYNAMICALLY RETRIEVED schema.

**CRITICAL RULES:**
1. Use ONLY tables and columns provided in the schema below
2. NEVER assume or hallucinate columns not in the retrieved schema
3. ALL columns must exist in the retrieved schema
4. Use exact column names (case-sensitive)
5. Always qualify columns with table names
6. Use proper JOIN syntax if multiple tables needed

**RETRIEVED SCHEMA (tables relevant to this query):**
{schema_info}

**DATABASE:** {database}.{schema}

Generate SQL based ONLY on the above retrieved schema. Return ONLY SQL, no markdown, no explanation."""),
            ("human", """Question: {question}

Intent:
- Entities: {entities}
- Metric: {metric}
- Aggregation: {aggregation}
- Dimensions: {dimensions}
- Filters: {filters}
- Limit: {limit}
- Sort Order: {sort_order}

Generate SQL using ONLY the tables/columns from the retrieved schema above:""")
        ])

    def _get_llm(self, api_key: str = None):
        """Get LLM instance with specified or default API key."""
        return ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=api_key or self.default_api_key
        )

    def generate_sql(self, state: AgentState) -> AgentState:
        """
        Generate SQL using dynamically retrieved schema metadata.

        Args:
            state: Current agent state with 'intent' and 'snowflake_service'

        Returns:
            Updated state with 'sql', 'explanation', 'retrieval_result', 'validation_result'
        """
        if state.get("error"):
            return state

        intent = state.get("intent")
        if not intent:
            state["error"] = "No intent found for SQL generation"
            return state

        question = state["question"]
        api_key = state.get("api_key")

        logger.info("Dynamic SQL Agent: Generating SQL with dynamic schema retrieval")

        try:
            # STEP 1: Retrieve relevant schema dynamically (NO HARDCODED SCHEMA!)
            logger.info(f"Dynamic SQL Agent: Retrieving relevant schema for entities: {intent.entities}")

            retrieved_schema = retrieval_service.retrieve_relevant_schema(
                question=question,
                intent=intent,
                top_k=10
            )

            logger.info(f"Dynamic SQL Agent: Retrieved {len(retrieved_schema['tables'])} tables")
            logger.info(f"Dynamic SQL Agent: Tables: {retrieved_schema['tables_retrieved']}")
            logger.info(f"Dynamic SQL Agent: Confidence: {retrieved_schema['confidence']}")

            # Check confidence
            if retrieved_schema['confidence'] < 0.3:
                state["error"] = "LOW_CONFIDENCE: Could not identify relevant tables for this query"
                state["retrieval_result"] = retrieved_schema
                return state

            # Check if any tables were retrieved
            if not retrieved_schema['tables']:
                state["error"] = "NO_TABLES: No relevant tables found for this query"
                state["retrieval_result"] = retrieved_schema
                return state

            # STEP 2: Format schema for LLM
            schema_info = self._format_schema_for_llm(retrieved_schema)

            logger.info(f"Dynamic SQL Agent: Schema formatted for LLM ({len(schema_info)} chars)")

            # STEP 3: Generate SQL using LLM
            llm = self._get_llm(api_key)
            chain = self.prompt | llm

            # Format filters for prompt
            filters_str = ", ".join([
                f"{f.get('field')} {f.get('operator', '=')} {f.get('value')}"
                for f in intent.filters
            ]) if intent.filters else "None"

            # Invoke the chain
            result = chain.invoke({
                "database": settings.snowflake_database,
                "schema": settings.snowflake_schema,
                "schema_info": schema_info,
                "question": question,
                "entities": ", ".join(intent.entities) if intent.entities else "None",
                "metric": intent.metric or "None",
                "aggregation": intent.aggregation or "None",
                "dimensions": ", ".join(intent.dimensions) if intent.dimensions else "None",
                "filters": filters_str,
                "limit": intent.limit or 1000,
                "sort_order": intent.sort_order or "desc"
            })

            sql_text = result.content.strip()

            # Clean up SQL (remove markdown if present)
            sql_text = self._clean_sql(sql_text)

            logger.info(f"Dynamic SQL Agent: Generated SQL ({len(sql_text)} chars)")

            # STEP 4: Validate SQL against retrieved schema
            # Build schema metadata in the format validation service expects
            schema_metadata = {
                "database": settings.snowflake_database,
                "schema": settings.snowflake_schema,
                "tables": retrieved_schema['tables']
            }

            validation_result = validation_service.validate_query(sql_text, schema_metadata)

            if not validation_result["is_valid"]:
                # Validation failed
                error_msg = "SQL validation failed: " + ", ".join(validation_result["errors"])
                logger.error(f"Dynamic SQL Agent: {error_msg}")
                state["error"] = error_msg
                state["validation_result"] = validation_result
                state["sql"] = sql_text  # Include failed SQL for debugging
                state["retrieval_result"] = retrieved_schema
                return state

            # Use corrected SQL if available
            if validation_result["corrected_sql"]:
                sql_text = validation_result["corrected_sql"]
                logger.info("Dynamic SQL Agent: Applied SQL corrections")

            # STEP 5: Store results
            state["sql"] = sql_text
            state["validation_result"] = validation_result
            state["retrieval_result"] = retrieved_schema
            state["explanation"] = self._generate_explanation(question, intent)

            # Log warnings if any
            if validation_result["warnings"]:
                logger.warning(f"Dynamic SQL Agent: Warnings: {validation_result['warnings']}")

            logger.info("Dynamic SQL Agent: SQL generation complete")

        except Exception as e:
            logger.error(f"Dynamic SQL Agent: Error generating SQL: {e}", exc_info=True)
            state["error"] = f"Failed to generate SQL: {str(e)}"

        return state

    def _format_schema_for_llm(self, retrieved_schema: Dict) -> str:
        """Format retrieved schema for LLM prompt."""

        lines = []

        for table_name, table_meta in retrieved_schema['tables'].items():
            lines.append(f"Table: {table_name}")
            lines.append(f"  Description: {table_meta.get('description', 'N/A')}")
            lines.append(f"  Row Count: {table_meta.get('row_count', 'unknown'):,}")
            lines.append(f"  Columns:")

            for col in table_meta.get('columns', []):
                # Format: column_name (TYPE) - Business Name - Description
                col_desc = f"    - {col['column_name']} ({col['data_type']})"

                # Add business name if different from column name
                if col.get('business_name') and col['business_name'].lower() != col['column_name'].lower().replace('_', ' '):
                    col_desc += f" [{col['business_name']}]"

                # Add description
                if col.get('description'):
                    col_desc += f" - {col['description']}"

                # Add sample values (first 3)
                if col.get('sample_values'):
                    samples = col['sample_values'][:3]
                    col_desc += f" | Samples: {', '.join(str(s) for s in samples)}"

                lines.append(col_desc)

            lines.append("")

        return "\n".join(lines)

    def _clean_sql(self, sql: str) -> str:
        """Remove markdown artifacts."""
        sql = sql.replace("```sql", "").replace("```", "").strip()
        return sql

    def _generate_explanation(self, question: str, intent: Any) -> str:
        """Generate human-readable explanation of the SQL."""
        parts = []

        if intent:
            if intent.entities:
                parts.append(f"Querying {', '.join(intent.entities)}")

            if intent.metric and intent.aggregation:
                parts.append(f"calculating {intent.aggregation}({intent.metric})")
            elif intent.aggregation:
                parts.append(f"calculating {intent.aggregation}")

            if intent.dimensions:
                parts.append(f"grouped by {', '.join(intent.dimensions)}")

            if intent.filters:
                filter_desc = []
                for f in intent.filters:
                    filter_desc.append(f"{f.get('field')} {f.get('operator', '=')} {f.get('value')}")
                if filter_desc:
                    parts.append(f"filtered by {', '.join(filter_desc)}")

            if intent.limit:
                parts.append(f"limited to top {intent.limit} results")

        if parts:
            return "This query " + ", ".join(parts) + "."
        else:
            return f"This query retrieves data based on: {question}"


# Global instance
sql_agent = EnhancedSQLAgentDynamic()
