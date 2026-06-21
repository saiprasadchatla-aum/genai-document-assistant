"""
GenAI Document Assistant - FastAPI Backend Entrypoint
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="GenAI Document Assistant API",
    description="Agentic AI-powered document question-answering system",
    version="1.0.0"
)

# CORS middleware to allow Streamlit frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
