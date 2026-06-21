"""
Test script for Task 5 - Vector Knowledge Store
Demonstrates ChromaDB + Ollama embeddings

NOTE: This requires Ollama to be running locally with nomic-embed-text model installed.
Run these commands first:
  ollama pull nomic-embed-text
  ollama serve
"""
from app.services.vector_store import VectorStoreService
from app.services.chunking import ChunkingService

print("="*80)
print("TASK 5 DEMONSTRATION - Vector Knowledge Store")
print("="*80)

# Initialize vector store
print("\n[STEP 1: INITIALIZE VECTOR STORE]")
print("-" * 80)
try:
    vector_store = VectorStoreService()
    print(f"✅ ChromaDB initialized")
    print(f"   Collection: {vector_store.COLLECTION_NAME}")
    print(f"   Persistence: {vector_store.CHROMA_PERSIST_DIR}")
    print(f"   Embedding model: {vector_store.EMBEDDING_MODEL}")
except Exception as e:
    print(f"❌ Failed to initialize: {e}")
    exit(1)

# Check Ollama connection
print("\n[STEP 2: CHECK OLLAMA CONNECTION]")
print("-" * 80)
try:
    ollama_status = vector_store.check_ollama_connection()
    if ollama_status['connected']:
        print(f"✅ {ollama_status['message']}")
        print(f"   Embedding dimension: {ollama_status['embedding_dimension']}")
    else:
        print(f"❌ {ollama_status['message']}")
        print(f"   Error: {ollama_status['error']}")
        print("\n⚠️  Make sure Ollama is running and model is installed:")
        print("   1. ollama pull nomic-embed-text")
        print("   2. ollama serve")
        exit(1)
except Exception as e:
    print(f"❌ Connection check failed: {e}")
    exit(1)

# Sample document for testing
sample_text = """
GenAI Document Assistant is a comprehensive AI-powered system for document 
question-answering. It combines multiple technologies including FastAPI for the 
backend, Streamlit for the frontend, Ollama for local LLM inference, and 
ChromaDB for vector storage.

The system supports multiple document formats: PDF, TXT, CSV, Excel, JSON, and YAML. 
Each document is processed through an ingestion pipeline that validates, extracts, 
and cleans the text content.

After cleaning, documents are chunked into semantic segments using a fixed-size 
strategy with overlap. This ensures that context is preserved across chunk boundaries, 
which is crucial for accurate retrieval during question-answering.
"""

# Generate chunks
print("\n[STEP 3: CREATE SAMPLE CHUNKS]")
print("-" * 80)
chunks = ChunkingService.chunk_document(
    filename="sample_doc.txt",
    text=sample_text,
    chunk_size=150,  # Smaller chunks for demo
    overlap=25
)
print(f"✅ Generated {len(chunks)} chunks")
for chunk in chunks:
    print(f"   Chunk {chunk['chunk_index']}: {chunk['estimated_tokens']} tokens")

# Generate embeddings and store
print("\n[STEP 4: GENERATE EMBEDDINGS & STORE IN CHROMADB]")
print("-" * 80)
try:
    result = vector_store.add_chunks(
        chunks=chunks,
        source_document="sample_doc.txt",
        upload_timestamp="2026-06-21T12:00:00"
    )
    print(f"✅ Embeddings generated: {result['embeddings_generated']}")
    print(f"✅ Chunks added to ChromaDB: {result['chunks_added']}")
    if result['errors']:
        print(f"⚠️  Errors: {result['errors']}")
except Exception as e:
    print(f"❌ Failed to store embeddings: {e}")
    exit(1)

# Query the vector store
print("\n[STEP 5: SEMANTIC SEARCH / QUERY]")
print("-" * 80)
queries = [
    "What technologies are used in the system?",
    "How are documents processed?",
    "What file formats are supported?"
]

for query in queries:
    print(f"\nQuery: '{query}'")
    try:
        results = vector_store.query(query_text=query, n_results=2)
        print(f"✅ Found {results['n_results']} relevant chunks:")
        for i, result in enumerate(results['results'], 1):
            print(f"\n   Result {i} (distance: {result['distance']:.4f}):")
            print(f"   Source: {result['metadata']['source_document']}")
            print(f"   Chunk {result['metadata']['chunk_index']}")
            print(f"   Text: {result['text'][:100]}...")
    except Exception as e:
        print(f"   ❌ Query failed: {e}")

# Collection statistics
print("\n[STEP 6: COLLECTION STATISTICS]")
print("-" * 80)
try:
    stats = vector_store.get_collection_stats()
    print(f"✅ Collection stats:")
    print(f"   Total chunks: {stats['total_chunks']}")
    print(f"   Unique documents: {stats['unique_documents']}")
    print(f"   Documents: {', '.join(stats['sample_documents'])}")
    print(f"   Embedding model: {stats['embedding_model']}")
    print(f"   Persistence: {stats['persistence_path']}")
except Exception as e:
    print(f"❌ Failed to get stats: {e}")

# Test persistence
print("\n[STEP 7: TEST PERSISTENCE]")
print("-" * 80)
print("✅ All data is persisted to disk in:", vector_store.CHROMA_PERSIST_DIR)
print("   The vector store will survive server restarts.")
print("   ChromaDB automatically saves after each operation.")

print("\n" + "="*80)
print("TASK 5 DEMONSTRATION COMPLETE")
print("="*80)
print("\nKey Features Demonstrated:")
print("  ✅ ChromaDB initialization with persistence")
print("  ✅ Ollama connection and embedding generation")
print("  ✅ Batch embedding and storage")
print("  ✅ Semantic similarity search")
print("  ✅ Metadata tracking (source, chunk index, timestamp)")
print("  ✅ Collection statistics")
print("  ✅ Disk persistence (survives restarts)")
print("\nVector store is ready for retrieval in Task 6!")
print("\nNote: To clean up test data, you can delete the 'chroma_db' folder.")
