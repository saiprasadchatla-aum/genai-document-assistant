"""
GenAI Document Assistant - FastAPI Backend Entrypoint
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.utils.logging_config import LoggerConfig

# Initialize centralized logging (Task 9)
LoggerConfig.setup(log_dir="logs", log_level="INFO")
logger = LoggerConfig.get_logger(__name__)

app = FastAPI(
    title="GenAI Document Assistant API",
    description="Agentic AI-powered document question-answering system with safety controls",
    version="1.0.0"
)

logger.info("Initializing GenAI Document Assistant API")

# CORS middleware to allow Streamlit frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["documents"])


@app.get("/health-check")
async def health_check():
    """
    Health check endpoint to verify API is running
    """
    return {
        "status": "ok",
        "message": "GenAI Document Assistant API is running"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
