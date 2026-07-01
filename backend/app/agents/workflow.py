"""LangGraph workflow orchestrating the three agents."""
import logging
import time
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.intent_agent import intent_agent
from app.agents.planner_agent import planner_agent
from app.agents.sql_agent import sql_agent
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


# Create the LangGraph workflow
def create_workflow() -> StateGraph:
    """
    Create the LangGraph workflow with 3 agents + execution.

    Flow:
    User Question → Intent Agent → Planner Agent → SQL Agent → Execute SQL → Results
    """
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("extract_intent", intent_agent.extract_intent)
    workflow.add_node("create_plan", planner_agent.create_plan)
    workflow.add_node("generate_sql", sql_agent.generate_sql)
    workflow.add_node("execute_sql", execute_sql_node)

    # Define edges
    workflow.set_entry_point("extract_intent")

    workflow.add_edge("extract_intent", "create_plan")
    workflow.add_edge("create_plan", "generate_sql")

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
query_workflow = create_workflow()


async def process_query(question: str) -> AgentState:
    """
    Process a natural language question through the agent workflow.

    Args:
        question: Natural language question

    Returns:
        Final state with results
    """
    logger.info(f"=== Processing Query: {question} ===")

    initial_state: AgentState = {
        "question": question,
        "intent": None,
        "query_plan": None,
        "schema_context": None,
        "sql": None,
        "explanation": None,
        "results": None,
        "error": None,
        "confidence": 0.0,
        "execution_time_ms": 0.0
    }

    try:
        # Run the workflow
        final_state = query_workflow.invoke(initial_state)
        logger.info(f"=== Query Processing Complete ===")
        return final_state

    except Exception as e:
        logger.error(f"Workflow error: {e}")
        initial_state["error"] = f"Workflow failed: {str(e)}"
        return initial_state
