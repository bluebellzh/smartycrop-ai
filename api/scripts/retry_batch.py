#!/usr/bin/env python3
"""
Script to retry processing a stuck batch job
"""
import asyncio
import sys
from pathlib import Path
from uuid import UUID

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.database import BatchJob, BatchJobItem
from app.services.batch_service import BatchService
from app.core.database import AsyncSessionLocal
from sqlalchemy import select

async def retry_batch(batch_id: str):
    """Retry processing a batch job"""
    async with AsyncSessionLocal() as db:
        batch_service = BatchService()
        
        # Get the batch
        result = await db.execute(
            select(BatchJob).where(BatchJob.id == UUID(batch_id))
        )
        batch = result.scalar_one_or_none()
        
        if not batch:
            print(f"❌ Batch {batch_id} not found")
            return
        
        print(f"📊 Batch {batch_id}")
        print(f"   Status: {batch.status}")
        print(f"   Mode: {batch.mode}")
        print(f"   Total jobs: {batch.total_jobs}")
        print(f"   Completed: {batch.completed_jobs}")
        print(f"   Failed: {batch.failed_jobs}")
        
        # Reset batch status
        batch.status = "pending"
        
        # Reset all job items to pending
        result = await db.execute(
            select(BatchJobItem).where(BatchJobItem.batch_id == batch.id)
        )
        items = result.scalars().all()
        
        for item in items:
            item.status = "pending"
            item.started_at = None
            item.completed_at = None
            item.error_message = None
        
        await db.commit()
        
        print(f"✅ Reset batch and items to pending status")
        
        # Queue for processing
        queued = await batch_service.queue_batch_jobs(
            db, batch_id, failed_only=False
        )
        
        print(f"✅ Queued {queued} jobs for processing")

async def main():
    batch_id = "fcc780cd-b335-4c51-bb5e-cc61e8882802"
    if len(sys.argv) > 1:
        batch_id = sys.argv[1]
    
    await retry_batch(batch_id)

if __name__ == "__main__":
    asyncio.run(main())