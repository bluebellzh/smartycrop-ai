#!/bin/bash

echo "🧪 Testing Final Background Removal Implementation"
echo "=================================================="

# Test directly
echo -e "\n1️⃣ Testing script directly..."
python3 ai_background_remover_lite.py portrait.jpeg -o direct_test.png 2>&1 | grep -E "(AGGRESSIVE|portrait|smoothing)" | tail -5

# Check if server is running
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo -e "\n2️⃣ Testing through API..."
    
    # Create test request
    RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/extractions/remove-background \
        -F "file=@portrait.jpeg" \
        -F "output_format=png")
    
    JOB_ID=$(echo $RESPONSE | grep -o '"job_id":"[^"]*' | sed 's/"job_id":"//')
    
    if [ ! -z "$JOB_ID" ]; then
        echo "   Job created: $JOB_ID"
        echo "   Waiting for processing..."
        sleep 5
        
        # Check result
        if [ -f "storage/results/$JOB_ID/background_removed.png" ]; then
            echo "   ✅ Result created successfully"
            cp "storage/results/$JOB_ID/background_removed.png" api_test_result.png
            echo "   📁 Copied to: api_test_result.png"
        else
            echo "   ❌ Result not found"
        fi
    fi
else
    echo -e "\n⚠️  API not running. Start with: ./start-lite.sh"
fi

echo -e "\n📊 Results:"
echo "   - direct_test.png - Direct script output"
echo "   - api_test_result.png - API output (if server running)"
echo ""
echo "The edges should now be MUCH smoother with aggressive feathering!"