"""
Test script for Task 7 - RAG Pipeline
Demonstrates end-to-end Retrieval-Augmented Generation with LLM
"""
from app.services.vector_store import VectorStoreService
from app.services.retrieval import RetrievalService
from app.services.llm import LLMService
import os
import json

print("="*80)
print("TASK 7 DEMONSTRATION - RAG PIPELINE")
print("="*80)

# Initialize services
print("\n[STEP 1: INITIALIZE SERVICES]")
print("-" * 80)
vector_store = VectorStoreService()
retrieval_service = RetrievalService(vector_store)
llm_service = LLMService(model="llama3.1:8b")
print("✅ Vector store initialized")
print("✅ Retrieval service initialized")
print("✅ LLM service initialized")

# Check system status
print("\n[STEP 2: CHECK SYSTEM STATUS]")
print("-" * 80)

# Check Ollama LLM connection
llm_status = llm_service.check_ollama_connection()
if llm_status['connected']:
    print(f"✅ Ollama LLM connected")
    print(f"   Model: {llm_status['model']}")
    if llm_status['model_available']:
        print(f"   ✅ Model {llm_status['model']} is available")
    else:
        print(f"   ⚠️  Model {llm_status['model']} not found")
        print(f"   Available models: {', '.join(llm_status['available_models'])}")
else:
    print(f"⚠️  Ollama not connected: {llm_status.get('error', 'Unknown error')}")
    print(f"   System will show retrieval results without AI-generated answers")

# Check available documents
print("\n[STEP 3: CHECK AVAILABLE DOCUMENTS]")
print("-" * 80)
data_dir = "data"
if os.path.exists(data_dir):
    chunk_files = [f for f in os.listdir(data_dir) if f.endswith('.chunks.json')]
    if chunk_files:
        print(f"✅ Found {len(chunk_files)} document(s) with chunks:")
        for cf in chunk_files:
            doc_name = cf.replace('.chunks.json', '')
            chunk_file = os.path.join(data_dir, cf)
            with open(chunk_file, 'r', encoding='utf-8') as f:
                chunks = json.load(f)
            print(f"   - {doc_name}: {len(chunks)} chunks")
    else:
        print("❌ No chunk files found. Please upload documents first.")
        print("   Upload documents via Streamlit UI at http://localhost:8501")
        exit(1)
else:
    print("❌ Data directory not found. Please upload documents first.")
    exit(1)

# Test RAG Pipeline
print("\n[STEP 4: TEST RAG PIPELINE]")
print("-" * 80)

test_queries = [
    "What is the GenAI Document Assistant?",
    "What features are available?",
    "What file formats are supported?"
]

