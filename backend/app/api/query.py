"""Query API endpoints."""
import logging
from fastapi import APIRouter, HTTPException
from app.models import QueryRequest, QueryResponse
from app.agents.workflow_v2 import process_query_v2

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=QueryResponse)
async def query_data(request: QueryRequest):
    """
    Process a natural language query and return results (2-agent workflow).

    Args:
        request: Query request with natural language question

    Returns:
        Query response with SQL, explanation, and results
    """
    logger.info(f"Received query (2-agent): {request.question}")

    try:
        # Process through 2-agent workflow
        final_state = await process_query_v2(request.question)

        # Check for errors
        if final_state.get("error"):
            raise HTTPException(
                status_code=400,
                detail=f"Query processing failed: {final_state['error']}"
            )

        # Build response
        response = QueryResponse(
            question=request.question,
            intent=final_state["intent"],
            sql=final_state["sql"] or "",
            explanation=final_state["explanation"] or "",
            results=final_state["results"] or [],
            row_count=len(final_state["results"] or []),
            execution_time_ms=final_state.get("execution_time_ms", 0.0),
            confidence=final_state.get("confidence", 0.0)
        )

        logger.info(f"Query successful: {response.row_count} rows returned")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check for query endpoint."""
    return {"status": "healthy", "service": "query"}
