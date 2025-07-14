# Makefile for Icon Extractor

.PHONY: help lite lite-docker full full-docker test clean

help:
	@echo "Icon Extractor - Available Commands"
	@echo "=================================="
	@echo "make lite        - Run lite version (no S3, local storage)"
	@echo "make lite-docker - Run lite version with Docker"
	@echo "make full        - Run full version (requires S3, Redis, PostgreSQL)"
	@echo "make full-docker - Run full version with Docker"
	@echo "make test        - Run tests"
	@echo "make clean       - Clean up generated files"
	@echo ""
	@echo "Lite version stores everything locally and requires minimal setup."
	@echo "Full version uses S3 for storage and provides better scalability."

# Lite version - minimal dependencies
lite:
	@echo "Starting Icon Extractor - Lite Version"
	@./start-lite.sh

lite-docker:
	@echo "Starting Icon Extractor - Lite Version (Docker)"
	@docker-compose -f docker-compose.lite.yml up --build

lite-docker-down:
	@docker-compose -f docker-compose.lite.yml down

# Full version - all features
full:
	@echo "Starting Icon Extractor - Full Version"
	@echo "Make sure you have Redis, PostgreSQL, and S3 configured!"
	@cd api && make run-all

full-docker:
	@echo "Starting Icon Extractor - Full Version (Docker)"
	@docker-compose up --build

full-docker-down:
	@docker-compose down

# Testing
test:
	@echo "Running validation tests..."
	@python test_final_validation.py

test-extraction:
	@echo "Testing icon extraction..."
	@python perfect-icon-extractor.py icons.jpeg -g 3 4

# Database operations
db-init:
	@echo "Initializing database..."
	@cd api && alembic upgrade head

db-reset:
	@echo "Resetting database..."
	@cd api && alembic downgrade base && alembic upgrade head

# Cleanup
clean:
	@echo "Cleaning up..."
	@rm -rf storage/*
	@rm -rf validation_*
	@rm -rf test_*
	@rm -rf perfect_icons
	@rm -rf __pycache__
	@find . -name "*.pyc" -delete
	@find . -name ".pytest_cache" -type d -exec rm -rf {} +

clean-all: clean
	@echo "Deep cleaning..."
	@rm -rf data/*
	@rm -rf logs/*
	@cd api && rm -rf venv
	@cd frontend && rm -rf node_modules

# Development helpers
install-deps:
	@echo "Installing all dependencies..."
	@cd api && pip install -r requirements.txt
	@cd frontend && npm install

format:
	@echo "Formatting code..."
	@cd api && black . --exclude venv
	@cd api && isort . --skip venv

lint:
	@echo "Linting code..."
	@cd api && flake8 . --exclude venv
	@cd api && mypy . --exclude venv

# Status check
status:
	@echo "Checking service status..."
	@curl -s http://localhost:8000/health | jq . || echo "API not running"
	@curl -s http://localhost:3000 > /dev/null && echo "Frontend: Running ✅" || echo "Frontend: Not running ❌"

# Docker Commands
docker-build:
	@echo "🔨 Building Docker images..."
	@docker-compose build

docker-logs:
	@docker-compose logs -f

docker-stop:
	@docker-compose down

# Installation Commands
install-deps:
	@echo "📦 Installing all dependencies..."
	@pip install -r requirements.txt 2>/dev/null || pip install pillow numpy opencv-python-headless scipy scikit-learn
	@pip install fastapi uvicorn[standard] aiofiles sqlalchemy aiosqlite pydantic python-multipart
	@[ -d "frontend" ] && cd frontend && npm install || true

# Quick Start
quickstart: install-deps lite
	@echo "🎉 Icon Extractor is ready!"
	@echo "Visit http://localhost:8000/docs to start extracting icons"