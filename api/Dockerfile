FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    curl \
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

# Copy application code
COPY . .

# Copy production environment file (this will be mounted via volume)

# Create necessary directories
RUN mkdir -p /tmp/iconextractor

# Expose port
EXPOSE 8000

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Default command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]