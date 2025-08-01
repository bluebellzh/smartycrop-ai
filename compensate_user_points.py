#!/usr/bin/env python3
"""
Script to compensate user for pricing discrepancy.
User paid $39.99 expecting to pay $5.00 based on incorrect frontend pricing.
Add bonus points to compensate for the price difference.
"""

import asyncio
import sys
import os
from decimal import Decimal
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

# Add the API directory to the path
sys.path.append('./api')

from app.core.database import get_async_session_factory
from app.models.database import User, PointsTransaction
from app.core.config import settings

async def compensate_user():
    """Add bonus points to compensate for pricing discrepancy"""
    
    # Create async session
    async_session_factory = get_async_session_factory()
    
    async with async_session_factory() as db:
        # Find user by email
        user_email = "your-email@example.com"
        stmt = select(User).where(User.email == user_email)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            print(f"User with email {user_email} not found")
            return
        
        print(f"Found user: {user.full_name} ({user.email})")
        print(f"Current balance: {user.points_balance} points")
        
        # Calculate compensation
        # User paid $39.99 but expected to pay $5.00
        # Price difference: $34.99
        # At the rate of $39.99 for 50 points, that's about $0.80 per point
        # So $34.99 ÷ $0.80 = ~44 bonus points
        
        bonus_points = 44
        print(f"Adding {bonus_points} bonus points as compensation for pricing discrepancy")
        
        # Update user balance
        new_balance = user.points_balance + bonus_points
        stmt = update(User).where(User.id == user.id).values(points_balance=new_balance)
        await db.execute(stmt)
        
        # Create transaction record
        transaction = PointsTransaction(
            user_id=user.id,
            amount=bonus_points,
            type="bonus",
            description="Compensation for pricing discrepancy - frontend showed $5.00 but charged $39.99",
            balance_after=new_balance
        )
        db.add(transaction)
        
        await db.commit()
        
        print(f"✅ Successfully added {bonus_points} bonus points")
        print(f"New balance: {new_balance} points")
        print(f"Transaction recorded with description: {transaction.description}")

if __name__ == "__main__":
    asyncio.run(compensate_user())