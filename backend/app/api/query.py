"""Query API endpoints."""
import logging
import time
import uuid
from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from app.models import QueryRequest, QueryResponse
from app.agents.workflow_v2 import process_query_v2
from app.core.logging_config import query_logger, token_logger, telemetry_logger, error_logger
from app.services.token_tracker import token_tracker
from app.services.langsmith_service import langsmith_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=QueryResponse)
async def query_data(
    request: QueryRequest,
    x_openai_api_key: Optional[str] = Header(None, alias="X-OpenAI-API-Key")
):
    """
    Process a natural language query and return results (2-agent workflow).

    Args:
        request: Query request with natural language question

    Returns:
        Query response with SQL, explanation, and results
    """
    query_id = str(uuid.uuid4())
    start_time = time.time()

    # Log query start
    query_logger.info("Query started", extra={
        'extra_data': {
            'query_id': query_id,
            'question': request.question
        }
    })

    logger.info(f"Received query (2-agent): {request.question} [ID: {query_id}]")

    try:
        # Process through 2-agent workflow with optional user API key
        final_state = await process_query_v2(request.question, api_key=x_openai_api_key)

        # Check for errors
        if final_state.get("error"):
            error_logger.error("Query processing failed", extra={
                'extra_data': {
                    'query_id': query_id,
                    'error': final_state['error']
                }
            })
            raise HTTPException(
                status_code=400,
                detail=f"Query processing failed: {final_state['error']}"
            )

        # Track tokens
        token_data = token_tracker.track_query({
            'prompt': request.question + str(final_state.get('intent', {})),
            'completion': final_state.get('sql', '') + final_state.get('explanation', '')
        })

        # Log tokens
        token_logger.info("Token usage", extra={
            'extra_data': {
                'query_id': query_id,
                **token_data
            }
        })

        # Calculate total time
        total_time = (time.time() - start_time) * 1000

        # Log telemetry
        telemetry_logger.info("Query completed", extra={
            'extra_data': {
                'query_id': query_id,
                'total_time_ms': total_time,
                'row_count': len(final_state.get('results', [])),
                'success': True,
                **token_data
            }
        })

        # Build response with tracking data
        response = QueryResponse(
            question=request.question,
            intent=final_state["intent"],
            sql=final_state["sql"] or "",
            explanation=final_state["explanation"] or "",
            results=final_state["results"] or [],
            row_count=len(final_state["results"] or []),
            execution_time_ms=final_state.get("execution_time_ms", 0.0),
            confidence=final_state.get("confidence", 0.0),
            prompt_tokens=token_data.get("prompt_tokens"),
            completion_tokens=token_data.get("completion_tokens"),
            total_tokens=token_data.get("total_tokens"),
            cost_usd=token_data.get("cost_usd")
        )

        logger.info(f"Query successful: {response.row_count} rows returned, ${token_data['cost_usd']} cost")
        return response

    except HTTPException:
        raise
    except Exception as e:
        error_logger.error(f"Query endpoint error: {str(e)}", extra={
            'extra_data': {'query_id': query_id}
        })
        logger.error(f"Query endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check for query endpoint."""
    return {"status": "healthy", "service": "query"}
