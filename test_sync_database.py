#!/usr/bin/env python3
"""
Simple test script to verify the sync database implementation
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from app.core.sync_database import get_sync_db, init_sync_db
from app.models.database import ExtractionJob
from app.models.schemas import JobStatusEnum

def test_sync_database():
    """Test that the sync database configuration works"""
    print("Testing sync database connection...")
    
    try:
        # Test database connection
        with next(get_sync_db()) as session:
            # Try to query for jobs (this will test if the connection works)
            jobs = session.query(ExtractionJob).limit(5).all()
            print(f"✅ Successfully connected to database, found {len(jobs)} jobs")
            
            # Test if we can create a simple query
            pending_jobs = session.query(ExtractionJob).filter(
                ExtractionJob.status == JobStatusEnum.PENDING
            ).count()
            print(f"✅ Found {pending_jobs} pending jobs")
            
        print("✅ All database tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_import_tasks():
    """Test that all task modules can be imported"""
    print("\nTesting task imports...")
    
    try:
        # Test background tasks
        from worker.tasks.background import process_background_removal
        print("✅ Background tasks imported successfully")
        
        # Test extraction tasks
        from worker.tasks.extraction import process_extraction
        print("✅ Extraction tasks imported successfully")
        
        # Test webhook tasks
        from worker.tasks.webhook import send_webhook_notification
        print("✅ Webhook tasks imported successfully")
        
        # Test cleanup tasks
        from worker.tasks.cleanup import cleanup_expired_jobs
        print("✅ Cleanup tasks imported successfully")
        
        print("✅ All task imports successful!")
        return True
        
    except Exception as e:
        print(f"❌ Task import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔧 Testing SQLAlchemy sync database fix for Celery tasks\n")
    
    db_test = test_sync_database()
    import_test = test_import_tasks()
    
    if db_test and import_test:
        print("\n🎉 All tests passed! The sync database fix is working correctly.")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Check the output above for details.")
        sys.exit(1)