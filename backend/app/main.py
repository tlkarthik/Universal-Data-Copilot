"""FastAPI application entry point."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.services import snowflake_service

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    logger.info("Starting Universal Data Copilot API...")
    logger.info(f"Environment: {settings.environment}")

    # Test Snowflake connection
    try:
        if snowflake_service.test_connection():
            logger.info("✓ Snowflake connection successful")
        else:
            logger.warning("✗ Snowflake connection failed")
    except Exception as e:
        logger.error(f"✗ Snowflake connection error: {e}")

    yield

    # Shutdown
    logger.info("Shutting down...")
    snowflake_service.close()


app = FastAPI(
    title="Universal Data Copilot API",
    description="AI-powered natural language to SQL conversion for enterprise data",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Universal Data Copilot API",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    snowflake_status = snowflake_service.test_connection()

    return {
        "status": "healthy" if snowflake_status else "degraded",
        "services": {
            "api": "up",
            "snowflake": "up" if snowflake_status else "down"
        }
    }


# Import and include routers
from app.api import query_router
from app.api.enrichment import router as enrichment_router

app.include_router(query_router, prefix="/api/query", tags=["query"])
app.include_router(enrichment_router, tags=["enrichment"])
