"""
Streaming Support - Server-Sent Events for real-time responses
"""

import asyncio
from typing import AsyncGenerator
from langbase import get_runner


async def stream_response(langbase_client, query: str, model: str, api_key: str) -> AsyncGenerator[str, None]:
    """
    Stream tokens from Langbase agent.
    
    Usage:
        async for token in stream_response(client, query, model, key):
            print(token, end="", flush=True)
    """
    try:
        response = langbase_client.agent.run(
            input=[{"role": "user", "content": query}],
            model=model,
            api_key=api_key,
            stream=True,
        )
        
        runner = get_runner(response)
        for chunk in runner.text_generator():
            yield chunk
            
    except Exception as e:
        yield f"\n[Erro: {str(e)}]"


def format_sse(data: str, event: str = "message") -> str:
    """Format data as Server-Sent Event."""
    return f"event: {event}\ndata: {data}\n\n"
