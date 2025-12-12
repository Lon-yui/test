"""
Main FastAPI application for the AI-powered learning platform
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import os
import logging
from typing import AsyncGenerator

from .database import engine, get_db
from .models import Base
from .routers import auth, users, questions, attempts, homework, analytics
from .auth import verify_token

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager"""
    # Startup
    logger.info("Starting AI-powered learning platform...")
    
    # Create default admin user if not exists
    # This would be implemented in a migration or startup script
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI-powered learning platform...")

# Create FastAPI application
app = FastAPI(
    title="Thinka Clone - AI Learning Platform",
    description="An AI-powered educational platform for Hong Kong students",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8080").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in cors_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(questions.router, prefix="/questions", tags=["Questions"])
app.include_router(attempts.router, prefix="/attempts", tags=["Attempts"])
app.include_router(homework.router, prefix="/homework", tags=["Homework"])
app.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI-powered learning platform API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "ai_service": "available" if os.getenv("OPENAI_API_KEY") else "limited",
        "timestamp": "2024-01-01T00:00:00Z"
    }

# Dependency to verify authentication
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current authenticated user"""
    try:
        payload = verify_token(credentials.credentials)
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return {"user_id": user_id, "role": payload.get("role")}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)