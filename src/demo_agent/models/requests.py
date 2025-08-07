"""Request models for the demo agent API."""

from typing import Optional

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Request model for agent queries."""
    
    query: str = Field(
        ..., 
        min_length=1, 
        max_length=1000, 
        description="User query to be processed by the agent"
    )
    session_id: Optional[str] = Field(
        None, 
        description="Optional session identifier for conversation tracking"
    )
    context: Optional[str] = Field(
        None,
        max_length=2000,
        description="Optional additional context for the query"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query": "How can I reset my password?",
                "session_id": "user-123-session",
                "context": "User is having trouble logging in"
            }
        }


class HealthCheckRequest(BaseModel):
    """Request model for detailed health checks."""
    
    include_dependencies: bool = Field(
        False,
        description="Whether to include dependency health checks"
    )