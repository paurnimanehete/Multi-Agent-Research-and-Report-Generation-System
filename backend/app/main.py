from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import research, chat
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.redis import redis_client
from contextlib import asynccontextmanager
from loguru import logger
from langchain.globals import set_llm_cache
from langchain.cache import InMemoryCache

from app.db.database import create_db_and_tables

from app.services.health_service import health_service

# Initialize LangChain cache to prevent duplicate LLM calls and save quota
set_llm_cache(InMemoryCache())

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    create_db_and_tables()
    await redis_client.connect()
    
    # Validate Configuration
    warnings = settings.validate_keys()
    for warning in warnings:
        logger.warning(warning)
        
    # Initial Health Check
    health = await health_service.get_system_health()
    if health["status"] == "healthy":
        logger.info("All systems healthy")
    else:
        logger.warning(f"System state: {health['status']} - {health['services']}")
        
    logger.info("Application startup complete")
    yield
    # Shutdown logic
    await redis_client.disconnect()
    logger.info("Application shutdown complete")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_logging()

app.include_router(research.router, prefix=f"{settings.API_V1_STR}", tags=["research"])
app.include_router(chat.router, prefix=f"{settings.API_V1_STR}/chat", tags=["chat"])

@app.get("/")
async def root():
    # Force uvicorn reload to pick up saved .env API keys
    return {"message": "Welcome to the Multi-Agent Research System API"}

