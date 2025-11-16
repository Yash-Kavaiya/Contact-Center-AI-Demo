#!/bin/bash

# Contact Center AI - Docker Deployment Script

set -e

echo "===================================="
echo "Contact Center AI - Deployment"
echo "===================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

print_success "Docker and Docker Compose are installed"

# Parse command line arguments
COMMAND=${1:-up}

case $COMMAND in
    up)
        print_info "Starting services..."
        docker-compose up -d
        print_success "Services started"
        echo ""
        echo "Services are running:"
        echo "  - Frontend: http://localhost:3000"
        echo "  - Backend API: http://localhost:8000"
        echo "  - API Docs: http://localhost:8000/docs"
        echo ""
        echo "To view logs: docker-compose logs -f"
        echo "To stop: ./deploy.sh down"
        ;;
    down)
        print_info "Stopping services..."
        docker-compose down
        print_success "Services stopped"
        ;;
    restart)
        print_info "Restarting services..."
        docker-compose restart
        print_success "Services restarted"
        ;;
    build)
        print_info "Building images..."
        docker-compose build --no-cache
        print_success "Images built"
        ;;
    logs)
        docker-compose logs -f
        ;;
    status)
        docker-compose ps
        ;;
    clean)
        print_info "Cleaning up..."
        docker-compose down -v
        docker system prune -f
        print_success "Cleanup complete"
        ;;
    *)
        echo "Usage: ./deploy.sh [command]"
        echo ""
        echo "Commands:"
        echo "  up       - Start all services (default)"
        echo "  down     - Stop all services"
        echo "  restart  - Restart all services"
        echo "  build    - Rebuild Docker images"
        echo "  logs     - View service logs"
        echo "  status   - Show service status"
        echo "  clean    - Stop services and clean up"
        ;;
esac
