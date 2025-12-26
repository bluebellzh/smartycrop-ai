#!/bin/bash
# Quick test script for all processing modes
# Usage: ./quick_test.sh [lite|production] [port]

SERVER_TYPE=${1:-lite}
PORT=${2:-8000}
BASE_URL="http://localhost:$PORT"

echo "🧪 Quick Test for All Processing Modes"
echo "======================================"
echo "Server Type: $SERVER_TYPE"
echo "Base URL: $BASE_URL"
echo ""

# Function to test endpoint
test_endpoint() {
    local url=$1
    local description=$2
    
    echo -n "Testing $description... "
    
    if curl -s -f "$url" > /dev/null 2>&1; then
        echo "✅ OK"
    else
        echo "❌ FAILED"
    fi
}

# Test health endpoints
echo "🏥 Health Checks:"
test_endpoint "$BASE_URL/health" "Basic health"
test_endpoint "$BASE_URL/api/v1/health/ai-models" "AI models health"
echo ""

# Test processing modes
echo "🔧 Processing Mode Tests:"
echo ""

# Test ICON mode
echo "📱 Testing ICON mode..."
if [ -f "animal_moods.jpeg" ]; then
    echo "Using animal_moods.jpeg for icon test"
    RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/extractions/" \
        -F "file=@animal_moods.jpeg" \
        -F "mode=icon" \
        -F "grid_rows=2" \
        -F "grid_cols=2")
    
    if [ $? -eq 0 ]; then
        JOB_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('jobId', 'none'))")
        echo "✅ Icon job created: $JOB_ID"
        
        # Wait and check status
        echo "⏳ Waiting for completion..."
        for i in {1..30}; do
            STATUS_RESPONSE=$(curl -s "$BASE_URL/api/v1/extractions/$JOB_ID")
            STATUS=$(echo "$STATUS_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('status', 'unknown'))")
            
            if [ "$STATUS" = "completed" ]; then
                echo "✅ Icon processing completed"
                break
            elif [ "$STATUS" = "failed" ]; then
                echo "❌ Icon processing failed"
                break
            fi
            
            sleep 2
        done
    else
        echo "❌ Icon job creation failed"
    fi
else
    echo "⚠️  No animal_moods.jpeg found, skipping icon test"
fi

echo ""

# Test PORTRAIT mode
echo "👤 Testing PORTRAIT mode..."
if [ -f "portrait.jpeg" ]; then
    echo "Using portrait.jpeg for portrait test"
    RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/extractions/" \
        -F "file=@portrait.jpeg" \
        -F "mode=portrait")
    
    if [ $? -eq 0 ]; then
        JOB_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('jobId', 'none'))")
        echo "✅ Portrait job created: $JOB_ID"
        
        # Wait and check status
        echo "⏳ Waiting for completion..."
        for i in {1..30}; do
            STATUS_RESPONSE=$(curl -s "$BASE_URL/api/v1/extractions/$JOB_ID")
            STATUS=$(echo "$STATUS_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('status', 'unknown'))")
            
            if [ "$STATUS" = "completed" ]; then
                echo "✅ Portrait processing completed"
                
                # Test background application
                echo "🎨 Testing background application..."
                BG_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/extractions/apply-background" \
                    -F "job_id=$JOB_ID" \
                    -F "background_type=color" \
                    -F "background_value=#FF0000")
                
                if [ $? -eq 0 ]; then
                    BG_JOB_ID=$(echo "$BG_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('jobId', 'none'))")
                    echo "✅ Background application job created: $BG_JOB_ID"
                else
                    echo "❌ Background application failed"
                fi
                
                break
            elif [ "$STATUS" = "failed" ]; then
                echo "❌ Portrait processing failed"
                break
            fi
            
            sleep 2
        done
    else
        echo "❌ Portrait job creation failed"
    fi
else
    echo "⚠️  No portrait.jpeg found, skipping portrait test"
fi

echo ""

# Test OBJECT mode
echo "🎯 Testing OBJECT mode..."
if [ -f "test_image.png" ]; then
    echo "Using test_image.png for object test"
    RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/extractions/" \
        -F "file=@test_image.png" \
        -F "mode=object")
    
    if [ $? -eq 0 ]; then
        JOB_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('jobId', 'none'))")
        echo "✅ Object job created: $JOB_ID"
        
        # Wait and check status
        echo "⏳ Waiting for completion..."
        for i in {1..30}; do
            STATUS_RESPONSE=$(curl -s "$BASE_URL/api/v1/extractions/$JOB_ID")
            STATUS=$(echo "$STATUS_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('status', 'unknown'))")
            
            if [ "$STATUS" = "completed" ]; then
                echo "✅ Object processing completed"
                break
            elif [ "$STATUS" = "failed" ]; then
                echo "❌ Object processing failed"
                break
            fi
            
            sleep 2
        done
    else
        echo "❌ Object job creation failed"
    fi
else
    echo "⚠️  No test_image.png found, skipping object test"
fi

echo ""
echo "🏁 Quick test completed!"
echo "For detailed testing, run: python3 test_modes_simple.py --url $BASE_URL"