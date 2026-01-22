"""
Test Agent - Query the Langbase Agent
Tests the master-intelligence-advisor with sample queries in PT-BR
"""

import os
import sys
from config import get_langbase_client, get_llm_api_key, CONFIG


def test_pipe_query(query: str):
    """Test a query using the pre-configured pipe."""
    print(f"\n📤 Query (Pipe): {query}")
    print("-" * 50)
    
    langbase = get_langbase_client()
    pipe_name = CONFIG["pipe"]["name"]
    
    try:
        response = langbase.pipes.run(
            name=pipe_name,
            messages=[{"role": "user", "content": query}],
            stream=False,
        )
        
        # Extract response
        if isinstance(response, dict):
            output = response.get("completion", response.get("output", str(response)))
        else:
            output = str(response)
        
        print(f"📥 Response:\n{output}")
        return output
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_agent_query(query: str):
    """Test a query using direct agent call (without pipe)."""
    print(f"\n📤 Query (Agent): {query}")
    print("-" * 50)
    
    langbase = get_langbase_client()
    llm_key = get_llm_api_key()
    model = CONFIG["pipe"]["model"]
    
    try:
        response = langbase.agent.run(
            input=[{"role": "user", "content": query}],
            model=model,
            api_key=llm_key,
        )
        
        output = response.get("output", str(response))
        print(f"📥 Response:\n{output}")
        return output
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_memory_retrieval(query: str):
    """Test RAG memory retrieval."""
    print(f"\n🔍 Memory Retrieval: {query}")
    print("-" * 50)
    
    langbase = get_langbase_client()
    memory_name = CONFIG["memory"]["name"]
    
    try:
        results = langbase.memories.retrieve(
            query=query,
            memory=[{"name": memory_name}],
            top_k=3,
        )
        
        print(f"📥 Retrieved {len(results)} chunks:")
        for i, chunk in enumerate(results, 1):
            content = chunk.get("content", str(chunk))[:200]
            print(f"   [{i}] {content}...")
        return results
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def run_all_tests():
    """Run all test queries."""
    print("🧪 Testing Langbase Agent...\n")
    print("=" * 60)
    
    # Test queries in PT-BR (as required by agent)
    test_queries = [
        "Qual é o MAPE geral do modelo de Telecom?",
        "Quais são as 5 principais famílias de materiais da Nova Corrente?",
        "Explique o conceito de Lead Time para um executivo.",
        "Qual é o status atual do ROI do projeto?",
    ]
    
    # Test 1: Memory retrieval
    print("\n" + "=" * 60)
    print("📋 TEST 1: Memory Retrieval (RAG)")
    print("=" * 60)
    test_memory_retrieval("MAPE Telecom material elétrico")
    
    # Test 2: Pipe query (if pipe exists)
    print("\n" + "=" * 60)
    print("📋 TEST 2: Pipe Query")
    print("=" * 60)
    for query in test_queries[:2]:
        test_pipe_query(query)
    
    # Test 3: Direct agent query
    print("\n" + "=" * 60)
    print("📋 TEST 3: Direct Agent Query")
    print("=" * 60)
    test_agent_query(test_queries[0])
    
    print("\n" + "=" * 60)
    print("🎉 All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
