"""
Simple Test - Minimal test to debug Langbase API issues
"""

import os
from dotenv import load_dotenv

# Load .env from current directory
load_dotenv()

print("=" * 60)
print("🧪 Langbase Simple Test")
print("=" * 60)

# Check environment
langbase_key = os.getenv("LANGBASE_API_KEY")
llm_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")

print(f"\n📋 Environment Check:")
print(f"   LANGBASE_API_KEY: {'✅ Set' if langbase_key else '❌ Missing'}")
print(f"   LLM_API_KEY: {'✅ Set' if llm_key else '❌ Missing'}")

if not langbase_key:
    print("\n❌ LANGBASE_API_KEY not found. Exiting.")
    exit(1)

# Import and test
from langbase import Langbase

langbase = Langbase(api_key=langbase_key)

# Test 1: List memories
print("\n" + "=" * 60)
print("📋 TEST 1: List Memories")
print("=" * 60)
try:
    memories = langbase.memories.list()
    print(f"✅ Found {len(memories) if memories else 0} memories")
    if memories:
        for m in memories[:5]:
            print(f"   - {m.get('name', m)}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: List pipes
print("\n" + "=" * 60)
print("📋 TEST 2: List Pipes")
print("=" * 60)
try:
    pipes = langbase.pipes.list()
    print(f"✅ Found {len(pipes) if pipes else 0} pipes")
    if pipes:
        for p in pipes[:5]:
            print(f"   - {p.get('name', p)}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Memory retrieval
print("\n" + "=" * 60)
print("📋 TEST 3: Memory Retrieval")
print("=" * 60)
try:
    results = langbase.memories.retrieve(
        query="MAPE Telecom",
        memory=[{"name": "nova-corrente-knowledge"}],
        top_k=2,
    )
    print(f"✅ Retrieved {len(results) if results else 0} chunks")
    if results:
        for i, r in enumerate(results[:2], 1):
            content = str(r)[:100]
            print(f"   [{i}] {content}...")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 4: Run pipe (the main test)
print("\n" + "=" * 60)
print("📋 TEST 4: Run Pipe")
print("=" * 60)
try:
    response = langbase.pipes.run(
        name="master-intelligence-advisor",
        messages=[{"role": "user", "content": "Olá, qual é seu nome?"}],
        stream=False,
    )
    print(f"✅ Response type: {type(response)}")
    print(f"📥 Response: {response}")
except Exception as e:
    print(f"❌ Error type: {type(e).__name__}")
    print(f"❌ Error: {e}")

# Test 5: Direct agent call (if pipe fails)
print("\n" + "=" * 60)
print("📋 TEST 5: Direct Agent Call")
print("=" * 60)
if llm_key:
    try:
        response = langbase.agent.run(
            input=[{"role": "user", "content": "Olá, diga oi em português."}],
            model="openai:gpt-4o-mini",  # Try different model
            api_key=llm_key,
        )
        print(f"✅ Response: {response}")
    except Exception as e:
        print(f"❌ Error type: {type(e).__name__}")
        print(f"❌ Error: {e}")
else:
    print("⚠️ Skipped - No LLM_API_KEY")

print("\n" + "=" * 60)
print("🎉 Tests completed!")
print("=" * 60)
