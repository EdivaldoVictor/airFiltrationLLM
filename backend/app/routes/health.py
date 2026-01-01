import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from utils import get_db, health_check
from utils.cache import get_cache_stats
from services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/health")
async def health_endpoint():
    """Basic health check endpoint."""
    return {
        "status": "ok",
        "service": "air-filtration-llm-api",
    }


@router.get("/health/detailed")
async def detailed_health_check(db: Session = Depends(get_db)):
    """Detailed health check including all services."""
    
    # Check database
    db_healthy = health_check()
    
    # Check cache
    cache_stats = await get_cache_stats()
    cache_healthy = cache_stats.get("status") == "online"
    
    # Check LLM service
    llm_service = get_llm_service()
    llm_healthy = await llm_service.health_check()
    
    overall_healthy = db_healthy and cache_healthy and llm_healthy
    
    return {
        "status": "ok" if overall_healthy else "degraded",
        "services": {
            "database": {
                "status": "healthy" if db_healthy else "unhealthy",
            },
            "cache": {
                "status": cache_stats.get("status"),
                "stats": cache_stats,
            },
            "llm": {
                "status": "healthy" if llm_healthy else "unhealthy",
                "model": "phi",
            },
        },
    }


@router.get("/health/cache")
async def cache_health():
    """Cache health check endpoint."""
    stats = await get_cache_stats()
    return stats


@router.get("/health/database")
async def database_health(db: Session = Depends(get_db)):
    """Database health check endpoint."""
    is_healthy = health_check()
    return {
        "status": "healthy" if is_healthy else "unhealthy",
        "database": "postgresql",
    }
