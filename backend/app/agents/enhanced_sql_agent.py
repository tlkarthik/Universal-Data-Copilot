"""Enhanced SQL Generator Agent - directly generates SQL from intent and schema."""
import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.agents.state import AgentState

logger = logging.getLogger(__name__)


# Schema metadata (from planner_agent)
SCHEMA_METADATA = {
    "supplier_master": {
        "columns": ["supplier_id", "supplier_name", "supplier_type", "country", "region", "city",
                   "category", "risk_score", "esg_score", "payment_terms", "currency", "status", "created_date"],
        "description": "Supplier/vendor master data",
        "primary_key": "supplier_id"
    },
    "employee_master": {
        "columns": ["employee_id", "employee_name", "department", "cost_center", "manager_id",
                   "region", "designation", "status"],
        "description": "Employee master data",
        "primary_key": "employee_id"
    },
    "item_master": {
        "columns": ["item_id", "item_name", "category", "subcategory", "unit_price",
                   "manufacturer", "brand", "country_of_origin", "status"],
        "description": "Item/product master data",
        "primary_key": "item_id"
    }
}

# Entity to table mapping
ENTITY_TABLE_MAP = {
    "supplier": "supplier_master",
    "employee": "employee_master",
    "buyer": "employee_master",
    "item": "item_master",
    "product": "item_master"
}


class EnhancedSQLAgent:
    """Generate SQL directly from intent and schema (no intermediate planner)."""

    def __init__(self):
        """Initialize the Enhanced SQL Agent."""
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=settings.openai_api_key
        )

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert SQL generator for Snowflake databases.

Generate clean, efficient SQL queries directly from user intent and schema.

Available Schema:
{schema_info}

Rules:
1. Generate valid Snowflake SQL syntax
2. Use exact table and column names from schema above
3. Always add "LIMIT 1000" if no limit specified (for safety)
4. Use proper JOIN syntax if multiple tables needed
5. Apply filters in WHERE clause
6. Use GROUP BY for aggregations
7. Add ORDER BY as specified in intent
8. Quote identifiers if they contain special characters
9. Keep queries simple and readable
10. Validate all columns exist in schema

Important:
- Database: PROCUREMENT_DB
- Schema: PROCUREMENT
- Always use SELECT, never UPDATE/DELETE/DROP
- Prefix columns with table name (e.g., supplier_master.region)

Examples:

Question: "Show top 10 suppliers by region"
Intent: {{"entities": ["supplier"], "dimensions": ["region"], "limit": 10}}
SQL:
```sql
SELECT
    supplier_master.region,
    COUNT(*) as count
FROM PROCUREMENT_DB.PROCUREMENT.supplier_master
GROUP BY supplier_master.region
ORDER BY count DESC
LIMIT 10
```

Question: "List suppliers in APAC region"
Intent: {{"entities": ["supplier"], "filters": [{{"field": "region", "value": "APAC"}}]}}
SQL:
```sql
SELECT
    supplier_master.supplier_id,
    supplier_master.supplier_name,
    supplier_master.region,
    supplier_master.country
FROM PROCUREMENT_DB.PROCUREMENT.supplier_master
WHERE supplier_master.region = 'APAC'
LIMIT 1000
```

Question: "Count employees by department"
Intent: {{"entities": ["employee"], "aggregation": "count", "dimensions": ["department"]}}
SQL:
```sql
SELECT
    employee_master.department,
    COUNT(*) as count
FROM PROCUREMENT_DB.PROCUREMENT.employee_master
GROUP BY employee_master.department
ORDER BY count DESC
LIMIT 1000
```

Return ONLY the SQL query. No markdown code blocks. No explanation. Just the SQL."""),
            ("human", """Generate SQL for this query:

Question: {question}

Intent:
- Entities: {entities}
- Metric: {metric}
- Aggregation: {aggregation}
- Dimensions: {dimensions}
- Filters: {filters}
- Limit: {limit}
- Sort Order: {sort_order}

Generate the SQL query:""")
        ])

    def _get_schema_info(self) -> str:
        """Get formatted schema information."""
        info = []
        for table, meta in SCHEMA_METADATA.items():
            cols = ", ".join(meta["columns"])
            info.append(f"Table: {table}\n  Description: {meta['description']}\n  Columns: {cols}")
        return "\n\n".join(info)

    def _identify_tables(self, entities: list) -> list:
        """Identify which tables are needed based on intent entities."""
        tables = []
        for entity in entities:
            entity_lower = entity.lower()
            if entity_lower in ENTITY_TABLE_MAP:
                table = ENTITY_TABLE_MAP[entity_lower]
                if table not in tables:
                    tables.append(table)

        # Default to supplier_master if no tables identified
        if not tables:
            tables = ["supplier_master"]

        return tables

    def generate_sql(self, state: AgentState) -> AgentState:
        """
        Generate SQL directly from intent and schema.

        Args:
            state: Current agent state with 'intent'

        Returns:
            Updated state with 'sql' and 'explanation'
        """
        if state.get("error"):
            return state

        intent = state.get("intent")
        if not intent:
            state["error"] = "No intent found for SQL generation"
            return state

        question = state["question"]
        logger.info(f"Enhanced SQL Agent: Generating SQL for entities: {intent.entities}")

        try:
            # Identify relevant tables
            tables = self._identify_tables(intent.entities)
            state["tables_used"] = tables  # Store for audit

            # Create the chain
            chain = self.prompt | self.llm

            # Format filters for prompt
            filters_str = ", ".join([
                f"{f.get('field')} {f.get('operator', '=')} {f.get('value')}"
                for f in intent.filters
            ]) if intent.filters else "None"

            # Invoke the chain
            result = chain.invoke({
                "schema_info": self._get_schema_info(),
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
            if sql_text.startswith("```"):
                lines = sql_text.split("\n")
                # Remove first line (```sql) and last line (```)
                sql_text = "\n".join(lines[1:-1]) if len(lines) > 2 else sql_text
                sql_text = sql_text.replace("```sql", "").replace("```", "")

            sql_text = sql_text.strip()

            # Add LIMIT if not present (safety)
            if "LIMIT" not in sql_text.upper():
                sql_text += "\nLIMIT 1000"

            logger.info(f"Enhanced SQL Agent: Generated SQL ({len(sql_text)} chars)")

            state["sql"] = sql_text

            # Generate explanation
            state["explanation"] = self._generate_explanation(question, sql_text, intent)

        except Exception as e:
            logger.error(f"Enhanced SQL Agent: Error generating SQL: {e}")
            state["error"] = f"Failed to generate SQL: {str(e)}"

        return state

    def _generate_explanation(self, question: str, sql: str, intent: Any) -> str:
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
enhanced_sql_agent = EnhancedSQLAgent()
