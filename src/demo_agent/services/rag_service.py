"""RAG (Retrieval-Augmented Generation) service for the demo agent."""

import logging
from typing import List, Optional

from src.demo_agent.config.settings import settings
from src.demo_agent.core.exceptions import RAGError

logger = logging.getLogger(__name__)


class RAGService:
    """Service for handling RAG operations."""

    def __init__(self):
        """Initialize RAG service."""
        self.corpus_id = settings.RAG_CORPUS_ID
        self.project_id = settings.GCP_PROJECT_ID
        self.region = settings.GCP_REGION
        self.enabled = settings.enable_rag
        
        if self.enabled:
            logger.info("RAG service initialized with corpus ID: %s", self.corpus_id)
        else:
            logger.info("RAG service initialized in demo mode (disabled)")

    async def search_documents(self, query: str, max_results: int = 5) -> List[str]:
        """Search for relevant documents based on the query.
        
        Args:
            query: The search query
            max_results: Maximum number of results to return
            
        Returns:
            List of relevant document excerpts
            
        Raises:
            RAGError: If there's an error during search
        """
        if not self.enabled:
            logger.info("RAG is disabled, returning demo context")
            return self._get_demo_context(query)
            
        try:
            # In a real implementation, this would use Vertex AI Search
            # For demo purposes, we'll return mock results
            logger.info("Searching documents for query: %s", query)
            
            # Mock search results based on query keywords
            mock_results = self._generate_mock_results(query, max_results)
            
            logger.info("Found %d relevant documents", len(mock_results))
            return mock_results
            
        except Exception as e:
            logger.error("Error searching documents: %s", e)
            raise RAGError(f"Failed to search documents: {e}") from e

    def _get_demo_context(self, query: str) -> List[str]:
        """Get demo context based on query keywords.
        
        Args:
            query: The search query
            
        Returns:
            List of demo context strings
        """
        query_lower = query.lower()
        
        # Demo knowledge base
        demo_contexts = {
            "password": [
                "To reset your password, go to the login page and click 'Forgot Password'.",
                "Passwords must be at least 8 characters long and contain uppercase, lowercase, and numbers."
            ],
            "login": [
                "If you're having trouble logging in, check your username and password.",
                "Make sure your account is not locked due to multiple failed attempts."
            ],
            "account": [
                "You can manage your account settings in the user profile section.",
                "Account information can be updated through the settings menu."
            ],
            "support": [
                "For technical support, please contact our help desk.",
                "Support is available Monday through Friday, 9 AM to 5 PM."
            ],
            "billing": [
                "Billing information can be found in your account dashboard.",
                "Payment methods can be updated in the billing section."
            ]
        }
        
        # Find relevant contexts based on keywords
        relevant_contexts = []
        for keyword, contexts in demo_contexts.items():
            if keyword in query_lower:
                relevant_contexts.extend(contexts)
        
        # If no specific contexts found, return general help
        if not relevant_contexts:
            relevant_contexts = [
                "I'm here to help you with your questions.",
                "Please provide more specific details about what you need assistance with."
            ]
        
        return relevant_contexts[:5]  # Limit to 5 results

    def _generate_mock_results(self, query: str, max_results: int) -> List[str]:
        """Generate mock search results for demo purposes.
        
        Args:
            query: The search query
            max_results: Maximum number of results
            
        Returns:
            List of mock document excerpts
        """
        # This would be replaced with actual Vertex AI Search implementation
        mock_results = [
            f"Document excerpt related to: {query}",
            f"Additional information about: {query}",
            f"Best practices for: {query}",
            f"Troubleshooting guide for: {query}",
            f"FAQ entry about: {query}"
        ]
        
        return mock_results[:max_results]

    async def get_context_for_query(self, query: str) -> Optional[str]:
        """Get formatted context for a query.
        
        Args:
            query: The user query
            
        Returns:
            Formatted context string or None if no context found
        """
        try:
            documents = await self.search_documents(query)
            
            if not documents:
                return None
                
            # Format context for the AI model
            context = "\n\n".join([
                f"Context {i+1}: {doc}" 
                for i, doc in enumerate(documents)
            ])
            
            return context
            
        except RAGError:
            logger.warning("Failed to get context for query: %s", query)
            return None

    def health_check(self) -> dict:
        """Check the health of the RAG service.
        
        Returns:
            Dictionary with health status information
        """
        try:
            status = {
                "status": "healthy" if self.enabled else "disabled",
                "enabled": self.enabled,
                "corpus_id": self.corpus_id if self.enabled else "N/A",
                "project_id": self.project_id,
                "region": self.region
            }
            
            if self.enabled:
                # In a real implementation, you might test the connection here
                status["connection"] = "mock_connected"
            
            return status
            
        except Exception as e:
            logger.error("RAG service health check failed: %s", e)
            return {
                "status": "unhealthy",
                "error": str(e)
            }