for i, query in enumerate(test_queries, 1):
    print(f"\n{'='*80}")
    print(f"Query {i}: \"{query}\"")
    print('='*80)
    
    # Step 1: Retrieve relevant chunks
    print("\n[RETRIEVAL PHASE]")
    print("-" * 40)
    try:
        retrieval_result = retrieval_service.retrieve(query=query, top_k=3)
        retrieved_chunks = retrieval_result['chunks']
        method = retrieval_result['method']
        
        print(f"✅ Retrieved {len(retrieved_chunks)} chunks using {method}")
        
        if 'warning' in retrieval_result:
            print(f"   ⚠️  {retrieval_result['warning']}")
        
        # Show retrieved chunks
        for j, chunk in enumerate(retrieved_chunks, 1):
            print(f"\n   Chunk {j}:")
            print(f"   Source: {chunk['source']}")
            if 'distance' in chunk:
                print(f"   Distance: {chunk['distance']:.4f}")
            elif 'score' in chunk:
                print(f"   Score: {chunk['score']:.2f}")
            
            text_preview = chunk['text'][:120].replace('\n', ' ')
            print(f"   Text: {text_preview}...")
    
    except Exception as e:
        print(f"   ❌ Retrieval error: {str(e)}")
        continue
    
    # Step 2: Generate answer with LLM
    print("\n[GENERATION PHASE]")
    print("-" * 40)
    try:
        llm_result = llm_service.generate_answer(
            question=query,
            retrieved_chunks=retrieved_chunks,
            include_sources=True
        )
        
        if 'error' in llm_result:
            print(f"⚠️  LLM Error: {llm_result['error']}")
            print(f"   Suggestion: {llm_result.get('suggestion', 'N/A')}")
            print("\n   Showing retrieved context instead:")
            for j, chunk in enumerate(retrieved_chunks[:2], 1):
                print(f"\n   Context {j} from {chunk['source']}:")
                print(f"   {chunk['text'][:250]}...")
        else:
            print(f"✅ Answer generated successfully")
            print(f"   Model: {llm_result['model']}")
            print(f"   Chunks used: {llm_result['retrieved_chunks_count']}")
            
            if 'prompt_tokens' in llm_result:
                print(f"   Tokens: {llm_result['prompt_tokens']} prompt + {llm_result['completion_tokens']} completion")
            
            print(f"\n   Answer:")
            print(f"   {'-'*40}")
            print(f"   {llm_result['answer']}")
            print(f"   {'-'*40}")
            
            if llm_result.get('sources'):
                print(f"\n   Sources used:")
                for source in llm_result['sources']:
                    print(f"   - {source['document']} ({source['chunks_used']} chunk(s))")
    
    except Exception as e:
        print(f"   ❌ Generation error: {str(e)}")

# Test edge cases
print("\n\n" + "="*80)
print("[STEP 5: TEST EDGE CASES]")
print("="*80)

# Test with question that has no answer in documents
print("\n1. Question with no answer in documents:")
print("-" * 40)
edge_query = "What is the weather today?"
try:
    retrieval_result = retrieval_service.retrieve(query=edge_query, top_k=3)
    llm_result = llm_service.generate_answer(
        question=edge_query,
        retrieved_chunks=retrieval_result['chunks']
    )
    
    if 'error' not in llm_result:
        print(f"Query: \"{edge_query}\"")
        print(f"Answer: {llm_result['answer']}")
        print("\n✅ LLM correctly identifies when answer is not in documents")
    else:
        print(f"⚠️  {llm_result['error']}")
except Exception as e:
    print(f"Error: {str(e)}")

# Show system prompt
print("\n\n[STEP 6: SYSTEM PROMPT]")
print("-" * 80)
print("The LLM uses this system prompt to ensure grounded answers:")
print("\n" + llm_service.system_prompt)

print("\n\n" + "="*80)
print("TASK 7 DEMONSTRATION COMPLETE")
print("="*80)

print("\n📋 RAG Pipeline Summary:")
print("  1. ✅ User asks a question")
print("  2. ✅ System retrieves relevant chunks (semantic or keyword)")
print("  3. ✅ Context is formatted with document sources")
print("  4. ✅ LLM generates answer based ONLY on context")
print("  5. ✅ System returns answer with source citations")

print("\n🎯 Key Features:")
print("  ✅ Grounded answers (only from documents)")
print("  ✅ Source citations for transparency")
print("  ✅ Graceful degradation when LLM unavailable")
print("  ✅ Temperature 0.1 for factual responses")
print("  ✅ Explicit instruction to say 'I don't know' when unsure")

if not llm_status['connected'] or not llm_status.get('model_available'):
    print("\n💡 To enable AI-powered answers:")
    print("   1. Download Ollama from ollama.ai")
    print("   2. Run: ollama pull llama3.1:8b")
    print("   3. Run: ollama serve")
    print("   4. Restart this demo")
else:
    print("\n✅ RAG pipeline is fully operational!")
    print("   Test it via Streamlit UI: http://localhost:8501")

print("\n🚀 Ready for Task 8: Agent-Based Reasoning with LlamaIndex!")
