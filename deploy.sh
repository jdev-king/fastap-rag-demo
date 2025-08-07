#!/bin/bash

# FastAPI Demo Deployment Script for Google Cloud Run
# This script builds and deploys the FastAPI demo application to Google Cloud Run

set -e  # Exit on any error

# Configuration
PROJECT_ID="your-gcp-project-id"  # Replace with your actual project ID
SERVICE_NAME="fastapi-rag-demo"
REGION="us-central1"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_requirements() {
    print_status "Checking requirements..."
    
    if ! command -v gcloud &> /dev/null; then
        print_error "gcloud CLI is not installed. Please install it first."
        exit 1
    fi
    
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install it first."
        exit 1
    fi
    
    print_success "All requirements are met."
}

# Set the Google Cloud project
set_project() {
    print_status "Setting Google Cloud project to ${PROJECT_ID}..."
    gcloud config set project "${PROJECT_ID}"
    print_success "Project set successfully."
}

# Enable required APIs
enable_apis() {
    print_status "Enabling required Google Cloud APIs..."
    gcloud services enable cloudbuild.googleapis.com
    gcloud services enable run.googleapis.com
    gcloud services enable aiplatform.googleapis.com
    print_success "APIs enabled successfully."
}

# Build the Docker image
build_image() {
    print_status "Building Docker image..."
    gcloud builds submit --tag "${IMAGE_NAME}" .
    print_success "Docker image built successfully."
}

# Deploy to Cloud Run
deploy_service() {
    print_status "Deploying to Cloud Run..."
    
    gcloud run deploy "${SERVICE_NAME}" \
        --image="${IMAGE_NAME}" \
        --platform=managed \
        --region="${REGION}" \
        --allow-unauthenticated \
        --port=8000 \
        --memory=1Gi \
        --cpu=1 \
        --min-instances=0 \
        --max-instances=10 \
        --timeout=300 \
        --concurrency=80 \
        --set-env-vars="DEMO_MODE=true,ENABLE_RAG=false" \
        --execution-environment=gen2
    
    print_success "Service deployed successfully."
}

# Get service URL
get_service_url() {
    print_status "Getting service URL..."
    SERVICE_URL=$(gcloud run services describe "${SERVICE_NAME}" --region="${REGION}" --format="value(status.url)")
    print_success "Service is available at: ${SERVICE_URL}"
    print_status "API documentation available at: ${SERVICE_URL}/docs"
}

# Main deployment function
main() {
    echo "======================================"
    echo "  FastAPI Demo Deployment Script"
    echo "======================================"
    echo ""
    
    # Check if PROJECT_ID is set
    if [ "${PROJECT_ID}" = "your-gcp-project-id" ]; then
        print_error "Please update the PROJECT_ID variable in this script with your actual Google Cloud Project ID."
        exit 1
    fi
    
    # Check if .env file exists
    if [ ! -f ".env" ]; then
        print_warning ".env file not found. Make sure to set environment variables in Cloud Run or create a .env file."
    fi
    
    check_requirements
    set_project
    enable_apis
    build_image
    deploy_service
    get_service_url
    
    echo ""
    print_success "Deployment completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Update your environment variables in the Cloud Run console if needed"
    echo "2. Test the API endpoints using the documentation at ${SERVICE_URL}/docs"
    echo "3. Monitor logs with: gcloud logs tail --service=${SERVICE_NAME}"
    echo ""
}

# Run main function
main "$@"