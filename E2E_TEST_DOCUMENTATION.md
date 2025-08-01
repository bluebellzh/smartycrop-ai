# E2E Test Documentation for Email Validation

## Overview
This document describes the end-to-end tests for the SmartyCrop email validation system. The tests cover the complete user journey from registration to email verification and points allocation.

## Test Structure

### Backend Tests (`api/tests/e2e/test_email_validation_flow.py`)

#### TestEmailValidationFlow
- **test_full_registration_and_verification_flow**: Complete flow from registration to verification
- **test_resend_verification_email**: Email resending with rate limiting
- **test_login_unverified_user**: Login behavior for unverified accounts
- **test_expired_verification_token**: Handling of expired tokens
- **test_already_verified_user**: Preventing double verification
- **test_oauth_user_registration**: OAuth users are pre-verified

#### TestEmailValidationEdgeCases
- **test_invalid_verification_token**: Invalid token format handling
- **test_resend_nonexistent_email**: Security - don't reveal if email exists
- **test_concurrent_verification_attempts**: Race condition handling

### Frontend Tests (`smartcrop-web/tests/e2e/email-validation.spec.ts`)

#### Email Validation Flow
- **Complete registration and email verification flow**: Full user journey
- **Resend verification email with rate limiting**: UI behavior for resending
- **Login with unverified account redirects**: Redirect logic
- **Invalid verification token shows error**: Error handling
- **Direct navigation guards**: Route protection
- **Email verification page UI elements**: UI component testing

#### Error Handling
- **Network error handling**: Graceful degradation
- **Duplicate email registration**: User feedback

## Running Tests

### Quick Start
```bash
# Run all E2E tests
./run-e2e-tests.sh

# Run only backend tests
./run-e2e-tests.sh --backend

# Run only frontend tests
./run-e2e-tests.sh --frontend

# Run smoke tests
./run-e2e-tests.sh --smoke

# Run in watch mode
./run-e2e-tests.sh --watch
```

### Using Make Commands
```bash
# Set up test environment
make -f tests.mk test-setup

# Run all tests
make -f tests.mk test-all

# Run specific test suite
make -f tests.mk test-backend
make -f tests.mk test-frontend

# Clean up test data
make -f tests.mk test-cleanup
```

### Manual Test Execution

#### Backend Tests
```bash
cd api
python -m pytest tests/e2e/test_email_validation_flow.py -v
```

#### Frontend Tests
```bash
cd smartcrop-web
npx playwright test

# Run with UI mode for debugging
npx playwright test --ui

# Run specific test file
npx playwright test tests/e2e/email-validation.spec.ts
```

## Test Environment

### Required Services
1. **PostgreSQL**: Test database
2. **Redis**: Rate limiting and caching
3. **MailHog**: Email capture for testing

### Environment Variables
```env
# Backend
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost/smartycrop_test
REDIS_URL=redis://localhost:6379/15
SMTP_HOST=localhost
SMTP_PORT=1025
SECRET_KEY=test-secret-key

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Test Data

### Test Users
- Email format: `test_<random>@example.com`
- Password: `TestPassword123!`
- Points after verification: 10

### Test Fixtures
- `test_user_data`: Common user data
- `invalid_emails`: Invalid email formats
- `weak_passwords`: Password validation testing
- `authenticated_client`: Pre-authenticated API client

## Debugging Tests

### View Emails in MailHog
1. Open http://localhost:8025
2. All test emails will appear here
3. Click on email to view content

### Backend Test Debugging
```bash
# Run with verbose output
python -m pytest tests/e2e/test_email_validation_flow.py -vv

# Run specific test
python -m pytest tests/e2e/test_email_validation_flow.py::TestEmailValidationFlow::test_full_registration_and_verification_flow

# Run with debugging
python -m pytest tests/e2e/test_email_validation_flow.py --pdb
```

### Frontend Test Debugging
```bash
# Run in headed mode (see browser)
npx playwright test --headed

# Run with debugging
npx playwright test --debug

# Generate trace for failed tests
npx playwright test --trace on
```

## CI/CD Integration

### GitHub Actions
The `.github/workflows/e2e-tests.yml` workflow runs tests on:
- Push to main/develop branches
- Pull requests

### Local CI Simulation
```bash
# Run tests as they would in CI
make -f tests.mk test-ci
```

## Test Coverage

### Backend Coverage
```bash
cd api
python -m pytest tests/e2e/test_email_validation_flow.py --cov=app --cov-report=html
# View report at api/htmlcov/index.html
```

### Frontend Coverage
Playwright tests focus on user interactions rather than code coverage.

## Common Issues

### Tests Failing - Services Not Running
```bash
# Ensure all services are up
docker-compose up -d postgres redis mailhog

# Check service status
docker-compose ps
```

### Database Migration Issues
```bash
# Reset test database
docker-compose exec postgres dropdb -U postgres smartycrop_test
docker-compose exec postgres createdb -U postgres smartycrop_test
cd api && alembic upgrade head
```

### Port Conflicts
- Backend API: 8000
- Frontend: 3000
- MailHog SMTP: 1025
- MailHog UI: 8025

### Rate Limiting in Tests
Tests include delays for rate limiting. If tests fail due to rate limits:
1. Clear Redis: `docker-compose exec redis redis-cli -n 15 FLUSHDB`
2. Wait 60 seconds between test runs

## Best Practices

1. **Isolation**: Each test should be independent
2. **Cleanup**: Tests clean up their data
3. **Unique Emails**: Use generated emails to avoid conflicts
4. **Mocking**: Email sending is mocked in backend tests
5. **Real Flow**: Frontend tests use real email flow via MailHog

## Adding New Tests

### Backend Test Template
```python
@pytest.mark.asyncio
async def test_new_feature(async_client: AsyncClient, test_db):
    """Test description"""
    # Arrange
    test_data = {...}
    
    # Act
    response = await async_client.post("/endpoint", json=test_data)
    
    # Assert
    assert response.status_code == 200
    # Additional assertions
```

### Frontend Test Template
```typescript
test('new feature test', async ({ page }) => {
  // Navigate
  await page.goto('/page')
  
  // Interact
  await page.click('button')
  
  // Assert
  await expect(page.locator('selector')).toBeVisible()
})
```

## Maintenance

### Updating Tests
1. Update test data if schema changes
2. Update selectors if UI changes
3. Update assertions if behavior changes

### Test Health
- Run tests regularly
- Fix flaky tests immediately
- Keep tests fast (< 5 minutes total)
- Remove obsolete tests