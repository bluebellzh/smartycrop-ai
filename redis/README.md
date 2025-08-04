# Redis Configuration

This directory contains Redis configuration files for different environments.

## Files

- `redis.dev.conf` - Development configuration (no persistence, optimized for speed)
- `redis.prod.conf` - Production configuration (AOF + RDB persistence, security enabled)

## Development Mode

The development configuration:
- Disables all persistence (no AOF, no RDB snapshots)
- Sets memory limit to 512MB
- Optimized for fast restarts and development workflow
- No password required

## Production Mode

The production configuration:
- Enables AOF with `appendfsync everysec` for durability
- Configures RDB snapshots at regular intervals
- Sets memory limit to 2GB with LRU eviction
- Requires password authentication
- Disables dangerous commands
- Enables syslog logging

## Usage

### Development (default)
```bash
docker-compose up -d
```

### Production
```bash
# Set required environment variables
export REDIS_PASSWORD=your-secure-password
export REDIS_DATA_PATH=/path/to/redis/data

# Use production config
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Monitoring

To monitor Redis performance:
```bash
# Check memory usage
docker-compose exec redis redis-cli INFO memory

# Check persistence status
docker-compose exec redis redis-cli INFO persistence

# Monitor in real-time
docker-compose exec redis redis-cli --stat
```

## Troubleshooting

If you encounter "No space left on device" errors:

1. Check disk space: `df -h`
2. Check Redis memory: `docker-compose exec redis redis-cli INFO memory`
3. Force AOF rewrite: `docker-compose exec redis redis-cli BGREWRITEAOF`
4. Clear old RDB files: Check `/data` directory in container

## Backup

For production, regularly backup the Redis data:
```bash
# Create backup
docker-compose exec redis redis-cli BGSAVE

# Copy RDB file
docker cp iconextractor-redis-1:/data/dump.rdb ./backups/redis-$(date +%Y%m%d).rdb
```