#!/bin/bash

echo "Starting MyLang Compiler Frontend..."
echo

# Change to frontend directory
cd "$(dirname "$0")/frontend/src"

# Check if Python is available
if command -v python3 &> /dev/null; then
    echo "Using Python's built-in HTTP server..."
    echo
    echo "Frontend available at: http://localhost:8000"
    echo "Press Ctrl+C to stop the server"
    echo
    python3 -m http.server 8000
elif command -v python &> /dev/null; then
    echo "Using Python's built-in HTTP server..."
    echo
    echo "Frontend available at: http://localhost:8000"
    echo "Press Ctrl+C to stop the server"
    echo
    python -m http.server 8000
else
    echo "Error: Python not found"
    echo "Please install Python to serve the frontend"
    echo
    echo "Alternatively, you can:"
    echo "1. Open frontend/src/index.html directly in a browser"
    echo "2. Use any other HTTP server to serve the frontend/src directory"
    exit 1
fi
