#!/bin/bash

# Test background removal API with curl
# Usage: ./test_background_removal_curl.sh

API_URL="${1:-http://localhost:8000}"
IMAGE_FILE="portrait.jpeg"

echo "🎯 Testing Background Removal API"
echo "📸 Image: $IMAGE_FILE"
echo "🌐 API: $API_URL"
echo "========================================"

# Check if image exists
if [ ! -f "$IMAGE_FILE" ]; then
    echo "❌ Error: $IMAGE_FILE not found!"
    exit 1
fi

# Step 1: Upload image and create job
echo -e "\n1️⃣ Creating background removal job..."
RESPONSE=$(curl -s -X POST \
    "$API_URL/api/v1/extractions/remove-background" \
    -F "file=@$IMAGE_FILE" \
    -F "export_formats=png" \
    -F "processing_step=REMOVE")

# Extract job ID
JOB_ID=$(echo $RESPONSE | grep -o '"id":"[^"]*' | sed 's/"id":"//')

if [ -z "$JOB_ID" ]; then
    echo "❌ Failed to create job"
    echo "Response: $RESPONSE"
    exit 1
fi

echo "✅ Job created: $JOB_ID"

# Step 2: Poll for completion
echo -e "\n2️⃣ Processing..."
MAX_ATTEMPTS=30
ATTEMPT=0

while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    RESPONSE=$(curl -s "$API_URL/api/v1/extractions/$JOB_ID")
    STATUS=$(echo $RESPONSE | grep -o '"status":"[^"]*' | sed 's/"status":"//')
    PROGRESS=$(echo $RESPONSE | grep -o '"progress":[0-9.]*' | sed 's/"progress"://')
    
    printf "\r⏳ Status: %s | Progress: %.1f%%" "$STATUS" "$PROGRESS"
    
    if [ "$STATUS" = "completed" ]; then
        echo -e "\n✅ Processing completed!"
        break
    elif [ "$STATUS" = "failed" ]; then
        ERROR=$(echo $RESPONSE | grep -o '"error_message":"[^"]*' | sed 's/"error_message":"//')
        echo -e "\n❌ Processing failed: $ERROR"
        exit 1
    fi
    
    sleep 2
    ((ATTEMPT++))
done

if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
    echo -e "\n⏰ Timeout waiting for completion"
    exit 1
fi

# Step 3: Get result URL
echo -e "\n3️⃣ Getting result..."
PREVIEW_URL=$(echo $RESPONSE | grep -o '"preview_url":"[^"]*' | sed 's/"preview_url":"//')

if [ -z "$PREVIEW_URL" ]; then
    echo "❌ No preview URL found"
    echo "Response: $RESPONSE"
    exit 1
fi

# Step 4: Download result
OUTPUT_FILE="portrait_background_removed.png"
echo "📥 Downloading result to $OUTPUT_FILE..."
curl -s -o "$OUTPUT_FILE" "$PREVIEW_URL"

if [ -f "$OUTPUT_FILE" ]; then
    echo "✅ Downloaded successfully!"
    
    # Get file info
    FILE_SIZE=$(ls -lh "$OUTPUT_FILE" | awk '{print $5}')
    echo "💾 File size: $FILE_SIZE"
    
    # Check if ImageMagick is available for analysis
    if command -v identify &> /dev/null; then
        echo -e "\n🔍 Image analysis:"
        identify -verbose "$OUTPUT_FILE" | grep -E "(Geometry|Colorspace|Alpha|Type)" | head -5
    fi
    
    echo -e "\n✅ Test completed!"
    echo "📁 Output saved to: $OUTPUT_FILE"
    
    # Extract processing details
    PROCESSING_TIME=$(echo $RESPONSE | grep -o '"processing_time_ms":[0-9]*' | sed 's/"processing_time_ms"://')
    if [ ! -z "$PROCESSING_TIME" ]; then
        echo "⏱️  Processing time: ${PROCESSING_TIME}ms"
    fi
else
    echo "❌ Failed to download result"
    exit 1
fi

echo -e "\n🎯 Next steps:"
echo "   1. Open $OUTPUT_FILE to check quality"
echo "   2. Compare with original $IMAGE_FILE"
echo "   3. Look for smooth edges and hair detail"