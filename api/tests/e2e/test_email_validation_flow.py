"""
End-to-end tests for email validation flow
"""
import pytest
import asyncio
from datetime import datetime, timedelta
from sqlalchemy import select
from httpx import AsyncClient
from unittest.mock import Mock, patch, AsyncMock

from app.models.database import User, EmailVerificationToken, PointsTransaction
from app.services.email_verification import EmailVerificationService
from app.services.email_service import EmailService
from app.core.config import get_settings

settings = get_settings()


@pytest.mark.asyncio
class TestEmailValidationFlow:
    """Test complete email validation flow"""

    async def test_full_registration_and_verification_flow(
        self, async_client: AsyncClient, test_db
    ):
        """Test complete flow from registration to email verification"""
        # 1. Register a new user
        register_data = {
            "email": "test_e2e@example.com",
            "password": "TestPassword123!",
            "full_name": "Test User",
        }

        # Mock email sending
        with patch(
            "app.services.email_service.EmailService.send_email", new_callable=AsyncMock
        ) as mock_send:
            mock_send.return_value = True

            response = await async_client.post(
                "/api/v1/auth/register", json=register_data
            )
            assert response.status_code == 200

            data = response.json()
            assert data["user"]["email"] == register_data["email"]
            assert data["user"]["email_verified"] is False
            assert data["user"]["points_balance"] == 0  # No points yet
            assert "access_token" in data
            assert "refresh_token" in data

            # Verify email was called
            mock_send.assert_called_once()
            call_args = mock_send.call_args[1]
            assert call_args["to_email"] == register_data["email"]
            assert "Verify your SmartyCrop account" in call_args["subject"]

        # 2. Check that verification token was created
        async with test_db() as db:
            stmt = select(User).where(User.email == register_data["email"])
            result = await db.execute(stmt)
            user = result.scalar_one()

            stmt = select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
            result = await db.execute(stmt)
            token = result.scalar_one()

            assert token is not None
            assert token.used_at is None
            assert token.expires_at > datetime.utcnow()

            verification_token = token.token
            user_id = user.id

        # 3. Attempt to access protected endpoint while unverified
        headers = {"Authorization": f"Bearer {data['access_token']}"}
        response = await async_client.get(
            "/api/v1/auth/verification-status", headers=headers
        )
        assert response.status_code == 200
        status_data = response.json()
        assert status_data["email_verified"] is False
        assert status_data["email"] == register_data["email"]

        # 4. Verify email with token
        response = await async_client.post(
            f"/api/v1/auth/verify-email/{verification_token}"
        )
        assert response.status_code == 200

        verify_data = response.json()
        assert verify_data["user"]["email_verified"] is True
        assert verify_data["user"]["points_balance"] == settings.signup_bonus_credits
        assert "access_token" in verify_data

        # 5. Check database state after verification
        async with test_db() as db:
            stmt = select(User).where(User.id == user_id)
            result = await db.execute(stmt)
            user = result.scalar_one()

            assert user.email_verified is True
            assert user.points_balance == settings.signup_bonus_credits

            # Check token is marked as used
            stmt = select(EmailVerificationToken).where(
                EmailVerificationToken.token == verification_token
            )
            result = await db.execute(stmt)
            token = result.scalar_one()
            assert token.used_at is not None

            # Check points transaction was created
            stmt = select(PointsTransaction).where(PointsTransaction.user_id == user_id)
            result = await db.execute(stmt)
            transaction = result.scalar_one()

            assert transaction.type == "bonus"
            assert transaction.amount == settings.signup_bonus_credits
            assert transaction.reference_type == "email_verification"

    async def test_resend_verification_email(self, async_client: AsyncClient, test_db):
        """Test resending verification email with rate limiting"""
        # Create unverified user
        register_data = {
            "email": "test_resend@example.com",
            "password": "TestPassword123!",
            "full_name": "Test Resend",
        }

        with patch(
            "app.services.email_service.EmailService.send_email", new_callable=AsyncMock
        ) as mock_send:
            mock_send.return_value = True

            response = await async_client.post(
                "/api/v1/auth/register", json=register_data
            )
            assert response.status_code == 200

        # Test resend email
        with patch(
            "app.services.email_service.EmailService.send_email", new_callable=AsyncMock
        ) as mock_send:
            mock_send.return_value = True

            # First resend should work
            response = await async_client.post(
                "/api/v1/auth/resend-verification",
                json={"email": register_data["email"]},
            )
            assert response.status_code == 200
            assert "Verification email sent" in response.json()["message"]
            mock_send.assert_called_once()

            # Second immediate resend should be rate limited
            response = await async_client.post(
                "/api/v1/auth/resend-verification",
                json={"email": register_data["email"]},
            )
            assert response.status_code == 429
            assert "Too many resend attempts" in response.json()["detail"]

    async def test_login_unverified_user(self, async_client: AsyncClient, test_db):
        """Test login behavior for unverified users"""
        # Create unverified user
        register_data = {
            "email": "test_unverified@example.com",
            "password": "TestPassword123!",
            "full_name": "Test Unverified",
        }

        with patch(
            "app.services.email_service.EmailService.send_email", new_callable=AsyncMock
        ):
            response = await async_client.post(
                "/api/v1/auth/register", json=register_data
            )
            assert response.status_code == 200

        # Login with unverified account
        login_data = {
            "email": register_data["email"],
            "password": register_data["password"],
        }

        response = await async_client.post("/api/v1/auth/login", json=login_data)
        assert response.status_code == 200

        data = response.json()
        assert data["user"]["email_verified"] is False
        assert data["user"]["points_balance"] == 0

    async def test_expired_verification_token(self, async_client: AsyncClient, test_db):
        """Test verification with expired token"""
        # Create user with expired token
        register_data = {
            "email": "test_expired@example.com",
            "password": "TestPassword123!",
            "full_name": "Test Expired",
        }

        with patch(
            "app.services.email_service.EmailService.send_email", new_callable=AsyncMock
        ):
            response = await async_client.post(
                "/api/v1/auth/register", json=register_data
            )
            assert response.status_code == 200

        # Manually expire the token
        async with test_db() as db:
            stmt = select(User).where(User.email == register_data["email"])
            result = await db.execute(stmt)
            user = result.scalar_one()

            stmt = select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
            result = await db.execute(stmt)
            token = result.scalar_one()

            # Set expiration to past
            token.expires_at = datetime.utcnow() - timedelta(hours=1)
            await db.commit()

            expired_token = token.token

        # Try to verify with expired token
        response = await async_client.post(f"/api/v1/auth/verify-email/{expired_token}")
        assert response.status_code == 400
        assert "Invalid or expired verification token" in response.json()["detail"]

    async def test_already_verified_user(self, async_client: AsyncClient, test_db):
        """Test verification for already verified user"""
        # Create and verify user
        register_data = {
            "email": "test_already_verified@example.com",
            "password": "TestPassword123!",
            "full_name": "Test Already Verified",
        }

        with patch(
            "app.services.email_service.EmailService.send_email", new_callable=AsyncMock
        ):
            response = await async_client.post(
                "/api/v1/auth/register", json=register_data
            )
            assert response.status_code == 200

        # Get token and verify
        async with test_db() as db:
            stmt = select(User).where(User.email == register_data["email"])
            result = await db.execute(stmt)
            user = result.scalar_one()

            stmt = select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
            result = await db.execute(stmt)
            token = result.scalar_one()
            verification_token = token.token

        # First verification
        response = await async_client.post(
            f"/api/v1/auth/verify-email/{verification_token}"
        )
        assert response.status_code == 200

        # Try to verify again with same token
        response = await async_client.post(
            f"/api/v1/auth/verify-email/{verification_token}"
        )
        assert response.status_code == 400  # Token already used

        # Try to resend verification for verified user
        response = await async_client.post(
            "/api/v1/auth/resend-verification", json={"email": register_data["email"]}
        )
        assert response.status_code == 400
        assert "Email is already verified" in response.json()["detail"]

    async def test_oauth_user_registration(self, async_client: AsyncClient, test_db):
        """Test that OAuth users are pre-verified and get points immediately"""
        # This would normally be handled by OAuth callback
        # For testing, we'll directly create an OAuth user
        from app.core.auth import create_user

        async with test_db() as db:
            user = await create_user(
                email="oauth_user@example.com",
                password="not_used",  # OAuth users don't use passwords
                full_name="OAuth User",
                auth_provider="google",
                auth_provider_id="google_123",
                db=db,
            )

            assert user.email_verified is True
            assert user.points_balance == settings.signup_bonus_credits

            # Check no verification token was created
            stmt = select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
            result = await db.execute(stmt)
            tokens = result.scalars().all()
            assert len(tokens) == 0


