#!/bin/bash
set -e

echo "🚀 AI Model Volume Setup for Icon Extractor"
echo "==========================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Create volume if it doesn't exist
echo "📦 Creating Docker volume for AI models..."
docker volume create iconextractor_ai_models || true

# Check if models already exist in volume
echo "🔍 Checking if models already exist..."
MODELS_EXIST=$(docker run --rm -v iconextractor_ai_models:/root/.u2net alpine sh -c "ls -la /root/.u2net/*.onnx 2>/dev/null | wc -l" || echo "0")

if [ "$MODELS_EXIST" -ge "2" ]; then
    echo "✅ Models already exist in volume!"
    echo "   Found $MODELS_EXIST model files"
    
    # Show model details
    docker run --rm -v iconextractor_ai_models:/root/.u2net alpine sh -c "
        echo '📊 Model details:'
        for f in /root/.u2net/*.onnx; do
            if [ -f \"\$f\" ]; then
                size=\$(du -h \"\$f\" | cut -f1)
                echo \"   - \$(basename \"\$f\"): \$size\"
            fi
        done
    "
    
    read -p "Do you want to re-download models? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "✨ Using existing models. Build will be fast!"
        exit 0
    fi
fi

# Download models using a temporary container
echo "📥 Downloading AI models to volume..."
echo "   This will take a few minutes on first run..."

# Download models using wget/curl - more reliable than Python dependencies
docker run --rm \
    -v iconextractor_ai_models:/root/.u2net \
    alpine:latest sh -c "
        echo '🔧 Installing download tools...'
        apk add --no-cache curl
        
        echo '📥 Downloading models...'
        cd /root/.u2net
        
        # Download u2net model if not exists
        if [ ! -f u2net.onnx ]; then
            echo '  Downloading u2net.onnx (168MB)...'
            curl -L -o u2net.onnx \
                https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx
            echo '  ✅ u2net.onnx downloaded'
        else
            echo '  ✅ u2net.onnx already exists'
        fi
        
        # Download u2net_human_seg model if not exists
        if [ ! -f u2net_human_seg.onnx ]; then
            echo '  Downloading u2net_human_seg.onnx (168MB)...'
            curl -L -o u2net_human_seg.onnx \
                https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx
            echo '  ✅ u2net_human_seg.onnx downloaded'
        else
            echo '  ✅ u2net_human_seg.onnx already exists'
        fi
        
        echo ''
        echo '✅ Models downloaded to volume!'
        echo '📊 Volume contents:'
        ls -lah /root/.u2net/
    "

echo ""
echo "✨ AI models successfully downloaded to Docker volume!"
echo "📦 Volume name: iconextractor_ai_models"
echo ""
echo "🏃 Your builds will now be much faster!"
echo "   Models will persist across container rebuilds"
echo ""
echo "💡 To remove models and free space:"
echo "   docker volume rm iconextractor_ai_models"