#!/bin/bash
# Quick start script for Cloud Storage API

echo "Starting Cloud Storage API Server..."

# Activate virtual environment
source ../Cloud_Storage/bin/activate

# Change to project directory
cd "$(dirname "$0")"

# Run uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

