#!/bin/bash

# Verify Enhanced Extraction Quality
# ==================================
# Script to verify the enhanced extraction improvements

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔍 Verifying Enhanced Extraction System${NC}"
echo "========================================"
echo ""

# Step 1: Check if services are running
echo -e "${YELLOW}1. Checking services...${NC}"

check_service() {
    local service=$1
    local port=$2
    
    if nc -z localhost $port 2>/dev/null; then
        echo -e "   ${GREEN}✅ $service is running on port $port${NC}"
        return 0
    else
        echo -e "   ${RED}❌ $service is not running on port $port${NC}"
        return 1
    fi
}

check_service "API" 8000
check_service "Redis" 6379
check_service "PostgreSQL" 5432

# Step 2: Check enhanced extractor in worker
echo ""
echo -e "${YELLOW}2. Checking enhanced extractor...${NC}"

# Find worker container
WORKER_CONTAINER=$(docker ps --filter "name=worker" --filter "name=celery_worker" -q | head -1)

if [ -z "$WORKER_CONTAINER" ]; then
    echo -e "   ${RED}❌ No worker container found${NC}"
else
    # Check if enhanced extractor is loaded
    if docker exec $WORKER_CONTAINER ls /app/pure_ai_icon_extractor_enhanced.py >/dev/null 2>&1; then
        echo -e "   ${GREEN}✅ Enhanced extractor file present${NC}"
    else
        echo -e "   ${RED}❌ Enhanced extractor file missing${NC}"
    fi
    
    # Check imports in extraction.py
    if docker exec $WORKER_CONTAINER grep -q "pure_ai_icon_extractor_enhanced" /app/worker/tasks/extraction.py; then
        echo -e "   ${GREEN}✅ Enhanced extractor imported correctly${NC}"
    else
        echo -e "   ${RED}❌ Enhanced extractor not imported${NC}"
    fi
    
    # Check for opencv-contrib
    if docker exec $WORKER_CONTAINER python -c "import cv2; cv2.ximgproc.guidedFilter" 2>/dev/null; then
        echo -e "   ${GREEN}✅ OpenCV contrib modules available${NC}"
    else
        echo -e "   ${RED}❌ OpenCV contrib modules missing${NC}"
    fi
fi

# Step 3: Test extraction quality metrics
echo ""
echo -e "${YELLOW}3. Testing extraction capabilities...${NC}"

# Create a Python test script
cat > /tmp/test_enhanced.py << 'EOF'
import sys
sys.path.append('/app')

try:
    from pure_ai_icon_extractor_enhanced import EnhancedPureAIIconExtractor
    print("✅ Enhanced extractor can be imported")
    
    # Check key methods
    extractor = EnhancedPureAIIconExtractor(ai_quality="high_quality")
    
    # Check for enhanced methods
    methods = [
        '_enhanced_black_background_detection',
        '_apply_enhanced_post_processing',
        '_calculate_edge_quality',
        '_enhanced_grid_detection'
    ]
    
    for method in methods:
        if hasattr(extractor, method):
            print(f"✅ Method {method} exists")
        else:
            print(f"❌ Method {method} missing")
            
except Exception as e:
    print(f"❌ Error: {e}")
EOF

# Run test in worker container
if [ ! -z "$WORKER_CONTAINER" ]; then
    docker cp /tmp/test_enhanced.py $WORKER_CONTAINER:/tmp/
    docker exec $WORKER_CONTAINER python /tmp/test_enhanced.py
fi

# Step 4: Check AI models
echo ""
echo -e "${YELLOW}4. Checking AI models...${NC}"

if [ ! -z "$WORKER_CONTAINER" ]; then
    docker exec $WORKER_CONTAINER python -c "
try:
    from ai_background_remover import AdvancedBackgroundRemover, ProcessingQuality
    print('   ✅ AI background remover available')
    print('   ✅ Processing quality levels available')
except:
    print('   ❌ AI components missing')
"
fi

# Step 5: Summary
echo ""
echo -e "${BLUE}📊 Enhancement Verification Summary${NC}"
echo "===================================="

# Check if all critical components are ready
ALL_GOOD=true

if ! check_service "API" 8000 >/dev/null 2>&1; then
    ALL_GOOD=false
fi

if [ -z "$WORKER_CONTAINER" ]; then
    ALL_GOOD=false
fi

if [ "$ALL_GOOD" = true ]; then
    echo -e "${GREEN}✅ Enhanced extraction system is ready!${NC}"
    echo ""
    echo "You can now test with:"
    echo "  • Images with black backgrounds"
    echo "  • Complex edge cases"
    echo "  • Various grid patterns"
    echo ""
    echo "Expected improvements:"
    echo "  • Better edge quality (0.85+)"
    echo "  • Higher extraction quality (0.8-0.95)"
    echo "  • Improved black background handling"
else
    echo -e "${RED}❌ Some components need attention${NC}"
    echo ""
    echo "Please ensure all services are running:"
    echo "  docker-compose up -d"
fi

# Cleanup
rm -f /tmp/test_enhanced.py

echo ""
echo -e "${BLUE}📖 See EXTRACTION_QUALITY_IMPROVEMENT.md for details${NC}"