"""
API route handlers for document upload and question answering
with safety controls and logging (Task 9)
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional
import os
from datetime import datetime
from app.services.ingestion import DocumentIngestionService
from app.services.chunking import ChunkingService
from app.services.vector_store import VectorStoreService
from app.services.retrieval import RetrievalService
from app.services.llm import LLMService
from app.services.agent import AgentService
from app.services.verification import OutputVerifier
from app.utils.logging_config import LoggerConfig

# Initialize logging
logger = LoggerConfig.get_logger(__name__)

router = APIRouter()

# Initialize services (singletons)
vector_store = VectorStoreService()
retrieval_service = RetrievalService(vector_store)
llm_service = LLMService(model="llama3.1:8b")
agent_service = AgentService(retrieval_service, llm_model="llama3.1:8b")
output_verifier = OutputVerifier()  # Task 9: Output verification

logger.info("API services initialized")


class QuestionRequest(BaseModel):
    question: str


class QuestionResponse(BaseModel):
    question: str
    answer: str
    sources: list = []
    verification: Optional[Dict] = None  # Task 9: Include verification results


class AgentQuestionResponse(BaseModel):
    question: str
    answer: str
    reasoning_steps: list = []
    agent_type: str = "ReActAgent"
    sources: list = []
    verification: Optional[Dict] = None  # Task 9: Include verification results


class UploadResponse(BaseModel):
    filename: str
    message: str
    upload_time: str
    file_size_kb: float
    text_length: int
    chunks_created: int
    avg_chunk_size_tokens: int
    embeddings_generated: int
    vector_store_status: str


@router.post("/upload-document", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    """
    Upload a document with validation and logging (Task 9)
    Validates, extracts text, cleans, chunks, and stores in vector DB
    """
    logger.info(f"Document upload started: {file.filename if file.filename else 'unnamed'}")
    
    try:
        if not file.filename:
            logger.warning("Upload attempted without filename")
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Read file content
        file_content = await file.read()
        upload_time = datetime.now().isoformat()
        
        logger.info(f"Processing file: {file.filename}, size: {len(file_content)} bytes")
        
        # Step 1: Ingest document (validate → extract → clean)
        cleaned_text, error = DocumentIngestionService.ingest_document(
            file.filename, 
            file_content
        )
        
        if error:
            raise HTTPException(status_code=400, detail=error)
        
        # Step 2: Chunk the text
        chunks = ChunkingService.chunk_document(
            filename=file.filename,
            text=cleaned_text,
            chunk_size=200,  # 200 tokens per chunk
            overlap=30       # 30 token overlap
        )
        
        # Get chunking statistics
        stats = ChunkingService.get_chunk_statistics(chunks)
        
        # Step 3: Generate embeddings and store in vector DB (try, but don't fail if Ollama not available)
        embeddings_generated = 0
        vector_status = "Pending - Ollama not configured"
        
        try:
            vector_result = vector_store.add_chunks(
                chunks=chunks,
                source_document=file.filename,
                upload_timestamp=upload_time
            )
            
            embeddings_generated = vector_result['embeddings_generated']
            
            if vector_result['errors']:
                # Log errors but don't fail the upload
                error_msg = "; ".join(vector_result['errors'][:3])  # First 3 errors
                vector_status = f"Partial success: {error_msg}"
            else:
                vector_status = f"Successfully stored {embeddings_generated} embeddings in ChromaDB"
        except Exception as e:
            # If Ollama is not available, continue without embeddings (can be added later)
            error_str = str(e)
            if "cannot connect" in error_str.lower() or "ollama" in error_str.lower():
                vector_status = "Ollama not available - document chunked but not embedded. Install Ollama and re-upload."
            else:
                vector_status = f"Embedding failed: {error_str[:100]}"
        
        # Save files to data directory
        data_dir = "data"
        os.makedirs(data_dir, exist_ok=True)
        
        # Save raw file
        file_path = os.path.join(data_dir, file.filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Save extracted text
        text_path = os.path.join(data_dir, f"{file.filename}.txt")
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(cleaned_text)
        
        # Save chunks as JSON
        import json
        chunks_path = os.path.join(data_dir, f"{file.filename}.chunks.json")
        with open(chunks_path, "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        
        file_size_kb = len(file_content) / 1024
        
        return UploadResponse(
            filename=file.filename,
            message=f"Successfully processed '{file.filename}'. {vector_status}",
            upload_time=upload_time,
            file_size_kb=round(file_size_kb, 2),
            text_length=len(cleaned_text),
            chunks_created=stats['total_chunks'],
            avg_chunk_size_tokens=stats['avg_chunk_size_tokens'],
            embeddings_generated=embeddings_generated,
            vector_store_status=vector_status
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.post("/ask-question", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest) -> QuestionResponse:
    """
    Ask a question about uploaded documents with output verification (Task 9)
    Uses intelligent retrieval and verifies answer quality
    """
    logger.info(f"Received question: {request.question[:100]}...")
    
    try:
        if not request.question or not request.question.strip():
            logger.warning("Empty question received")
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Retrieve relevant chunks
        try:
            retrieval_result = retrieval_service.retrieve(
                query=request.question,
                top_k=5
            )
            
            retrieved_chunks = retrieval_result['chunks']
            retrieval_method = retrieval_result['method']
            
            logger.info(f"Retrieved {len(retrieved_chunks)} chunks using {retrieval_method}")
            
            # Check if chunks were retrieved
            if not retrieved_chunks:
                logger.warning("No chunks retrieved")
                return QuestionResponse(
                    question=request.question,
                    answer="No relevant content found. Please upload documents first.",
                    sources=[],
                    verification=None
                )
            
            # Generate answer using LLM with retrieved context (RAG Pipeline)
            llm_result = llm_service.generate_answer(
                question=request.question,
                retrieved_chunks=retrieved_chunks,
                include_sources=True
            )
            
            verification_result = None
            
            # Handle LLM response
            if 'error' in llm_result:
                # LLM not available - provide helpful fallback
                logger.warning(f"LLM error: {llm_result['error']}")
                answer = f"⚠️ {llm_result['error']}\n\n"
                answer += f"📋 Retrieved {len(retrieved_chunks)} relevant chunks using {retrieval_method}:\n\n"
                
                # Show context preview
                for i, chunk in enumerate(retrieved_chunks[:3], 1):
                    text_preview = chunk['text'][:200].replace('\n', ' ')
                    answer += f"{i}. [{chunk['source']}] {text_preview}...\n\n"
                
                answer += f"💡 {llm_result.get('suggestion', 'Install Ollama to enable AI-powered answers.')}"
                
                sources = [f"{chunk['source']} (chunk {chunk['chunk_index']})" 
                          for chunk in retrieved_chunks]
            else:
                # LLM generated answer successfully - VERIFY OUTPUT (Task 9)
                answer = llm_result['answer']
                
                logger.info("Verifying LLM output...")
                verification_result = output_verifier.verify_output(
                    answer=answer,
                    question=request.question,
                    retrieved_chunks=retrieved_chunks,
                    threshold=0.6  # 60% minimum quality threshold
                )
                
                # If verification fails, use fallback response
                if not verification_result['passed']:
                    logger.warning(f"Output verification failed: {verification_result['overall_score']}")
                    LoggerConfig.log_security_event("VERIFICATION_FAILED", {
                        "question": request.question[:100],
                        "score": verification_result['overall_score'],
                        "recommendation": verification_result['recommendation']
                    })
                    
                    # Use safe fallback
                    answer = output_verifier.create_fallback_response(
                        question=request.question,
                        retrieved_chunks=retrieved_chunks,
                        error_message="Generated answer did not meet quality standards"
                    )
                else:
                    logger.info(f"Output verification passed: {verification_result['overall_score']}")
                
                # Format sources from LLM result
                sources = []
                for source_info in llm_result.get('sources', []):
                    doc = source_info['document']
                    chunks_used = source_info['chunks_used']
                    sources.append(f"{doc} ({chunks_used} chunk{'s' if chunks_used > 1 else ''} used)")
                
                # Add retrieval method info
                if retrieval_method == 'keyword_fallback':
                    answer += "\n\n⚠️ Note: Using keyword-based retrieval. Install Ollama for better semantic search."
            
            return QuestionResponse(
                question=request.question,
                answer=answer,
                sources=sources,
                verification=verification_result
            )
        
        except Exception as e:
            # If retrieval fails, return helpful error
            logger.error(f"Retrieval error: {str(e)}", exc_info=True)
            error_msg = str(e)
            if "no documents" in error_msg.lower():
                answer = "No documents have been uploaded yet. Please upload documents first."
            else:
                answer = f"Retrieval failed: {error_msg}. Please check that documents are uploaded and indexed."
            
            return QuestionResponse(
                question=request.question,
                answer=answer,
                sources=[]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@router.post("/ask-agent", response_model=AgentQuestionResponse)
async def ask_agent(request: QuestionRequest) -> AgentQuestionResponse:
    """
    Ask a question using the ReAct agent with multi-step reasoning
    
    The agent will:
    1. Plan: Break down the question into steps
    2. Retrieve: Search relevant documents using tools
    3. Reason: Analyze and connect information
    4. Respond: Provide a comprehensive grounded answer
    """
    try:
        if not request.question or not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Check agent availability
        status = agent_service.check_status()
        
        if not status['agent_available']:
            # Agent not available - use fallback RAG pipeline
            error_msg = status.get('error', 'Agent service unavailable')
            
            return AgentQuestionResponse(
                question=request.question,
                answer=f"⚠️ Agent not available: {error_msg}\n\n"
                       f"💡 Install Ollama and run:\n"
                       f"   ollama pull llama3.1:8b\n"
                       f"   ollama pull nomic-embed-text\n\n"
                       f"Using basic RAG pipeline instead. Try /ask-question endpoint.",
                reasoning_steps=[],
                agent_type="fallback",
                sources=[]
            )
        
        # Query the agent
        result = agent_service.query(request.question)
        
        if not result.get('success'):
            # Agent query failed
            return AgentQuestionResponse(
                question=request.question,
                answer=f"❌ {result.get('error', 'Unknown error')}\n\n"
                       f"{result.get('suggestion', '')}",
                reasoning_steps=[],
                agent_type="error",
                sources=[]
            )
        
        # Extract sources from reasoning steps
        sources = []
        for step in result.get('reasoning_steps', []):
            if step.get('type') == 'retrieval' and 'source' in step:
                source = step['source']
                if source not in sources:
                    sources.append(source)
        
        return AgentQuestionResponse(
            question=request.question,
            answer=result['answer'],
            reasoning_steps=result.get('reasoning_steps', []),
            agent_type=result.get('agent_type', 'ReActAgent'),
            sources=sources
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing agent question: {str(e)}")


@router.get("/agent-status")
async def agent_status():
    """
    Get the status of the agent service
    """
    status = agent_service.check_status()
    return {
        'agent_available': status['agent_available'],
        'llm_model': status['llm_model'],
        'embedding_model': status['embedding_model'],
        'error': status['error'],
        'endpoints': {
            'agent_qa': '/api/ask-agent',
            'basic_qa': '/api/ask-question',
            'upload': '/api/upload-document'
        }
    }
