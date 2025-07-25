# Admin Role Setup Guide

This guide explains how to set up and use the admin role system in IconExtractor.

## ✅ What's Implemented

The admin role system includes:

- **Admin authorization dependencies** (`require_admin_role`, `get_current_admin_user`)
- **Comprehensive admin API endpoints** for user management
- **Admin dashboard** with system statistics
- **User management** (list, search, update, bulk operations)
- **Role-based access control** (403 Forbidden for non-admins)
- **Audit logging** for all admin actions
- **Integration** with existing authentication system

## 🔧 Admin API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/admin/dashboard` | Complete admin dashboard data |
| GET | `/api/v1/admin/stats` | System statistics |
| GET | `/api/v1/admin/users` | List and search users |  
| GET | `/api/v1/admin/users/{user_id}` | Get user details |
| PATCH | `/api/v1/admin/users/{user_id}` | Update user |
| POST | `/api/v1/admin/users/bulk-action` | Bulk user operations |

## 👤 Creating Admin Users

### Method 1: Database Update (Recommended)

```sql
-- Make an existing user an admin
UPDATE users 
SET role = 'admin' 
WHERE email = 'your_email@example.com';

-- Verify the change
SELECT id, email, role, status FROM users WHERE role = 'admin';
```

### Method 2: Using psql Command Line

```bash
# Connect to database
psql $DATABASE_URL

# Update user role
UPDATE users SET role = 'admin' WHERE email = 'admin@yourcompany.com';
```

### Method 3: Environment Setup Script

Create a script to automatically create admin users on startup:

```python
# create_admin.py
import asyncio
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

async def create_admin_user():
    db_url = os.getenv('DATABASE_URL')
    engine = create_engine(db_url)
    
    with engine.connect() as conn:
        # Update existing user or create new admin
        conn.execute(text("""
            UPDATE users 
            SET role = 'admin' 
            WHERE email = :email
        """), {"email": "admin@iconextractor.com"})
        conn.commit()

if __name__ == "__main__":
    asyncio.run(create_admin_user())
```

## 🔐 Using Admin Endpoints

### Authentication

Admin endpoints require JWT authentication with admin role:

```bash
# Login to get JWT token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "your_password"}'

# Use token in admin requests
curl -X GET "http://localhost:8000/api/v1/admin/dashboard" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### Example Admin Operations

```bash
# Get system statistics
curl -X GET "http://localhost:8000/api/v1/admin/stats" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# List users with search
curl -X GET "http://localhost:8000/api/v1/admin/users?query=john&page=1&size=20" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Update user role
curl -X PATCH "http://localhost:8000/api/v1/admin/users/USER_ID" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"role": "admin", "status": "active"}'

# Bulk suspend users
curl -X POST "http://localhost:8000/api/v1/admin/users/bulk-action" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_ids": ["user1", "user2"],
    "action": "suspend"
  }'
```

## 🛡️ Security Features

### Role-Based Access Control
- All admin endpoints check for `admin` role
- Returns `403 Forbidden` for non-admin users
- Comprehensive logging of all admin actions

### Audit Logging
All admin actions are logged with:
- Admin user ID and email
- Action performed
- Target user/resource
- Timestamp
- Request details

### Rate Limiting
Admin endpoints inherit the same rate limiting as regular authenticated endpoints.

## 📊 Admin Dashboard Features

The admin dashboard provides:

### System Statistics
- Total users, active users, admin users
- Total extractions, extractions today
- Points usage statistics
- Revenue tracking
- Growth metrics (7-day)

### User Management
- List all users with filtering and search
- View detailed user profiles
- Update user roles and status
- Adjust points balances
- View user activity history

### Bulk Operations
- Suspend/activate multiple users
- Adjust points for multiple users
- Bulk user management actions

## 🔄 Testing Admin Functionality

Run the test script to verify implementation:

```bash
python test_admin_implementation.py
```

This will verify:
- ✅ All admin components import correctly
- ✅ Admin router is integrated
- ✅ All endpoints are properly configured
- ✅ Role-based access control is working

## 🚀 Next Steps

1. **Database Setup**: Ensure PostgreSQL is running and create admin users
2. **Frontend UI**: Build React components for admin dashboard
3. **Enhanced Logging**: Implement dedicated audit log storage
4. **Monitoring**: Add admin action monitoring and alerts

## 📝 Notes

- Admin role checking is performed at the dependency level
- All admin actions are logged for audit purposes
- The system integrates seamlessly with existing authentication
- Database schema already supports admin roles - no migration needed
- Admin endpoints follow RESTful conventions and include comprehensive error handling