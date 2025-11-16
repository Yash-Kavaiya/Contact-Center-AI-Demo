#!/bin/bash

# Contact Center AI - Setup Script
# This script sets up the development environment

set -e  # Exit on error

echo "=================================="
echo "Contact Center AI - Setup Script"
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if Python is installed
echo "Checking prerequisites..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi
print_success "Python 3 is installed"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi
print_success "Node.js is installed"

# Setup Backend
echo ""
echo "Setting up Backend..."
echo "--------------------"

cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_info "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
print_info "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
print_success "Python dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_info "Creating .env file from template..."
    cp .env.example .env
    print_success ".env file created - Please update with your API keys"
else
    print_info ".env file already exists"
fi

# Create necessary directories
print_info "Creating data directories..."
mkdir -p data logs
print_success "Directories created"

# Initialize database
print_info "Initializing database..."
python -c "from database import create_tables; create_tables()"
print_success "Database initialized"

cd ..

# Setup Frontend
echo ""
echo "Setting up Frontend..."
echo "---------------------"

cd frontend

# Install Node dependencies
print_info "Installing Node dependencies..."
npm install
print_success "Node dependencies installed"

# Create .env.local file if it doesn't exist
if [ ! -f ".env.local" ]; then
    print_info "Creating .env.local file from template..."
    cp .env.local.example .env.local
    print_success ".env.local file created"
else
    print_info ".env.local file already exists"
fi

cd ..

# Final message
echo ""
echo "=================================="
print_success "Setup completed successfully!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Update backend/.env with your API keys (OpenAI, Azure, etc.)"
echo "2. Update frontend/.env.local if needed"
echo "3. Start the backend: ./start-backend.sh"
echo "4. Start the frontend: ./start-frontend.sh"
echo "5. Or use Docker: docker-compose up"
echo ""
echo "Access the application:"
echo "  - Frontend: http://localhost:3000"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo ""
