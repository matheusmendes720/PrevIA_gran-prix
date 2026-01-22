"""
Setup Pipe (Agent) for Langbase
Creates the master-intelligence-advisor pipe with system prompt and memory
"""

import os
import sys
from pathlib import Path
from config import get_langbase_client, CONFIG


def load_system_prompt() -> str:
    """Load system prompt from AGENT_PROMPT_CONTEXT.md."""
    project_root = Path(__file__).parent.parent.parent
    prompt_file = project_root / "docs" / "AGENT_PROMPT_CONTEXT.md"
    
    if not prompt_file.exists():
        raise FileNotFoundError(f"System prompt file not found: {prompt_file}")
    
    with open(prompt_file, "r", encoding="utf-8") as f:
        return f.read()


def setup_pipe():
    """Create the agent pipe in Langbase."""
    print("🤖 Setting up Langbase Pipe (Agent)...\n")
    
    langbase = get_langbase_client()
    pipe_config = CONFIG["pipe"]
    memory_config = CONFIG["memory"]
    
    # Load system prompt
    print("📄 Loading system prompt from AGENT_PROMPT_CONTEXT.md...")
    system_prompt = load_system_prompt()
    print(f"   ✅ Loaded {len(system_prompt)} characters\n")
    
    try:
        # Create pipe with memory attached
        pipe = langbase.pipes.create(
            name=pipe_config["name"],
            model=pipe_config["model"],
            description="Strategic Market Intelligence Consultant for Nova Corrente. Omniscient RAG-powered agent.",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                }
            ],
            # Attach memory for RAG
            memory=[{"name": memory_config["name"]}],
        )
        
        print(f"✅ Pipe created successfully!")
        print(f"   Name:   {pipe_config['name']}")
        print(f"   Model:  {pipe_config['model']}")
        print(f"   Memory: {memory_config['name']}")
        return pipe
    
    except Exception as e:
        error_str = str(e).lower()
        if "already exists" in error_str or "duplicate" in error_str:
            print(f"ℹ️  Pipe '{pipe_config['name']}' already exists. Skipping creation.")
            return {"name": pipe_config["name"]}
        else:
            print(f"❌ Error creating pipe: {e}")
            sys.exit(1)


if __name__ == "__main__":
    setup_pipe()
    print("\n🎉 Pipe setup complete!")
