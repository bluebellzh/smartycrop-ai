#!/usr/bin/env python3
"""
Clean up test user records from the database
"""
import asyncio
import os
import sys
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Add the API app to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from api.app.models.database import User, EmailVerificationToken, PointsTransaction, EmailLog

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    print("❌ DATABASE_URL not found in .env file")
    sys.exit(1)

async def cleanup_user(email: str):
    """Clean up all records for a specific user email"""
    engine = create_async_engine(DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        try:
            # Find the user
            stmt = select(User).where(User.email == email)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                print(f"ℹ️  No user found with email: {email}")
                return
            
            user_id = user.id
            print(f"Found user: {user.email} (ID: {user_id})")
            print(f"Email verified: {user.email_verified}")
            print(f"Points balance: {user.points_balance}")
            
            # Delete related records
            print("\nDeleting related records...")
            
            # Delete email verification tokens
            stmt = delete(EmailVerificationToken).where(EmailVerificationToken.user_id == user_id)
            result = await session.execute(stmt)
            print(f"✓ Deleted {result.rowcount} email verification tokens")
            
            # Delete point transactions
            stmt = delete(PointsTransaction).where(PointsTransaction.user_id == user_id)
            result = await session.execute(stmt)
            print(f"✓ Deleted {result.rowcount} point transactions")
            
            # Delete email logs (if they reference user)
            stmt = delete(EmailLog).where(EmailLog.to_email == email)
            result = await session.execute(stmt)
            print(f"✓ Deleted {result.rowcount} email logs")
            
            # Finally, delete the user
            stmt = delete(User).where(User.id == user_id)
            result = await session.execute(stmt)
            print(f"✓ Deleted user record")
            
            # Commit all changes
            await session.commit()
            print("\n✅ Successfully cleaned up all records for user:", email)
            
        except Exception as e:
            await session.rollback()
            print(f"\n❌ Error during cleanup: {e}")
            raise
        finally:
            await engine.dispose()

async def main():
    """Main function"""
    print("SmartyCrop Test User Cleanup")
    print("=" * 40)
    
    # Ask for confirmation
    emails_to_clean = [
        "crystalzhang@outlook.com",
        "cryptatrading@outlook.com"
    ]
    
    print("\nThis will delete the following test users and all their data:")
    for email in emails_to_clean:
        print(f"  - {email}")
    
    confirm = input("\nAre you sure you want to proceed? (yes/no): ")
    if confirm.lower() != 'yes':
        print("Cancelled.")
        return
    
    # Clean up each email
    for email in emails_to_clean:
        print(f"\n🧹 Cleaning up {email}...")
        await cleanup_user(email)
    
    print("\n✅ Cleanup complete! You can now retry the registration process.")

if __name__ == "__main__":
    asyncio.run(main())