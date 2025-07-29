# Fix: ExtractionJob 'updated_at' Error

## Issue
The application was throwing an error: `'updated_at' is an invalid keyword argument for ExtractionJob` when trying to create extraction jobs.

## Root Cause
The Python model for `ExtractionJob` had the `updated_at` field commented out (line 96 in `api/app/models/database.py`):
```python
# updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Not in database yet
```

However, the service code in `api/app/services/extraction.py` was still trying to set this field when creating jobs.

## Solution
Removed all references to `updated_at` from the extraction service:
1. Removed `updated_at=datetime.utcnow()` from job creation in lines 91, 436, and 476
2. Removed `updated_at=datetime.utcnow()` from job update in line 157

## Files Modified
- `/api/app/services/extraction.py` - Removed 4 references to `updated_at`

## Testing
After applying the fix and restarting the API container, the extraction feature should work correctly without the keyword argument error.

## Note
The database schema (init-db-v6.sql) confirms that the `extraction_jobs` table does not have an `updated_at` column, so the fix aligns the code with the actual database structure.