"""Response models for the demo agent API."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class QueryResponse(BaseModel):
    """Response model for agent queries."""
    
    response: str = Field(
        ..., 
        description="Agent's response to the user query"
    )
    session_id: Optional[str] = Field(
        None, 
        description="Session identifier if provided in request"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp of the response"
    )
    confidence_score: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Confidence score of the response (0-1)"
    )
    sources: Optional[List[str]] = Field(
        None,
        description="Sources used to generate the response (if RAG is enabled)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "response": "To reset your password, please visit the login page and click 'Forgot Password'.",
                "session_id": "user-123-session",
                "timestamp": "2024-01-15T10:30:00Z",
                "confidence_score": 0.95,
                "sources": ["user_manual.pdf", "faq.md"]
            }
        }


class ErrorResponse(BaseModel):
    """Response model for API errors."""
    
    error: str = Field(
        ..., 
        description="Error message"
    )
    error_code: Optional[str] = Field(
        None,
        description="Specific error code for programmatic handling"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp of the error"
    )
    request_id: Optional[str] = Field(
        None,
        description="Request identifier for tracking"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Invalid query format",
                "error_code": "VALIDATION_ERROR",
                "timestamp": "2024-01-15T10:30:00Z",
                "request_id": "req-123-456"
            }
        }


class HealthResponse(BaseModel):
    """Response model for health checks."""
    
    status: str = Field(
        ..., 
        description="Overall health status"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp of the health check"
    )
    version: str = Field(
        "1.0.0",
        description="Application version"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00Z",
                "version": "1.0.0"
            }
        }


class DetailedHealthResponse(HealthResponse):
    """Response model for detailed health checks."""
    
    dependencies: Dict[str, Any] = Field(
        default_factory=dict,
        description="Health status of dependencies"
    )
    system_info: Dict[str, Any] = Field(
        default_factory=dict,
        description="System information"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00Z",
                "version": "1.0.0",
                "dependencies": {
                    "vertex_ai": "connected",
                    "rag_service": "available"
                },
                "system_info": {
                    "python_version": "3.11.0",
                    "platform": "linux"
                }
            }
        }