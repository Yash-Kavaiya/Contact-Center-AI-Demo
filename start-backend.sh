#!/bin/bash

# Contact Center AI - Backend Startup Script

set -e

echo "Starting Contact Center AI Backend..."

cd backend

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found. Please run ./setup.sh first."
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found. Using defaults."
fi

# Start the server
echo "Starting FastAPI server on http://localhost:8000"
python start.py
