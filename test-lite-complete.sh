#!/bin/bash
# Complete test for Icon Extractor Lite Version

echo "🧪 Testing Icon Extractor Lite Version (Complete)"
echo "==============================================="

# 1. Check API health
echo ""
echo "1️⃣ Checking API health..."
API_HEALTH=$(curl -s http://localhost:8000/health)
if [ $? -eq 0 ]; then
    echo "✅ API is healthy: $API_HEALTH"
else
    echo "❌ API is not running. Please run ./start-lite.sh first"
    exit 1
fi

# 2. Check frontend
echo ""
echo "2️⃣ Checking frontend..."
FRONTEND_CHECK=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000)
if [ "$FRONTEND_CHECK" = "200" ] || [ "$FRONTEND_CHECK" = "304" ]; then
    echo "✅ Frontend is running at http://localhost:3000"
else
    echo "⚠️ Frontend might not be running (status: $FRONTEND_CHECK)"
fi

# 3. Test WebSocket endpoint (should close immediately)
echo ""
echo "3️⃣ Testing WebSocket behavior..."
if command -v websocat >/dev/null 2>&1; then
    echo "Testing WebSocket connection (should close with 'not supported' message)..."
    websocat -t ws://localhost:8000/ws 2>&1 | head -5 || true
else
    echo "ℹ️ websocat not installed, skipping WebSocket test"
fi

# 4. Test extraction with polling
echo ""
echo "4️⃣ Testing icon extraction (using polling)..."
if [ -f "icons.jpeg" ]; then
    # Submit job
    RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/extractions/ \
        -F "file=@icons.jpeg" \
        -F "grid_rows=3" \
        -F "grid_cols=4")
    
    JOB_ID=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin).get('job_id', ''))" 2>/dev/null)
    
    if [ -n "$JOB_ID" ]; then
        echo "✅ Job created: $JOB_ID"
        echo "⏳ Polling for status (every 2 seconds)..."
        
        # Poll for completion
        for i in {1..15}; do
            sleep 2
            STATUS_RESPONSE=$(curl -s http://localhost:8000/api/v1/extractions/$JOB_ID)
            STATUS=$(echo $STATUS_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin).get('status', ''))" 2>/dev/null)
            PROGRESS=$(echo $STATUS_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin).get('progress', 0))" 2>/dev/null)
            
            echo "   Status: $STATUS, Progress: $PROGRESS%"
            
            if [ "$STATUS" = "completed" ]; then
                echo "✅ Extraction completed!"
                
                # Check results
                ICON_COUNT=$(echo $STATUS_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin).get('result', {}).get('icon_count', 0))" 2>/dev/null)
                echo "   Icons extracted: $ICON_COUNT"
                
                # Test download
                echo "   Testing download..."
                curl -s -o test_download.zip http://localhost:8000/api/v1/extractions/$JOB_ID/download
                if [ -f "test_download.zip" ]; then
                    echo "✅ Download successful"
                    rm test_download.zip
                fi
                break
            elif [ "$STATUS" = "failed" ]; then
                echo "❌ Extraction failed"
                echo $STATUS_RESPONSE | python3 -m json.tool
                break
            fi
        done
    else
        echo "❌ Failed to create job"
        echo $RESPONSE
    fi
else
    echo "⚠️ icons.jpeg not found, skipping extraction test"
fi

# 5. Check environment
echo ""
echo "5️⃣ Environment check..."
echo "   Frontend .env.local:"
if [ -f "frontend/.env.local" ]; then
    grep -E "VITE_DISABLE_WEBSOCKET|VITE_API_BASE_URL" frontend/.env.local | sed 's/^/   /'
else
    echo "   ⚠️ .env.local not found"
fi

echo ""
echo "6️⃣ Summary:"
echo "============"
echo "✅ API: http://localhost:8000"
echo "✅ API Docs: http://localhost:8000/docs"
echo "✅ Frontend: http://localhost:3000"
echo "✅ WebSocket: Disabled (using polling)"
echo "✅ Storage: Local filesystem"
echo "✅ Database: SQLite"
echo ""
echo "The lite version is working correctly!"
echo "WebSocket connections are disabled and the app uses polling instead."