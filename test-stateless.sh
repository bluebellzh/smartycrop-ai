#!/bin/bash
# Quick test script for stateless production features

echo "🧪 Testing Stateless Production Features"
echo "======================================="

# Check current directory
if [ ! -f "pure_ai_icon_extractor.py" ]; then
    echo "❌ Error: Please run this script from the iconExtractor directory"
    exit 1
fi

# Create virtual environment if needed
if [ ! -d "venv" ]; then
    echo "🐍 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install minimal dependencies
echo "📦 Installing minimal dependencies..."
pip install --upgrade pip
pip install fastapi uvicorn redis pillow python-multipart

# Create minimal test directories
mkdir -p /tmp/iconextractor
mkdir -p logs

# Set environment variables for testing
export STORAGE_MODE=stateless
export REDIS_URL=redis://localhost:6379/0
export TEMP_DIR=/tmp/iconextractor
export ENABLE_RESULT_CACHE=false
export ENABLE_AI_MODELS=false
export PYTHONPATH=$PWD:$PYTHONPATH

# Check if Redis is running
echo "🔴 Checking Redis..."
if ! command -v redis-server &> /dev/null; then
    echo "⚠️  Redis not found - caching will be disabled"
    export ENABLE_RESULT_CACHE=false
else
    if ! redis-cli ping >/dev/null 2>&1; then
        echo "🔄 Starting Redis..."
        redis-server --daemonize yes
        sleep 2
    fi
    echo "✅ Redis is ready"
fi

# Start the API with stateless features
echo "🌐 Starting API with stateless features..."
cd api
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload &
API_PID=$!

# Wait for API to start
echo "⏳ Waiting for API to start..."
cd ..
for i in {1..30}; do
    if curl -s http://localhost:8080/health >/dev/null 2>&1; then
        echo "✅ API is ready!"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ API failed to start after 30 seconds"
        kill $API_PID 2>/dev/null
        exit 1
    fi
    sleep 1
done

# Test the API
echo ""
echo "🧪 API Testing Results:"
echo "======================"
echo "🌐 API: http://localhost:8080"
echo "📚 API Docs: http://localhost:8080/docs"
echo "🔍 Health Check: $(curl -s http://localhost:8080/health)"
echo ""

# Test stateless endpoints
echo "🔧 Testing stateless endpoints..."
if curl -s http://localhost:8080/api/v1/extractions/ >/dev/null 2>&1; then
    echo "✅ Stateless extraction endpoint accessible"
else
    echo "❌ Stateless extraction endpoint not accessible"
fi

echo ""
echo "🧪 Manual Testing:"
echo "=================="
echo "Test icon extraction:"
echo "curl -X POST http://localhost:8080/api/v1/extractions/ \\"
echo "  -F 'file=@animal_moods.jpeg' \\"
echo "  -F 'mode=icon' \\"
echo "  -F 'grid_rows=2' \\"
echo "  -F 'grid_cols=2'"
echo ""
echo "Test portrait mode:"
echo "curl -X POST http://localhost:8080/api/v1/extractions/ \\"
echo "  -F 'file=@portrait.jpeg' \\"
echo "  -F 'mode=portrait'"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================="

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping test server..."
    kill $API_PID 2>/dev/null
    deactivate 2>/dev/null
    exit 0
}

trap cleanup EXIT INT TERM

# Keep script running
wait $API_PID