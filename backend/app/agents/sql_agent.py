"""SQL Generator Agent - converts query plan to executable SQL."""
import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.agents.state import AgentState

logger = logging.getLogger(__name__)


class SQLAgent:
    """Generate SQL from query execution plan."""

    def __init__(self):
        """Initialize the SQL Agent."""
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=settings.openai_api_key
        )

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert SQL generator for Snowflake databases.

Your job is to generate clean, efficient SQL queries based on the query plan.

Rules:
1. Generate valid Snowflake SQL syntax
2. Use the exact table and column names from the plan
3. Always add "LIMIT 1000" if no limit is specified (for safety)
4. Use proper JOIN syntax if multiple tables
5. Apply filters in WHERE clause
6. Use GROUP BY for aggregations
7. Add ORDER BY as specified
8. Quote identifiers if they contain special characters
9. Do NOT use subqueries unless absolutely necessary
10. Keep queries simple and readable

Important:
- Database: PROCUREMENT_DB
- Schema: PROCUREMENT
- Always use SELECT, never UPDATE/DELETE/DROP
- Validate column names against the schema

Return ONLY the SQL query. No explanation. No markdown. Just the SQL."""),
            ("human", """Generate SQL for this query plan:

Question: {question}

Intent:
{intent}

Query Plan:
Tables: {tables}
Columns: {columns}
Filters: {filters}
Group By: {group_by}
Order By: {order_by}
Limit: {limit}

Schema Context:
{schema_context}

Generate the SQL query:""")
        ])

    def _format_schema_context(self, schema_context: list) -> str:
        """Format schema context for prompt."""
        if not schema_context:
            return "No schema context"

        lines = []
        for ctx in schema_context:
            table = ctx["table"]
            cols = ", ".join(ctx["metadata"]["columns"])
            lines.append(f"{table}: {cols}")

        return "\n".join(lines)

    def generate_sql(self, state: AgentState) -> AgentState:
        """
        Generate SQL from query plan.

        Args:
            state: Current agent state with 'query_plan'

        Returns:
            Updated state with 'sql' and 'explanation'
        """
        if state.get("error"):
            return state

        query_plan = state.get("query_plan")
        if not query_plan:
            state["error"] = "No query plan found for SQL generation"
            return state

        question = state["question"]
        intent = state.get("intent")
        schema_context = state.get("schema_context", [])

        logger.info(f"SQL Agent: Generating SQL for tables: {query_plan.tables}")

        try:
            # Create the chain
            chain = self.prompt | self.llm

            # Invoke the chain
            sql = chain.invoke({
                "question": question,
                "intent": intent.dict() if intent else {},
                "tables": ", ".join(query_plan.tables),
                "columns": ", ".join(query_plan.columns) if query_plan.columns else "*",
                "filters": " AND ".join(query_plan.filters) if query_plan.filters else "None",
                "group_by": ", ".join(query_plan.group_by) if query_plan.group_by else "None",
                "order_by": query_plan.order_by or "None",
                "limit": query_plan.limit or 1000,
                "schema_context": self._format_schema_context(schema_context)
            })

            sql_text = sql.content.strip()

            # Clean up the SQL (remove markdown if present)
            if sql_text.startswith("```"):
                lines = sql_text.split("\n")
                sql_text = "\n".join(lines[1:-1]) if len(lines) > 2 else sql_text

            sql_text = sql_text.strip()

            # Add LIMIT if not present (safety)
            if "LIMIT" not in sql_text.upper():
                sql_text += " LIMIT 1000"

            logger.info(f"SQL Agent: Generated SQL ({len(sql_text)} chars)")

            state["sql"] = sql_text

            # Generate explanation
            state["explanation"] = self._generate_explanation(question, sql_text, intent)

        except Exception as e:
            logger.error(f"SQL Agent: Error generating SQL: {e}")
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

            if intent.dimensions:
                parts.append(f"grouped by {', '.join(intent.dimensions)}")

            if intent.filters:
                filter_desc = []
                for f in intent.filters:
                    filter_desc.append(f"{f.get('field')} {f.get('operator')} {f.get('value')}")
                if filter_desc:
                    parts.append(f"filtered by {', '.join(filter_desc)}")

            if intent.limit:
                parts.append(f"limited to top {intent.limit} results")

        if parts:
            return "This query " + ", ".join(parts) + "."
        else:
            return f"This query retrieves data based on: {question}"


# Global instance
sql_agent = SQLAgent()
