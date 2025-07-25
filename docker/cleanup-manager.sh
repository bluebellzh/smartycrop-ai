#!/bin/bash
# Docker-based cleanup management script for IconExtractor

set -e

# Configuration
COMPOSE_FILE="docker-compose.yml"
POSTGRES_CONTAINER="iconextractor-postgres-1"
API_CONTAINER="iconextractor-api-1"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

success() {
    echo -e "${GREEN}✅ $1${NC}"
}

warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if Docker is running
check_docker() {
    if ! docker info >/dev/null 2>&1; then
        error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
}

# Check if containers are running
check_containers() {
    if ! docker ps --format "table {{.Names}}" | grep -q "$POSTGRES_CONTAINER"; then
        error "PostgreSQL container is not running. Please start with: docker-compose up -d"
        exit 1
    fi
}

# Execute SQL in PostgreSQL container
exec_sql() {
    docker exec -i "$POSTGRES_CONTAINER" psql -U postgres -d iconextractor -t -c "$1" 2>/dev/null
}

# Show usage
usage() {
    cat << EOF
IconExtractor Cleanup Manager

Usage: $0 [COMMAND] [OPTIONS]

Commands:
    status              Show current database and cleanup status
    cleanup [DAYS]      Run cleanup (default: 7 days retention)
    dry-run [DAYS]      Show what would be cleaned without deleting
    analytics [PERIOD]  Generate analytics report (day|week|month)
    schedule            Show cleanup schedule
    logs                Show cleanup logs from Celery
    health              Check cleanup system health

Options:
    -h, --help         Show this help message

Examples:
    $0 status                    # Show current status
    $0 cleanup 14               # Clean jobs older than 14 days
    $0 dry-run                  # See what would be cleaned (7 days)
    $0 analytics week           # Generate weekly analytics
    $0 logs                     # Show recent cleanup logs

EOF
}

# Show current status
show_status() {
    log "Checking database status..."
    
    # Check if analytics tables exist
    analytics_exists=$(exec_sql "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'extraction_analytics')")
    if [[ "$analytics_exists" == "t" ]]; then
        success "Analytics system is installed"
    else
        error "Analytics system not found. Please run: docker-compose down && docker-compose up -d"
        return 1
    fi
    
    # Get job counts
    total_jobs=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs")
    old_jobs_7d=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs WHERE created_at < NOW() - INTERVAL '7 days'")
    old_jobs_30d=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs WHERE created_at < NOW() - INTERVAL '30 days'")
    
    # Get analytics counts
    analytics_rows=$(exec_sql "SELECT COUNT(*) FROM extraction_analytics")
    analytics_days=$(exec_sql "SELECT COUNT(DISTINCT date) FROM extraction_analytics")
    
    echo ""
    echo "📊 Database Status:"
    echo "  Total extraction jobs: $total_jobs"
    echo "  Jobs > 7 days old: $old_jobs_7d"
    echo "  Jobs > 30 days old: $old_jobs_30d"
    echo "  Analytics rows: $analytics_rows"
    echo "  Analytics coverage: $analytics_days days"
    
    # Show last cleanup
    last_cleanup=$(exec_sql "SELECT MAX(created_at) FROM extraction_analytics WHERE created_at > NOW() - INTERVAL '25 hours'")
    if [[ -n "$last_cleanup" && "$last_cleanup" != "" ]]; then
        echo "  Last aggregation: $last_cleanup"
        success "System is healthy"
    else
        warning "No recent aggregation found. Cleanup may not be running."
    fi
}

# Run cleanup
run_cleanup() {
    local retention_days=${1:-7}
    local dry_run=${2:-false}
    
    log "Running cleanup with ${retention_days}-day retention..."
    
    if [[ "$dry_run" == "true" ]]; then
        log "DRY RUN - No data will be deleted"
        
        # Show what would be cleaned
        old_jobs=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs WHERE created_at < NOW() - INTERVAL '${retention_days} days'")
        if [[ "$old_jobs" -gt 0 ]]; then
            echo "Would delete $old_jobs jobs older than $retention_days days"
            
            # Show distribution
            exec_sql "
                SELECT 
                    CASE 
                        WHEN created_at > NOW() - INTERVAL '$retention_days days' THEN '< $retention_days days'
                        WHEN created_at > NOW() - INTERVAL '$(($retention_days * 2)) days' THEN '$retention_days-$((retention_days * 2)) days'
                        ELSE '> $((retention_days * 2)) days'
                    END as age_group,
                    COUNT(*) as count
                FROM extraction_jobs
                GROUP BY age_group
                ORDER BY age_group
            " | while read line; do
                echo "  $line"
            done
        else
            success "No jobs to delete"
        fi
    else
        # Run actual cleanup
        result=$(exec_sql "SELECT * FROM cleanup_old_extraction_jobs($retention_days)")
        if [[ -n "$result" ]]; then
            echo "Cleanup results: $result"
            success "Cleanup completed"
        else
            error "Cleanup failed"
            return 1
        fi
    fi
}

