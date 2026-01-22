"""
Setup Memory (RAG) for Langbase
Creates the nova-corrente-knowledge memory for RAG retrieval
"""

import sys
from config import get_langbase_client, CONFIG


def setup_memory():
    """Create the memory (RAG) store in Langbase."""
    print("🧠 Setting up Langbase Memory (RAG)...\n")
    
    langbase = get_langbase_client()
    memory_config = CONFIG["memory"]
    
    try:
        # Create memory
        memory = langbase.memories.create(
            name=memory_config["name"],
            description=memory_config["description"],
        )
        print(f"✅ Memory created successfully!")
        print(f"   Name: {memory_config['name']}")
        print(f"   Description: {memory_config['description']}")
        return memory
    
    except Exception as e:
        error_str = str(e).lower()
        if "already exists" in error_str or "duplicate" in error_str:
            print(f"ℹ️  Memory '{memory_config['name']}' already exists. Skipping creation.")
            return {"name": memory_config["name"]}
        else:
            print(f"❌ Error creating memory: {e}")
            sys.exit(1)


if __name__ == "__main__":
    setup_memory()
    print("\n🎉 Memory setup complete!")
