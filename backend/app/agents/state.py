"""LangGraph agent state definition."""
from typing import TypedDict, List, Dict, Any, Optional
from app.models import Intent, QueryPlan


class AgentState(TypedDict):
    """Shared state between agents in the LangGraph workflow."""

    # Input
    question: str
    api_key: Optional[str]  # User-provided OpenAI API key

    # Intent Extraction Agent output
    intent: Optional[Intent]

    # Query Planner Agent output
    query_plan: Optional[QueryPlan]
    schema_context: Optional[List[Dict[str, Any]]]  # Relevant table/column info

    # SQL Generator Agent output
    sql: Optional[str]
    explanation: Optional[str]

    # Final results
    results: Optional[List[Dict[str, Any]]]
    error: Optional[str]
    confidence: float

    # Metadata
    execution_time_ms: float
