#!/bin/bash
# Start script for Icon Extractor Production using Docker Compose

echo "🚀 Starting Icon Extractor - Production Mode (Docker Compose)"
echo "============================================================"

# Check if we're in the right directory
if [ ! -f "docker-compose.production.yml" ]; then
    echo "❌ Error: Please run this script from the iconExtractor directory"
    exit 1
fi

# Check Docker requirements
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

# Load production environment
if [ -f ".env.production" ]; then
    export $(cat .env.production | grep -v '^#' | xargs)
    echo "✅ Loaded production environment"
else
    echo "❌ Error: .env.production not found"
    exit 1
fi

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down production services..."
    docker-compose -f docker-compose.production.yml down
    echo "✅ Production services stopped"
    exit 0
}

trap cleanup EXIT INT TERM

# Create necessary directories
echo "📁 Creating production directories..."
mkdir -p logs
mkdir -p storage/temp
mkdir -p backups

# Build frontend for production before starting services
if [ -d "frontend" ] && command -v npm >/dev/null 2>&1; then
    echo "⚛️ Building frontend for production..."
    cd frontend
    
    # Install dependencies if needed
    if [ ! -d "node_modules" ]; then
        echo "📦 Installing frontend dependencies..."
        npm install
    fi
    
    # Create production environment with proper WebSocket configuration (3-mode structure)
    cat > .env.production << EOF
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_WS_BASE_URL=ws://localhost:8000/ws
VITE_DEMO_MODE=false
VITE_ENABLE_WEBSOCKET=true
VITE_MODE_COUNT=3
EOF
    
    # Build for production - this creates the dist folder
    echo "🔨 Building frontend (this may take a minute)..."
    npm run build
    
    # Verify dist folder was created
    if [ -d "dist" ]; then
        echo "✅ Frontend built successfully"
    else
        echo "❌ Frontend build failed - dist folder not created"
        exit 1
    fi
    
    cd ..
fi

# Start production services using Docker Compose
echo ""
echo "🐳 Starting production services with Docker Compose..."

# Check if docker-compose.production.yml exists
if [ ! -f "docker-compose.production.yml" ]; then
    echo "❌ docker-compose.production.yml not found"
    exit 1
fi

# Stop any existing containers
docker-compose -f docker-compose.production.yml down 2>/dev/null || true

# Build and start all services
echo "🔨 Building Docker images..."
docker-compose -f docker-compose.production.yml build

echo "🚀 Starting services..."
docker-compose -f docker-compose.production.yml up -d

# Scale workers if specified
if [ -n "$CELERY_WORKERS" ]; then
    echo "📈 Scaling Celery workers to $CELERY_WORKERS..."
    docker-compose -f docker-compose.production.yml up -d --scale celery_worker=$CELERY_WORKERS
fi

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
for i in {1..60}; do
    if curl -s http://localhost:8000/health >/dev/null 2>&1; then
        echo "✅ API is ready!"
        break
    fi
    if [ $i -eq 60 ]; then
        echo "❌ API failed to start after 60 seconds"
        echo "Check logs with: docker-compose -f docker-compose.production.yml logs api"
        exit 1
    fi
    sleep 1
done

# Print status
echo ""
echo "🎉 Icon Extractor Production is running!"
echo "========================================"
echo "🌐 API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "⚛️ Frontend: http://localhost (served by nginx)"
echo "🔄 WebSocket: ws://localhost:8000/ws"
echo "🔄 WebSocket (job-specific): ws://localhost:8000/api/v1/ws/extractions/{job_id}"
echo "🎯 Modes: Icon Extraction, Portrait Removal, Object Segmentation (3 modes)"
echo ""
echo "🐳 Docker Services:"
echo "  - PostgreSQL: Database"
echo "  - Redis: Cache & Message Broker"
echo "  - API: FastAPI application"
echo "  - Celery Workers: Background processing"
echo "  - Celery Beat: Scheduled tasks"
echo "  - Flower: http://localhost:5555 (Celery monitoring)"
echo "  - Nginx: Reverse proxy (port 80)"
echo "  - Frontend: React application"
echo ""
echo "📊 Management Commands:"
echo "  - View logs: docker-compose -f docker-compose.production.yml logs -f"
echo "  - View specific service: docker-compose -f docker-compose.production.yml logs -f api"
echo "  - Stop all services: docker-compose -f docker-compose.production.yml down"
echo "  - Restart a service: docker-compose -f docker-compose.production.yml restart api"
echo "  - Scale workers: docker-compose -f docker-compose.production.yml up -d --scale celery_worker=4"
echo ""
echo "🧪 Test the API (3-mode structure):"
echo "# Icon Extraction:"
echo "curl -X POST http://localhost:8000/api/v1/extractions/ \\"
echo "  -F 'file=@test_image.png' \\"
echo "  -F 'mode=icon' \\"
echo "  -F 'grid_rows=3' \\"
echo "  -F 'grid_cols=4'"
echo ""
echo "# Portrait Removal:"
echo "curl -X POST http://localhost:8000/api/v1/extractions/ \\"
echo "  -F 'file=@portrait.jpg' \\"
echo "  -F 'mode=portrait'"
echo ""
echo "# Object Segmentation:"
echo "curl -X POST http://localhost:8000/api/v1/extractions/ \\"
echo "  -F 'file=@object.png' \\"
echo "  -F 'mode=object'"
echo ""
echo "🔌 Test WebSocket connection:"
echo "wscat -c ws://localhost:8000/ws"
echo "========================================"