"""
Retrieval service - handles semantic search and retrieval of relevant chunks
Works with ChromaDB vector store or falls back to keyword search
"""
from typing import List, Dict, Optional
from app.services.vector_store import VectorStoreService
import json
import os


class RetrievalService:
    """
    Service for retrieving relevant document chunks for a given query
    Supports both semantic search (with embeddings) and keyword fallback
    """
    
    # Default number of results to retrieve
    DEFAULT_TOP_K = 5
    
    def __init__(self, vector_store: VectorStoreService):
        """
        Initialize retrieval service
        
        Args:
            vector_store: VectorStoreService instance
        """
        self.vector_store = vector_store
    
    def retrieve(
        self,
        query: str,
        top_k: int = DEFAULT_TOP_K,
        filter_document: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Retrieve relevant chunks for a query
        
        Args:
            query: User's question/query
            top_k: Number of chunks to retrieve
            filter_document: Optional document name to filter by
            
        Returns:
            Dictionary with retrieved chunks and metadata
        """
        # Try semantic search first (requires Ollama)
        try:
            return self._semantic_retrieval(query, top_k, filter_document)
        except Exception as e:
            error_msg = str(e)
            
            # If Ollama not available, fall back to keyword search
            if "ollama" in error_msg.lower() or "connect" in error_msg.lower():
                return self._keyword_fallback_retrieval(query, top_k, filter_document)
            
            # If no documents in vector store, try loading from files
            if "no" in error_msg.lower() or "empty" in error_msg.lower():
                return self._keyword_fallback_retrieval(query, top_k, filter_document)
            
            # Other errors
            raise Exception(f"Retrieval failed: {error_msg}")
    
    def _semantic_retrieval(
        self,
        query: str,
        top_k: int,
        filter_document: Optional[str]
    ) -> Dict[str, any]:
        """
        Semantic retrieval using vector similarity search
        
        Args:
            query: User's question
            top_k: Number of results
            filter_document: Optional document filter
            
        Returns:
            Dictionary with retrieved chunks
        """
        # Build metadata filter if document specified
        filter_metadata = None
        if filter_document:
            filter_metadata = {"source_document": filter_document}
        
        # Query vector store
        results = self.vector_store.query(
            query_text=query,
            n_results=top_k,
            filter_metadata=filter_metadata
        )
        
        # Format results
        retrieved_chunks = []
        for result in results['results']:
            retrieved_chunks.append({
                'text': result['text'],
                'source': result['metadata']['source_document'],
                'chunk_index': result['metadata']['chunk_index'],
                'distance': result.get('distance', 0.0),
                'retrieval_method': 'semantic_search'
            })
        
        return {
            'query': query,
            'method': 'semantic_search',
            'top_k': top_k,
            'retrieved': len(retrieved_chunks),
            'chunks': retrieved_chunks,
            'message': f'Retrieved {len(retrieved_chunks)} chunks using semantic search'
        }
    
    def _keyword_fallback_retrieval(
        self,
        query: str,
        top_k: int,
        filter_document: Optional[str]
    ) -> Dict[str, any]:
        """
        Fallback keyword-based retrieval when embeddings not available
        Loads chunks from saved JSON files and ranks by keyword overlap
        
        Args:
            query: User's question
            top_k: Number of results
            filter_document: Optional document filter
            
        Returns:
            Dictionary with retrieved chunks
        """
        # Load all chunk files from data directory
        data_dir = "data"
        all_chunks = []
        
        if not os.path.exists(data_dir):
            return {
                'query': query,
                'method': 'keyword_fallback',
                'top_k': top_k,
                'retrieved': 0,
                'chunks': [],
                'message': 'No documents found. Please upload documents first.'
            }
        
        # Load chunk files
        for filename in os.listdir(data_dir):
            if filename.endswith('.chunks.json'):
                # Apply document filter if specified
                doc_name = filename.replace('.chunks.json', '')
                if filter_document and doc_name != filter_document:
                    continue
                
                chunk_file = os.path.join(data_dir, filename)
                try:
                    with open(chunk_file, 'r', encoding='utf-8') as f:
                        chunks = json.load(f)
                        for chunk in chunks:
                            all_chunks.append({
                                'text': chunk['text'],
                                'source': chunk['source_document'],
                                'chunk_index': chunk['chunk_index'],
                                'char_count': chunk['char_count']
                            })
                except Exception as e:
                    continue
        
        if not all_chunks:
            return {
                'query': query,
                'method': 'keyword_fallback',
                'top_k': top_k,
                'retrieved': 0,
                'chunks': [],
                'message': 'No document chunks found. Embeddings not available and no chunk files found.'
            }
        
        # Rank chunks by keyword overlap
        query_keywords = self._extract_keywords(query)
        scored_chunks = []
        
        for chunk in all_chunks:
            score = self._keyword_score(query_keywords, chunk['text'])
            scored_chunks.append({
                'text': chunk['text'],
                'source': chunk['source'],
                'chunk_index': chunk['chunk_index'],
                'score': score,
                'retrieval_method': 'keyword_fallback'
            })
        
        # Sort by score and take top_k
        scored_chunks.sort(key=lambda x: x['score'], reverse=True)
        top_chunks = scored_chunks[:top_k]
        
        return {
            'query': query,
            'method': 'keyword_fallback',
            'top_k': top_k,
            'retrieved': len(top_chunks),
            'chunks': top_chunks,
            'message': f'Retrieved {len(top_chunks)} chunks using keyword fallback (Ollama not available)',
            'warning': 'Using keyword-based retrieval. Install Ollama for better semantic search.'
        }
    
    @staticmethod
    def _extract_keywords(text: str) -> List[str]:
        """
        Extract keywords from text for keyword-based search
        
        Args:
            text: Input text
            
        Returns:
            List of keywords (lowercase, no stop words)
        """
        # Simple keyword extraction - remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'is', 'are', 'was', 'were', 'been', 'be', 'have', 'has',
            'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may',
            'might', 'can', 'this', 'that', 'these', 'those', 'what', 'which', 'who',
            'how', 'when', 'where', 'why'
        }
        
        # Simple tokenization
        words = text.lower().split()
        keywords = [w.strip('.,!?;:()[]{}') for w in words if len(w) > 2]
        keywords = [w for w in keywords if w not in stop_words and w.isalnum()]
        
        return keywords
    
    @staticmethod
    def _keyword_score(query_keywords: List[str], text: str) -> float:
        """
        Calculate keyword overlap score
        
        Args:
            query_keywords: Keywords from query
            text: Chunk text
            
        Returns:
            Score (0.0 to 1.0)
        """
        if not query_keywords:
            return 0.0
        
        text_lower = text.lower()
        matches = sum(1 for keyword in query_keywords if keyword in text_lower)
        
        # Normalize by number of query keywords
        return matches / len(query_keywords)
    
    def get_retrieval_stats(self) -> Dict[str, any]:
        """
        Get statistics about the retrieval system
        
        Returns:
            Dictionary with stats
        """
        try:
            vector_stats = self.vector_store.get_collection_stats()
            ollama_status = self.vector_store.check_ollama_connection()
            
            return {
                'vector_store': {
                    'total_chunks': vector_stats['total_chunks'],
                    'unique_documents': vector_stats['unique_documents'],
                    'embedding_model': vector_stats['embedding_model']
                },
                'ollama': {
                    'connected': ollama_status['connected'],
                    'model': ollama_status['model']
                },
                'retrieval_methods': {
                    'semantic_search': ollama_status['connected'],
                    'keyword_fallback': True
                }
            }
        except Exception as e:
            return {
                'error': str(e),
                'message': 'Could not get retrieval stats'
            }
