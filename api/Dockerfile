FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including execstack for ONNX fix
RUN apt-get update && apt-get install -y \
    build-essential \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libpq-dev \
    curl \
    execstack \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Build args for pip configuration
ARG PIP_TIMEOUT=300
ARG PIP_RETRIES=5

# Upgrade pip first
RUN pip install --upgrade pip

# Install Python dependencies with better error handling
RUN pip install --no-cache-dir \
    --timeout=${PIP_TIMEOUT} \
    --retries=${PIP_RETRIES} \
    -r requirements.txt

# Fix ONNX runtime executable stack issue
RUN find /usr/local/lib/python3.11/site-packages/onnxruntime -name "*.so" -exec execstack -c {} \; 2>/dev/null || true

# Copy application code
COPY . .

# Copy entrypoint scripts
COPY entrypoint.sh /app/entrypoint.sh
COPY init_alembic.py /app/init_alembic.py
RUN chmod +x /app/entrypoint.sh

# Create necessary directories
RUN mkdir -p /tmp/smartycrop

# Expose port
EXPOSE 8000

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Default command - use entrypoint script to handle migrations
CMD ["/app/entrypoint.sh"]