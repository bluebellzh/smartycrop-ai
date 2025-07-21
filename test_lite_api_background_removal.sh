#!/bin/bash

# Test the background removal through the lite API
echo "🧪 Testing Background Removal via Lite API"
echo "=========================================="

# Check if server is running
if ! curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo "❌ Lite API is not running!"
    echo "   Please run: ./start-lite.sh"
    exit 1
fi

echo "✅ Lite API is running"

# Test background removal
echo -e "\n📸 Testing portrait background removal..."
RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/extractions/remove-background \
    -F "file=@portrait.jpeg" \
    -F "output_format=png" \
    -F "quality=95")

# Extract job_id
JOB_ID=$(echo $RESPONSE | grep -o '"job_id":"[^"]*' | sed 's/"job_id":"//')

if [ -z "$JOB_ID" ]; then
    echo "❌ Failed to create job"
    echo "Response: $RESPONSE"
    exit 1
fi

echo "✅ Job created: $JOB_ID"

# Poll for completion
echo -e "\n⏳ Processing..."
MAX_ATTEMPTS=30
ATTEMPT=0

while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    STATUS_RESPONSE=$(curl -s "http://localhost:8000/api/v1/extractions/$JOB_ID")
    STATUS=$(echo $STATUS_RESPONSE | grep -o '"status":"[^"]*' | sed 's/"status":"//')
    PROGRESS=$(echo $STATUS_RESPONSE | grep -o '"progress":[0-9.]*' | sed 's/"progress"://')
    
    printf "\r   Status: %s | Progress: %.0f%%" "$STATUS" "$PROGRESS"
    
    if [ "$STATUS" = "completed" ]; then
        echo -e "\n✅ Background removal completed!"
        
        # Download result
        echo -e "\n📥 Downloading result..."
        RESULT_URL="http://localhost:8000/storage/results/$JOB_ID/background_removed.png"
        curl -s -o "lite_api_test_result.png" "$RESULT_URL"
        
        if [ -f "lite_api_test_result.png" ]; then
            echo "✅ Result saved: lite_api_test_result.png"
            
            # Check file size
            FILE_SIZE=$(ls -lh lite_api_test_result.png | awk '{print $5}')
            echo "📊 File size: $FILE_SIZE"
        else
            echo "❌ Failed to download result"
        fi
        
        break
    elif [ "$STATUS" = "failed" ]; then
        echo -e "\n❌ Processing failed!"
        echo "Response: $STATUS_RESPONSE"
        exit 1
    fi
    
    sleep 2
    ((ATTEMPT++))
done

if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
    echo -e "\n⏰ Timeout waiting for completion"
    exit 1
fi

echo -e "\n✅ Test completed successfully!"
echo "📋 Check lite_api_test_result.png for the output"