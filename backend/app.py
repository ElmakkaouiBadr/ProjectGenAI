from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from financial_advisor_service import query_engine
import logging
import logging.config
import uuid
import os
from datetime import datetime
from typing import Optional, List
from pathlib import Path

# Configure structured logging
try:
    logging.config.fileConfig('logging.conf', disable_existing_loggers=False)
except:
    logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(
    title="Financial Advisor API", 
    version="1.0",
    description="AI-powered financial advisor using RAG from PDF documents",
    docs_url="/docs" if os.getenv("ENABLE_DOCS", "true").lower() == "true" else None
)

cors_origins = os.getenv("CORS_ORIGINS", '["*"]')
if isinstance(cors_origins, str):
    import json
    try:
        cors_origins = json.loads(cors_origins)
    except:
        cors_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    allow_credentials=True,
)

class ChatResponse(BaseModel):
    message: str
    sources: List[str] = []
    message_id: str
    timestamp: str
    status: str = "delivered"
    session_id: Optional[str] = None

class UploadResponse(BaseModel):
    message: str
    filename: str
    size: int
    file_id: str

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    query_engine_status: str

def get_max_file_size():
    return int(os.getenv("MAX_FILE_SIZE", "52428800"))  # 50MB for PDFs

def get_allowed_file_types():
    return os.getenv("ALLOWED_FILE_TYPES", "application/pdf").split(",")

@app.post("/chat", response_model=ChatResponse)
async def chat(
    query: str = Form(...),
    session_id: Optional[str] = Form(None)
):
    try:
        if not query:
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        session_id = session_id or str(uuid.uuid4())
        message_id = str(uuid.uuid4())
        logging.info(f"Processing financial query: {message_id[:8]}... Session: {session_id[:8]}")

        if query_engine is None:
            raise HTTPException(status_code=503, detail="Financial advisor service not available")

        response_text, sources = query_engine.process_query(query, session_id)

        return ChatResponse(
            message=response_text,
            sources=sources,
            message_id=message_id,
            timestamp=datetime.now().isoformat(),
            status="delivered",
            session_id=session_id
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {str(e)}", exc_info=True)
        return ChatResponse(
            message="I apologize, but I encountered an error processing your request.",
            sources=[],
            message_id=message_id,
            timestamp=datetime.now().isoformat(),
            status="error",
            session_id=session_id
        )

@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        if file.size and file.size > get_max_file_size():
            raise HTTPException(status_code=413, detail="File too large (max 50MB)")
        
        content = await file.read()
        file_id = str(uuid.uuid4())

        upload_dir = Path("finance_files")
        upload_dir.mkdir(exist_ok=True)

        file_path = upload_dir / f"{file_id}_{file.filename}"
        with open(file_path, "wb") as f:
            f.write(content)

        logger.info(f"PDF uploaded: {file.filename} -> {file_path}")
        
        # Reload the index with new document
        if query_engine:
            query_engine.reload_documents()
            logger.info("Document index reloaded with new PDF")

        return UploadResponse(
            message=f"PDF '{file.filename}' uploaded and processed successfully",
            filename=file.filename,
            size=len(content),
            file_id=file_id
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="File upload failed")

@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0",
        query_engine_status="initialized" if query_engine else "unavailable"
    )

@app.get("/")
async def root():
    return {
        "name": "Financial Advisor API",
        "version": "1.0",
        "status": "running",
        "description": "AI-powered financial advisor using your uploaded PDF documents",
        "docs": "/docs" if os.getenv("ENABLE_DOCS", "true").lower() == "true" else "disabled",
        "endpoints": {
            "chat": "/chat - Ask financial questions",
            "upload": "/upload - Upload PDF documents",
            "health": "/health - Check system health"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", "8000")),
        reload=True,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
