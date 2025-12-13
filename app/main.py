"""
FastAPI application entry point.
Sets up the application, database, and routes.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import engine, Base
from app.routers import users, files
from app.s3 import ensure_bucket_exists, list_bucket_objects
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    Creates database tables and ensures S3 bucket exists on startup.
    """
    # Startup
    logger.info("Starting up application...")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")
    
    # Ensure S3 bucket exists
    try:
        ensure_bucket_exists()
        logger.info("S3 bucket verified/created")
    except Exception as e:
        logger.error(f"Failed to ensure S3 bucket exists: {e}")
        # Don't raise - allow app to start even if S3 is not ready
        # In production, you might want to fail fast
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")


# Create FastAPI app
app = FastAPI(
    title="Cloud Storage API",
    description="Private cloud storage system with file sharing and secure downloads",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router)
app.include_router(files.router)

# Serve static files (frontend)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    # Mount static files directory to serve CSS, JS, etc.
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/app")
    async def serve_frontend():
        """Serve the frontend application."""
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return {"message": "Frontend not found"}
    
    # Serve frontend static files (CSS, JS) with correct paths
    @app.get("/style.css")
    async def serve_css():
        """Serve CSS file."""
        css_path = os.path.join(frontend_path, "style.css")
        if os.path.exists(css_path):
            return FileResponse(css_path, media_type="text/css")
        return {"message": "CSS not found"}
    
    @app.get("/app.js")
    async def serve_js():
        """Serve JavaScript file."""
        js_path = os.path.join(frontend_path, "app.js")
        if os.path.exists(js_path):
            return FileResponse(js_path, media_type="application/javascript")
        return {"message": "JS not found"}


@app.get("/")
async def root():
    """
    Root endpoint.
    """
    return {
        "message": "Cloud Storage API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy"}



@app.get("/debug/s3-keys")
def debug_s3_keys():
    keys = list_bucket_objects()
    return {"keys": keys}