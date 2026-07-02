"""Intent Extraction Agent - extracts user intent from natural language."""
import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.core.config import settings
from app.models import Intent
from app.agents.state import AgentState

logger = logging.getLogger(__name__)


class IntentAgent:
    """Extract intent from natural language queries."""

    def __init__(self):
        """Initialize the Intent Agent with default settings."""
        self.default_api_key = settings.openai_api_key
        self.parser = JsonOutputParser(pydantic_object=Intent)

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at extracting structured intent from natural language queries about procurement data.

Available entities:
- supplier: Information about suppliers/vendors
- employee: Information about employees/buyers
- item: Information about items/products
- purchase_order (po): Purchase order information
- invoice: Invoice information
- payment: Payment information
- contract: Contract information

Common metrics:
- spend: Total spending amount
- count: Count of records
- average_amount: Average value
- total_quantity: Total quantity

Extract the following from the user's question:
1. entities: Main entities being queried (list)
2. metric: What to measure (spend, count, etc.)
3. aggregation: How to aggregate (sum, count, avg, max, min)
4. dimensions: What to group by (region, category, supplier_name, etc.)
5. filters: Conditions to filter by (list of dict with field, operator, value)
6. time_period: Time-based filters (last quarter, this year, etc.)
7. limit: Number of results to return
8. sort_order: asc or desc

Examples:
Q: "Show top 10 suppliers by spend"
A: {{"entities": ["supplier"], "metric": "spend", "aggregation": "sum", "dimensions": ["supplier_name"], "filters": [], "limit": 10, "sort_order": "desc"}}

Q: "List suppliers in APAC region with high risk score"
A: {{"entities": ["supplier"], "metric": null, "aggregation": null, "dimensions": [], "filters": [{{"field": "region", "operator": "=", "value": "APAC"}}, {{"field": "risk_score", "operator": ">", "value": 70}}], "limit": null, "sort_order": "desc"}}

Q: "Count purchase orders by status"
A: {{"entities": ["purchase_order"], "metric": "count", "aggregation": "count", "dimensions": ["status"], "filters": [], "limit": null, "sort_order": "desc"}}

Return ONLY valid JSON matching the schema. No additional text.

{format_instructions}"""),
            ("human", "{question}")
        ])

    def _get_llm(self, api_key: str = None):
        """Get LLM instance with specified or default API key."""
        return ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=api_key or self.default_api_key
        )

    def extract_intent(self, state: AgentState) -> AgentState:
        """
        Extract intent from the user's question.

        Args:
            state: Current agent state with 'question'

        Returns:
            Updated state with 'intent'
        """
        question = state["question"]
        api_key = state.get("api_key")
        logger.info(f"Intent Agent: Extracting intent from: {question}")

        try:
            # Get LLM with appropriate API key
            llm = self._get_llm(api_key)

            # Create the chain
            chain = self.prompt | llm | self.parser

            # Get format instructions
            format_instructions = self.parser.get_format_instructions()

            # Invoke the chain
            result = chain.invoke({
                "question": question,
                "format_instructions": format_instructions
            })

            # Parse to Intent model
            intent = Intent(**result)
            logger.info(f"Intent Agent: Extracted intent - entities: {intent.entities}, metric: {intent.metric}")

            state["intent"] = intent
            state["confidence"] = 0.8  # Initial confidence

        except Exception as e:
            logger.error(f"Intent Agent: Error extracting intent: {e}")
            state["error"] = f"Failed to extract intent: {str(e)}"
            state["confidence"] = 0.0

        return state


# Global instance
intent_agent = IntentAgent()
