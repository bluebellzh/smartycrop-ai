#!/bin/bash
set -e

echo "🔍 Checking AI Models Status"
echo "============================"

# Check if volume exists
if docker volume inspect iconextractor_ai_models >/dev/null 2>&1; then
    echo "✅ Volume 'iconextractor_ai_models' exists"
    
    # Check models in volume
    echo ""
    echo "📊 Model files:"
    docker run --rm -v iconextractor_ai_models:/models alpine sh -c "
        if [ -d /models ]; then
            for f in /models/*.onnx; do
                if [ -f \"\$f\" ]; then
                    size=\$(du -h \"\$f\" | cut -f1)
                    echo \"   ✅ \$(basename \"\$f\"): \$size\"
                fi
            done
        fi
    "
    
    # Also check the .u2net path that rembg expects
    docker run --rm -v iconextractor_ai_models:/root/.u2net alpine sh -c "
        if [ -d /root/.u2net ]; then
            echo ''
            echo '📁 Models in /root/.u2net (rembg path):'
            for f in /root/.u2net/*.onnx; do
                if [ -f \"\$f\" ]; then
                    size=\$(du -h \"\$f\" | cut -f1)
                    echo \"   ✅ \$(basename \"\$f\"): \$size\"
                fi
            done
        fi
    "
    
    echo ""
    echo "✨ Models are ready for use!"
else
    echo "❌ Volume 'iconextractor_ai_models' does not exist"
    echo ""
    echo "Run ./download-models-to-volume.sh to create it"
fi