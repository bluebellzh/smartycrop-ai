# Makefile for SmartyCrop E2E Testing

.PHONY: help
help:
	@echo "Available commands:"
	@echo "  make test-setup      - Set up test environment"
	@echo "  make test-backend    - Run backend E2E tests"
	@echo "  make test-frontend   - Run frontend E2E tests"
	@echo "  make test-all        - Run all E2E tests"
	@echo "  make test-cleanup    - Clean up test data"
	@echo "  make mailhog-start   - Start MailHog for email testing"
	@echo "  make mailhog-stop    - Stop MailHog"

# Test environment setup
.PHONY: test-setup
test-setup:
	@echo "Setting up test environment..."
	# Create test database
	@docker-compose exec postgres createdb -U postgres smartycrop_test || true
	# Run migrations on test database
	@cd api && DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost/smartycrop_test alembic upgrade head
	# Install test dependencies
	@cd api && pip install pytest pytest-asyncio httpx
	@cd smartcrop-web && npm install -D @playwright/test
	@cd smartcrop-web && npx playwright install
	@echo "Test environment ready!"

# Start services for testing
.PHONY: test-services-start
test-services-start:
	@echo "Starting test services..."
	@docker-compose up -d postgres redis mailhog
	@echo "Waiting for services to be ready..."
	@sleep 5
	@echo "Services started!"

# Stop test services
.PHONY: test-services-stop
test-services-stop:
	@echo "Stopping test services..."
	@docker-compose stop postgres redis mailhog
	@echo "Services stopped!"

# Run backend E2E tests
.PHONY: test-backend
test-backend: test-services-start
	@echo "Running backend E2E tests..."
	@cd api && python -m pytest tests/e2e/test_email_validation_flow.py -v --tb=short

# Run frontend E2E tests
.PHONY: test-frontend
test-frontend: test-services-start
	@echo "Running frontend E2E tests..."
	@cd smartcrop-web && npx playwright test

# Run all E2E tests
.PHONY: test-all
test-all: test-services-start test-backend test-frontend
	@echo "All tests completed!"

# Run specific test file
.PHONY: test-file
test-file: test-services-start
	@echo "Running specific test file: $(FILE)"
	@if [ -z "$(FILE)" ]; then \
		echo "Error: Please specify FILE=path/to/test"; \
		exit 1; \
	fi
	@if [[ "$(FILE)" == *.py ]]; then \
		cd api && python -m pytest $(FILE) -v; \
	elif [[ "$(FILE)" == *.spec.ts ]]; then \
		cd smartcrop-web && npx playwright test $(FILE); \
	else \
		echo "Error: Unknown test file type"; \
		exit 1; \
	fi

# Clean up test data
.PHONY: test-cleanup
test-cleanup:
	@echo "Cleaning up test data..."
	# Clear test database
	@docker-compose exec postgres psql -U postgres -d smartycrop_test -c "TRUNCATE TABLE users, email_verification_tokens, points_transactions CASCADE;" || true
	# Clear Redis test data
	@docker-compose exec redis redis-cli -n 15 FLUSHDB || true
	@echo "Test data cleaned!"

# MailHog specific commands
.PHONY: mailhog-start
mailhog-start:
	@echo "Starting MailHog..."
	@docker-compose up -d mailhog
	@echo "MailHog started!"
	@echo "SMTP: localhost:1025"
	@echo "Web UI: http://localhost:8025"

.PHONY: mailhog-stop
mailhog-stop:
	@echo "Stopping MailHog..."
	@docker-compose stop mailhog
	@echo "MailHog stopped!"

# Run tests in watch mode
.PHONY: test-watch-backend
test-watch-backend: test-services-start
	@echo "Running backend tests in watch mode..."
	@cd api && python -m pytest tests/e2e/test_email_validation_flow.py -v --tb=short --looponfail

.PHONY: test-watch-frontend
test-watch-frontend: test-services-start
	@echo "Running frontend tests in watch mode..."
	@cd smartcrop-web && npx playwright test --ui

# Generate test report
.PHONY: test-report
test-report:
	@echo "Generating test reports..."
	@cd smartcrop-web && npx playwright show-report
	
# Run tests with coverage
.PHONY: test-coverage
test-coverage: test-services-start
	@echo "Running tests with coverage..."
	@cd api && python -m pytest tests/e2e/test_email_validation_flow.py --cov=app --cov-report=html
	@echo "Coverage report generated at api/htmlcov/index.html"

# Quick smoke test
.PHONY: test-smoke
test-smoke: test-services-start
	@echo "Running smoke tests..."
	@cd api && python -m pytest tests/e2e/test_email_validation_flow.py::TestEmailValidationFlow::test_full_registration_and_verification_flow -v
	@cd smartcrop-web && npx playwright test -g "Complete registration and email verification flow"

# CI-specific test command
.PHONY: test-ci
test-ci:
	@echo "Running tests in CI mode..."
	@make test-setup
	@make test-all
	@make test-cleanup