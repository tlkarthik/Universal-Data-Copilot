"""Query Planner Agent - determines tables, joins, and execution plan."""
import logging
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.core.config import settings
from app.models import QueryPlan
from app.agents.state import AgentState

logger = logging.getLogger(__name__)

# Procurement schema metadata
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


class PlannerAgent:
    """Create query execution plan based on intent."""

    def __init__(self):
        """Initialize the Planner Agent."""
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=settings.openai_api_key
        )

        self.parser = JsonOutputParser(pydantic_object=QueryPlan)

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert SQL query planner for a procurement data warehouse.

Available schema:
{schema_info}

Your job is to create an execution plan that specifies:
1. tables: Which tables to query (list of table names)
2. joins: How to join tables (list of dict with table1, table2, condition)
3. columns: Which columns to select (list of column names with table prefix)
4. filters: WHERE clause conditions (list of SQL expressions)
5. group_by: GROUP BY columns (list)
6. order_by: ORDER BY clause (string)
7. limit: LIMIT value (integer or null)

Rules:
- Use table names from the schema above
- Always prefix columns with table name (e.g., supplier_master.supplier_name)
- For aggregations, include both the aggregate column and group by columns
- Keep it simple - only join tables if absolutely necessary
- Validate that all referenced columns exist in the schema

Example:
Intent: {{"entities": ["supplier"], "metric": "spend", "dimensions": ["region"], "limit": 10}}
Plan: {{"tables": ["supplier_master"], "joins": [], "columns": ["supplier_master.region", "SUM(supplier_master.spend) as total_spend"], "filters": [], "group_by": ["supplier_master.region"], "order_by": "total_spend DESC", "limit": 10}}

Return ONLY valid JSON. No additional text.

{format_instructions}"""),
            ("human", """Create a query plan for this intent:
{intent}

Question: {question}""")
        ])

    def _get_schema_info(self) -> str:
        """Get formatted schema information."""
        info = []
        for table, meta in SCHEMA_METADATA.items():
            cols = ", ".join(meta["columns"])
            info.append(f"- {table}: {meta['description']}\n  Columns: {cols}")
        return "\n\n".join(info)

    def _identify_tables(self, intent: Dict[str, Any]) -> List[str]:
        """Identify which tables are needed based on intent entities."""
        tables = []
        entities = intent.get("entities", [])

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

    def create_plan(self, state: AgentState) -> AgentState:
        """
        Create query execution plan.

        Args:
            state: Current agent state with 'intent'

        Returns:
            Updated state with 'query_plan'
        """
        if state.get("error"):
            return state

        intent = state.get("intent")
        if not intent:
            state["error"] = "No intent found for planning"
            return state

        question = state["question"]
        logger.info(f"Planner Agent: Creating query plan for entities: {intent.entities}")

        try:
            # Simple planning for MVP - identify tables
            tables = self._identify_tables(intent.dict())

            # Store schema context
            schema_context = [
                {"table": table, "metadata": SCHEMA_METADATA[table]}
                for table in tables if table in SCHEMA_METADATA
            ]
            state["schema_context"] = schema_context

            # Create the chain
            chain = self.prompt | self.llm | self.parser

            # Get format instructions
            format_instructions = self.parser.get_format_instructions()

            # Invoke the chain
            result = chain.invoke({
                "schema_info": self._get_schema_info(),
                "intent": intent.dict(),
                "question": question,
                "format_instructions": format_instructions
            })

            # Parse to QueryPlan model
            query_plan = QueryPlan(**result)
            logger.info(f"Planner Agent: Created plan - tables: {query_plan.tables}")

            state["query_plan"] = query_plan

        except Exception as e:
            logger.error(f"Planner Agent: Error creating plan: {e}")
            state["error"] = f"Failed to create query plan: {str(e)}"

        return state


# Global instance
planner_agent = PlannerAgent()