@pytest.mark.asyncio
class TestEmailValidationEdgeCases:
    """Test edge cases and error scenarios"""

    async def test_invalid_verification_token(self, async_client: AsyncClient):
        """Test verification with invalid token format"""
        response = await async_client.post(
            "/api/v1/auth/verify-email/invalid_token_123"
        )
        assert response.status_code == 400
        assert "Invalid or expired verification token" in response.json()["detail"]

    async def test_resend_nonexistent_email(self, async_client: AsyncClient):
        """Test resending to non-existent email"""
        response = await async_client.post(
            "/api/v1/auth/resend-verification",
            json={"email": "nonexistent@example.com"},
        )
        assert response.status_code == 200  # Don't reveal if email exists
        assert "If the email exists" in response.json()["message"]

    async def test_concurrent_verification_attempts(
        self, async_client: AsyncClient, test_db
    ):
        """Test concurrent verification attempts with same token"""
        # Create user
        register_data = {
            "email": "test_concurrent@example.com",
            "password": "TestPassword123!",
            "full_name": "Test Concurrent",
        }

        with patch(
            "app.services.email_service.EmailService.send_email", new_callable=AsyncMock
        ):
            response = await async_client.post(
                "/api/v1/auth/register", json=register_data
            )
            assert response.status_code == 200

        # Get token
        async with test_db() as db:
            stmt = select(User).where(User.email == register_data["email"])
            result = await db.execute(stmt)
            user = result.scalar_one()

            stmt = select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
            result = await db.execute(stmt)
            token = result.scalar_one()
            verification_token = token.token

        # Simulate concurrent requests
        tasks = [
            async_client.post(f"/api/v1/auth/verify-email/{verification_token}")
            for _ in range(3)
        ]

        responses = await asyncio.gather(*tasks, return_exceptions=True)

        # Only one should succeed
        success_count = sum(
            1
            for r in responses
            if not isinstance(r, Exception) and r.status_code == 200
        )
        assert success_count == 1

        # Others should fail
        fail_count = sum(
            1
            for r in responses
            if not isinstance(r, Exception) and r.status_code == 400
        )
        assert fail_count == 2
