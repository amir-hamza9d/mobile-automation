#!/bin/bash

# AI Mobile Automation Framework Deployment Script
# This script handles deployment to various environments

set -e  # Exit on any error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DEFAULT_ENV="development"
DEFAULT_VERSION="latest"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Help function
show_help() {
    cat << EOF
AI Mobile Automation Framework Deployment Script

Usage: $0 [OPTIONS] COMMAND

Commands:
    local       Deploy locally using Docker Compose
    docker      Build and run Docker container
    k8s         Deploy to Kubernetes cluster
    aws         Deploy to AWS ECS
    gcp         Deploy to Google Cloud Run
    azure       Deploy to Azure Container Instances
    test        Run deployment tests
    clean       Clean up deployment artifacts

Options:
    -e, --env ENV           Environment (development, staging, production) [default: development]
    -v, --version VERSION   Version tag [default: latest]
    -c, --config CONFIG     Configuration file path
    -h, --help             Show this help message

Examples:
    $0 local                           # Deploy locally
    $0 docker -v 1.0.0                # Build Docker image with version 1.0.0
    $0 k8s -e production               # Deploy to Kubernetes production
    $0 aws -e staging -v 1.2.3        # Deploy to AWS staging with version 1.2.3

EOF
}

# Parse command line arguments
parse_args() {
    ENVIRONMENT="$DEFAULT_ENV"
    VERSION="$DEFAULT_VERSION"
    CONFIG_FILE=""
    COMMAND=""

    while [[ $# -gt 0 ]]; do
        case $1 in
            -e|--env)
                ENVIRONMENT="$2"
                shift 2
                ;;
            -v|--version)
                VERSION="$2"
                shift 2
                ;;
            -c|--config)
                CONFIG_FILE="$2"
                shift 2
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            local|docker|k8s|aws|gcp|azure|test|clean)
                COMMAND="$1"
                shift
                ;;
            *)
                log_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done

    if [[ -z "$COMMAND" ]]; then
        log_error "No command specified"
        show_help
        exit 1
    fi
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."

    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi

    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi

    # Check if required files exist
    if [[ ! -f "$PROJECT_ROOT/Dockerfile" ]]; then
        log_error "Dockerfile not found in project root"
        exit 1
    fi

    if [[ ! -f "$PROJECT_ROOT/docker-compose.yml" ]]; then
        log_error "docker-compose.yml not found in project root"
        exit 1
    fi

    log_success "Prerequisites check passed"
}

# Build Docker image
build_docker_image() {
    log_info "Building Docker image..."
    
    cd "$PROJECT_ROOT"
    
    # Build the image
    docker build -t "ai-mobile-automation:$VERSION" .
    
    # Tag as latest if not already latest
    if [[ "$VERSION" != "latest" ]]; then
        docker tag "ai-mobile-automation:$VERSION" "ai-mobile-automation:latest"
    fi
    
    log_success "Docker image built successfully"
}

# Deploy locally using Docker Compose
deploy_local() {
    log_info "Deploying locally using Docker Compose..."
    
    cd "$PROJECT_ROOT"
    
    # Set environment variables
    export ENVIRONMENT="$ENVIRONMENT"
    export VERSION="$VERSION"
    
    # Stop existing containers
    docker-compose down
    
    # Build and start services
    docker-compose up --build -d
    
    # Wait for services to be ready
    log_info "Waiting for services to be ready..."
    sleep 30
    
    # Check health
    if curl -f http://localhost:5000/api/system/health > /dev/null 2>&1; then
        log_success "Local deployment successful!"
        log_info "Dashboard: http://localhost:5000"
        log_info "API: http://localhost:5000/api"
        log_info "Grafana: http://localhost:3000 (admin/admin)"
    else
        log_error "Health check failed"
        docker-compose logs ai-mobile-automation
        exit 1
    fi
}

# Deploy using Docker only
deploy_docker() {
    log_info "Deploying using Docker..."
    
    build_docker_image
    
    # Stop existing container
    docker stop ai-mobile-automation 2>/dev/null || true
    docker rm ai-mobile-automation 2>/dev/null || true
    
    # Run new container
    docker run -d \
        --name ai-mobile-automation \
        -p 5000:5000 \
        -p 4723:4723 \
        -v "$PROJECT_ROOT/config:/app/config" \
        -v "$PROJECT_ROOT/logs:/app/logs" \
        -v "$PROJECT_ROOT/reports:/app/reports" \
        -v "$PROJECT_ROOT/screenshots:/app/screenshots" \
        -e ENVIRONMENT="$ENVIRONMENT" \
        "ai-mobile-automation:$VERSION"
    
    # Wait for container to be ready
    log_info "Waiting for container to be ready..."
    sleep 20
    
    # Check health
    if curl -f http://localhost:5000/api/system/health > /dev/null 2>&1; then
        log_success "Docker deployment successful!"
        log_info "Dashboard: http://localhost:5000"
    else
        log_error "Health check failed"
        docker logs ai-mobile-automation
        exit 1
    fi
}

