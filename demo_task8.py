"""
Test script for Task 8 - Agent-Based Reasoning
Demonstrates ReAct agent with multi-step reasoning capabilities
"""
import requests
import json

print("="*80)
print("TASK 8 DEMONSTRATION - AGENT-BASED REASONING")
print("="*80)

# Check agent status
print("\n[STEP 1: CHECK AGENT STATUS]")
print("-" * 80)

try:
    response = requests.get("http://localhost:8000/api/agent-status", timeout=5)
    
    if response.status_code == 200:
        status = response.json()
        print(f"✅ Agent Status Endpoint: {response.status_code}")
        print(f"\nAgent Available: {status['agent_available']}")
        print(f"LLM Model: {status['llm_model']}")
        print(f"Embedding Model: {status['embedding_model']}")
        
        if status['error']:
            print(f"\n⚠️  Error: {status['error']}")
            print("\n💡 To enable the agent:")
            print("   1. Download Ollama from ollama.ai")
            print("   2. Run: ollama pull llama3.1:8b")
            print("   3. Run: ollama pull nomic-embed-text")
            print("   4. Run: ollama serve")
        
        print(f"\nAvailable Endpoints:")
        for name, path in status['endpoints'].items():
            print(f"  - {name}: {path}")
    else:
        print(f"❌ Error: Status {response.status_code}")
        print(f"   Response: {response.text}")

except Exception as e:
    print(f"❌ Request failed: {str(e)}")

# Test the agent with various questions
print("\n\n[STEP 2: TEST AGENT-BASED Q&A]")
print("-" * 80)

test_questions = [
    {
        "question": "What is the GenAI Document Assistant and what are its main features?",
        "expected": "Agent should plan, retrieve from docs, analyze, and provide comprehensive answer"
    },
    {
        "question": "Compare the technologies used in the backend vs frontend of this system",
        "expected": "Agent should retrieve info about both, then compare and contrast"
    },
    {
        "question": "Can you list all available documents and summarize one of them?",
        "expected": "Agent should use list_documents tool first, then get_document_summary tool"
    }
]

for i, test_case in enumerate(test_questions, 1):
    question = test_case['question']
    expected = test_case['expected']
    
    print(f"\n{'='*80}")
    print(f"Test {i}: {question}")
    print(f"Expected: {expected}")
    print('='*80)
    
    try:
        response = requests.post(
            "http://localhost:8000/api/ask-agent",
            json={"question": question},
            timeout=30  # Agent may take longer to reason
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ Status: {response.status_code}")
            print(f"Agent Type: {result['agent_type']}")
            
            # Show reasoning steps
            if result.get('reasoning_steps'):
                print(f"\n[REASONING STEPS]")
                print("-" * 40)
                for step in result['reasoning_steps']:
                    step_num = step.get('step', '?')
                    step_type = step.get('type', 'unknown')
                    content = step.get('content', '')[:150]
                    
                    print(f"\nStep {step_num} ({step_type}):")
                    if step_type == 'retrieval' and 'source' in step:
                        print(f"  Source: {step['source']}")
                    print(f"  Content: {content}...")
            
            # Show answer
            print(f"\n[FINAL ANSWER]")
            print("-" * 40)
            print(result['answer'])
            
            # Show sources
            if result.get('sources'):
                print(f"\n[SOURCES USED]")
                print("-" * 40)
                for source in result['sources']:
                    print(f"  - {source}")
        else:
            print(f"\n❌ Error: Status {response.status_code}")
            print(f"   Response: {response.text[:500]}")
    
    except requests.exceptions.Timeout:
        print(f"\n⏱️ Request timed out (agent may be processing)")
    except Exception as e:
        print(f"\n❌ Request failed: {str(e)}")

# Compare with basic RAG
print("\n\n[STEP 3: COMPARE AGENT vs BASIC RAG]")
print("-" * 80)

comparison_question = "What features are available?"

print(f"\nQuestion: \"{comparison_question}\"")

# Test basic RAG
print(f"\n[BASIC RAG RESPONSE]")
print("-" * 40)
try:
    response = requests.post(
        "http://localhost:8000/api/ask-question",
        json={"question": comparison_question},
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        answer = result['answer'][:300]
        print(f"{answer}...")
        print(f"\nSources: {len(result.get('sources', []))} document(s)")
except Exception as e:
    print(f"Error: {str(e)}")

# Test agent
print(f"\n[AGENT-BASED RESPONSE]")
print("-" * 40)
try:
    response = requests.post(
        "http://localhost:8000/api/ask-agent",
        json={"question": comparison_question},
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        answer = result['answer'][:300]
        print(f"{answer}...")
        print(f"\nReasoning Steps: {len(result.get('reasoning_steps', []))}")
        print(f"Sources: {len(result.get('sources', []))} document(s)")
except Exception as e:
    print(f"Error: {str(e)}")

# Show agent architecture
print("\n\n[STEP 4: AGENT ARCHITECTURE]")
print("-" * 80)
print("""
The ReAct Agent follows a 4-phase reasoning cycle:

1. 🎯 PLANNER Role:
   - Breaks down complex queries into logical sub-tasks
   - Identifies what information is needed
   - Plans the retrieval strategy

2. 🔍 RETRIEVER Role:
   - Uses document_search tool to find relevant chunks
   - Uses list_documents tool to see available docs
   - Uses get_document_summary tool for doc overviews
   - Retrieves information from multiple sources

3. 🧠 REASONER Role:
   - Analyzes retrieved information
   - Connects insights across documents
   - Identifies patterns and relationships
   - Draws logical conclusions

4. 📝 RESPONDER Role:
   - Synthesizes findings into coherent answer
   - Cites sources for transparency
   - Provides comprehensive response
   - Acknowledges limitations if info insufficient

Tools Available:
  - document_search(query, top_k): Search for relevant content
  - list_available_documents(): See all uploaded docs
  - get_document_summary(document_name): Get doc overview
""")

print("\n" + "="*80)
print("TASK 8 DEMONSTRATION COMPLETE")
print("="*80)

print("\n📋 Agent Capabilities Summary:")
print("  ✅ Multi-step reasoning (Plan → Retrieve → Reason → Respond)")
print("  ✅ Tool usage (3 tools: search, list, summarize)")
print("  ✅ Transparent reasoning steps")
print("  ✅ Source citation")
print("  ✅ Handles complex queries requiring multiple steps")
print("  ✅ Graceful degradation when Ollama unavailable")

print("\n🎯 Key Differences from Basic RAG:")
print("  • Basic RAG: Single retrieval → Direct LLM answer")
print("  • Agent: Plan → Multiple retrievals → Analysis → Synthesis")
print("  • Agent can use tools, basic RAG cannot")
print("  • Agent shows reasoning process, basic RAG is black box")
print("  • Agent better for complex multi-part questions")

if not status.get('agent_available', False):
    print("\n💡 Agent is currently using fallback mode")
    print("   Install Ollama to see full ReAct reasoning capabilities:")
    print("   1. ollama pull llama3.1:8b")
    print("   2. ollama pull nomic-embed-text")
    print("   3. Restart the server")
else:
    print("\n✅ Agent is fully operational!")
    print("   Test complex questions via:")
    print("   - API: POST http://localhost:8000/api/ask-agent")
    print("   - UI: http://localhost:8501 (can be extended)")

print("\n🚀 Ready for Task 9: Reliability & Safety Controls!")
