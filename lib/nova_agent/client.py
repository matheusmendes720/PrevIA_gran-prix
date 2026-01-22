"""
Langbase Client Library - Enterprise Edition
Production-ready wrapper with retry, caching, and observability
"""

import os
from typing import Optional, List, Dict, Any, Generator
from dataclasses import dataclass, field
from datetime import datetime

from langbase import Langbase, get_runner
from dotenv import load_dotenv

from .utils import (
    retry_with_backoff,
    cached,
    response_cache,
    validate_query,
    ValidationError,
    get_fallback_response,
    RequestContext,
    logger,
)

load_dotenv()


@dataclass
class AgentResponse:
    """Response from the agent."""
    content: str
    thread_id: Optional[str] = None
    sources: Optional[List[Dict[str, Any]]] = None
    cached: bool = False
    duration_ms: float = 0
    request_id: Optional[str] = None
    raw: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class NovaCorrenteAgent:
    """
    Nova Corrente Master Intelligence Agent - Enterprise Edition
    Production-ready wrapper with:
    - Retry logic with exponential backoff
    - Response caching
    - Input validation
    - Structured logging
    - Request tracing
    """

    def __init__(
        self,
        langbase_api_key: Optional[str] = None,
        llm_api_key: Optional[str] = None,
        cache_enabled: bool = True,
        cache_ttl: int = 300,
    ):
        """
        Initialize the agent.
        
        Args:
            langbase_api_key: Langbase API key (or from env LANGBASE_API_KEY)
            llm_api_key: LLM provider API key (or from env LLM_API_KEY)
            cache_enabled: Whether to enable response caching
            cache_ttl: Cache time-to-live in seconds
        """
        self.langbase_api_key = langbase_api_key or os.getenv("LANGBASE_API_KEY")
        self.llm_api_key = (
            llm_api_key 
            or os.getenv("LLM_API_KEY") 
            or os.getenv("OPENAI_API_KEY")
        )
        
        if not self.langbase_api_key:
            raise ValueError("LANGBASE_API_KEY is required")
        
        self.client = Langbase(api_key=self.langbase_api_key)
        self.cache_enabled = cache_enabled
        self.cache_ttl = cache_ttl
        
        # Configuration
        self.pipe_name = "master-intelligence-advisor"
        self.memory_name = "nova-corrente-knowledge"
        self.model = "openai:gpt-4o-mini"
        
        logger.info(f"Agent initialized: pipe={self.pipe_name}, model={self.model}")

    def ask(
        self, 
        query: str, 
        stream: bool = False,
        use_cache: bool = True,
    ) -> AgentResponse:
        """
        Ask the agent a question with production-grade handling.
        
        Args:
            query: The question to ask (should be in Portuguese)
            stream: Whether to stream the response
            use_cache: Whether to use response cache
        
        Returns:
            AgentResponse with the agent's answer
        """
        ctx = RequestContext()
        ctx.log_event("request_start", {"query_length": len(query)})
        
        try:
            # Validate input
            query = validate_query(query)
            ctx.log_event("validation_passed")
            
            # Check cache
            if use_cache and self.cache_enabled and not stream:
                cache_key = response_cache._make_key("ask", query)
                cached_content = response_cache.get(cache_key)
                if cached_content:
                    ctx.log_event("cache_hit")
                    return AgentResponse(
                        content=cached_content,
                        cached=True,
                        duration_ms=ctx.get_duration_ms(),
                        request_id=ctx.request_id,
                    )
            
            # Execute query with retry
            ctx.log_event("api_call_start")
            response = self._execute_query(query, stream)
            ctx.log_event("api_call_complete")
            
            # Parse response
            if stream:
                return self._handle_stream(response, ctx)
            
            content = self._extract_content(response)
            
            # Cache the result
            if use_cache and self.cache_enabled:
                response_cache.set(cache_key, content, self.cache_ttl)
                ctx.log_event("cache_set")
            
            ctx.log_event("request_complete")
            logger.info(f"Request {ctx.request_id} completed in {ctx.get_duration_ms():.0f}ms")
            
            return AgentResponse(
                content=content,
                cached=False,
                duration_ms=ctx.get_duration_ms(),
                request_id=ctx.request_id,
                raw=response if isinstance(response, dict) else None,
            )
        
        except ValidationError as e:
            ctx.log_event("validation_error", {"error": str(e)})
            logger.warning(f"Validation error: {e}")
            return AgentResponse(
                content=get_fallback_response("validation"),
                error=str(e),
                duration_ms=ctx.get_duration_ms(),
                request_id=ctx.request_id,
            )
        
        except Exception as e:
            ctx.log_event("error", {"error": str(e), "type": type(e).__name__})
            logger.error(f"Request {ctx.request_id} failed: {e}")
            return AgentResponse(
                content=get_fallback_response("default"),
                error=str(e),
                duration_ms=ctx.get_duration_ms(),
                request_id=ctx.request_id,
            )

    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def _execute_query(self, query: str, stream: bool = False) -> Any:
        """Execute query with retry logic."""
        return self.client.agent.run(
            input=[{"role": "user", "content": query}],
            model=self.model,
            api_key=self.llm_api_key,
            stream=stream,
        )

    def _extract_content(self, response: Any) -> str:
        """Extract content from response."""
        if isinstance(response, dict):
            return response.get("output", response.get("completion", str(response)))
        return str(response)

    def _handle_stream(self, response: Any, ctx: RequestContext) -> Generator[str, None, None]:
        """Handle streaming response."""
        runner = get_runner(response)
        for content in runner.text_generator():
            yield content

    def retrieve_context(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context from memory.
        
        Args:
            query: Search query
            top_k: Number of results to return
        
        Returns:
            List of relevant document chunks
        """
        try:
            results = self.client.memories.retrieve(
                query=query,
                memory=[{"name": self.memory_name}],
                top_k=top_k,
            )
            logger.debug(f"Retrieved {len(results) if results else 0} chunks")
            return results or []
        except Exception as e:
            logger.error(f"Memory retrieval failed: {e}")
            return []

    def health_check(self) -> Dict[str, Any]:
        """Check agent health status."""
        try:
            # Quick test query
            response = self._execute_query("Teste de saúde do sistema.", stream=False)
            return {
                "status": "healthy",
                "pipe": self.pipe_name,
                "model": self.model,
                "memory": self.memory_name,
                "cache_stats": response_cache.stats(),
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
            }


# Singleton instance
_agent_instance: Optional[NovaCorrenteAgent] = None


def get_agent(**kwargs) -> NovaCorrenteAgent:
    """Get or create singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = NovaCorrenteAgent(**kwargs)
    return _agent_instance


def ask(query: str, **kwargs) -> str:
    """Quick function to ask the agent."""
    agent = get_agent()
    response = agent.ask(query, **kwargs)
    return response.content
