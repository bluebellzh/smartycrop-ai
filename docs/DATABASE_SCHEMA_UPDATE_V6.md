# Database Schema Update v6

## Overview
This update fixes the password column naming inconsistency and adds missing columns to support the complete user management system.

## Changes Made

### 1. Password Column Fix
- **Changed**: `hashed_password` → `password_hash`
- **Reason**: The application code expects `password_hash` but the database had `hashed_password`

### 2. Added Missing User Columns
- `auth_provider_id` (VARCHAR(255)) - For OAuth provider user IDs
- `subscription_id` (UUID) - Reference to user's subscription
- `settings` (JSONB) - User settings storage
- `preferences` (JSONB) - User preferences storage  
- `deleted_at` (TIMESTAMP) - For soft delete support

### 3. Updated Indexes
- Changed `idx_users_oauth` to `idx_users_auth_provider` using the correct column
- Added `idx_users_status` for better query performance

### 4. Fixed Enum Types
- Updated User model to properly use SQLAlchemy enums with value serialization
- `AuthProvider` enum: email, google, facebook, apple
- `UserStatus` enum: active, suspended, inactive

## Migration Files

### SQL Migration
- Location: `/migrations/001_fix_password_column.sql`
- This file handles the column renaming and adds missing columns

### Alembic Migration
- Location: `/api/alembic/versions/004_fix_password_column.py`
- Handles the same changes through Alembic for existing deployments

### Init Script
- Location: `/init-db-v6.sql`
- Complete schema for fresh installations

## Docker Updates

### docker-compose.yml
```yaml
volumes:
  - ./init-db-v6.sql:/docker-entrypoint-initdb.d/01-init-db.sql
  - ./migrations/001_fix_password_column.sql:/docker-entrypoint-initdb.d/02-fix-password-column.sql
```

### Automatic Migration
The API container's entrypoint script automatically runs Alembic migrations on startup, ensuring the database is always up to date.

## For Existing Deployments

If you have an existing deployment with data:

1. **Backup your database first!**
2. The migration will automatically:
   - Rename `hashed_password` to `password_hash`
   - Preserve all existing password data
   - Add the new columns with appropriate defaults
3. The application will continue to work seamlessly

## Testing

After deployment, test user registration and authentication:

```bash
# Test registration
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPassword123!",
    "full_name": "Test User"
  }'

# Test login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPassword123!"
  }'
```

## Admin User Setup

To create an admin user:

```sql
UPDATE users SET role = 'admin' WHERE email = 'your-admin@email.com';
```

Or use Docker:

```bash
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c \
  "UPDATE users SET role = 'admin' WHERE email = 'your-admin@email.com'"
```