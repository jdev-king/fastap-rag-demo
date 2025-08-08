# FastAPI Customer Service Agent Demo

This is a demo project showcasing a FastAPI-based customer service agent using Google Cloud Vertex AI and RAG (Retrieval-Augmented Generation) capabilities.

<img width="100%" src="https://miro.medium.com/v2/resize:fit:720/format:webp/1*e5Pubsohcopriv355ozJXQ.png">

## Features

- **FastAPI Framework**: Modern, fast web framework for building APIs
- **Google Cloud Vertex AI Integration**: AI-powered responses using Gemini models
- **RAG Implementation**: Retrieval-Augmented Generation for context-aware responses
- **Modular Architecture**: Clean separation of concerns with services, models, and routes
- **CORS Support**: Cross-origin resource sharing configuration
- **Health Checks**: Built-in health monitoring endpoints
- **Environment Configuration**: Flexible configuration management

## Project Structure

```
fastapi-rag-demo/
├── src/
│   └── demo_agent/
│       ├── api/
│       │   └── routes/
│       │       ├── agent.py      # Agent endpoints
│       │       └── health.py     # Health check endpoints
│       ├── config/
│       │   └── settings.py       # Configuration management
│       ├── core/
│       │   ├── dependencies.py   # Dependency injection
│       │   └── exceptions.py     # Custom exceptions
│       ├── models/
│       │   ├── requests.py       # Request models
│       │   └── responses.py      # Response models
│       └── services/
│           ├── agent_service.py  # AI agent logic
│           └── rag_service.py    # RAG implementation
├── main.py                       # Application entry point
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
└── Dockerfile                    # Container configuration
```

## Setup

### Prerequisites

- Python 3.10+
- Google Cloud Project with Vertex AI enabled
- Google Cloud credentials configured

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd fastapi-rag-demo
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your Google Cloud configuration
```

5. Run the application:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Agent Endpoints
- `POST /api/v1/agent/query` - Send a query to the AI agent

### Health Endpoints
- `GET /api/v1/health` - Basic health check
- `GET /api/v1/health/detailed` - Detailed health information

## Configuration

The application uses environment variables for configuration. See `.env.example` for required variables:

- `GCP_PROJECT_ID`: Your Google Cloud Project ID
- `GCP_REGION`: Google Cloud region (e.g., us-central1)
- `RAG_CORPUS_ID`: Vertex AI Search corpus ID (optional for demo)

## Docker Deployment

Build and run with Docker:

```bash
docker build -t fastapi-rag-demo .
docker run -p 8000:8000 --env-file .env fastapi-rag-demo
```

## Google Cloud Run Deployment

Deploy to Google Cloud Run:

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/fastapi-rag-demo

# Deploy to Cloud Run
gcloud run deploy fastapi-rag-demo \
  --image gcr.io/YOUR_PROJECT_ID/fastapi-rag-demo \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## Development

### Code Style

This project follows Python best practices:
- Type hints throughout the codebase
- Pydantic models for data validation
- Structured logging
- Error handling with custom exceptions
- Dependency injection pattern

### Testing

Run tests with:
```bash
pytest
```

## License

This is a demo project for educational purposes.

## Contributing

This is a demo project. Feel free to fork and modify for your own learning purposes.