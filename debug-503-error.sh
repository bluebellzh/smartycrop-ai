#!/bin/bash

# Debug 503 Service Unavailable Error
# ====================================
# Diagnoses and fixes common causes of 503 errors

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔍 Debugging 503 Service Unavailable Error${NC}"
echo "=========================================="
echo ""

# Determine compose file
COMPOSE_FILE="docker-compose.yml"
if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
fi

# Step 1: Check if services are running
echo -e "${YELLOW}1. Checking service status...${NC}"

check_service() {
    local service=$1
    local status=$(docker-compose -f $COMPOSE_FILE ps $service 2>/dev/null | grep -c "Up" || echo "0")
    
    if [ "$status" -gt 0 ]; then
        echo -e "   ${GREEN}✅ $service is running${NC}"
        return 0
    else
        echo -e "   ${RED}❌ $service is NOT running${NC}"
        return 1
    fi
}

SERVICES_OK=true
check_service "api" || SERVICES_OK=false
check_service "worker" || check_service "celery_worker" || SERVICES_OK=false
check_service "postgres" || SERVICES_OK=false
check_service "redis" || SERVICES_OK=false

# Step 2: Check container health
echo ""
echo -e "${YELLOW}2. Checking container health...${NC}"

# Get unhealthy containers
UNHEALTHY=$(docker ps --filter "health=unhealthy" --format "table {{.Names}}\t{{.Status}}" | grep -v NAMES || true)

if [ -z "$UNHEALTHY" ]; then
    echo -e "   ${GREEN}✅ All containers are healthy${NC}"
else
    echo -e "   ${RED}❌ Unhealthy containers found:${NC}"
    echo "$UNHEALTHY"
fi

# Step 3: Check API logs for errors
echo ""
echo -e "${YELLOW}3. Checking API logs...${NC}"

API_ERRORS=$(docker-compose -f $COMPOSE_FILE logs --tail=50 api 2>&1 | grep -iE "error|exception|failed|refused" | tail -5 || true)

if [ -z "$API_ERRORS" ]; then
    echo -e "   ${GREEN}✅ No recent errors in API logs${NC}"
else
    echo -e "   ${RED}❌ Recent API errors:${NC}"
    echo "$API_ERRORS" | sed 's/^/     /'
fi

# Step 4: Check worker logs
echo ""
echo -e "${YELLOW}4. Checking worker logs...${NC}"

WORKER_SERVICE="worker"
if [ "$1" == "--production" ]; then
    WORKER_SERVICE="celery_worker"
fi

WORKER_ERRORS=$(docker-compose -f $COMPOSE_FILE logs --tail=50 $WORKER_SERVICE 2>&1 | grep -iE "error|exception|failed|import" | tail -5 || true)

if [ -z "$WORKER_ERRORS" ]; then
    echo -e "   ${GREEN}✅ No recent errors in worker logs${NC}"
else
    echo -e "   ${RED}❌ Recent worker errors:${NC}"
    echo "$WORKER_ERRORS" | sed 's/^/     /'
fi

# Step 5: Check database connectivity
echo ""
echo -e "${YELLOW}5. Testing database connection...${NC}"

DB_TEST=$(docker-compose -f $COMPOSE_FILE exec -T postgres psql -U postgres -d iconextractor -c "SELECT 1" 2>&1 || echo "FAILED")

if echo "$DB_TEST" | grep -q "1"; then
    echo -e "   ${GREEN}✅ Database connection OK${NC}"
else
    echo -e "   ${RED}❌ Database connection failed${NC}"
    echo "   Error: $DB_TEST"
fi

# Step 6: Check Redis connectivity
echo ""
echo -e "${YELLOW}6. Testing Redis connection...${NC}"

REDIS_TEST=$(docker-compose -f $COMPOSE_FILE exec -T redis redis-cli ping 2>&1 || echo "FAILED")

if [ "$REDIS_TEST" == "PONG" ]; then
    echo -e "   ${GREEN}✅ Redis connection OK${NC}"
else
    echo -e "   ${RED}❌ Redis connection failed${NC}"
    echo "   Error: $REDIS_TEST"
fi

# Step 7: Check disk space
echo ""
echo -e "${YELLOW}7. Checking disk space...${NC}"

DISK_USAGE=$(df -h / | tail -1 | awk '{print $5}' | sed 's/%//')

if [ "$DISK_USAGE" -lt 90 ]; then
    echo -e "   ${GREEN}✅ Disk usage: ${DISK_USAGE}%${NC}"
else
    echo -e "   ${RED}❌ Disk usage critical: ${DISK_USAGE}%${NC}"
fi

# Step 8: Proposed fixes
echo ""
echo -e "${BLUE}🔧 Proposed Fixes:${NC}"
echo "=================="

if [ "$SERVICES_OK" = false ]; then
    echo -e "${YELLOW}➜ Start stopped services:${NC}"
    echo "  docker-compose -f $COMPOSE_FILE up -d"
    echo ""
fi

if [ ! -z "$WORKER_ERRORS" ]; then
    echo -e "${YELLOW}➜ Restart worker to fix import errors:${NC}"
    echo "  docker-compose -f $COMPOSE_FILE restart $WORKER_SERVICE"
    echo ""
fi

if [ "$DISK_USAGE" -gt 90 ]; then
    echo -e "${YELLOW}➜ Free up disk space:${NC}"
    echo "  docker system prune -f"
    echo "  docker volume prune -f"
    echo ""
fi

# Step 9: Quick fix attempt
if [ "$2" == "--fix" ]; then
    echo -e "${YELLOW}🔧 Attempting automatic fixes...${NC}"
    
    # Restart services
    echo "Restarting services..."
    docker-compose -f $COMPOSE_FILE restart api $WORKER_SERVICE
    
    # Wait for services to start
    echo "Waiting for services to be ready..."
    sleep 15
    
    # Check if API is responding
    if curl -f -s http://localhost:8000/api/v1/health >/dev/null; then
        echo -e "${GREEN}✅ API is now responding!${NC}"
    else
        echo -e "${RED}❌ API still not responding${NC}"
    fi
fi

# Summary
echo ""
echo -e "${BLUE}📊 Summary:${NC}"
echo "==========="

if [ "$SERVICES_OK" = true ] && [ -z "$API_ERRORS" ] && [ -z "$WORKER_ERRORS" ]; then
    echo -e "${GREEN}✅ Services appear to be running correctly${NC}"
    echo ""
    echo "Try these additional steps:"
    echo "1. Clear browser cache and reload"
    echo "2. Check nginx logs: docker-compose logs nginx"
    echo "3. Restart all services: docker-compose restart"
else
    echo -e "${RED}❌ Issues detected - see fixes above${NC}"
    echo ""
    echo "To apply automatic fixes, run:"
    echo "  $0 $1 --fix"
fi

echo ""
echo "For detailed logs:"
echo "  docker-compose -f $COMPOSE_FILE logs -f api worker"