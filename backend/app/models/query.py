"""Pydantic models for query processing."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """User query request."""
    question: str = Field(..., description="Natural language question")
    session_id: Optional[str] = Field(None, description="Session ID for conversation context")


class TableInfo(BaseModel):
    """Information about a database table."""
    table_name: str
    columns: List[str]
    description: Optional[str] = None


class Intent(BaseModel):
    """Extracted intent from natural language."""
    entities: List[str] = Field(default_factory=list, description="Main entities (supplier, employee, etc.)")
    metric: Optional[str] = Field(None, description="Metric to calculate (spend, count, etc.)")
    aggregation: Optional[str] = Field(None, description="Aggregation function (sum, count, avg, etc.)")
    dimensions: List[str] = Field(default_factory=list, description="Group by dimensions")
    filters: List[Dict[str, Any]] = Field(default_factory=list, description="Filter conditions")
    time_period: Optional[str] = Field(None, description="Time period filter")
    limit: Optional[int] = Field(None, description="Result limit")
    sort_order: Optional[str] = Field("desc", description="Sort order (asc/desc)")


class QueryPlan(BaseModel):
    """Execution plan for the query."""
    tables: List[str] = Field(default_factory=list, description="Tables needed")
    joins: List[Dict[str, str]] = Field(default_factory=list, description="Join conditions")
    columns: List[str] = Field(default_factory=list, description="Columns to select")
    filters: List[str] = Field(default_factory=list, description="WHERE conditions")
    group_by: List[str] = Field(default_factory=list, description="GROUP BY columns")
    order_by: Optional[str] = Field(None, description="ORDER BY clause")
    limit: Optional[int] = Field(None, description="LIMIT value")


class QueryResponse(BaseModel):
    """Query execution response."""
    question: str
    intent: Intent
    sql: str
    explanation: str
    results: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: float
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score")

    # Token usage tracking
    prompt_tokens: Optional[int] = Field(None, description="Tokens used in prompt")
    completion_tokens: Optional[int] = Field(None, description="Tokens used in completion")
    total_tokens: Optional[int] = Field(None, description="Total tokens used")
    cost_usd: Optional[float] = Field(None, description="Cost in USD")
