#!/usr/bin/env python3
"""Detailed test of payment endpoint"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, text
from app.models.database import User, Payment
from app.core.config import get_settings
from app.models.schemas import PaymentResponse, PaymentHistoryResponse
from decimal import Decimal
import traceback

settings = get_settings()

async def test_payment_detailed():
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
            
        print(f"Test user: {user.email} (ID: {user.id})")
        
        # Check payments table structure
        print("\nChecking payments table structure...")
        result = await db.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'payments'
            ORDER BY ordinal_position
        """))
        columns = result.fetchall()
        print("Columns:")
        for col in columns:
            print(f"  - {col[0]}: {col[1]}")
        
        # Try to query payments
        print("\nQuerying payments...")
        try:
            stmt = (
                select(Payment)
                .where(Payment.user_id == user.id)
                .limit(5)
            )
            result = await db.execute(stmt)
            payments = result.scalars().all()
            print(f"Found {len(payments)} payments")
            
            # Try to create PaymentResponse objects
            print("\nTrying to create PaymentResponse objects...")
            for p in payments:
                try:
                    print(f"\nPayment {p.id}:")
                    print(f"  Type: {p.type}")
                    print(f"  Amount: {p.amount} (type: {type(p.amount)})")
                    print(f"  Currency: {p.currency}")
                    print(f"  Status: {p.status} (type: {type(p.status)})")
                    print(f"  Product Type: {p.product_type}")
                    
                    # Try to create response
                    response = PaymentResponse(
                        id=str(p.id),
                        type=p.type,
                        amount=p.amount,
                        currency=p.currency,
                        status=p.status,
                        product_type=p.product_type,
                        created_at=p.created_at,
                        completed_at=p.completed_at
                    )
                    print(f"  ✓ PaymentResponse created successfully")
                except Exception as e:
                    print(f"  ✗ Error creating PaymentResponse: {type(e).__name__}: {str(e)}")
                    traceback.print_exc()
                    
        except Exception as e:
            print(f"Error querying payments: {type(e).__name__}: {str(e)}")
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_payment_detailed())