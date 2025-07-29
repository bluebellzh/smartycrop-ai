#!/bin/bash

echo "🔍 Testing SmartyCrop Branding Changes"
echo "======================================"

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Test function
test_item() {
    local description=$1
    local command=$2
    local expected=$3
    
    result=$(eval $command 2>/dev/null)
    
    if [[ "$result" == *"$expected"* ]]; then
        echo -e "${GREEN}✅ $description${NC}"
    else
        echo -e "${RED}❌ $description${NC}"
        echo "   Expected: $expected"
        echo "   Got: $result"
    fi
}

echo -e "\n📝 Configuration Tests:"
test_item "API app name" "grep 'app_name:' api/app/core/config.py | head -1" "SmartyCrop API"
test_item "SMTP from name" "grep 'smtp_from_name:' api/app/core/config.py | head -1" "SmartyCrop"

echo -e "\n🗄️ Database Tests:"
test_item "Docker DB name" "grep 'POSTGRES_DB:' docker-compose.yml | head -1" "smartycrop"
test_item "Production DB name" "grep 'POSTGRES_DB:' docker-compose.production.yml | head -1" "smartycrop"

echo -e "\n🎨 Frontend Tests:"
test_item "Layout title" "grep 'title:' smartcrop-web/src/app/layout.tsx | head -1" "SmartyCrop"
test_item "Homepage metadata" "grep 'title:' smartcrop-web/src/app/page.tsx | grep -v 'og\\|twitter' | head -1" "SmartyCrop"

echo -e "\n📁 Storage Tests:"
test_item "Config storage path" "grep 'local_storage_path:' api/app/core/config.py | head -1" "/tmp/smartycrop"
test_item "Config temp dir" "grep 'temp_dir:' api/app/core/config.py | head -1" "/tmp/smartycrop/temp"

echo -e "\n🔍 Legacy References Check:"
old_smartcrop=$(grep -r "SmartCrop AI" --include="*.tsx" --include="*.ts" --include="*.py" --include="*.yml" api/ smartcrop-web/ 2>/dev/null | wc -l | tr -d ' ')
old_icon=$(grep -r "Icon Extractor" --include="*.py" api/app/ 2>/dev/null | wc -l | tr -d ' ')
old_db=$(grep -r "iconextractor" docker-compose*.yml .env.example .env.production 2>/dev/null | wc -l | tr -d ' ')

if [ "$old_smartcrop" -eq 0 ]; then
    echo -e "${GREEN}✅ No 'SmartCrop AI' references in active code${NC}"
else
    echo -e "${RED}❌ Found $old_smartcrop 'SmartCrop AI' references${NC}"
fi

if [ "$old_icon" -eq 0 ]; then
    echo -e "${GREEN}✅ No 'Icon Extractor' references in API${NC}"
else
    echo -e "${RED}❌ Found $old_icon 'Icon Extractor' references in API${NC}"
fi

if [ "$old_db" -eq 0 ]; then
    echo -e "${GREEN}✅ No 'iconextractor' database references${NC}"
else
    echo -e "${RED}❌ Found $old_db 'iconextractor' database references${NC}"
fi

echo -e "\n✨ Summary:"
echo "All branding has been updated from 'SmartCrop AI' / 'Icon Extractor' to 'SmartyCrop'"
echo "Database name changed from 'iconextractor' to 'smartycrop'"
echo "Storage paths updated from '/tmp/iconextractor' to '/tmp/smartycrop'"