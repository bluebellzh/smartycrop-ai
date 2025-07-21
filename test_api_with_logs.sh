#!/bin/bash

# Test background removal and capture logs
echo "📸 Testing background removal with portrait.jpeg..."

# Create the API request
RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/extractions/remove-background \
    -F "file=@portrait.jpeg" \
    -F "output_format=png" \
    -F "quality=95")

echo "API Response: $RESPONSE"

# Extract job_id
JOB_ID=$(echo $RESPONSE | grep -o '"job_id":"[^"]*' | sed 's/"job_id":"//')

if [ -z "$JOB_ID" ]; then
    echo "❌ Failed to create job"
    exit 1
fi

echo "✅ Job created: $JOB_ID"

# Give it time to process
echo "⏳ Waiting for processing (check server logs)..."
sleep 5

# Check status
STATUS_RESPONSE=$(curl -s "http://localhost:8000/api/v1/extractions/$JOB_ID")
echo "Status Response: $STATUS_RESPONSE"

# Check if the result file exists
RESULT_FILE="storage/results/$JOB_ID/background_replaced.png"
if [ -f "$RESULT_FILE" ]; then
    echo "✅ Result file exists: $RESULT_FILE"
    ls -la "$RESULT_FILE"
else
    echo "❌ Result file not found: $RESULT_FILE"
    # Check what files exist
    echo "Files in results directory:"
    ls -la "storage/results/$JOB_ID/" 2>/dev/null || echo "Directory not found"
fi

echo ""
echo "📋 Check the server terminal for detailed logs!"