#!/bin/bash

# Contact Center AI - Frontend Startup Script

set -e

echo "Starting Contact Center AI Frontend..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Error: node_modules not found. Please run ./setup.sh first."
    exit 1
fi

# Check if .env.local exists
if [ ! -f ".env.local" ]; then
    echo "Warning: .env.local file not found. Using defaults."
fi

# Start the development server
echo "Starting Next.js development server on http://localhost:3000"
npm run dev
