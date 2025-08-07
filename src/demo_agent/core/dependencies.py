"""Dependency injection for the demo agent application."""

from functools import lru_cache

from src.demo_agent.services.agent_service import AgentService
from src.demo_agent.services.rag_service import RAGService


@lru_cache()
def get_rag_service() -> RAGService:
    """Get RAG service instance."""
    return RAGService()


@lru_cache()
def get_agent_service() -> AgentService:
    """Get agent service instance."""
    rag_service = get_rag_service()
    return AgentService(rag_service=rag_service)