# Generate analytics report
generate_analytics() {
    local period=${1:-day}
    local days=${2:-30}
    
    log "Generating ${period}ly analytics report (last $days days)..."
    
    case $period in
        day)
            exec_sql "
                SELECT 
                    date,
                    SUM(total_jobs) as jobs,
                    SUM(successful_jobs) as success,
                    SUM(failed_jobs) as failed,
                    ROUND(SUM(successful_jobs)::numeric / NULLIF(SUM(total_jobs), 0) * 100, 1) as success_rate,
                    SUM(total_points_used) as points
                FROM extraction_analytics_daily
                WHERE date >= CURRENT_DATE - INTERVAL '$days days'
                GROUP BY date
                ORDER BY date DESC
                LIMIT 10
            "
            ;;
        week)
            exec_sql "
                SELECT 
                    DATE_TRUNC('week', date) as week,
                    SUM(total_jobs) as jobs,
                    SUM(successful_jobs) as success,
                    SUM(failed_jobs) as failed,
                    ROUND(SUM(successful_jobs)::numeric / NULLIF(SUM(total_jobs), 0) * 100, 1) as success_rate,
                    SUM(total_points_used) as points
                FROM extraction_analytics_daily
                WHERE date >= CURRENT_DATE - INTERVAL '$days days'
                GROUP BY DATE_TRUNC('week', date)
                ORDER BY week DESC
                LIMIT 4
            "
            ;;
        month)
            exec_sql "
                SELECT 
                    month,
                    SUM(total_jobs) as jobs,
                    SUM(successful_jobs) as success,
                    SUM(failed_jobs) as failed,
                    ROUND(SUM(successful_jobs)::numeric / NULLIF(SUM(total_jobs), 0) * 100, 1) as success_rate,
                    SUM(total_points_used) as points
                FROM extraction_analytics_monthly
                GROUP BY month
                ORDER BY month DESC
                LIMIT 6
            "
            ;;
        *)
            error "Invalid period. Use: day, week, or month"
            return 1
            ;;
    esac
}

# Show cleanup schedule
show_schedule() {
    log "Cleanup schedule (from Celery Beat):"
    echo ""
    echo "📅 Scheduled Tasks:"
    echo "  • Daily cleanup: 3:00 AM (7-day retention)"
    echo "  • Analytics aggregation: Every 30 minutes"
    echo "  • Weekly reports: Mondays at 9:00 AM"
    echo "  • Monthly reports: 1st of month at 9:00 AM"
    echo ""
    
    # Check if beat is running
    if docker ps --format "table {{.Names}}" | grep -q "beat"; then
        success "Celery Beat is running"
    else
        warning "Celery Beat is not running. Scheduled tasks won't execute."
        echo "  Start with: docker-compose up -d beat"
    fi
}

# Show cleanup logs
show_logs() {
    log "Recent cleanup logs from Celery..."
    
    # Try to get logs from beat and worker containers
    if docker ps --format "table {{.Names}}" | grep -q "beat"; then
        echo ""
        echo "=== Celery Beat Logs ==="
        docker logs --tail=50 iconextractor-beat-1 2>/dev/null | grep -i "cleanup\|analytics" || echo "No cleanup logs found"
    fi
    
    if docker ps --format "table {{.Names}}" | grep -q "worker"; then
        echo ""
        echo "=== Celery Worker Logs ==="
        docker logs --tail=50 iconextractor-worker-1 2>/dev/null | grep -i "cleanup\|analytics" || echo "No cleanup logs found"
    fi
}

# Check system health
check_health() {
    log "Checking cleanup system health..."
    
    local issues=0
    
    # Check containers
    if docker ps --format "table {{.Names}}" | grep -q "$POSTGRES_CONTAINER"; then
        success "PostgreSQL container running"
    else
        error "PostgreSQL container not running"
        ((issues++))
    fi
    
    if docker ps --format "table {{.Names}}" | grep -q "beat"; then
        success "Celery Beat running"
    else
        warning "Celery Beat not running (scheduled cleanup disabled)"
        ((issues++))
    fi
    
    if docker ps --format "table {{.Names}}" | grep -q "worker"; then
        success "Celery Worker running"
    else
        error "Celery Worker not running"
        ((issues++))
    fi
    
    # Check analytics system
    analytics_exists=$(exec_sql "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'extraction_analytics')")
    if [[ "$analytics_exists" == "t" ]]; then
        success "Analytics tables exist"
    else
        error "Analytics tables missing"
        ((issues++))
    fi
    
    # Check functions
    cleanup_exists=$(exec_sql "SELECT EXISTS (SELECT FROM pg_proc WHERE proname = 'cleanup_old_extraction_jobs')")
    if [[ "$cleanup_exists" == "t" ]]; then
        success "Cleanup functions exist"
    else
        error "Cleanup functions missing"
        ((issues++))
    fi
    
    echo ""
    if [[ $issues -eq 0 ]]; then
        success "All systems healthy"
    else
        error "$issues issues found"
        echo ""
        echo "To fix issues:"
        echo "  1. Restart services: docker-compose down && docker-compose up -d"
        echo "  2. Check logs: $0 logs"
        echo "  3. Manual cleanup: $0 cleanup"
    fi
}

# Main script
main() {
    check_docker
    
    case "${1:-status}" in
        status)
            check_containers
            show_status
            ;;
        cleanup)
            check_containers
            run_cleanup "$2" false
            ;;
        dry-run)
            check_containers
            run_cleanup "$2" true
            ;;
        analytics)
            check_containers
            generate_analytics "$2" "$3"
            ;;
        schedule)
            show_schedule
            ;;
        logs)
            show_logs
            ;;
        health)
            check_health
            ;;
        -h|--help|help)
            usage
            ;;
        *)
            error "Unknown command: $1"
            usage
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"