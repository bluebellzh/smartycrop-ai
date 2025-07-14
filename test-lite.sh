#!/bin/bash
# Test script for Icon Extractor Lite Version

echo "🧪 Testing Icon Extractor Lite Version"
echo "====================================="

# Check if API is running
echo "1️⃣ Checking API health..."
HEALTH_RESPONSE=$(curl -s http://localhost:8000/health)
if [ $? -eq 0 ]; then
    echo "✅ API is healthy: $HEALTH_RESPONSE"
else
    echo "❌ API is not running. Please run ./start-lite.sh first"
    exit 1
fi

# Test with icons.jpeg if it exists
if [ -f "icons.jpeg" ]; then
    echo ""
    echo "2️⃣ Testing icon extraction with icons.jpeg (3×4 grid)..."
    
    # Submit extraction job
    RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/extractions/ \
        -F "file=@icons.jpeg" \
        -F "grid_rows=3" \
        -F "grid_cols=4")
    
    JOB_ID=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['job_id'])" 2>/dev/null)
    
    if [ -n "$JOB_ID" ]; then
        echo "✅ Job created: $JOB_ID"
        
        # Wait for processing
        echo "⏳ Waiting for processing to complete..."
        for i in {1..30}; do
            STATUS_RESPONSE=$(curl -s http://localhost:8000/api/v1/extractions/$JOB_ID)
            STATUS=$(echo $STATUS_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['status'])" 2>/dev/null)
            
            if [ "$STATUS" = "completed" ]; then
                echo "✅ Job completed!"
                
                # Check results
                RESULTS_DIR="storage/results/$JOB_ID"
                if [ -d "$RESULTS_DIR/icons" ]; then
                    ICON_COUNT=$(ls $RESULTS_DIR/icons/*.png 2>/dev/null | wc -l)
                    echo "✅ Extracted $ICON_COUNT icons"
                    ls $RESULTS_DIR/icons/
                else
                    echo "⚠️ No icons found in results directory"
                fi
                
                break
            elif [ "$STATUS" = "failed" ]; then
                echo "❌ Job failed!"
                echo $STATUS_RESPONSE | python3 -m json.tool
                break
            fi
            
            sleep 1
        done
        
        if [ "$STATUS" != "completed" ] && [ "$STATUS" != "failed" ]; then
            echo "⏱️ Job still processing after 30 seconds"
        fi
    else
        echo "❌ Failed to create job"
        echo $RESPONSE
    fi
else
    echo "⚠️ icons.jpeg not found, skipping extraction test"
fi

echo ""
echo "3️⃣ API Documentation available at:"
echo "🌐 http://localhost:8000/docs"
echo ""
echo "✨ Lite version test complete!"