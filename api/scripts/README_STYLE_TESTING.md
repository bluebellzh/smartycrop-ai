# Style Gallery Testing Guide

This guide explains how to test the Style Gallery backend implementation.

## Prerequisites

1. **Database Setup**: Ensure PostgreSQL is running and the database is created
2. **Environment Variables**: Set up your `.env` file with:
   - `RUNWARE_API_KEY`: Your Runware API key
   - Database connection details
   - Other required settings

3. **Dependencies**: Install required packages:
   ```bash
   pip install aiohttp pillow
   ```

## Step 1: Seed Initial Data

Before testing, you need to populate the database with styles, templates, and AI models:

```bash
cd api
python scripts/seed_styles_data.py
```

This will create:
- 3 AI models (flux_dev, kontext_dev, kontext_pro)
- 3 styles (one-line, watercolor, oil-painting)
- 6 templates (2 per style)

## Step 2: Create Test User

You need a test user with points. You can either:

1. Use the admin script to create a user:
   ```bash
   python scripts/create_test_user.py
   ```

2. Or manually create via API:
   ```bash
   curl -X POST http://localhost:8000/api/v1/auth/register \
     -H "Content-Type: application/json" \
     -d '{
       "email": "test@example.com",
       "password": "testpassword123",
       "full_name": "Test User"
     }'
   ```

   Then add points to the user (requires admin access).

## Step 3: Run the Test

### Basic Test
```bash
cd api
python scripts/test_style_generation.py
```

### Test with Auto-Seeding
```bash
python scripts/test_style_generation.py --seed
```

### With Custom Credentials
```bash
export TEST_EMAIL="your-test@example.com"
export TEST_PASSWORD="your-password"
export API_BASE_URL="http://localhost:8000"
python scripts/test_style_generation.py
```

## What the Test Does

The test script performs the following:

1. **Authentication**: Logs in with test credentials
2. **Discovery**: Fetches available styles and models
3. **Generation Tests**: Runs 3 test cases:
   - One-line minimal with flux_dev (default model)
   - Watercolor soft with flux_dev
   - Oil painting impressionist with kontext_dev
4. **Status Polling**: Monitors job progress
5. **HD Download**: Tests HD download for successful jobs
6. **Summary Report**: Shows success/failure statistics

## Expected Output

Successful test output should look like:
```
🚀 Starting Style Generation Test
🔐 Logging in...
✅ Login successful

📋 Fetching available styles...
✅ Found 3 styles:
  - one-line: One-Line Drawing (cost: 2 points)
    • minimal: Minimal
    • detailed: Detailed
  ...

🤖 Fetching available models...
✅ Found 3 models:
  ✓ flux_dev: Flux Dev (runware)
  ✓ kontext_dev: Kontext Dev (runware)
  💎 kontext_pro: Kontext Pro (runware)

🎨 Testing style generation...
Test 1/3: One-line minimal with flux_dev (default)
✅ Job created: abc-123-def
✅ Generation completed in 2345ms

📊 Test Summary
Total tests: 3
✅ Successful: 3
❌ Failed: 0
⏱️ Timeout: 0
```

## API Endpoints

The implementation provides these endpoints:

- `GET /api/v1/styles/available` - Get all available styles and templates
- `GET /api/v1/styles/models` - Get all available AI models
- `POST /api/v1/styles/generate` - Generate a style transformation
- `GET /api/v1/styles/status/{job_id}` - Check generation status
- `POST /api/v1/styles/download-hd/{job_id}` - Download HD version
- `GET /api/v1/styles/history` - Get user's generation history
- `GET /api/v1/styles/templates/{style}/{template}/{type}` - Get template preview images

## Troubleshooting

### Database Connection Issues
- Check PostgreSQL is running: `pg_isready`
- Verify database exists: `psql -U postgres -c "\l"`
- Check connection string in `.env`

### Runware API Issues
- Verify `RUNWARE_API_KEY` is set correctly
- Check API key has sufficient credits
- Monitor API response in logs

### Points Issues
- Ensure test user has sufficient points (minimum 6 for 3 tests)
- Each generation costs 2 points
- HD download costs additional 2 points

### Image Generation Failures
- Check worker is running: `celery -A app.worker worker --loglevel=info`
- Monitor worker logs for errors
- Verify Redis is running for task queue

## Manual Testing with cURL

### Get Available Styles
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/styles/available
```

### Generate Style (with flux_dev default)
```bash
curl -X POST http://localhost:8000/api/v1/styles/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test_image.jpg" \
  -F "style_code=one-line" \
  -F "template_code=minimal" \
  -F "model_code=flux_dev" \
  -F "custom_prompt=artistic portrait" \
  -F 'model_parameters={"steps": 30, "guidanceScale": 7.0}'
```

### Check Status
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/styles/status/JOB_ID
```

## Model Selection

By default, the API uses `flux_dev` model when not specified. You can choose from:

- **flux_dev** (default): Best overall quality, supports all styles
- **kontext_dev**: Faster, good for basic styles
- **kontext_pro**: Premium model with enhanced quality

The model can be specified in the `model_code` parameter of the generation request.