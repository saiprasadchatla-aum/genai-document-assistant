"""
LLM Service for Answer Generation
Handles interaction with Ollama LLM for generating grounded answers
"""
import ollama
from typing import List, Dict, Any, Optional


class LLMService:
    """Service for generating answers using LLM with retrieved context"""
    
    def __init__(self, model: str = "llama3.1:8b"):
        """
        Initialize LLM service
        
        Args:
            model: Ollama model name (default: llama3.1:8b)
        """
        self.model = model
        self.system_prompt = """You are a helpful AI assistant that answers questions based ONLY on the provided context.

IMPORTANT RULES:
1. Answer ONLY using information from the provided context
2. If the answer is not in the context, respond with: "I don't know - the answer is not in the provided documents."
3. Do NOT use your general knowledge or make assumptions
4. Cite which document(s) you used when possible
5. Be concise and factual
6. If the context is insufficient, acknowledge the limitation"""
    
    def check_ollama_connection(self) -> Dict[str, Any]:
        """
        Check if Ollama is available and the model is pulled
        
        Returns:
            Dict with connection status and model info
        """
        try:
            # Try to list models
            response = ollama.list()
            models = response.get('models', [])
            
            # Check if our model is available
            model_available = any(m['name'].startswith(self.model.split(':')[0]) for m in models)
            
            return {
                'connected': True,
                'model': self.model,
                'model_available': model_available,
                'available_models': [m['name'] for m in models]
            }
        except Exception as e:
            return {
                'connected': False,
                'error': str(e),
                'model': self.model
            }
    
    def generate_answer(
        self,
        question: str,
        retrieved_chunks: List[Dict[str, Any]],
        include_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Generate an answer to a question using retrieved context
        
        Args:
            question: User's question
            retrieved_chunks: List of retrieved chunk dictionaries with 'text' and 'source'
            include_sources: Whether to include source documents in response
        
        Returns:
            Dict containing answer, sources, and metadata
        """
        # Check Ollama connection
        connection_status = self.check_ollama_connection()
        
        if not connection_status['connected']:
            return {
                'answer': None,
                'error': f"Cannot connect to Ollama: {connection_status.get('error', 'Unknown error')}",
                'suggestion': "Please install Ollama from ollama.ai and run: ollama pull llama3.1:8b",
                'retrieved_chunks': retrieved_chunks
            }
        
        if not connection_status['model_available']:
            available = ', '.join(connection_status['available_models']) or 'none'
            return {
                'answer': None,
                'error': f"Model {self.model} not found",
                'suggestion': f"Run: ollama pull {self.model}. Available models: {available}",
                'retrieved_chunks': retrieved_chunks
            }
        
        # Build context from retrieved chunks
        context = self._build_context(retrieved_chunks)
        
        # Build the prompt
        user_prompt = f"""Context from retrieved documents:

{context}

Question: {question}

Answer based ONLY on the context above:"""
        
        try:
            # Call Ollama to generate answer
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': self.system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                options={
                    'temperature': 0.1,  # Low temperature for more factual responses
                    'top_p': 0.9,
                    'num_predict': 512   # Max tokens in response
                }
            )
            
            answer = response['message']['content'].strip()
            
            # Extract sources
            sources = []
            if include_sources:
                sources = self._extract_sources(retrieved_chunks)
            
            return {
                'answer': answer,
                'sources': sources,
                'model': self.model,
                'retrieved_chunks_count': len(retrieved_chunks),
                'prompt_tokens': response.get('prompt_eval_count', 0),
                'completion_tokens': response.get('eval_count', 0)
            }
        
        except Exception as e:
            return {
                'answer': None,
                'error': f"Error generating answer: {str(e)}",
                'retrieved_chunks': retrieved_chunks
            }
    
    def _build_context(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Build formatted context string from retrieved chunks
        
        Args:
            chunks: List of chunk dictionaries
        
        Returns:
            Formatted context string
        """
        if not chunks:
            return "No relevant context found."
        
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source = chunk.get('source', 'unknown')
            text = chunk.get('text', '')
            
            context_parts.append(f"[Document {i}: {source}]\n{text}")
        
        return "\n\n".join(context_parts)
    
    def _extract_sources(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract unique source documents from chunks
        
        Args:
            chunks: List of chunk dictionaries
        
        Returns:
            List of unique sources with metadata
        """
        sources_dict = {}
        
        for chunk in chunks:
            source = chunk.get('source', 'unknown')
            if source not in sources_dict:
                sources_dict[source] = {
                    'document': source,
                    'chunks_used': 0
                }
            sources_dict[source]['chunks_used'] += 1
        
        return list(sources_dict.values())
    
    def generate_streaming_answer(
        self,
        question: str,
        retrieved_chunks: List[Dict[str, Any]]
    ):
        """
        Generate an answer with streaming response (for future UI enhancement)
        
        Args:
            question: User's question
            retrieved_chunks: List of retrieved chunk dictionaries
        
        Yields:
            Chunks of generated text
        """
        connection_status = self.check_ollama_connection()
        
        if not connection_status['connected'] or not connection_status['model_available']:
            yield "Error: Ollama not available or model not found."
            return
        
        context = self._build_context(retrieved_chunks)
        user_prompt = f"""Context from retrieved documents:

{context}

Question: {question}

Answer based ONLY on the context above:"""
        
        try:
            stream = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': self.system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                stream=True,
                options={
                    'temperature': 0.1,
                    'top_p': 0.9,
                    'num_predict': 512
                }
            )
            
            for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    yield chunk['message']['content']
        
        except Exception as e:
            yield f"Error: {str(e)}"
