"""
Agent Service for Multi-Step Reasoning
Implements ReAct-style agent with Planner, Retriever, Reasoning, and Response roles
"""
from typing import Dict, Any, List, Optional
from llama_index.core import Settings, Document, VectorStoreIndex
from llama_index.core.agent import ReActAgent
from llama_index.core.tools import FunctionTool, QueryEngineTool
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding
from app.services.retrieval import RetrievalService
from app.services.vector_store import VectorStoreService
import os
import json


class AgentService:
    """
    Multi-agent reasoning service using LlamaIndex ReActAgent
    
    Implements four reasoning roles:
    1. Planner: Breaks down complex queries into steps
    2. Retriever: Fetches relevant document chunks
    3. Reasoner: Analyzes information and draws conclusions
    4. Responder: Formulates final grounded answer
    """
    
    def __init__(
        self,
        retrieval_service: RetrievalService,
        llm_model: str = "llama3.1:8b",
        embedding_model: str = "nomic-embed-text"
    ):
        """
        Initialize agent service
        
        Args:
            retrieval_service: Existing retrieval service for document search
            llm_model: Ollama LLM model name
            embedding_model: Ollama embedding model name
        """
        self.retrieval_service = retrieval_service
        self.llm_model = llm_model
        self.embedding_model = embedding_model
        self.agent = None
        self.agent_available = False
        
        # Try to initialize agent (graceful degradation if Ollama unavailable)
        try:
            self._initialize_agent()
            self.agent_available = True
        except Exception as e:
            self.agent_available = False
            self.initialization_error = str(e)
    
    def _initialize_agent(self):
        """Initialize LlamaIndex agent with tools"""
        
        # Configure LlamaIndex settings
        Settings.llm = Ollama(model=self.llm_model, request_timeout=60.0)
        Settings.embed_model = OllamaEmbedding(model_name=self.embedding_model)
        
        # Create tools for the agent
        tools = self._create_agent_tools()
        
        # Create ReActAgent with system prompt
        system_prompt = """You are an intelligent document assistant with multi-step reasoning capabilities.

Your approach follows these steps:
1. **PLAN**: Break down the user's question into logical sub-tasks
2. **RETRIEVE**: Use the document_search tool to find relevant information
3. **REASON**: Analyze the retrieved information and connect insights
4. **RESPOND**: Provide a comprehensive, grounded answer

IMPORTANT RULES:
- Always use the document_search tool to find information
- Base your answers ONLY on retrieved document content
- If information is insufficient, explicitly state what's missing
- Show your reasoning process step-by-step
- Cite source documents when providing answers
- If you cannot find the answer, say "I don't know based on the available documents"

Think step-by-step and be thorough in your analysis."""
        
        self.agent = ReActAgent.from_tools(
            tools,
            verbose=True,
            max_iterations=10,
            system_prompt=system_prompt
        )
    
    def _create_agent_tools(self) -> List[FunctionTool]:
        """
        Create tools that the agent can use
        
        Returns:
            List of FunctionTools for the agent
        """
        
        def document_search(query: str, top_k: int = 5) -> str:
            """
            Search for relevant information in uploaded documents.
            
            Args:
                query: The search query or question
                top_k: Number of top results to return (default: 5)
            
            Returns:
                Relevant document chunks with source information
            """
            try:
                result = self.retrieval_service.retrieve(query=query, top_k=top_k)
                
                if not result['chunks']:
                    return "No relevant documents found. The user may need to upload documents first."
                
                # Format results for agent
                formatted_results = []
                for i, chunk in enumerate(result['chunks'], 1):
                    source = chunk['source']
                    text = chunk['text']
                    chunk_idx = chunk['chunk_index']
                    
                    formatted_results.append(
                        f"[Result {i} - Source: {source}, Chunk: {chunk_idx}]\n{text}\n"
                    )
                
                response = f"Found {len(result['chunks'])} relevant chunks using {result['method']}:\n\n"
                response += "\n".join(formatted_results)
                
                if 'warning' in result:
                    response += f"\n\nNote: {result['warning']}"
                
                return response
            
            except Exception as e:
                return f"Error searching documents: {str(e)}"
        
        def list_available_documents() -> str:
            """
            List all uploaded documents available for searching.
            
            Returns:
                List of document names with chunk counts
            """
            try:
                data_dir = "data"
                if not os.path.exists(data_dir):
                    return "No documents uploaded yet."
                
                chunk_files = [f for f in os.listdir(data_dir) if f.endswith('.chunks.json')]
                
                if not chunk_files:
                    return "No documents uploaded yet."
                
                doc_list = []
                for chunk_file in chunk_files:
                    doc_name = chunk_file.replace('.chunks.json', '')
                    file_path = os.path.join(data_dir, chunk_file)
                    
                    with open(file_path, 'r', encoding='utf-8') as f:
                        chunks = json.load(f)
                    
                    doc_list.append(f"- {doc_name} ({len(chunks)} chunks)")
                
                return f"Available documents:\n" + "\n".join(doc_list)
            
            except Exception as e:
                return f"Error listing documents: {str(e)}"
        
        def get_document_summary(document_name: str) -> str:
            """
            Get a summary of a specific document's content.
            
            Args:
                document_name: Name of the document to summarize
            
            Returns:
                Summary information about the document
            """
            try:
                data_dir = "data"
                chunk_file = os.path.join(data_dir, f"{document_name}.chunks.json")
                
                if not os.path.exists(chunk_file):
                    return f"Document '{document_name}' not found."
                
                with open(chunk_file, 'r', encoding='utf-8') as f:
                    chunks = json.load(f)
                
                total_chunks = len(chunks)
                total_chars = sum(chunk['char_count'] for chunk in chunks)
                
                # Get first chunk as preview
                first_chunk = chunks[0]['text'][:300] if chunks else ""
                
                summary = f"Document: {document_name}\n"
                summary += f"Total chunks: {total_chunks}\n"
                summary += f"Total characters: {total_chars}\n"
                summary += f"\nPreview of first chunk:\n{first_chunk}..."
                
                return summary
            
            except Exception as e:
                return f"Error getting document summary: {str(e)}"
        
        # Create FunctionTools
        search_tool = FunctionTool.from_defaults(
            fn=document_search,
            name="document_search",
            description="Search for relevant information in uploaded documents. Use this tool to find answers to questions."
        )
        
        list_tool = FunctionTool.from_defaults(
            fn=list_available_documents,
            name="list_documents",
            description="List all available documents that can be searched. Use this to see what documents are available."
        )
        
        summary_tool = FunctionTool.from_defaults(
            fn=get_document_summary,
            name="get_document_summary",
            description="Get a summary of a specific document. Use this to understand what a document contains."
        )
        
        return [search_tool, list_tool, summary_tool]
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        Process a question using the ReAct agent with multi-step reasoning
        
        Args:
            question: User's question
        
        Returns:
            Dict containing answer, reasoning steps, and metadata
        """
        if not self.agent_available:
            return {
                'answer': None,
                'error': 'Agent not available',
                'details': getattr(self, 'initialization_error', 'Ollama not connected'),
                'suggestion': 'Install Ollama and run: ollama pull llama3.1:8b && ollama pull nomic-embed-text',
                'fallback': 'Using basic retrieval instead'
            }
        
        try:
            # Query the agent
            response = self.agent.chat(question)
            
            # Extract reasoning steps from agent's verbose output
            reasoning_steps = self._extract_reasoning_steps(response)
            
            return {
                'answer': str(response),
                'reasoning_steps': reasoning_steps,
                'agent_type': 'ReActAgent',
                'model': self.llm_model,
                'success': True
            }
        
        except Exception as e:
            return {
                'answer': None,
                'error': f'Agent query failed: {str(e)}',
                'suggestion': 'Ensure Ollama is running and models are available',
                'success': False
            }
    
    def _extract_reasoning_steps(self, response) -> List[Dict[str, str]]:
        """
        Extract reasoning steps from agent response
        
        Args:
            response: Agent response object
        
        Returns:
            List of reasoning steps with thought and action
        """
        steps = []
        
        # Try to extract from response sources if available
        if hasattr(response, 'source_nodes'):
            for i, node in enumerate(response.source_nodes, 1):
                steps.append({
                    'step': i,
                    'type': 'retrieval',
                    'content': node.text[:200] + '...',
                    'source': getattr(node, 'metadata', {}).get('source', 'unknown')
                })
        
        # Add final answer step
        steps.append({
            'step': len(steps) + 1,
            'type': 'response',
            'content': str(response)
        })
        
        return steps
    
    def check_status(self) -> Dict[str, Any]:
        """
        Check agent service status
        
        Returns:
            Status information
        """
        return {
            'agent_available': self.agent_available,
            'llm_model': self.llm_model,
            'embedding_model': self.embedding_model,
            'error': getattr(self, 'initialization_error', None) if not self.agent_available else None
        }
