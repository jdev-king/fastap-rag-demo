"""Health check API routes for the demo application."""

import logging
import platform
import sys
from datetime import datetime

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from src.demo_agent.core.dependencies import get_agent_service
from src.demo_agent.models.responses import DetailedHealthResponse, HealthResponse
from src.demo_agent.services.agent_service import AgentService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


@router.get(
    "/",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Basic health check",
    description="Perform a basic health check of the application.",
)
async def health_check() -> HealthResponse:
    """Perform a basic health check.
    
    Returns:
        HealthResponse indicating the application status
    """
    try:
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            version="1.0.0"
        )
    except Exception as e:
        logger.error("Health check failed: %s", e)
        return HealthResponse(
            status="unhealthy",
            timestamp=datetime.now(),
            version="1.0.0"
        )


@router.get(
    "/detailed",
    response_model=DetailedHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Detailed health check",
    description="Perform a detailed health check including dependencies and system information.",
)
async def detailed_health_check(
    agent_service: AgentService = Depends(get_agent_service)
) -> DetailedHealthResponse:
    """Perform a detailed health check including dependencies.
    
    Args:
        agent_service: Injected agent service instance
        
    Returns:
        DetailedHealthResponse with comprehensive health information
    """
    try:
        # Get agent service health
        agent_health = agent_service.health_check()
        
        # Determine overall status
        overall_status = "healthy"
        if agent_health.get("status") != "healthy":
            overall_status = "degraded"
        
        # Collect system information
        system_info = {
            "python_version": sys.version,
            "platform": platform.platform(),
            "architecture": platform.architecture()[0],
            "processor": platform.processor() or "unknown",
            "hostname": platform.node()
        }
        
        # Collect dependency information
        dependencies = {
            "agent_service": agent_health,
            "python_runtime": {
                "status": "healthy",
                "version": sys.version_info[:3]
            }
        }
        
        return DetailedHealthResponse(
            status=overall_status,
            timestamp=datetime.now(),
            version="1.0.0",
            dependencies=dependencies,
            system_info=system_info
        )
        
    except Exception as e:
        logger.error("Detailed health check failed: %s", e)
        return DetailedHealthResponse(
            status="unhealthy",
            timestamp=datetime.now(),
            version="1.0.0",
            dependencies={"error": str(e)},
            system_info={"error": "Failed to collect system info"}
        )


@router.get(
    "/liveness",
    status_code=status.HTTP_200_OK,
    summary="Liveness probe",
    description="Kubernetes liveness probe endpoint.",
)
async def liveness_probe() -> JSONResponse:
    """Liveness probe for Kubernetes.
    
    Returns:
        Simple JSON response indicating the application is alive
    """
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"status": "alive", "timestamp": datetime.now().isoformat()}
    )


@router.get(
    "/readiness",
    status_code=status.HTTP_200_OK,
    summary="Readiness probe",
    description="Kubernetes readiness probe endpoint.",
)
async def readiness_probe(
    agent_service: AgentService = Depends(get_agent_service)
) -> JSONResponse:
    """Readiness probe for Kubernetes.
    
    Args:
        agent_service: Injected agent service instance
        
    Returns:
        JSON response indicating if the application is ready to serve requests
    """
    try:
        # Check if critical services are ready
        agent_health = agent_service.health_check()
        
        if agent_health.get("status") == "healthy":
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status": "ready", 
                    "timestamp": datetime.now().isoformat()
                }
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={
                    "status": "not_ready",
                    "reason": "Agent service not healthy",
                    "timestamp": datetime.now().isoformat()
                }
            )
            
    except Exception as e:
        logger.error("Readiness probe failed: %s", e)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "reason": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )


@router.get(
    "/startup",
    status_code=status.HTTP_200_OK,
    summary="Startup probe",
    description="Kubernetes startup probe endpoint.",
)
async def startup_probe() -> JSONResponse:
    """Startup probe for Kubernetes.
    
    Returns:
        JSON response indicating the application has started successfully
    """
    try:
        # Perform basic startup checks
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": "started",
                "timestamp": datetime.now().isoformat(),
                "message": "Application started successfully"
            }
        )
        
    except Exception as e:
        logger.error("Startup probe failed: %s", e)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "starting",
                "reason": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )