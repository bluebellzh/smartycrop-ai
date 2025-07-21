#!/usr/bin/env python3
"""
Test script to verify the sync database fix for Celery background removal tasks

This script tests the fix for the SQLAlchemy greenlet/async issue by:
1. Creating a background removal job directly using our sync database
2. Running the sync version of the background removal task
3. Verifying the job completes successfully
"""

import sys
import os
import uuid
import tempfile
from datetime import datetime
from pathlib import Path

# Add the API directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

def test_sync_database_fix():
    """Test the sync database fix for background removal"""
    
    print("🔧 Testing Sync Database Fix for Background Removal")
    print("=" * 60)
    
    # Check if portrait.jpeg exists
    portrait_path = Path("portrait.jpeg")
    if not portrait_path.exists():
        print("❌ Error: portrait.jpeg not found!")
        return False
    
    print(f"✅ Found test image: {portrait_path}")
    
    try:
        # Import the sync database components
        from app.core.sync_database import get_sync_db, sync_engine, init_sync_db
        from app.models.database import ExtractionJob, Base
        from app.models.schemas import JobStatusEnum, ProcessingStepEnum
        
        print("✅ Successfully imported sync database components")
        
        # Test database connection
        print("\n1️⃣ Testing database connection...")
        
        # Initialize sync database
        init_sync_db()
        print("✅ Database initialized")
        
        # Create a test job
        job_id = str(uuid.uuid4())
        print(f"✅ Generated job ID: {job_id}")
        
        # Create job record using sync database
        with next(get_sync_db()) as session:
            job = ExtractionJob(
                id=job_id,
                status=JobStatusEnum.PENDING,
                processing_step=ProcessingStepEnum.REMOVE,
                image_url=None,
                image_key=None,
                export_formats=["png"],
                created_at=datetime.utcnow(),
                webhook_url=None,
                metadata={}
            )
            session.add(job)
            session.commit()
            
            print("✅ Job created in database using sync operations")
            
            # Verify job exists
            retrieved_job = session.query(ExtractionJob).filter(ExtractionJob.id == job_id).first()
            if retrieved_job:
                print(f"✅ Job retrieved successfully: {retrieved_job.status}")
            else:
                print("❌ Failed to retrieve job")
                return False
        
        print("\n2️⃣ Testing background removal task...")
        
        # Copy the portrait to temporary location for processing
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_image_path = Path(temp_dir) / "test_portrait.jpeg"
            import shutil
            shutil.copy2(portrait_path, temp_image_path)
            
            # Import the background task
            from worker.tasks.background import process_background_removal
            
            # Update job with image path for processing
            with next(get_sync_db()) as session:
                job = session.query(ExtractionJob).filter(ExtractionJob.id == job_id).first()
                job.image_url = f"file://{temp_image_path}"
                session.commit()
                print("✅ Job updated with image path")
            
            # Create a mock task object
            class MockTask:
                def __init__(self, job_id):
                    self.request = type('obj', (object,), {'id': f'task-{job_id}'})()
                    self._db_engine = sync_engine
                
                @property
                def db_engine(self):
                    return self._db_engine
            
            mock_task = MockTask(job_id)
            
            # Test the sync background removal task
            print("🔄 Running background removal task with sync database...")
            
            try:
                result = process_background_removal(mock_task, job_id)
                print(f"✅ Background removal task completed!")
                print(f"📊 Result: {result}")
                
                # Check job status in database
                with next(get_sync_db()) as session:
                    final_job = session.query(ExtractionJob).filter(ExtractionJob.id == job_id).first()
                    if final_job:
                        print(f"✅ Final job status: {final_job.status}")
                        if final_job.status == JobStatusEnum.COMPLETED:
                            print("🎉 SUCCESS: Job completed successfully!")
                            if final_job.processing_time_ms:
                                print(f"⏱️  Processing time: {final_job.processing_time_ms}ms")
                            
                            # Check if intermediate result exists
                            if final_job.intermediate_result:
                                print(f"📁 Intermediate result: {final_job.intermediate_result}")
                            
                            return True
                        else:
                            print(f"❌ Job failed with status: {final_job.status}")
                            if final_job.error_message:
                                print(f"💥 Error: {final_job.error_message}")
                            return False
                    else:
                        print("❌ Job not found in database")
                        return False
                        
            except Exception as e:
                print(f"❌ Background removal task failed: {e}")
                import traceback
                traceback.print_exc()
                return False
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("🧪 SQLAlchemy Sync Database Fix - Background Removal Test")
    print("=" * 60)
    print("This test verifies that the sync database implementation")
    print("fixes the greenlet/async issue in Celery background removal tasks.")
    print("=" * 60)
    
    success = test_sync_database_fix()
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 SUCCESS: Sync Database Fix is Working!")
        print("=" * 60)
        print("✅ Background removal tasks can now run without SQLAlchemy errors")
        print("✅ Sync database operations work correctly in Celery")
        print("✅ The greenlet/async issue has been resolved")
        print("=" * 60)
        return 0
    else:
        print("\n" + "=" * 60)
        print("❌ FAILURE: Test did not complete successfully")
        print("=" * 60)
        print("Please check the error messages above for details")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())