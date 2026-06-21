"""
Vector store service - handles embeddings and ChromaDB operations
Uses Ollama for local embeddings and ChromaDB for vector storage
"""
import chromadb
from chromadb.config import Settings
import ollama
from typing import List, Dict, Optional
from datetime import datetime
import os


class VectorStoreService:
    """
    Service for managing vector embeddings and storage using ChromaDB + Ollama
    """
    
    # ChromaDB persistence directory
    CHROMA_PERSIST_DIR = "chroma_db"
    
    # Collection name for document chunks
    COLLECTION_NAME = "document_chunks"
    
    # Ollama embedding model
    EMBEDDING_MODEL = "nomic-embed-text"
    
    def __init__(self):
        """Initialize ChromaDB client and collection"""
        # Create persistence directory if it doesn't exist
        os.makedirs(self.CHROMA_PERSIST_DIR, exist_ok=True)
        
        # Initialize ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=self.CHROMA_PERSIST_DIR,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"description": "Document chunks with embeddings for RAG"}
        )
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using Ollama
        
        Args:
            text: Input text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        try:
            response = ollama.embeddings(
                model=self.EMBEDDING_MODEL,
                prompt=text
            )
            return response['embedding']
        except Exception as e:
            # Provide helpful error message if Ollama is not running
            error_msg = str(e)
            if "connection" in error_msg.lower() or "refused" in error_msg.lower():
                raise Exception(
                    f"Cannot connect to Ollama. Please ensure:\n"
                    f"  1. Ollama is installed\n"
                    f"  2. Ollama service is running ('ollama serve' in terminal)\n"
                    f"  3. Model '{self.EMBEDDING_MODEL}' is pulled ('ollama pull {self.EMBEDDING_MODEL}')\n"
                    f"Original error: {error_msg}"
                )
            raise Exception(f"Failed to generate embedding with Ollama: {error_msg}")
    
    def add_chunks(
        self,
        chunks: List[Dict[str, any]],
        source_document: str,
        upload_timestamp: str
    ) -> Dict[str, any]:
        """
        Add document chunks to vector store with embeddings
        
        Args:
            chunks: List of chunk dictionaries from ChunkingService
            source_document: Source document filename
            upload_timestamp: ISO timestamp of upload
            
        Returns:
            Dictionary with ingestion statistics
        """
        if not chunks:
            return {
                "chunks_added": 0,
                "embeddings_generated": 0,
                "errors": []
            }
        
        chunk_ids = []
        chunk_texts = []
        chunk_embeddings = []
        chunk_metadatas = []
        errors = []
        
        for chunk in chunks:
            try:
                # Generate unique ID for chunk
                chunk_id = f"{source_document}__chunk_{chunk['chunk_index']}"
                chunk_ids.append(chunk_id)
                
                # Extract chunk text
                chunk_text = chunk['text']
                chunk_texts.append(chunk_text)
                
                # Generate embedding
                embedding = self.generate_embedding(chunk_text)
                chunk_embeddings.append(embedding)
                
                # Prepare metadata
                metadata = {
                    "source_document": source_document,
                    "chunk_index": chunk['chunk_index'],
                    "total_chunks": chunk.get('total_chunks', len(chunks)),
                    "char_count": chunk['char_count'],
                    "estimated_tokens": chunk['estimated_tokens'],
                    "upload_timestamp": upload_timestamp
                }
                chunk_metadatas.append(metadata)
                
            except Exception as e:
                errors.append(f"Error processing chunk {chunk.get('chunk_index', '?')}: {str(e)}")
        
        # Add all chunks to ChromaDB in batch
        if chunk_ids:
            try:
                self.collection.add(
                    ids=chunk_ids,
                    documents=chunk_texts,
                    embeddings=chunk_embeddings,
                    metadatas=chunk_metadatas
                )
            except Exception as e:
                errors.append(f"Error adding chunks to ChromaDB: {str(e)}")
        
        return {
            "chunks_added": len(chunk_ids),
            "embeddings_generated": len(chunk_embeddings),
            "errors": errors
        }
    
    def query(
        self,
        query_text: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> Dict[str, any]:
        """
        Query vector store for similar chunks
        
        Args:
            query_text: Query text to search for
            n_results: Number of results to return (default: 5)
            filter_metadata: Optional metadata filters
            
        Returns:
            Dictionary with query results
        """
        try:
            # Generate embedding for query
            query_embedding = self.generate_embedding(query_text)
            
            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=filter_metadata
            )
            
            # Format results
            formatted_results = []
            if results['ids'] and len(results['ids']) > 0:
                for i in range(len(results['ids'][0])):
                    formatted_results.append({
                        'id': results['ids'][0][i],
                        'text': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if 'distances' in results else None
                    })
            
            return {
                'query': query_text,
                'n_results': len(formatted_results),
                'results': formatted_results
            }
        
        except Exception as e:
            raise Exception(f"Query failed: {str(e)}")
    
    def delete_document(self, source_document: str) -> int:
        """
        Delete all chunks from a specific document
        
        Args:
            source_document: Document filename to delete
            
        Returns:
            Number of chunks deleted
        """
        try:
            # Find all chunks from this document
            results = self.collection.get(
                where={"source_document": source_document}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                return len(results['ids'])
            
            return 0
        
        except Exception as e:
            raise Exception(f"Failed to delete document: {str(e)}")
    
    def get_collection_stats(self) -> Dict[str, any]:
        """
        Get statistics about the vector store collection
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            count = self.collection.count()
            
            # Get sample to determine unique documents
            sample = self.collection.get(limit=1000)
            unique_docs = set()
            if sample['metadatas']:
                for metadata in sample['metadatas']:
                    unique_docs.add(metadata.get('source_document', 'unknown'))
            
            return {
                'total_chunks': count,
                'unique_documents': len(unique_docs),
                'sample_documents': list(unique_docs)[:10],  # First 10 docs
                'collection_name': self.COLLECTION_NAME,
                'persistence_path': self.CHROMA_PERSIST_DIR,
                'embedding_model': self.EMBEDDING_MODEL
            }
        
        except Exception as e:
            raise Exception(f"Failed to get stats: {str(e)}")
    
    def reset_collection(self) -> bool:
        """
        Reset (clear) the entire collection
        WARNING: This deletes all stored vectors!
        
        Returns:
            True if successful
        """
        try:
            self.client.delete_collection(name=self.COLLECTION_NAME)
            self.collection = self.client.get_or_create_collection(
                name=self.COLLECTION_NAME,
                metadata={"description": "Document chunks with embeddings for RAG"}
            )
            return True
        except Exception as e:
            raise Exception(f"Failed to reset collection: {str(e)}")
    
    def check_ollama_connection(self) -> Dict[str, any]:
        """
        Check if Ollama is accessible and has the embedding model
        
        Returns:
            Dictionary with connection status
        """
        try:
            # Try to generate a test embedding
            test_embedding = self.generate_embedding("test connection")
            
            return {
                'connected': True,
                'model': self.EMBEDDING_MODEL,
                'embedding_dimension': len(test_embedding),
                'message': f'Successfully connected to Ollama with {self.EMBEDDING_MODEL}'
            }
        
        except Exception as e:
            return {
                'connected': False,
                'model': self.EMBEDDING_MODEL,
                'error': str(e),
                'message': f'Failed to connect to Ollama: {str(e)}'
            }
