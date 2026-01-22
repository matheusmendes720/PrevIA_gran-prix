"""
Supabase FastAPI Gateway - PrevIA Edition
Orchestrates Langbase Expert Agents and integrates Supabase Vector/Data services.
"""

import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from supabase import create_client, Client
from langbase import Langbase
from dotenv import load_dotenv

# Load ENV
load_dotenv()

class Settings(BaseSettings):
    SUPABASE_URL: str = Field(..., env="SUPABASE_URL")
    SUPABASE_SERVICE_ROLE_KEY: str = Field(..., env="SUPABASE_SERVICE_ROLE_KEY")
    LANGBASE_API_KEY: str = Field(..., env="LANGBASE_API_KEY")
    CORS_ORIGINS: List[str] = ["*"]

    class Config:
        env_file = ".env"

# Initialize settings
try:
    settings = Settings()
except Exception as e:
    print(f"Warning: Environment settings missing: {e}")
    # We allow startup for partial functionality if needed, but critical routes will fail
    settings = None

# App initialization
app = FastAPI(
    title="PrevIA Supabase Gateway",
    description="Enterprise Gateway for Langbase Orchestration & Supabase Vector Services",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if settings else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Clients
def get_supabase() -> Client:
    if not settings:
        raise HTTPException(status_code=500, detail="Supabase configuration missing")
    return create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)

def get_langbase() -> Langbase:
    if not settings:
        raise HTTPException(status_code=500, detail="Langbase configuration missing")
    return Langbase(api_key=settings.LANGBASE_API_KEY)

# Models
class ChatRequest(BaseModel):
    query: str
    expert: str = "master-intelligence-advisor"
    use_vector_context: bool = True

class ChatResponse(BaseModel):
    text: str
    expert_used: str
    vector_matches: Optional[List[dict]] = None

# Routes
@app.get("/health")
async def health():
    status = {
        "gateway": "online",
        "supabase": "connected" if settings else "missing_config",
        "langbase": "ready" if settings and settings.LANGBASE_API_KEY else "missing_key"
    }
    return status

@app.post("/chat", response_model=ChatResponse)
async def chat_expert(request: ChatRequest, sb: Client = Depends(get_supabase), lb: Langbase = Depends(get_langbase)):
    """
    Orchestrate a chat interaction:
    1. Optional: Retrieve context from Supabase Vector Store.
    2. Route to specific Langbase Expert Pipe.
    3. Log interaction back to Supabase.
    """
    vector_matches = []
    
    # 1. Vector Lookup
    if request.use_vector_context:
        try:
            # Placeholder for actual embedding generation and RPC call
            # In production, use lb.generate_embedding() if available or OpenAI directly
            # For now, we perform a select as a placeholder for connectivity
            _ = sb.table("items").select("id").limit(1).execute()
        except Exception:
            # Silently fail vector lookup to allow expert agent to answer generally
            pass

    # 2. Call Langbase Expert
    try:
        pipe = lb.pipe(name=request.expert)
        response = pipe.run(messages=[{"role": "user", "content": request.query}])
        text_response = response.content
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Expert Agent Error: {str(e)}")

    # 3. Log to Supabase (Observability)
    try:
        sb.table("agent_logs").insert({
            "query": request.query,
            "response": text_response,
            "expert": request.expert
        }).execute()
    except Exception:
        # Don't fail the request if logging fails
        pass

    return ChatResponse(
        text=text_response,
        expert_used=request.expert,
        vector_matches=vector_matches if vector_matches else None
    )

# Run: uvicorn api.supabase_gateway:app --reload --port 8080
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
