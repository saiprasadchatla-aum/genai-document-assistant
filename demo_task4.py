"""
Test script for Task 4 - Chunking Service
Demonstrates fixed-size chunking with overlap
"""
from app.services.chunking import ChunkingService

print("="*80)
print("TASK 4 DEMONSTRATION - Chunking for Semantic Search")
print("="*80)

# Sample text for testing
sample_text = """
GenAI Document Assistant is an AI-powered document question-answering system. 
It uses Retrieval-Augmented Generation (RAG) to provide accurate answers based on 
uploaded documents. The system supports multiple file formats including PDF, TXT, 
CSV, Excel, JSON, and YAML.

The architecture consists of three main layers. First, the backend API built with 
FastAPI handles all document processing. Second, the frontend UI uses Streamlit 
for user interaction. Third, the AI layer uses Ollama for local LLM inference and 
ChromaDB for vector storage.

Key features include document ingestion with validation, text extraction and cleaning, 
semantic chunking for better retrieval, vector embeddings using nomic-embed-text, 
and agentic reasoning with LlamaIndex ReActAgent. All processing is done locally 
with zero API costs.

The chunking strategy uses fixed-size segments with overlap to maintain context 
across chunks. Each chunk is approximately 200 tokens with 30 tokens of overlap. 
This ensures that relevant information near chunk boundaries is not lost during 
retrieval.
"""

print("\n[TEST 1: TOKEN ESTIMATION]")
print("-" * 80)
estimated_tokens = ChunkingService.estimate_tokens(sample_text)
print(f"Original text length: {len(sample_text)} characters")
print(f"Estimated tokens: {estimated_tokens} tokens")
print(f"Using heuristic: ~{ChunkingService.CHARS_PER_TOKEN} chars per token")

print("\n[TEST 2: SENTENCE SPLITTING]")
print("-" * 80)
sentences = ChunkingService._split_into_sentences(sample_text)
print(f"Text split into {len(sentences)} sentences:")
for i, sentence in enumerate(sentences[:5], 1):  # Show first 5
    print(f"  {i}. {sentence[:80]}{'...' if len(sentence) > 80 else ''}")
if len(sentences) > 5:
    print(f"  ... and {len(sentences) - 5} more sentences")

print("\n[TEST 3: CHUNKING WITH DEFAULT PARAMETERS]")
print("-" * 80)
chunks = ChunkingService.chunk_text(sample_text)
print(f"Text chunked into {len(chunks)} chunks")
print(f"Chunk size: {ChunkingService.DEFAULT_CHUNK_SIZE} tokens")
print(f"Overlap: {ChunkingService.DEFAULT_OVERLAP} tokens")

for chunk in chunks:
    print(f"\n  Chunk {chunk['chunk_index']}:")
    print(f"    Characters: {chunk['char_count']}")
    print(f"    Est. tokens: {chunk['estimated_tokens']}")
    print(f"    Text preview: {chunk['text'][:100]}...")

print("\n[TEST 4: CHUNKING WITH METADATA]")
print("-" * 80)
chunks_with_metadata = ChunkingService.chunk_document(
    filename="test_document.txt",
    text=sample_text,
    chunk_size=200,
    overlap=30
)

print(f"Document: {chunks_with_metadata[0]['source_document']}")
print(f"Total chunks: {chunks_with_metadata[0]['total_chunks']}")

print("\n[TEST 5: CHUNK STATISTICS]")
print("-" * 80)
stats = ChunkingService.get_chunk_statistics(chunks_with_metadata)
print(f"Total chunks: {stats['total_chunks']}")
print(f"Total characters: {stats['total_characters']}")
print(f"Total estimated tokens: {stats['total_estimated_tokens']}")
print(f"Average chunk size: {stats['avg_chunk_size_chars']} chars / {stats['avg_chunk_size_tokens']} tokens")
print(f"Min chunk size: {stats['min_chunk_size_chars']} chars / {stats['min_chunk_size_tokens']} tokens")
print(f"Max chunk size: {stats['max_chunk_size_chars']} chars / {stats['max_chunk_size_tokens']} tokens")

print("\n[TEST 6: DIFFERENT CHUNK SIZES]")
print("-" * 80)

# Small chunks
small_chunks = ChunkingService.chunk_text(sample_text, chunk_size=100, overlap=20)
print(f"Small chunks (100 tokens, 20 overlap): {len(small_chunks)} chunks")

# Large chunks
large_chunks = ChunkingService.chunk_text(sample_text, chunk_size=300, overlap=50)
print(f"Large chunks (300 tokens, 50 overlap): {len(large_chunks)} chunks")

# No overlap
no_overlap_chunks = ChunkingService.chunk_text(sample_text, chunk_size=200, overlap=0)
print(f"No overlap (200 tokens, 0 overlap): {len(no_overlap_chunks)} chunks")

print("\n[TEST 7: OVERLAP DEMONSTRATION]")
print("-" * 80)
if len(chunks) >= 2:
    chunk1_end = chunks[0]['text'][-100:]
    chunk2_start = chunks[1]['text'][:100]
    print("End of Chunk 0:")
    print(f"  ...{chunk1_end}")
    print("\nStart of Chunk 1:")
    print(f"  {chunk2_start}...")
    print("\n✓ Notice the overlap maintains context between chunks")

print("\n" + "="*80)
print("TASK 4 DEMONSTRATION COMPLETE")
print("="*80)
print("\nKey Features Demonstrated:")
print("  ✅ Token estimation (4 chars per token heuristic)")
print("  ✅ Sentence-boundary splitting for better chunks")
print("  ✅ Fixed-size chunking with configurable parameters")
print("  ✅ Overlapping chunks to preserve context")
print("  ✅ Metadata tracking (source, index, sizes)")
print("  ✅ Chunk statistics calculation")
print("  ✅ Modular design (easy to swap strategies)")
print("\nChunks are ready for embedding in Task 5!")
