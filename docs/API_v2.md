# Icon Extractor Pro API Documentation v2

## Overview

Icon Extractor Pro provides a comprehensive REST API for icon extraction, background removal, and user management. The API supports both anonymous access (with watermarks) and authenticated access with a points-based system.

## Base URL

```
https://api.iconextractor.pro/api/v1
```

For local development:
```
http://localhost:8000/api/v1
```

## Authentication

The API supports three authentication methods:

### 1. Anonymous Access
No authentication required, but results will be watermarked.

### 2. JWT Authentication (Recommended for Users)
Include the JWT token in the Authorization header:
```
Authorization: Bearer <jwt_token>
```

### 3. API Key Authentication (For Programmatic Access)
Include the API key in the Authorization header:
```
Authorization: Bearer ik_<your_api_key>
```

## Rate Limiting

- **Anonymous users**: 10 requests per minute
- **Authenticated users**: 60 requests per minute
- **API keys**: Configurable rate limit (default 100/minute)

## Points System

- Each extraction costs 1 point
- Points are only deducted after successful job completion
- Failed extractions do not consume points
- New users receive 3 free points
- Additional points can be purchased or obtained through subscriptions

## API Endpoints

### Authentication Endpoints

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe"  // optional
}

Response:
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "points_balance": 3,
    "status": "active",
    "role": "user"
  }
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}

Response: Same as register
```

#### Refresh Token
```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJ..."
}

Response:
{
  "access_token": "eyJ...",
  "user": {...}
}
```

#### OAuth Login
```http
GET /auth/oauth/{provider}?redirect_uri=<your_app_url>

Providers: google, facebook, apple
```

### User Management Endpoints

#### Get Current User
```http
GET /users/me
Authorization: Bearer <jwt_token>

