#!/bin/bash
# Start the Universal Data Copilot backend

cd "$(dirname "$0")"

echo "Starting Universal Data Copilot Backend..."
echo "=========================================="

# Check if .env exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo "Please create .env file with credentials"
    exit 1
fi

# Start uvicorn
echo "Starting FastAPI server on http://localhost:8000"
echo ""

cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
