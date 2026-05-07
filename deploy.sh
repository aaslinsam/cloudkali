#!/bin/bash
# CloudKali Deployment Script
echo "🚀 Starting CloudKali deployment..."

# Set script to exit on any error
set -e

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

# Check if Docker is running
check_docker() {
    print_status "Checking Docker status..."
    if docker info > /dev/null 2>&1; then
        print_success "Docker is running"
    else
        print_error "Docker is not running. Please start Docker Desktop or Docker service."
        exit 1
    fi
}

# Check if docker-compose is available
check_docker_compose() {
    print_status "Checking Docker Compose..."
    if command -v docker-compose > /dev/null 2>&1; then
        print_success "Docker Compose is available"
    else
        print_error "Docker Compose is not installed or not in PATH"
        exit 1
    fi
}

# Build Kali Docker image
build_kali_image() {
    print_status "Building Kali Linux Docker image..."
    if [ -d "images/kali-desktop" ]; then
        docker build -t cloudkali/kali-desktop ./images/kali-desktop
        print_success "Kali Docker image built successfully"
    else
        print_warning "Kali image directory not found, skipping Kali image build"
    fi
}

# Stop existing containers
stop_existing_containers() {
    print_status "Stopping existing containers..."
    docker-compose down 2>/dev/null || true
    print_success "Existing containers stopped"
}

# Clean up old images and containers
cleanup_docker() {
    print_status "Cleaning up old Docker resources..."
    docker system prune -f
    print_success "Docker cleanup completed"
}

# Build and start all services
start_services() {
    print_status "Building and starting all services..."
    docker-compose up -d --build
    
    print_status "Waiting for services to start..."
    sleep 15
    
    # Check if services are running
    if docker-compose ps | grep -q "Up"; then
        print_success "Services are starting up"
    else
        print_error "Failed to start services"
        docker-compose logs
        exit 1
    fi
}

# Wait for services to be ready
wait_for_services() {
    print_status "Waiting for services to be ready..."
    
    # Wait for backend health check
    print_status "Checking backend health..."
    for i in {1..30}; do
        if curl -f http://localhost:8000/health > /dev/null 2>&1; then
            print_success "Backend is ready"
            break
        else
            if [ $i -eq 30 ]; then
                print_error "Backend failed to start within 30 seconds"
                docker-compose logs backend
                exit 1
            fi
            echo "Attempt $i: Backend not ready yet, waiting..."
            sleep 2
        fi
    done
    
    # Wait for frontend
    print_status "Checking frontend..."
    for i in {1..30}; do
        if curl -f http://localhost:3000 > /dev/null 2>&1; then
            print_success "Frontend is ready"
            break
        else
            if [ $i -eq 30 ]; then
                print_error "Frontend failed to start within 30 seconds"
                docker-compose logs frontend
                exit 1
            fi
            echo "Attempt $i: Frontend not ready yet, waiting..."
            sleep 2
        fi
    done
    
    # Wait for nginx
    print_status "Checking nginx..."
    for i in {1..15}; do
        if curl -f http://localhost > /dev/null 2>&1; then
            print_success "Nginx is ready"
            break
        else
            if [ $i -eq 15 ]; then
                print_warning "Nginx might still be starting, but deployment continues"
                break
            fi
            echo "Attempt $i: Nginx not ready yet, waiting..."
            sleep 2
        fi
    done
}

# Show deployment status
show_status() {
    print_status "Deployment completed successfully!"
    echo ""
    echo "🌐 Access Points:"
    echo "   Frontend:     http://localhost:3000"
    echo "   Backend:      http://localhost:8000/docs"
    echo "   API Health:   http://localhost:8000/health"
    echo "   Nginx Proxy:  http://localhost"
    echo "   Kali Lab:     http://localhost:6080 (when session is active)"
    echo ""
    echo "🔐 Default Credentials:"
    echo "   Username: admin"
    echo "   Password: admin123"
    echo ""
    echo "📊 Service Status:"
    docker-compose ps
    echo ""
    echo "📝 Recent Logs:"
    docker-compose logs --tail=10
}

# Show logs if requested
show_logs() {
    if [ "$1" = "--logs" ]; then
        print_status "Showing live logs (Ctrl+C to exit)..."
        docker-compose logs -f
    fi
}

# Main deployment function
main() {
    echo "🎯 CloudKali Deployment Script"
    echo "================================"
    echo ""
    
    # Check prerequisites
    check_docker
    check_docker_compose
    
    # Build images
    build_kali_image
    
    # Clean up
    stop_existing_containers
    cleanup_docker
    
    # Start services
    start_services
    
    # Wait for readiness
    wait_for_services
    
    # Show status
    show_status
    
    # Show logs if requested
    show_logs "$1"
    
    print_success "🎉 CloudKali deployment completed!"
}

# Handle script arguments
case "$1" in
    --help|-h)
        echo "CloudKali Deployment Script"
        echo "Usage: $0 [--logs|--help]"
        echo ""
        echo "Options:"
        echo "  --logs     Show live logs after deployment"
        echo "  --help     Show this help message"
        echo ""
        echo "Examples:"
        echo "  $0              # Deploy and show status"
        echo "  $0 --logs       # Deploy and show live logs"
        exit 0
        ;;
    --logs)
        main --logs
        ;;
    "")
        main
        ;;
    *)
        print_error "Unknown option: $1"
        echo "Use --help for usage information"
        exit 1
        ;;
esac
