"""
FastAPI Main Application
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.llm.ollama_client import ollama_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown"""
    # Startup
    print("🚀 Starting Course Automation Platform...")

    auto_create_schema = os.getenv("AUTO_CREATE_SCHEMA", "true").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }

    if auto_create_schema:
        Base.metadata.create_all(bind=engine)
        print("✅ Database initialized (AUTO_CREATE_SCHEMA enabled)")
    else:
        print("ℹ️  AUTO_CREATE_SCHEMA disabled; expecting Alembic-managed schema")
    
    # Check Ollama connection
    is_healthy = await ollama_client.check_health()
    if is_healthy:
        models = await ollama_client.list_models()
        print(f"✅ Ollama connected - Available models: {', '.join(models)}")
    else:
        print("⚠️  Ollama not available - LLM features will not work")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down...")
    await ollama_client.close()


# Create FastAPI app
app = FastAPI(
    title="Course Automation Platform API",
    description="AI-powered course creation and automation platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for Angular frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://localhost:4300"],  # Angular ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import API routers
from app.api import courses, lessons, assessments, export
from app.api import analytics, adaptive, mindmaps, mentor_scripts, localization, blooms

# Include API routers
app.include_router(courses.router, prefix="/api")
app.include_router(lessons.router, prefix="/api")
app.include_router(assessments.router, prefix="/api")
app.include_router(export.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(adaptive.router, prefix="/api")
app.include_router(mindmaps.router, prefix="/api")
app.include_router(mentor_scripts.router, prefix="/api")
app.include_router(localization.router, prefix="/api")
app.include_router(blooms.router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Course Automation Platform API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    ollama_status = await ollama_client.check_health()
    
    return {
        "status": "healthy",
        "database": "connected",
        "ollama": "connected" if ollama_status else "disconnected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
