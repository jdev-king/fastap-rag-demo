import logging

import vertexai
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.demo_agent.api.routes import agent, health
from src.demo_agent.config.settings import settings
from src.demo_agent.core.exceptions import ConfigurationError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Application factory."""
    # Validate configuration
    if not all([settings.GCP_PROJECT_ID, settings.GCP_REGION]):
        raise ConfigurationError(
            "Missing required environment variables: GCP_PROJECT_ID, GCP_REGION"
        )

    # Initialize Vertex AI
    vertexai.init(project=settings.GCP_PROJECT_ID, location=settings.GCP_REGION)

    # Create FastAPI app
    app = FastAPI(
        title="FastAPI Customer Service Agent Demo",
        description="AI-powered customer service agent demo using RAG and Vertex AI",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(agent.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )