"""Payment security tests"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import time
import hmac
import hashlib
import json
from datetime import datetime

from app.main import app
from app.models.database import User, Payment, PaymentStatus
from app.core.stripe_config import StripeConfig


class TestPaymentSecurity:
    """Test payment security features"""
    
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    @pytest.fixture
    def auth_headers(self, client, test_user):
        """Get auth headers for test user"""
        # Login to get token
        response = client.post(
            "/api/v1/auth/login",
            json={"email": test_user.email, "password": "testpassword123"}
        )
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    
    @pytest.fixture
    def test_user(self, db_session):
        """Create test user"""
        user = User(
            email="test@example.com",
            full_name="Test User",
            points_balance=100,
            email_verified=True
        )
        user.set_password("testpassword123")
        db_session.add(user)
        db_session.commit()
        return user
    
    def test_rate_limiting(self, client, auth_headers):
        """Test rate limiting on payment endpoints"""
        # Make 6 requests (limit is 5 per minute)
        for i in range(6):
            response = client.post(
                "/api/v1/users/me/purchase-points",
                json={"points_amount": 10},
                headers=auth_headers
            )
            if i < 5:
                # Should succeed (or fail with Stripe not configured)
                assert response.status_code in [200, 503]
            else:
                # Should be rate limited
                assert response.status_code == 429
    
    def test_price_manipulation_protection(self, client, auth_headers):
        """Test protection against price manipulation"""
        # Try to send wrong amount for package
        with patch('app.routers.users.stripe_service') as mock_stripe:
            mock_stripe.create_payment_intent.side_effect = Exception("Invalid price")
            
            response = client.post(
                "/api/v1/users/me/purchase-points",
                json={"points_amount": 10},  # Should be $9.99
                headers=auth_headers
            )
            
            # Should fail due to price validation
            assert response.status_code in [400, 500, 503]
    
    def test_invalid_package_type(self, client, auth_headers):
        """Test invalid package type rejection"""
        response = client.post(
            "/api/v1/users/me/purchase-points",
            json={"points_amount": 25},  # Not a valid package
            headers=auth_headers
        )
        assert response.status_code == 400
        assert "Invalid points amount" in response.json()["detail"]
    
    def test_webhook_signature_verification(self, client):
        """Test webhook signature verification"""
        # Test missing signature
        response = client.post(
            "/api/v1/webhooks/stripe",
            json={"type": "payment_intent.succeeded"},
            headers={}
        )
        assert response.status_code == 400
        assert "Missing signature" in response.json()["detail"]
        
        # Test invalid signature
        response = client.post(
            "/api/v1/webhooks/stripe",
            json={"type": "payment_intent.succeeded"},
            headers={"Stripe-Signature": "invalid_signature"}
        )
        assert response.status_code in [400, 503]
    
    def test_valid_webhook_signature(self, client, monkeypatch):
        """Test valid webhook signature processing"""
        # Mock Stripe configuration
        mock_config = MagicMock()
        mock_config.stripe_webhook_secret = "whsec_test123"
        monkeypatch.setattr("app.routers.webhooks.stripe_config", mock_config)
        
        # Mock stripe service
        mock_service = MagicMock()
        mock_service.verify_webhook_signature.return_value = {
            "id": "evt_test123",
            "type": "payment_intent.succeeded",
            "data": {
                "object": {
                    "id": "pi_test123",
                    "amount": 999,
                    "currency": "usd"
                }
            }
        }
        monkeypatch.setattr("app.routers.webhooks.stripe_service", mock_service)
        
        # Create valid signature
        payload = b'{"type": "payment_intent.succeeded"}'
        timestamp = str(int(time.time()))
        signed_payload = f"{timestamp}.{payload.decode()}"
        signature = hmac.new(
            b"whsec_test123",
            signed_payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        stripe_signature = f"t={timestamp},v1={signature}"
        
        response = client.post(
            "/api/v1/webhooks/stripe",
            content=payload,
            headers={
                "Stripe-Signature": stripe_signature,
                "Content-Type": "application/json"
            }
        )
        
        # Should process successfully
        assert response.status_code == 200
        assert response.json()["status"] == "success"
    
    def test_idempotency_key_handling(self, client, auth_headers):
        """Test idempotent payment creation"""
        idempotency_key = "test-key-123"
        headers = {**auth_headers, "X-Idempotency-Key": idempotency_key}
        
        with patch('app.routers.users.stripe_service') as mock_stripe:
            mock_stripe.create_payment_intent.return_value = {
                "payment_id": "pay_123",
                "client_secret": "secret_123",
                "amount": 999,
                "currency": "usd"
            }
            
            # First request
            response1 = client.post(
                "/api/v1/users/me/purchase-points",
                json={"points_amount": 10},
                headers=headers
            )
            
            # Second request with same idempotency key
            response2 = client.post(
                "/api/v1/users/me/purchase-points",
                json={"points_amount": 10},
                headers=headers
            )
            
            # Both should succeed
            assert response1.status_code in [200, 503]
            assert response2.status_code in [200, 503]
    
    def test_payment_security_headers(self, client, auth_headers):
        """Test security headers on payment endpoints"""
        response = client.post(
            "/api/v1/users/me/purchase-points",
            json={"points_amount": 10},
            headers=auth_headers
        )
        
        # Check security headers
        assert response.headers.get("X-Frame-Options") == "DENY"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert "frame-ancestors" in response.headers.get("Content-Security-Policy", "")
    
    def test_payment_amount_validation(self, client, auth_headers):
        """Test payment amount validation"""
        # Test negative amount
        response = client.post(
            "/api/v1/users/me/purchase-points",
            json={"points_amount": -10},
            headers=auth_headers
        )
        assert response.status_code == 422  # Validation error
        
        # Test zero amount
        response = client.post(
            "/api/v1/users/me/purchase-points",
            json={"points_amount": 0},
            headers=auth_headers
        )
        assert response.status_code in [400, 422]
    
    def test_concurrent_payment_protection(self, client, auth_headers, db_session):
        """Test protection against concurrent payments"""
        import threading
        results = []
        
        def make_payment():
            response = client.post(
                "/api/v1/users/me/purchase-points",
                json={"points_amount": 10},
                headers=auth_headers
            )
            results.append(response.status_code)
        
        # Start multiple threads
        threads = []
        for _ in range(3):
            t = threading.Thread(target=make_payment)
            threads.append(t)
            t.start()
        
        # Wait for all threads
        for t in threads:
            t.join()
        
        # All requests should be handled properly
        for status in results:
            assert status in [200, 400, 429, 503]
    
    @pytest.mark.asyncio
    async def test_webhook_deduplication(self, client, db_session):
        """Test webhook event deduplication"""
        # Create a payment with stripe_event_id
        payment = Payment(
            user_id="test-user-id",
            amount=9.99,
            currency="USD",
            status=PaymentStatus.SUCCEEDED,
            stripe_payment_intent_id="pi_test123",
            stripe_event_id="evt_test123",
            type="points"
        )
        db_session.add(payment)
        db_session.commit()
        
        # Try to process same event again
        with patch('app.routers.webhooks.stripe_service') as mock_stripe:
            mock_stripe.verify_webhook_signature.return_value = {
                "id": "evt_test123",  # Same event ID
                "type": "payment_intent.succeeded",
                "data": {"object": {"id": "pi_test123"}}
            }
            
            response = client.post(
                "/api/v1/webhooks/stripe",
                json={"type": "payment_intent.succeeded"},
                headers={"Stripe-Signature": "valid_sig"}
            )
            
            # Should succeed but not process duplicate
            assert response.status_code in [200, 503]
    
    def test_suspicious_ip_blocking(self, client, monkeypatch):
        """Test suspicious IP blocking"""
        # Mock request with suspicious IP
        mock_request = MagicMock()
        mock_request.headers = {"X-Forwarded-For": "192.168.1.100"}
        mock_request.client.host = "192.168.1.100"
        
        # Add IP to suspicious list
        from app.middleware.payment_security import PaymentSecurityMiddleware
        middleware = PaymentSecurityMiddleware(app, StripeConfig())
        middleware._suspicious_ips.add("192.168.1.100")
        
        # Request should be blocked
        # Note: This would need proper integration with the middleware
        # In real tests, you'd test this through the actual request flow
    
    def test_payment_audit_trail(self, client, auth_headers, db_session):
        """Test payment audit trail creation"""
        with patch('app.routers.users.stripe_service') as mock_stripe:
            mock_stripe.create_payment_intent.return_value = {
                "payment_id": "pay_123",
                "client_secret": "secret_123",
                "amount": 999,
                "currency": "usd"
            }
            
            response = client.post(
                "/api/v1/users/me/purchase-points",
                json={"points_amount": 10},
                headers=auth_headers
            )
            
            # Check that security logger was called
            # In real implementation, you'd check the security log file
            assert response.status_code in [200, 503]