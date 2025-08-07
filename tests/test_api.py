"""Test cases for the FastAPI demo application."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from main import app

# Create test client
client = TestClient(app)


class TestHealthEndpoints:
    """Test cases for health check endpoints."""

    def test_basic_health_check(self):
        """Test basic health check endpoint."""
        response = client.get("/api/v1/health/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert data["version"] == "1.0.0"

    def test_liveness_probe(self):
        """Test liveness probe endpoint."""
        response = client.get("/api/v1/health/liveness")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "alive"
        assert "timestamp" in data

    def test_startup_probe(self):
        """Test startup probe endpoint."""
        response = client.get("/api/v1/health/startup")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "started"
        assert "timestamp" in data


class TestAgentEndpoints:
    """Test cases for agent endpoints."""

    def test_agent_info(self):
        """Test agent info endpoint."""
        response = client.get("/api/v1/agent/info")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Demo Customer Service Agent"
        assert data["version"] == "1.0.0"
        assert "capabilities" in data
        assert "supported_languages" in data

    @patch('src.demo_agent.services.agent_service.AgentService.generate_response')
    async def test_query_agent_success(self, mock_generate_response):
        """Test successful agent query."""
        # Mock the agent service response
        mock_generate_response.return_value = "This is a test response"
        
        query_data = {
            "query": "How can I reset my password?",
            "session_id": "test-session-123"
        }
        
        response = client.post("/api/v1/agent/query", json=query_data)
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert data["session_id"] == "test-session-123"
        assert "timestamp" in data

    def test_query_agent_empty_query(self):
        """Test agent query with empty query."""
        query_data = {
            "query": "",
            "session_id": "test-session-123"
        }
        
        response = client.post("/api/v1/agent/query", json=query_data)
        assert response.status_code == 422  # Validation error

    def test_query_agent_missing_query(self):
        """Test agent query with missing query field."""
        query_data = {
            "session_id": "test-session-123"
        }
        
        response = client.post("/api/v1/agent/query", json=query_data)
        assert response.status_code == 422  # Validation error

    def test_query_agent_long_query(self):
        """Test agent query with very long query."""
        query_data = {
            "query": "x" * 1001,  # Exceeds max length of 1000
            "session_id": "test-session-123"
        }
        
        response = client.post("/api/v1/agent/query", json=query_data)
        assert response.status_code == 422  # Validation error


class TestAPIDocumentation:
    """Test cases for API documentation endpoints."""

    def test_openapi_schema(self):
        """Test OpenAPI schema endpoint."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert data["info"]["title"] == "FastAPI Customer Service Agent Demo"

    def test_docs_endpoint(self):
        """Test Swagger UI documentation endpoint."""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_redoc_endpoint(self):
        """Test ReDoc documentation endpoint."""
        response = client.get("/redoc")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]


class TestCORS:
    """Test cases for CORS configuration."""

    def test_cors_preflight(self):
        """Test CORS preflight request."""
        response = client.options(
            "/api/v1/agent/query",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
        )
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers


@pytest.fixture
def mock_agent_service():
    """Mock agent service for testing."""
    with patch('src.demo_agent.core.dependencies.get_agent_service') as mock:
        mock_service = AsyncMock()
        mock_service.generate_response.return_value = "Mocked response"
        mock_service.health_check.return_value = {"status": "healthy"}
        mock.return_value = mock_service
        yield mock_service


@pytest.fixture
def mock_rag_service():
    """Mock RAG service for testing."""
    with patch('src.demo_agent.core.dependencies.get_rag_service') as mock:
        mock_service = AsyncMock()
        mock_service.search_documents.return_value = ["Mock document 1", "Mock document 2"]
        mock_service.get_context_for_query.return_value = "Mock context"
        mock_service.health_check.return_value = {"status": "healthy"}
        mock.return_value = mock_service
        yield mock_service


if __name__ == "__main__":
    pytest.main([__file__])