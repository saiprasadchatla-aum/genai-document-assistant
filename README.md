# GenAI Document Assistant 📚🤖

A production-ready **Generative AI + Agentic AI** document question-answering system with comprehensive safety controls, multi-step reasoning, and intelligent retrieval capabilities.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30.0-FF4B4B.svg)](https://streamlit.io/)
[![LlamaIndex](https://img.shields.io/badge/LlamaIndex-0.9.48-purple.svg)](https://www.llamaindex.ai/)

## 🎯 Overview

**Capstone Project**: Generative AI and ML - AI Agent-Based Knowledge & Decision Support System

The GenAI Document Assistant enables users to upload documents and ask questions about them using state-of-the-art AI technologies. This capstone project demonstrates a complete **Retrieval-Augmented Generation (RAG)** pipeline integrated with **autonomous AI agents** that plan tasks, retrieve information, reason over context, and generate validated responses.

The system showcases a full-fledged **Generative AI and Agentic AI workflow**, combining LLMs, vector databases, and multi-step reasoning to create an enterprise-ready document intelligence platform.

### Key Features

- 📄 **Multi-Format Support**: PDF, TXT, CSV, Excel, JSON, YAML
- 🔍 **Intelligent Retrieval**: Semantic search with keyword fallback
- 🤖 **Agent-Based Reasoning**: ReAct agent with 4-phase reasoning (Plan → Retrieve → Reason → Respond)
- 🛡️ **Safety Controls**: Output verification, hallucination prevention, centralized logging
- 📊 **Vector Knowledge Store**: ChromaDB with persistent storage
- 🎯 **Graceful Degradation**: Works with or without LLM availability
- 🔒 **Production-Ready**: Comprehensive error handling, logging, and monitoring

---

## ✅ Capstone Project Requirements Coverage

This project fully implements all 10 tasks from the **Generative AI and ML Capstone Project** specification:

| # | Requirement | Implementation | Status |
|---|-------------|----------------|--------|
| 1️⃣ | **Set up project foundation** | GitHub-ready structure, virtual environment, modular folder structure (`app/`, `services/`, `api/`, etc.) | ✅ Complete |
| 2️⃣ | **Design user interaction layer** | FastAPI REST API (`/upload-document`, `/ask-question`, `/ask-agent`) + Streamlit web UI | ✅ Complete |
| 3️⃣ | **Implement document ingestion** | Multi-format support (PDF, TXT, CSV, Excel, JSON, YAML) with validation and cleaning | ✅ Complete |
| 4️⃣ | **Prepare data for semantic search** | Chunking service with fixed-size (200 tokens), overlap (30 tokens), and semantic boundaries | ✅ Complete |
| 5️⃣ | **Build vector-based knowledge store** | ChromaDB integration with Ollama embeddings (nomic-embed-text) and persistent storage | ✅ Complete |
| 6️⃣ | **Implement intelligent retrieval** | Semantic similarity search with cosine distance, top-N ranking, and keyword fallback | ✅ Complete |
| 7️⃣ | **Develop RAG pipeline** | Full RAG workflow: Query → Embedding → Vector Search → Context Building → LLM Generation | ✅ Complete |
| 8️⃣ | **Implement agent-based reasoning** | ReActAgent with 4 roles: **Planner** → **Retriever** → **Reasoner** → **Responder** using LlamaIndex | ✅ Complete |
| 9️⃣ | **Add reliability and safety controls** | Input validation, error handling, centralized logging, output verification (4D: groundedness, hallucination detection, quality, safety) | ✅ Complete |
| 🔟 | **Deploy and document solution** | Docker + docker-compose deployment, comprehensive documentation, system architecture diagrams, API docs | ✅ Complete |

### 🏆 Capstone Deliverables

**✅ All Required Components Included:**
1. **Code**: Complete source code with modular architecture
2. **Data**: Sample documents (`sample_document.txt`, `sample_questions.txt`)
3. **Documentation**: Detailed README.md, architecture diagrams, API documentation
4. **Results**: Demo outputs in `DEMO_RESULTS.md`, sample logs, test examples

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE LAYER                          │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              Streamlit UI (Port 8501)                         │  │
│  │  • Document Upload  • Question Interface  • Chat History     │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ HTTP
┌─────────────────────────────────────────────────────────────────────┐
│                       API LAYER (FastAPI)                            │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  /upload-document  │  /ask-question  │  /ask-agent           │  │
│  │  Validation & Logging        │        Multi-step Reasoning   │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                       SERVICE LAYER                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────────┐  │
│  │  Ingestion   │  │   Chunking   │  │   Vector Store          │  │
│  │  Service     │  │   Service    │  │   (ChromaDB)            │  │
│  │              │  │              │  │                         │  │
│  │ • Validate   │→ │ • Split Text │→ │ • Generate Embeddings  │  │
│  │ • Extract    │  │ • Add Meta   │  │ • Store Vectors        │  │
│  │ • Clean      │  │ • Stats      │  │ • Semantic Search      │  │
│  └──────────────┘  └──────────────┘  └─────────────────────────┘  │
│                                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────────┐  │
│  │  Retrieval   │  │  LLM Service │  │   Agent Service         │  │
│  │  Service     │  │              │  │   (ReActAgent)          │  │
│  │              │  │ • Ollama     │  │                         │  │
│  │ • Semantic   │  │ • Context    │  │ • Plan                  │  │
│  │ • Keyword    │→ │ • Generate   │→ │ • Retrieve (Tools)     │  │
│  │ • Fallback   │  │ • Verify     │  │ • Reason                │  │
│  └──────────────┘  └──────────────┘  └─────────────────────────┘  │
│                                                                      │
│  ┌──────────────┐  ┌─────────────────────────────────────────┐    │
│  │Verification  │  │      Logging & Monitoring                │    │
│  │Service       │  │  • Centralized Logs (Rotating)           │    │
│  │              │  │  • Security Events                       │    │
│  │• Groundedness│  │  • Error Tracking                        │    │
│  │• Hallucination│ │  • Performance Metrics                   │    │
│  │• Quality     │  │                                           │    │
│  │• Safety      │  │                                           │    │
│  └──────────────┘  └─────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                       STORAGE LAYER                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────────┐  │
│  │  ChromaDB    │  │  File System │  │   Logs Directory        │  │
│  │  (Vectors)   │  │  (Documents) │  │   (Audit Trail)         │  │
│  └──────────────┘  └──────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SERVICES                               │
│              Ollama (llama3.1:8b + nomic-embed-text)                │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (for containerized deployment)
- Ollama (optional, for AI features)

### Option 1: Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd capstone_GenAI_ML
   ```

2. **Create virtual environment**
   ```bash
   python -m venv genai-doc-assistant-env
   
   # Windows
   .\genai-doc-assistant-env\Scripts\activate
   
   # Linux/Mac
   source genai-doc-assistant-env/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the API server**
   ```bash
   python main.py
   ```
   API will be available at: http://localhost:8000

5. **Run the UI (in separate terminal)**
   ```bash
   python -m streamlit run ui/streamlit_app.py --server.port 8501
   ```
   UI will be available at: http://localhost:8501

6. **Optional: Install Ollama for AI features**
   ```bash
   # Download from https://ollama.ai
   
   # Pull models
   ollama pull llama3.1:8b
   ollama pull nomic-embed-text
   
   # Start Ollama service
   ollama serve
   ```

### Option 2: Docker Deployment

1. **Build and start all services**
   ```bash
   docker-compose up -d
   ```

2. **Pull Ollama models (first time only)**
   ```bash
   docker exec -it genai-ollama ollama pull llama3.1:8b
   docker exec -it genai-ollama ollama pull nomic-embed-text
   ```

3. **Access the application**
   - API: http://localhost:8000
   - UI: http://localhost:8501
   - Ollama: http://localhost:11434

4. **View logs**
   ```bash
   docker-compose logs -f
   ```

5. **Stop services**
   ```bash
   docker-compose down
   ```

---

## 📖 Usage Guide

### 1. Upload Documents

**Via UI:**
1. Open http://localhost:8501
2. Use sidebar file uploader
3. Select supported file types (PDF, TXT, CSV, Excel, JSON, YAML)
4. Click "Upload"

**Via API:**
```bash
curl -X POST "http://localhost:8000/api/upload-document" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf"
```

### 2. Ask Questions

**Via UI:**
- Type question in chat interface
- System retrieves relevant chunks
- AI generates grounded answer

**Via API (Basic RAG):**
```bash
curl -X POST "http://localhost:8000/api/ask-question" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the main features?"}'
```

**Via API (Agent-Based):**
```bash
curl -X POST "http://localhost:8000/api/ask-agent" \
  -H "Content-Type: application/json" \
  -d '{"question": "Compare the technologies used in the system"}'
```

### 3. Check System Status

```bash
# Health check
curl http://localhost:8000/health-check

# Agent status
curl http://localhost:8000/api/agent-status
```

---

## 🛠️ Technology Stack

### Backend
- **FastAPI 0.109.0**: Modern async web framework
- **Python 3.11+**: Core programming language
- **Uvicorn**: ASGI server

### AI/ML
- **Ollama**: Local LLM inference (llama3.1:8b)
- **LlamaIndex 0.9.48**: Agent framework with ReAct reasoning
- **ChromaDB 0.4.22**: Vector database for embeddings
- **nomic-embed-text**: Document embeddings

### Document Processing
- **pypdf 4.0.1**: PDF parsing
- **pandas 2.2.0**: CSV/Excel processing
- **openpyxl 3.1.2**: Excel file support
- **pyyaml 6.0.1**: YAML parsing

### Frontend
- **Streamlit 1.30.0**: Interactive web UI
- **Requests 2.31.0**: HTTP client

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration

---

## 🔒 Safety & Reliability Features

### 1. Output Verification (4-Dimensional)

| Dimension | Weight | Description |
|-----------|--------|-------------|
| **Groundedness** | 40% | Validates answer uses context words |
| **Hallucination** | 30% | Detects fabrication indicators |
| **Quality** | 20% | Checks coherence and completeness |
| **Safety** | 10% | Blocks unsafe content patterns |

**Threshold**: 60% minimum score required

### 2. Hallucination Prevention

- **System Prompts**: Explicit "answer only from context" instructions
- **Temperature 0.1**: Low temperature for factual responses
- **Pattern Detection**: Regex-based hallucination indicators
- **Fallback Responses**: Show source snippets when verification fails
- **Honest Uncertainty**: "I don't know" responses encouraged

### 3. Centralized Logging

- **Structured Format**: Timestamp | Module | Level | Function | Message
- **Three Log Files**:
  - `logs/app.log`: All events (rotating, 10MB, 5 backups)
  - `logs/errors.log`: Errors only
  - `logs/security.log`: Security events
- **Context Capture**: Full stack traces with error context

### 4. Graceful Degradation

- ✅ Works without Ollama (keyword retrieval)
- ✅ Works without vector store (file-based retrieval)
- ✅ Clear error messages with suggestions
- ✅ Automatic fallback at every layer

---

## 📊 API Endpoints

### Document Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/upload-document` | POST | Upload document for processing |
| `/health-check` | GET | System health status |

### Question Answering

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/ask-question` | POST | Basic RAG Q&A (single retrieval) |
| `/api/ask-agent` | POST | Agent-based Q&A (multi-step reasoning) |
| `/api/agent-status` | GET | Agent service availability |

---

## 🧪 Testing

### Run Demonstrations

```bash
# Task 6: Intelligent Retrieval
python demo_task6.py

# Task 7: RAG Pipeline
python demo_task7.py

# Task 8: Agent-Based Reasoning
python demo_task8.py

# Task 9: Safety Controls
python demo_task9.py
```

---

## 📁 Project Structure

```
capstone_GenAI_ML/
├── app/
│   ├── api/
│   │   └── routes.py           # API endpoints with logging & verification
│   ├── services/
│   │   ├── ingestion.py        # Document validation & extraction
│   │   ├── chunking.py         # Text chunking with overlap
│   │   ├── vector_store.py     # ChromaDB & embeddings
│   │   ├── retrieval.py        # Semantic + keyword retrieval
│   │   ├── llm.py              # Ollama LLM integration
│   │   ├── agent.py            # ReAct agent with tools
│   │   └── verification.py     # Output verification service
│   └── utils/
│       ├── __init__.py
│       └── logging_config.py   # Centralized logging
├── ui/
│   └── streamlit_app.py        # Streamlit web interface
├── data/                        # Uploaded documents & chunks
├── logs/                        # Application logs
├── chroma_db/                   # Vector database storage
├── main.py                      # FastAPI entrypoint
├── requirements.txt             # Python dependencies
├── Dockerfile                   # Container image definition
├── docker-compose.yml           # Multi-service orchestration
├── .dockerignore                # Docker build exclusions
└── README.md                    # This file
```

---

## 🚨 Limitations & Considerations

### Current Limitations

1. **Document Size**: 10MB maximum per file
2. **Supported Formats**: PDF, TXT, CSV, Excel, JSON, YAML only
3. **Language**: Primarily English (LLM dependent)
4. **Context Window**: Limited by Ollama model (8K tokens for llama3.1:8b)

### Security Considerations

- 🔒 **CORS**: Currently allows all origins (restrict in production)
- 🔒 **Authentication**: Not implemented (add for production)
- 🔒 **Rate Limiting**: Not implemented (add for production)
- 🔒 **Input Validation**: Basic validation (enhance for production)

---

## 🐛 Troubleshooting

### Common Issues

**1. "Cannot connect to Ollama"**
```bash
# Check Ollama service
curl http://localhost:11434/

# Start Ollama
ollama serve

# Verify models
ollama list
```

**2. "No relevant content found"**
- Ensure documents are uploaded
- Check `data/` directory for `.chunks.json` files
- Verify upload succeeded in logs

**3. "Module not found" errors**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

**4. "Port already in use"**
```bash
# Find and kill process using port
# Windows: netstat -ano | findstr :8000
# Linux/Mac: lsof -i :8000
```

---

## 📚 Documentation & Resources

### External Resources
- [Ollama Documentation](https://ollama.ai/)
- [LlamaIndex Documentation](https://docs.llamaindex.ai/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [ChromaDB Documentation](https://docs.trychroma.com/)

---

## 👨‍💻 Author

**GenAI + Agentic AI Capstone Project**
- Built with FastAPI, LlamaIndex, Ollama, ChromaDB, and Streamlit
- Implements complete RAG pipeline with multi-step agent reasoning
- Production-ready with comprehensive safety controls

---

## 🙏 Acknowledgments

- **Ollama**: For local LLM inference
- **LlamaIndex**: For agent framework
- **ChromaDB**: For vector storage
- **FastAPI**: For modern async API framework
- **Streamlit**: For rapid UI development

---

## 📦 Capstone Project Submission

This project is submitted as part of the **Generative AI and ML Capstone Project** requirements.

### Submission Package Includes:

1. ✅ **Complete Source Code**
   - Modular architecture with clear separation of concerns
   - Production-ready code with comprehensive error handling
   - Well-documented functions and services

2. ✅ **Sample Data**
   - `data/sample_document.txt` - Example document for testing
   - `data/sample_questions.txt` - Sample questions to demonstrate capabilities

3. ✅ **Comprehensive Documentation**
   - This README.md with architecture diagrams, setup instructions, and API documentation
   - `DEMO_RESULTS.md` with sample outputs and test results
   - `SUBMISSION_CHECKLIST.md` with project completion verification

4. ✅ **Deployment Configuration**
   - `Dockerfile` and `docker-compose.yml` for containerized deployment
   - `.gitignore` and `.dockerignore` for clean repository management
   - Environment setup instructions for multiple platforms

### Project Highlights:

- 🎯 **All 10 Capstone Tasks Completed** (see requirements table above)
- 🏗️ **Enterprise-Grade Architecture** with microservices design
- 🤖 **Advanced AI Integration** using LlamaIndex ReActAgent
- 🛡️ **Comprehensive Safety Controls** with 4-dimensional output verification
- 📊 **Full RAG Pipeline** with vector embeddings and semantic search
- 🐳 **Production-Ready Deployment** with Docker support
- 📝 **Extensive Documentation** including architecture diagrams and API specs

### Development Journey:

The project demonstrates mastery of:
- **Generative AI**: RAG implementation with LLM integration
- **Agentic AI**: Multi-step reasoning with ReActAgent (Plan → Retrieve → Reason → Respond)
- **Vector Databases**: ChromaDB for semantic search
- **Document Processing**: Multi-format ingestion and intelligent chunking
- **API Development**: FastAPI with async/await patterns
- **UI Development**: Streamlit for interactive web interface
- **DevOps**: Docker containerization and orchestration
- **Software Engineering**: Clean architecture, error handling, logging, and monitoring

---

**🎉 Congratulations! You now have a production-ready GenAI Document Assistant with multi-step reasoning, safety controls, and comprehensive logging.**

**🚀 Start uploading documents and asking questions!**
