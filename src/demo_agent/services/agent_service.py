"""Agent service for handling AI interactions using Vertex AI."""

import logging
from typing import Optional

import vertexai
from vertexai.generative_models import (
    GenerationConfig,
    GenerativeModel,
    HarmBlockThreshold,
    HarmCategory,
    SafetySetting,
)

from src.demo_agent.config.settings import settings
from src.demo_agent.core.exceptions import AgentError
from src.demo_agent.services.rag_service import RAGService

logger = logging.getLogger(__name__)


class AgentService:
    """Service for managing AI agent interactions using Vertex AI SDK."""

    SYSTEM_PROMPT = """
    You are a helpful and knowledgeable customer service assistant for a software company.
    Your role is to assist customers by answering their questions about our software and services.
    
    Instructions:
    - Always be polite, helpful, and professional in your responses.
    - Use the provided context information to answer questions when available.
    - If you don't have enough information to answer a question, politely say so and suggest contacting support.
    - Keep your responses concise and easy to understand.
    - Respond in the same language as the user's question.
    - For simple greetings, respond with a friendly greeting without searching for additional information.
    - If asked about your creator or developer, mention this is a demo application.
    """

    def __init__(self, rag_service: RAGService):
        """Initialize the agent service.
        
        Args:
            rag_service: RAG service instance for document retrieval
        """
        self.rag_service = rag_service
        self._model: Optional[GenerativeModel] = None
        self._generation_config: Optional[GenerationConfig] = None
        self._safety_settings: Optional[list[SafetySetting]] = None
        self._initialize_vertexai()

    def _initialize_vertexai(self) -> None:
        """Initialize Vertex AI with project configuration."""
        try:
            vertexai.init(project=settings.GCP_PROJECT_ID, location=settings.GCP_REGION)
            logger.info("Vertex AI initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize Vertex AI: %s", e)
            raise AgentError(f"Failed to initialize Vertex AI: {e}") from e

    def _get_model(self) -> GenerativeModel:
        """Get or create the generative model instance.
        
        Returns:
            GenerativeModel instance
        """
        if self._model is None:
            try:
                self._model = GenerativeModel(
                    model_name=settings.model_name,
                    generation_config=self._get_generation_config(),
                    safety_settings=self._get_safety_settings(),
                    system_instruction=self.SYSTEM_PROMPT,
                )
                logger.info("Generative model initialized: %s", settings.model_name)
            except Exception as e:
                logger.error("Failed to initialize model: %s", e)
                raise AgentError(f"Failed to initialize model: {e}") from e
        
        return self._model

    def _get_generation_config(self) -> GenerationConfig:
        """Get or create the generation configuration.
        
        Returns:
            GenerationConfig instance
        """
        if self._generation_config is None:
            self._generation_config = GenerationConfig(
                max_output_tokens=settings.max_output_tokens,
                temperature=settings.temperature,
                top_p=settings.top_p,
            )
            logger.debug("Generation config created")
        
        return self._generation_config

    def _get_safety_settings(self) -> list[SafetySetting]:
        """Get or create safety settings for the model.
        
        Returns:
            List of SafetySetting instances
        """
        if self._safety_settings is None:
            self._safety_settings = [
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    threshold=HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                ),
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    threshold=HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                ),
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                    threshold=HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                ),
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_HARASSMENT,
                    threshold=HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                ),
            ]
            logger.debug("Safety settings created")
        
        return self._safety_settings

    def _is_simple_greeting(self, query: str) -> bool:
        """Check if the query is a simple greeting.
        
        Args:
            query: User query to check
            
        Returns:
            True if it's a simple greeting, False otherwise
        """
        greetings = [
            "hello", "hi", "hey", "good morning", "good afternoon", "good evening",
            "hola", "buenos días", "buenas tardes", "buenas noches",
            "saludo", "saludos"
        ]
        
        query_lower = query.lower().strip()
        return any(greeting in query_lower for greeting in greetings) and len(query_lower.split()) <= 3

    async def generate_response(self, query: str, session_id: Optional[str] = None) -> str:
        """Generate a response to the user query.
        
        Args:
            query: User query
            session_id: Optional session identifier
            
        Returns:
            Generated response text
            
        Raises:
            AgentError: If there's an error generating the response
        """
        try:
            logger.info("Processing query for session %s", session_id or "anonymous")
            
            # Check if it's a simple greeting
            if self._is_simple_greeting(query):
                return self._generate_simple_greeting_response(query)
            
            # Get context from RAG service
            context = await self.rag_service.get_context_for_query(query)
            
            # Prepare the prompt
            if context:
                prompt = f"""Context information:
{context}

User question: {query}

Please provide a helpful response based on the context above."""
            else:
                prompt = f"""User question: {query}

Please provide a helpful response. If you don't have specific information about this topic, politely let the user know and suggest they contact support for more detailed assistance."""
            
            # Generate response using the model
            model = self._get_model()
            response = model.generate_content(prompt)
            
            if not response.text:
                logger.warning("Empty response generated for query: %s", query)
                return "I apologize, but I'm having trouble generating a response right now. Please try again or contact support for assistance."
            
            logger.info("Response generated successfully")
            return response.text.strip()
            
        except Exception as e:
            logger.error("Error generating response: %s", e)
            raise AgentError(f"Failed to generate response: {e}") from e

    def _generate_simple_greeting_response(self, query: str) -> str:
        """Generate a simple greeting response.
        
        Args:
            query: The greeting query
            
        Returns:
            Appropriate greeting response
        """
        query_lower = query.lower()
        
        if any(spanish in query_lower for spanish in ["hola", "buenos", "buenas"]):
            return "¡Hola! Soy tu asistente virtual. ¿En qué puedo ayudarte hoy?"
        else:
            return "Hello! I'm your virtual assistant. How can I help you today?"

    def health_check(self) -> dict:
        """Check the health of the agent service.
        
        Returns:
            Dictionary with health status information
        """
        try:
            # Test model initialization
            model = self._get_model()
            
            status = {
                "status": "healthy",
                "model_name": settings.model_name,
                "project_id": settings.GCP_PROJECT_ID,
                "region": settings.GCP_REGION,
                "model_initialized": model is not None,
                "rag_service": self.rag_service.health_check()
            }
            
            return status
            
        except Exception as e:
            logger.error("Agent service health check failed: %s", e)
            return {
                "status": "unhealthy",
                "error": str(e),
                "rag_service": self.rag_service.health_check()
            }