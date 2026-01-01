"""Query processing endpoints."""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from utils import get_db
from schemas import QueryRequest, QueryResponse, QueryTypeEnum
from services.query_service import QueryService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/process", response_model=QueryResponse)
async def process_query(
    query_request: QueryRequest,
    db: Session = Depends(get_db),
):
    """Process a customer query and generate recommendations."""
    try:
        result = await QueryService.process_customer_query(db, query_request)
        
        # Fetch the full query with recommendations
        query_obj = QueryService.get_query_by_id(db, result["query_id"])
        if not query_obj:
            raise HTTPException(status_code=404, detail="Query not found")
        
        return query_obj
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail="Failed to process query")


@router.get("/{query_id}", response_model=QueryResponse)
async def get_query(
    query_id: int,
    db: Session = Depends(get_db),
):
    """Get a query by ID with recommendations."""
    try:
        query = QueryService.get_query_by_id(db, query_id)
        if not query:
            raise HTTPException(status_code=404, detail="Query not found")
        return query
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting query: {e}")
        raise HTTPException(status_code=500, detail="Failed to get query")


@router.get("/history/{customer_id}")
async def get_customer_history(
    customer_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get query history for a customer."""
    try:
        queries, total = QueryService.get_query_history(
            db,
            customer_id=customer_id,
            skip=skip,
            limit=limit,
        )
        return {
            "total": total,
            "items": queries,
            "page": skip // limit + 1,
            "page_size": limit,
        }
    except Exception as e:
        logger.error(f"Error getting customer history: {e}")
        raise HTTPException(status_code=500, detail="Failed to get customer history")


@router.get("/")
async def list_queries(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List all queries with pagination."""
    try:
        queries, total = QueryService.get_query_history(
            db,
            skip=skip,
            limit=limit,
        )
        return {
            "total": total,
            "items": queries,
            "page": skip // limit + 1,
            "page_size": limit,
        }
    except Exception as e:
        logger.error(f"Error listing queries: {e}")
        raise HTTPException(status_code=500, detail="Failed to list queries")
