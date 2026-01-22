"""
Update Pipe (Agent) for Langbase
Updates the existing master-intelligence-advisor pipe with new system prompt
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def load_system_prompt() -> str:
    """Load system prompt from AGENT_PROMPT_CONTEXT.md."""
    project_root = Path(__file__).parent.parent.parent
    prompt_file = project_root / "docs" / "AGENT_PROMPT_CONTEXT.md"
    
    if not prompt_file.exists():
        raise FileNotFoundError(f"System prompt file not found: {prompt_file}")
    
    with open(prompt_file, "r", encoding="utf-8") as f:
        return f.read()


def update_pipe():
    """Update the existing agent pipe in Langbase."""
    from langbase import Langbase
    
    print("🔄 Updating Langbase Pipe (Agent)...\n")
    
    api_key = os.getenv("LANGBASE_API_KEY")
    if not api_key:
        raise ValueError("LANGBASE_API_KEY is required")
    
    langbase = Langbase(api_key=api_key)
    
    pipe_name = "master-intelligence-advisor"
    memory_name = "nova-corrente-knowledge"
    
    # Load system prompt
    print("📄 Loading system prompt from AGENT_PROMPT_CONTEXT.md...")
    system_prompt = load_system_prompt()
    print(f"   ✅ Loaded {len(system_prompt)} characters\n")
    
    try:
        # Try to update the pipe
        pipe = langbase.pipes.update(
            name=pipe_name,
            model="openai:gpt-4o-mini",
            description="Strategic Market Intelligence Consultant for Nova Corrente. Omniscient RAG-powered agent with Industry Case Studies.",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                }
            ],
            memory=[{"name": memory_name}],
        )
        
        print(f"✅ Pipe updated successfully!")
        print(f"   Name:   {pipe_name}")
        print(f"   Prompt: {len(system_prompt)} chars")
        print(f"   Memory: {memory_name}")
        return pipe
    
    except AttributeError:
        print("⚠️  Update method not available in SDK.")
        print("   Trying to delete and recreate...")
        
        try:
            # Delete existing pipe
            langbase.pipes.delete(name=pipe_name)
            print(f"   🗑️ Deleted existing pipe '{pipe_name}'")
        except Exception as e:
            print(f"   ⚠️ Could not delete: {e}")
        
        # Create new pipe
        pipe = langbase.pipes.create(
            name=pipe_name,
            model="openai:gpt-4o-mini",
            description="Strategic Market Intelligence Consultant for Nova Corrente. Omniscient RAG-powered agent with Industry Case Studies.",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                }
            ],
            memory=[{"name": memory_name}],
        )
        print(f"   ✅ Pipe recreated with new prompt!")
        return pipe
    
    except Exception as e:
        print(f"❌ Error updating pipe: {e}")
        sys.exit(1)


if __name__ == "__main__":
    update_pipe()
    print("\n🎉 Pipe update complete!")
