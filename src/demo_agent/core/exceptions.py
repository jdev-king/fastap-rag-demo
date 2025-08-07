"""Custom exceptions for the demo agent application."""


class DemoAgentError(Exception):
    """Base exception for demo agent errors."""
    pass


class ConfigurationError(DemoAgentError):
    """Raised when there's a configuration error."""
    pass


class AgentError(DemoAgentError):
    """Raised when there's an error in agent processing."""
    pass


class RAGError(DemoAgentError):
    """Raised when there's an error in RAG processing."""
    pass


class ModelError(DemoAgentError):
    """Raised when there's an error with the AI model."""
    pass


class ValidationError(DemoAgentError):
    """Raised when there's a validation error."""
    pass