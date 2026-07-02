"""
Enrichment API - Trigger schema enrichment pipeline
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

from app.services.enrichment import enrichment_service
from app.services.metadata import metadata_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/enrichment", tags=["enrichment"])


class EnrichmentRequest(BaseModel):
    """Request to trigger enrichment."""
    mode: str = "full"  # "full" or "incremental"
    clear_existing: bool = False  # Clear database before enrichment


class EnrichmentResponse(BaseModel):
    """Enrichment result."""
    success: bool
    tables_enriched: int
    columns_enriched: int
    cost_usd: float
    duration_seconds: int
    message: str


class MetadataStatsResponse(BaseModel):
    """Metadata statistics."""
    tables: int
    columns: int
    database_path: str


@router.post("/run", response_model=EnrichmentResponse)
async def run_enrichment(request: EnrichmentRequest):
    """
    Trigger schema enrichment pipeline.

    This will:
    1. Fetch tables from Snowflake INFORMATION_SCHEMA
    2. Auto-enrich columns (samples, cardinality, null %)
    3. AI-enrich with GPT-4o (descriptions, synonyms)
    4. Save to SQLite database

    Example:
    ```
    POST /api/enrichment/run
    {
        "mode": "full",
        "clear_existing": true
    }
    ```

    Cost: ~$0.20-0.30 for 100-120 columns
    Time: ~3-5 minutes
    """
    logger.info(f"Enrichment requested: mode={request.mode}, clear={request.clear_existing}")

    try:
        # Clear existing data if requested
        if request.clear_existing:
            logger.info("Clearing existing metadata from database")
            metadata_service.clear_all_data()

        # Run enrichment
        result = await enrichment_service.enrich_full_schema(mode=request.mode)

        return EnrichmentResponse(
            success=True,
            tables_enriched=result["tables_enriched"],
            columns_enriched=result["columns_enriched"],
            cost_usd=result["cost_usd"],
            duration_seconds=result["duration_seconds"],
            message=f"Successfully enriched {result['tables_enriched']} tables with {result['columns_enriched']} columns"
        )

    except Exception as e:
        logger.error(f"Enrichment failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Enrichment failed: {str(e)}"
        )


@router.get("/stats", response_model=MetadataStatsResponse)
async def get_metadata_stats():
    """
    Get current metadata statistics.

    Returns count of tables and columns in the database.
    """
    try:
        table_count = metadata_service.get_table_count()
        column_count = metadata_service.get_column_count()

        return MetadataStatsResponse(
            tables=table_count,
            columns=column_count,
            database_path=metadata_service.db_path
        )

    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get metadata stats: {str(e)}"
        )


@router.get("/tables")
async def get_all_tables():
    """
    Get all enriched tables from database.

    Returns the full enriched metadata in the same format as enriched_metadata.json
    """
    try:
        tables = metadata_service.get_all_tables()

        return {
            "database": "PROCUREMENT_DB",
            "schema": "PROCUREMENT",
            "tables": tables,
            "count": len(tables)
        }

    except Exception as e:
        logger.error(f"Failed to get tables: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get tables: {str(e)}"
        )


@router.delete("/clear")
async def clear_metadata():
    """
    Clear all metadata from database.

    WARNING: This will delete all enriched metadata!
    """
    try:
        metadata_service.clear_all_data()

        return {
            "success": True,
            "message": "All metadata cleared from database"
        }

    except Exception as e:
        logger.error(f"Failed to clear metadata: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear metadata: {str(e)}"
        )
