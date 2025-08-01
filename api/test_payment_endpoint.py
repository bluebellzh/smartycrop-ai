#!/usr/bin/env python3
"""Direct test of the payment endpoint"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, func, and_
import sqlalchemy as sa
from app.models.database import User, Payment
from app.core.config import get_settings

settings = get_settings()

async def test_payment_query():
    # Create database engine
    engine = create_async_engine(settings.database_url, echo=True)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as db:
        # Get test user
        stmt = select(User).where(User.email == "test@example.com")
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            print("Test user not found!")
            return
            
        print(f"Test user ID: {user.id}")
        
        # Try the payment query
        print("\nTesting payment query...")
        try:
            # Get payments
            stmt = (
                select(Payment)
                .where(Payment.user_id == user.id)
                .order_by(Payment.created_at.desc())
                .limit(20)
            )
            result = await db.execute(stmt)
            payments = result.scalars().all()
            print(f"Found {len(payments)} payments")
            
            # Calculate total spent - this is where the error might be
            print("\nTesting sum query...")
            total_stmt = (
                select(func.sum(func.cast(Payment.amount, sa.Float)))
                .where(
                    and_(
                        Payment.user_id == user.id,
                        Payment.status == "completed"
                    )
                )
            )
            total_result = await db.execute(total_stmt)
            total_spent = total_result.scalar()
            print(f"Total spent raw: {total_spent}")
            print(f"Total spent float: {float(total_spent or 0)}")
            
        except Exception as e:
            print(f"Error: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_payment_query())