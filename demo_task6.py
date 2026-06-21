"""
Test script for Task 6 - Intelligent Retrieval
Demonstrates both semantic search and keyword fallback retrieval
"""
from app.services.vector_store import VectorStoreService
from app.services.retrieval import RetrievalService
from app.services.chunking import ChunkingService
import os
import json

print("="*80)
print("TASK 6 DEMONSTRATION - Intelligent Retrieval")
print("="*80)

# Initialize services
print("\n[STEP 1: INITIALIZE SERVICES]")
print("-" * 80)
vector_store = VectorStoreService()
retrieval_service = RetrievalService(vector_store)
print("✅ Vector store initialized")
print("✅ Retrieval service initialized")

# Check what documents are available
print("\n[STEP 2: CHECK AVAILABLE DOCUMENTS]")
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
        exit(1)
else:
    print("❌ Data directory not found. Please upload documents first.")
    exit(1)

# Check Ollama status
print("\n[STEP 3: CHECK RETRIEVAL METHODS]")
print("-" * 80)
try:
    stats = retrieval_service.get_retrieval_stats()
    if 'ollama' in stats and stats['ollama']['connected']:
        print(f"✅ Semantic search available (Ollama connected)")
        print(f"   Model: {stats['ollama']['model']}")
    else:
        print(f"⚠️  Semantic search not available (Ollama not connected)")
        print(f"   Falling back to keyword-based retrieval")
    
    if 'vector_store' in stats:
        print(f"   Vector store chunks: {stats['vector_store']['total_chunks']}")
        print(f"   Unique documents: {stats['vector_store']['unique_documents']}")
except Exception as e:
    print(f"⚠️  Using keyword fallback: {str(e)[:80]}")

# Test queries
print("\n[STEP 4: TEST RETRIEVAL]")
print("-" * 80)

test_queries = [
    "What technologies are used in the system?",
    "How does document processing work?",
    "What file formats are supported?"
]

for i, query in enumerate(test_queries, 1):
    print(f"\nQuery {i}: \"{query}\"")
    print("-" * 40)
    
    try:
        result = retrieval_service.retrieve(query=query, top_k=3)
        
        print(f"✅ Method: {result['method']}")
        print(f"   Retrieved: {result['retrieved']} chunks")
        
        if 'warning' in result:
            print(f"   ⚠️  {result['warning']}")
        
        for j, chunk in enumerate(result['chunks'], 1):
            print(f"\n   Result {j}:")
            print(f"   Source: {chunk['source']}")
            print(f"   Chunk: {chunk['chunk_index']}")
            
            if 'distance' in chunk:
                print(f"   Distance: {chunk['distance']:.4f}")
            elif 'score' in chunk:
                print(f"   Score: {chunk['score']:.2f}")
            
            # Show first 150 characters of text
            text_preview = chunk['text'][:150].replace('\n', ' ')
            print(f"   Text: {text_preview}...")
    
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

# Test with specific document filter
print("\n[STEP 5: TEST DOCUMENT FILTERING]")
print("-" * 80)
if chunk_files:
    first_doc = chunk_files[0].replace('.chunks.json', '')
    print(f"Filtering by document: {first_doc}")
    
    try:
        result = retrieval_service.retrieve(
            query="system features",
            top_k=2,
            filter_document=first_doc
        )
        print(f"✅ Retrieved {result['retrieved']} chunks from {first_doc}")
    except Exception as e:
        print(f"⚠️  Error: {str(e)}")

# Show keyword extraction
print("\n[STEP 6: KEYWORD EXTRACTION EXAMPLE]")
print("-" * 80)
sample_query = "What are the main features of the document assistant?"
keywords = RetrievalService._extract_keywords(sample_query)
print(f"Query: \"{sample_query}\"")
print(f"Keywords extracted: {', '.join(keywords)}")

print("\n" + "="*80)
print("TASK 6 DEMONSTRATION COMPLETE")
print("="*80)
print("\nKey Features Demonstrated:")
print("  ✅ Intelligent retrieval service")
print("  ✅ Semantic search (when Ollama available)")
print("  ✅ Keyword fallback (when Ollama not available)")
print("  ✅ Top-K retrieval (configurable)")
print("  ✅ Document filtering")
print("  ✅ Keyword extraction and scoring")
print("  ✅ Graceful degradation")
print("\nRetrieval system is ready for RAG pipeline in Task 7!")
print("\n💡 Tip: Install Ollama for better semantic search:")
print("   1. Download from ollama.ai")
print("   2. ollama pull nomic-embed-text")
print("   3. ollama serve")
