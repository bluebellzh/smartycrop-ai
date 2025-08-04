#!/bin/bash
set -e

echo "🚀 Starting SmartyCrop API in production mode..."

echo "⏳ Waiting for database..."
sleep 5

echo "🏥 Checking database health..."
python -c "
import asyncio
import asyncpg
import os
import sys

async def check_db():
    try:
        # Convert asyncpg URL to regular postgresql URL for asyncpg
        db_url = os.getenv('DATABASE_URL')
        if db_url.startswith('postgresql+asyncpg://'):
            db_url = db_url.replace('postgresql+asyncpg://', 'postgresql://')
        
        conn = await asyncpg.connect(db_url)
        result = await conn.fetchval('SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = \$1', 'public')
        await conn.close()
        print(f'✅ Database connected successfully. Found {result} tables.')
        return result > 10  # Expect at least 10 tables from init-db.sql
    except Exception as e:
        print(f'❌ Database connection failed: {e}')
        return False

if not asyncio.run(check_db()):
    print('❌ Database health check failed')
    sys.exit(1)
"

echo "🚀 Starting FastAPI server without migrations..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000