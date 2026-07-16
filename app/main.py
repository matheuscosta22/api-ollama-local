from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.models import ChatRequest, ChatResponse, HealthResponse
from app.services.llm_service import OllamaService
from app.utils.logging_config import setup_logging, get_logger, set_request_id
from app.config import settings

ollama_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global ollama_service
    
    setup_logging(settings.log_level)
    
    logger = get_logger(__name__)
    logger.info("Starting API application")
    
    ollama_service = OllamaService()
    
    health = await ollama_service.check_health()
    if health["status"] == "connected":
        logger.info("Successfully connected to Ollama", extra=health)
    else:
        logger.warning("Could not connect to Ollama on startup", extra=health)
    
    yield
    
    logger.info("Shutting down API application")


app = FastAPI(
    title="API LLM",
    description="API FastAPI com LLM Llama 3.1 8B via Ollama",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = get_logger(__name__)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    request_id = set_request_id()
    
    logger.info(
        f"Request started",
        extra={
            "method": request.method,
            "path": request.url.path,
            "client": request.client.host if request.client else None
        }
    )
    
    try:
        response = await call_next(request)
        
        logger.info(
            f"Request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code
            }
        )
        
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as e:
        logger.error(
            f"Request failed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "error": str(e)
            }
        )
        raise


@app.get("/health", response_model=HealthResponse)
async def health_check():
    try:
        health = await ollama_service.check_health()
        
        if health["status"] == "disconnected":
            return HealthResponse(
                status="unhealthy",
                ollama_status="disconnected",
                model=ollama_service.model
            )
        
        if not health.get("model_available", False):
            return HealthResponse(
                status="degraded",
                ollama_status="connected",
                model=f"{ollama_service.model} (not available)"
            )
        
        return HealthResponse(
            status="healthy",
            ollama_status="connected",
            model=ollama_service.model
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unavailable")


@app.post("/predict", response_model=ChatResponse)
async def predict(request: ChatRequest):
    try:
        if not request.messages:
            raise HTTPException(status_code=400, detail="Messages list cannot be empty")
        
        logger.info(
            "Processing prediction request",
            extra={
                "num_messages": len(request.messages),
                "temperature": request.temperature,
                "max_tokens": request.max_tokens
            }
        )
        
        result = await ollama_service.chat(
            messages=request.messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        return ChatResponse(
            message=result["message"],
            model=result["model"],
            tokens_used=result.get("tokens_used")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    return {
        "message": "API LLM - FastAPI + Ollama",
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "docs": "/docs"
        }
    }