Response:
{
  "id": "uuid",
  "email": "user@example.com",
  "points_balance": 10,
  "status": "active",
  "role": "user",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### Get User Profile (Extended)
```http
GET /users/profile
Authorization: Bearer <jwt_token>

Response:
{
  ...user data,
  "subscription": {
    "plan_type": "pro",
    "status": "active",
    "current_period_end": "2024-02-01T00:00:00Z",
    "points_per_month": 100,
    "points_remaining": 75
  },
  "usage_stats": {
    "total_extractions": 25,
    "extractions_this_month": 10,
    "points_used_this_month": 10,
    "watermarked_extractions": 0
  }
}
```

#### Update User Profile
```http
PATCH /users/me
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "full_name": "Jane Doe",
  "preferences": {
    "language": "en",
    "theme": "dark"
  }
}
```

### Extraction Endpoints

#### Submit Extraction Job
```http
POST /extractions/
Authorization: Bearer <token>  // Optional - anonymous access available
Content-Type: multipart/form-data

Form Data:
- file: <image file>
- mode: "icon" | "portrait" | "object"
- export_formats: "png,svg"  // comma-separated
- grid_rows: 4  // optional, for icon mode
- grid_cols: 4  // optional, for icon mode
- custom_grid_lines: JSON string  // optional, for custom grids
- webhook_url: "https://your-app.com/webhook"  // optional

Response:
{
  "job_id": "uuid",
  "status": "PENDING",
  "created_at": "2024-01-01T00:00:00Z",
  "estimated_completion": "2024-01-01T00:00:30Z"
}
```

#### Get Job Status
```http
GET /extractions/{job_id}
Authorization: Bearer <token>  // Optional if job was created anonymously

Response:
{
  "job_id": "uuid",
  "status": "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED",
  "progress": 50.0,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:15Z",
  "result_url": "/api/v1/extractions/{job_id}/results",  // when completed
  "error": "error message"  // if failed
}
```

#### Get Job Results
```http
GET /extractions/{job_id}/results
Authorization: Bearer <token>

Response:
{
  "job_id": "uuid",
  "status": "completed",
  "source_image": {
    "url": "https://...",
    "width": 1024,
    "height": 1024
  },
  "grid_info": {
    "rows": 4,
    "cols": 4,
    "detected_cells": 16
  },
  "icons": [
    {
      "id": "icon_0_0",
      "position": {"row": 0, "col": 0},
      "bounds": {"x": 0, "y": 0, "width": 256, "height": 256},
      "formats": {
        "png": "https://...",
        "svg": "https://..."
      }
    },
    ...
  ],
  "export_urls": {
    "zip": "https://...",
    "sprite_sheet": "https://..."
  }
}
```

#### Download Results
```http
GET /extractions/{job_id}/download/{format}
Authorization: Bearer <token>

Formats: png, svg, sprite_sheet, zip
Returns: Binary file download
```

#### Cancel Job
```http
DELETE /extractions/{job_id}
Authorization: Bearer <token>

Response:
{
  "message": "Job cancelled successfully"
}
```

### Background Processing Endpoints

#### Remove Background
```http
POST /extractions/remove-background
Authorization: Bearer <token>
Content-Type: multipart/form-data

Form Data:
- file: <image file>
- output_format: "png" | "webp"
- quality: 95  // 1-100
- webhook_url: "https://..."  // optional

Response: Same as extraction job
```

#### Apply Background
```http
POST /extractions/apply-background
Authorization: Bearer <token>
Content-Type: application/json

{
  "job_id": "uuid",  // from remove-background job
  "background": {
    "type": "color",
    "value": "#FFFFFF"
  },
  "output_format": "png",
  "quality": 95
}

Background Types:
- color: {"type": "color", "value": "#FFFFFF"}
- gradient: {
    "type": "gradient",
    "gradientStart": "#FF6B6B",
    "gradientEnd": "#4ECDC4",
    "gradientDirection": "vertical" | "horizontal" | "diagonal"
  }
- pattern: {
    "type": "pattern",
    "patternType": "stripes" | "dots" | "grid",
    "patternColor": "#E0E0E0",
    "patternSize": 20
  }
- image: {"type": "image", "value": "https://..."}
```

### Points & Payments

#### Get Points Transactions
```http
GET /users/points/transactions?limit=50&offset=0
Authorization: Bearer <jwt_token>

Response:
{
  "transactions": [
    {
      "id": "uuid",
      "type": "purchase" | "usage" | "refund" | "bonus",
      "amount": -1,
      "balance_after": 9,
      "description": "Icon extraction - object mode",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 100
}
```

#### Purchase Points
```http
POST /payments/checkout
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "package_id": "points_10",  // or "points_50"
  "success_url": "https://your-app.com/success",
  "cancel_url": "https://your-app.com/cancel"
}

Response:
{
  "checkout_url": "https://checkout.stripe.com/...",
  "session_id": "cs_..."
}
```

#### Get Available Packages
```http
GET /payments/packages

Response:
{
  "packages": [
    {
      "id": "points_10",
      "name": "10 Points",
      "points": 10,
      "price": 100,  // in cents
      "currency": "usd"
    },
    {
      "id": "points_50",
      "name": "50 Points",
      "points": 50,
      "price": 500,
      "currency": "usd"
    }
  ]
}
```

### Subscription Management

#### Get Subscription Plans
```http
GET /subscriptions/plans

Response:
{
  "plans": [
    {
      "id": "pro_monthly",
      "name": "Pro Monthly",
      "price": 999,  // in cents
      "currency": "usd",
      "interval": "month",
      "points_per_month": 100,
      "features": [
        "100 points per month",
        "No watermarks",
        "Priority processing",
        "API access"
      ]
    }
  ]
}
```

#### Subscribe
```http
POST /subscriptions/subscribe
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "plan_id": "pro_monthly",
  "success_url": "https://your-app.com/success",
  "cancel_url": "https://your-app.com/cancel"
}

Response:
{
  "checkout_url": "https://checkout.stripe.com/...",
  "session_id": "cs_..."
}
```

#### Cancel Subscription
```http
POST /subscriptions/cancel
Authorization: Bearer <jwt_token>

Response:
{
  "message": "Subscription will be cancelled at the end of the billing period",
  "cancel_at": "2024-02-01T00:00:00Z"
}
```

### API Key Management

#### List API Keys
```http
GET /users/api-keys
Authorization: Bearer <jwt_token>

Response:
{
  "api_keys": [
    {
      "id": "uuid",
      "name": "Production Key",
      "key_prefix": "ik_live_abc",
      "created_at": "2024-01-01T00:00:00Z",
      "last_used_at": "2024-01-15T00:00:00Z",
      "is_active": true
    }
  ]
}
```

#### Create API Key
```http
POST /users/api-keys
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "name": "Production Key"
}

Response:
{
  "id": "uuid",
  "name": "Production Key",
  "key": "ik_live_abcdef123456",  // Only shown once!
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### Delete API Key
```http
DELETE /users/api-keys/{key_id}
Authorization: Bearer <jwt_token>

Response:
{
  "message": "API key deleted successfully"
}
```

## Webhooks

When a `webhook_url` is provided, the system will send a POST request upon job completion:

```http
POST <your_webhook_url>
Content-Type: application/json

{
  "event": "extraction.completed" | "extraction.failed",
  "job_id": "uuid",
  "status": "completed" | "failed",
  "result_url": "https://...",  // if completed
  "error": "error message",  // if failed
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message",
  "code": "ERROR_CODE"  // optional
}
```

Common HTTP status codes:
- `400` - Bad Request (invalid input)
- `401` - Unauthorized (missing/invalid token)
- `402` - Payment Required (insufficient points)
- `403` - Forbidden (access denied)
- `404` - Not Found
- `422` - Unprocessable Entity (validation error)
- `429` - Too Many Requests (rate limit exceeded)
- `500` - Internal Server Error

## Migration from v1

Key changes from v1:
1. Authentication is now optional but recommended
2. Points are deducted only after successful completion
3. New user management endpoints
4. OAuth support added
5. Subscription system added
6. Webhook support improved

## SDK Examples

### JavaScript/TypeScript
```typescript
const api = axios.create({
  baseURL: 'https://api.iconextractor.pro/api/v1',
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

// Submit extraction
const formData = new FormData();
formData.append('file', imageFile);
formData.append('mode', 'icon');
formData.append('export_formats', 'png,svg');

const { data } = await api.post('/extractions/', formData);
const jobId = data.job_id;

// Poll for status
const pollStatus = async () => {
  const { data } = await api.get(`/extractions/${jobId}`);
  if (data.status === 'completed') {
    const results = await api.get(`/extractions/${jobId}/results`);
    console.log('Results:', results.data);
  } else if (data.status === 'failed') {
    console.error('Job failed:', data.error);
  } else {
    setTimeout(pollStatus, 2000);
  }
};
```

### Python
```python
import requests

# Setup
api_base = "https://api.iconextractor.pro/api/v1"
headers = {"Authorization": f"Bearer {token}"}

# Submit extraction
with open("image.png", "rb") as f:
    files = {"file": f}
    data = {
        "mode": "icon",
        "export_formats": "png,svg",
        "grid_rows": 4,
        "grid_cols": 4
    }
    response = requests.post(
        f"{api_base}/extractions/",
        headers=headers,
        files=files,
        data=data
    )
    job = response.json()

# Check status
status = requests.get(
    f"{api_base}/extractions/{job['job_id']}",
    headers=headers
).json()

if status["status"] == "completed":
    results = requests.get(
        f"{api_base}/extractions/{job['job_id']}/results",
        headers=headers
    ).json()
```

## Support

For API support, please contact support@iconextractor.pro or visit our documentation at https://docs.iconextractor.pro