"""
FastAPI Endpoint for Nova Corrente Agent - Enterprise Edition
Production-grade REST API with validation, caching, and observability
"""

import os
import sys
from typing import Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
import time

# Add lib to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))

from nova_agent import get_agent, AgentResponse, ValidationError, response_cache, logger


# FastAPI app
app = FastAPI(
    title="Nova Corrente Intelligence API",
    description="Strategic Market Intelligence Agent for Nova Corrente - Enterprise Edition",
    version="2.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_timing_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = (time.time() - start_time) * 1000
    response.headers["X-Response-Time"] = f"{duration:.0f}ms"
    return response


# Request/Response models
class QueryRequest(BaseModel):
    """Request body for agent query."""
    query: str = Field(..., min_length=1, max_length=4000, description="The question to ask")
    include_sources: bool = Field(False, description="Include RAG sources in response")
    use_cache: bool = Field(True, description="Use response caching")
    
    @validator("query")
    def clean_query(cls, v):
        return v.strip()


class QueryResponse(BaseModel):
    """Response from agent query."""
    response: str
    cached: bool = False
    duration_ms: float = 0
    request_id: Optional[str] = None
    sources: Optional[list] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    pipe: Optional[str] = None
    model: Optional[str] = None
    memory: Optional[str] = None
    cache_stats: Optional[dict] = None
    error: Optional[str] = None


class CacheStatsResponse(BaseModel):
    """Cache statistics response."""
    hits: int
    misses: int
    hit_rate: str
    size: int


# Exception handler
@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": str(exc), "type": "validation_error"},
    )


# Endpoints
@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "agent": "Nova Corrente Master Intelligence - Enterprise",
        "version": "2.0.0",
    }


@app.post("/ask", response_model=QueryResponse)
async def ask_agent(request: QueryRequest):
    """
    Ask the Nova Corrente Intelligence Agent.
    
    The agent responds in Brazilian Portuguese (PT-BR) and provides
    strategic advice based on ML forecasting and supply chain data.
    
    Features:
    - Automatic retry with exponential backoff
    - Response caching (5 minute TTL)
    - Input validation
    - Graceful error handling
    
    Example queries:
    - "Qual é o MAPE geral do modelo de Telecom?"
    - "Quais são as principais famílias de materiais?"
    - "Explique o conceito de Lead Time para um executivo."
    """
    try:
        agent = get_agent()
        result = agent.ask(
            request.query,
            use_cache=request.use_cache,
        )
        
        # Get sources if requested
        sources = None
        if request.include_sources:
            sources = agent.retrieve_context(request.query, top_k=3)
        
        return QueryResponse(
            response=result.content,
            cached=result.cached,
            duration_ms=result.duration_ms,
            request_id=result.request_id,
            sources=sources,
            error=result.error,
        )
    
    except Exception as e:
        logger.error(f"API error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}",
        )


@app.get("/health", response_model=HealthResponse)
async def health():
    """Detailed health check with system status."""
    try:
        agent = get_agent()
        health_data = agent.health_check()
        return HealthResponse(**health_data)
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            error=str(e),
        )


@app.get("/cache/stats", response_model=CacheStatsResponse)
async def cache_stats():
    """Get cache statistics."""
    return CacheStatsResponse(**response_cache.stats())


@app.post("/cache/clear")
async def clear_cache():
    """Clear the response cache."""
    response_cache.clear()
    return {"message": "Cache cleared", "success": True}


# Run with: uvicorn api.agent_endpoint:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