# Deploy to Kubernetes
deploy_k8s() {
    log_info "Deploying to Kubernetes..."
    
    # Check if kubectl is installed
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl is not installed. Please install kubectl first."
        exit 1
    fi
    
    # Check if connected to cluster
    if ! kubectl cluster-info &> /dev/null; then
        log_error "Not connected to Kubernetes cluster"
        exit 1
    fi
    
    # Apply Kubernetes manifests
    kubectl apply -f "$PROJECT_ROOT/k8s/"
    
    # Wait for deployment
    kubectl rollout status deployment/ai-mobile-automation
    
    # Get service URL
    SERVICE_URL=$(kubectl get service ai-mobile-automation -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
    
    if [[ -n "$SERVICE_URL" ]]; then
        log_success "Kubernetes deployment successful!"
        log_info "Service URL: http://$SERVICE_URL"
    else
        log_warning "Service URL not available yet. Check with: kubectl get services"
    fi
}

# Deploy to AWS ECS
deploy_aws() {
    log_info "Deploying to AWS ECS..."
    
    # Check if AWS CLI is installed
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is not installed. Please install AWS CLI first."
        exit 1
    fi
    
    # Build and push to ECR
    AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    AWS_REGION=$(aws configure get region)
    ECR_REPO="$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/ai-mobile-automation"
    
    # Login to ECR
    aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$ECR_REPO"
    
    # Build and tag image
    docker build -t "ai-mobile-automation:$VERSION" .
    docker tag "ai-mobile-automation:$VERSION" "$ECR_REPO:$VERSION"
    
    # Push to ECR
    docker push "$ECR_REPO:$VERSION"
    
    # Update ECS service
    aws ecs update-service \
        --cluster ai-mobile-automation \
        --service ai-mobile-automation \
        --force-new-deployment
    
    log_success "AWS ECS deployment initiated"
}

# Deploy to Google Cloud Run
deploy_gcp() {
    log_info "Deploying to Google Cloud Run..."
    
    # Check if gcloud is installed
    if ! command -v gcloud &> /dev/null; then
        log_error "gcloud CLI is not installed. Please install Google Cloud SDK first."
        exit 1
    fi
    
    # Build and deploy
    gcloud run deploy ai-mobile-automation \
        --source . \
        --platform managed \
        --region us-central1 \
        --allow-unauthenticated \
        --set-env-vars ENVIRONMENT="$ENVIRONMENT"
    
    log_success "Google Cloud Run deployment successful!"
}

# Deploy to Azure Container Instances
deploy_azure() {
    log_info "Deploying to Azure Container Instances..."
    
    # Check if Azure CLI is installed
    if ! command -v az &> /dev/null; then
        log_error "Azure CLI is not installed. Please install Azure CLI first."
        exit 1
    fi
    
    # Build and push to ACR
    ACR_NAME="aimobileautomation"
    
    # Build image
    az acr build --registry "$ACR_NAME" --image "ai-mobile-automation:$VERSION" .
    
    # Deploy to ACI
    az container create \
        --resource-group ai-mobile-automation \
        --name ai-mobile-automation \
        --image "$ACR_NAME.azurecr.io/ai-mobile-automation:$VERSION" \
        --ports 5000 4723 \
        --environment-variables ENVIRONMENT="$ENVIRONMENT" \
        --restart-policy Always
    
    log_success "Azure Container Instances deployment successful!"
}

# Run deployment tests
run_tests() {
    log_info "Running deployment tests..."
    
    # Basic health check
    if curl -f http://localhost:5000/api/system/health > /dev/null 2>&1; then
        log_success "Health check passed"
    else
        log_error "Health check failed"
        return 1
    fi
    
    # API tests
    if curl -f http://localhost:5000/api/system/info > /dev/null 2>&1; then
        log_success "API test passed"
    else
        log_error "API test failed"
        return 1
    fi
    
    log_success "All deployment tests passed"
}

# Clean up deployment artifacts
clean_up() {
    log_info "Cleaning up deployment artifacts..."
    
    # Stop and remove containers
    docker-compose down --volumes --remove-orphans 2>/dev/null || true
    
    # Remove images
    docker rmi "ai-mobile-automation:$VERSION" 2>/dev/null || true
    docker rmi "ai-mobile-automation:latest" 2>/dev/null || true
    
    # Clean up unused Docker resources
    docker system prune -f
    
    log_success "Cleanup completed"
}

# Main execution
main() {
    parse_args "$@"
    
    log_info "Starting deployment with environment: $ENVIRONMENT, version: $VERSION"
    
    case "$COMMAND" in
        local)
            check_prerequisites
            deploy_local
            ;;
        docker)
            check_prerequisites
            deploy_docker
            ;;
        k8s)
            deploy_k8s
            ;;
        aws)
            deploy_aws
            ;;
        gcp)
            deploy_gcp
            ;;
        azure)
            deploy_azure
            ;;
        test)
            run_tests
            ;;
        clean)
            clean_up
            ;;
        *)
            log_error "Unknown command: $COMMAND"
            show_help
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"
