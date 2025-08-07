"""Agent API routes for the demo application."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse

from src.demo_agent.core.dependencies import get_agent_service
from src.demo_agent.core.exceptions import AgentError, ValidationError
from src.demo_agent.models.requests import QueryRequest
from src.demo_agent.models.responses import ErrorResponse, QueryResponse
from src.demo_agent.services.agent_service import AgentService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/agent", tags=["agent"])


@router.post(
    "/query",
    response_model=QueryResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        422: {"model": ErrorResponse, "description": "Validation Error"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"},
    },
    summary="Process user query",
    description="Send a query to the AI agent and receive a response based on available knowledge.",
)
async def query_agent(
    request: QueryRequest, 
    agent_service: AgentService = Depends(get_agent_service)
) -> QueryResponse:
    """Process a user query through the AI agent.
    
    Args:
        request: The query request containing user input
        agent_service: Injected agent service instance
        
    Returns:
        QueryResponse with the agent's response
        
    Raises:
        HTTPException: For various error conditions
    """
    try:
        logger.info(
            "Processing query request for session: %s", 
            request.session_id or "anonymous"
        )
        
        # Validate query content
        if not request.query.strip():
            raise ValidationError("Query cannot be empty")
        
        # Generate response using the agent service
        response_text = await agent_service.generate_response(
            query=request.query,
            session_id=request.session_id
        )
        
        # Create response object
        response = QueryResponse(
            response=response_text,
            session_id=request.session_id,
            confidence_score=0.85,  # Mock confidence score for demo
            sources=["demo_knowledge_base"] if response_text else None
        )
        
        logger.info("Query processed successfully")
        return response
        
    except ValidationError as e:
        logger.warning("Validation error: %s", e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        ) from e
        
    except AgentError as e:
        logger.error("Agent error: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process your request. Please try again later."
        ) from e
        
    except Exception as e:
        logger.error("Unexpected error processing query: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred. Please try again later."
        ) from e


@router.get(
    "/status",
    summary="Get agent status",
    description="Check the current status and health of the AI agent service.",
)
async def get_agent_status(
    agent_service: AgentService = Depends(get_agent_service)
) -> JSONResponse:
    """Get the current status of the agent service.
    
    Args:
        agent_service: Injected agent service instance
        
    Returns:
        JSON response with agent status information
    """
    try:
        status_info = agent_service.health_check()
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "agent_status": status_info,
                "message": "Agent service is operational"
            }
        )
        
    except Exception as e:
        logger.error("Error checking agent status: %s", e)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Failed to check agent status",
                "detail": str(e)
            }
        )


@router.get(
    "/info",
    summary="Get agent information",
    description="Get information about the AI agent capabilities and configuration.",
)
async def get_agent_info() -> JSONResponse:
    """Get information about the AI agent.
    
    Returns:
        JSON response with agent information
    """
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "name": "Demo Customer Service Agent",
            "version": "1.0.0",
            "description": "AI-powered customer service agent demo using Vertex AI and RAG",
            "capabilities": [
                "Natural language understanding",
                "Context-aware responses",
                "Multi-language support",
                "Knowledge base integration"
            ],
            "supported_languages": ["English", "Spanish"],
            "model_info": {
                "provider": "Google Vertex AI",
                "model": "Gemini 2.0 Flash"
            }
        }
    )