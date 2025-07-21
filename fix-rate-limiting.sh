#!/bin/bash

echo "Fixing nginx rate limiting configuration..."

# Create a temporary nginx config without rate limiting for extraction polling
cat > nginx.production.conf.temp << 'EOF'
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Logging
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for" '
                    'rt=$request_time uct="$upstream_connect_time" '
                    'uht="$upstream_header_time" urt="$upstream_response_time"';

    access_log /var/log/nginx/access.log main;

    # Performance
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;

    # Rate limiting - increased limits
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=600r/m;
    limit_req_zone $binary_remote_addr zone=upload_limit:10m rate=60r/m;

    # Upstream backend
    upstream api_backend {
        server iconextractor_api:8000;
        keepalive 32;
    }

    # Upstream frontend
    upstream frontend {
        server iconextractor_frontend:80;
        keepalive 32;
    }

    # HTTP server
    server {
        listen 80;
        server_name _;

        # Max upload size
        client_max_body_size 100M;
        client_body_buffer_size 1M;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;

        # Health check
        location /health {
            proxy_pass http://api_backend/api/v1/health;
            access_log off;
        }

        # API endpoints
        location /api/ {
            # Rate limiting with higher limits
            limit_req zone=api_limit burst=100 nodelay;

            proxy_pass http://api_backend;
            proxy_http_version 1.1;
            
            # Headers
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header X-Request-ID $request_id;
            
            # Connection pooling
            proxy_set_header Connection "";
            
            # Disable buffering for SSE/WebSocket
            proxy_buffering off;
        }

        # Static content and docs
        location /api/docs {
            proxy_pass http://api_backend/api/docs;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location /api/redoc {
            proxy_pass http://api_backend/api/redoc;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        # WebSocket support
        location /ws {
            proxy_pass http://api_backend/ws$is_args$args;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket timeouts
            proxy_read_timeout 3600s;
            proxy_send_timeout 3600s;
        }

        # Frontend static files
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Security - block common exploits
        location ~ /\.(?!well-known) {
            deny all;
        }
    }
}
EOF

# Backup the original
cp nginx.production.conf nginx.production.conf.backup

# Replace with the fixed version
mv nginx.production.conf.temp nginx.production.conf

echo "Restarting nginx with fixed configuration..."
docker-compose -f docker-compose.production.yml restart nginx

echo "Done! Rate limiting has been adjusted:"
echo "- API rate limit: 600 requests/minute (10 req/sec)"
echo "- Upload rate limit: 60 requests/minute (1 req/sec)"
echo "- Burst capacity: 100 requests"
echo ""
echo "Your application should now work without 503 errors during polling."