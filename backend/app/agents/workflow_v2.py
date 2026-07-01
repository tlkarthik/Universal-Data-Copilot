"""LangGraph workflow with 2 agents (Intent + Enhanced SQL)."""
import logging
import time
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.intent_agent import intent_agent
from app.agents.enhanced_sql_agent import enhanced_sql_agent
from app.services import snowflake_service

logger = logging.getLogger(__name__)


def execute_sql_node(state: AgentState) -> AgentState:
    """
    Execute the generated SQL and store results.

    Args:
        state: Current agent state with 'sql'

    Returns:
        Updated state with 'results'
    """
    if state.get("error"):
        return state

    sql = state.get("sql")
    if not sql:
        state["error"] = "No SQL found to execute"
        return state

    logger.info("Execution Node: Running SQL query")

    try:
        start_time = time.time()

        # Execute query
        results = snowflake_service.execute_query(sql)

        execution_time = (time.time() - start_time) * 1000  # Convert to ms

        logger.info(f"Execution Node: Query returned {len(results)} rows in {execution_time:.2f}ms")

        state["results"] = results
        state["execution_time_ms"] = execution_time

        # Boost confidence if results returned
        if results:
            state["confidence"] = min(state.get("confidence", 0.5) + 0.1, 1.0)

    except Exception as e:
        logger.error(f"Execution Node: Error executing SQL: {e}")
        state["error"] = f"SQL execution failed: {str(e)}"
        state["results"] = []
        state["execution_time_ms"] = 0.0
        state["confidence"] = 0.0

    return state


def should_continue(state: AgentState) -> str:
    """Determine if workflow should continue or end."""
    if state.get("error"):
        logger.warning(f"Workflow ending due to error: {state['error']}")
        return END

    return "execute_sql"


# Create the 2-agent LangGraph workflow
def create_workflow_v2() -> StateGraph:
    """
    Create the simplified 2-agent LangGraph workflow.

    Flow:
    User Question → Intent Agent → Enhanced SQL Agent → Execute SQL → Results
    """
    workflow = StateGraph(AgentState)

    # Add nodes (only 2 agents + execution)
    workflow.add_node("extract_intent", intent_agent.extract_intent)
    workflow.add_node("generate_sql", enhanced_sql_agent.generate_sql)
    workflow.add_node("execute_sql", execute_sql_node)

    # Define edges (simplified - no planner)
    workflow.set_entry_point("extract_intent")

    # Direct connection: Intent → SQL (no planner in between)
    workflow.add_edge("extract_intent", "generate_sql")

    # Conditional edge after SQL generation
    workflow.add_conditional_edges(
        "generate_sql",
        should_continue,
        {
            "execute_sql": "execute_sql",
            END: END
        }
    )

    workflow.add_edge("execute_sql", END)

    return workflow.compile()


# Global compiled workflow
query_workflow_v2 = create_workflow_v2()


async def process_query_v2(question: str, api_key: str = None) -> AgentState:
    """
    Process a natural language question through the 2-agent workflow.

    Args:
        question: Natural language question
        api_key: Optional user-provided OpenAI API key

    Returns:
        Final state with results
    """
    logger.info(f"=== Processing Query (2-Agent): {question} ===")
    if api_key:
        logger.info("Using user-provided API key")

    initial_state: AgentState = {
        "question": question,
        "intent": None,
        "query_plan": None,  # Not used in v2
        "schema_context": None,  # Not used in v2
        "sql": None,
        "explanation": None,
        "results": None,
        "error": None,
        "api_key": api_key,  # Pass API key through state
        "confidence": 0.0,
        "execution_time_ms": 0.0
    }

    try:
        # Run the workflow
        final_state = query_workflow_v2.invoke(initial_state)
        logger.info(f"=== Query Processing Complete (2-Agent) ===")
        return final_state

    except Exception as e:
        logger.error(f"Workflow error: {e}")
        initial_state["error"] = f"Workflow failed: {str(e)}"
        return initial_state
