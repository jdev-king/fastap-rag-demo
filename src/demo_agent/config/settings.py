from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings configuration."""
    
    # Google Cloud Configuration
    GCP_PROJECT_ID: str = "your-gcp-project-id"
    GCP_REGION: str = "us-central1"
    RAG_CORPUS_ID: str = "your-rag-corpus-id"  # Optional for demo

    # Model Configuration
    model_name: str = "gemini-2.0-flash-001"
    max_output_tokens: int = 8192
    temperature: float = 1.0
    top_p: float = 0.95

    # CORS Configuration
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:4200",
        "http://localhost:8080",
        "https://your-frontend-domain.com",
    ]

    # Demo Configuration
    demo_mode: bool = True
    enable_rag: bool = False  # Set to True if you have RAG corpus configured
    
    # Logging Configuration
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()