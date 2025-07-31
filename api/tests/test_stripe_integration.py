"""Stripe integration tests"""
import pytest
import pytest_asyncio
from unittest.mock import patch, MagicMock, AsyncMock
import stripe
from decimal import Decimal

from app.models.database import User, Payment, PointsTransaction, PaymentStatus
from app.services.stripe_service import StripeService
from app.core.stripe_config import StripeConfig


class TestStripeIntegration:
    """Test Stripe service integration"""
    
    @pytest_asyncio.fixture
    async def stripe_service(self):
        """Create Stripe service instance"""
        # Mock config for testing
        config = MagicMock(spec=StripeConfig)
        config.stripe_secret_key = "sk_test_fake"
        config.stripe_webhook_secret = "whsec_test_fake"
        config.stripe_api_version = "2023-10-16"
        config.stripe_webhook_tolerance = 300
        config.is_production = False
        config.get_price_id_for_package.return_value = "price_test123"
        
        return StripeService(config)
    
    @pytest_asyncio.fixture
    async def test_user(self, test_db):
        """Create a test user"""
        async with test_db() as db:
            user = User(
                email="stripe_test@example.com",
                full_name="Stripe Test User",
                points_balance=0,
                email_verified=True
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            return user
    
    @pytest.mark.asyncio
    async def test_create_customer(self, stripe_service, test_user, test_db):
        """Test Stripe customer creation"""
        async with test_db() as db:
            # Mock Stripe customer creation
            mock_customer = MagicMock()
            mock_customer.id = "cus_test123"
            mock_customer.deleted = False
            
            with patch('stripe.Customer.create', return_value=mock_customer):
                customer_id = await stripe_service.create_or_get_customer(test_user, db)
                
                assert customer_id == "cus_test123"
                
                # Verify user was updated
                await db.refresh(test_user)
                assert test_user.stripe_customer_id == "cus_test123"
    
    @pytest.mark.asyncio
    async def test_create_payment_intent(self, stripe_service, test_user, test_db):
        """Test payment intent creation"""
        async with test_db() as db:
            # Mock customer creation
            test_user.stripe_customer_id = "cus_test123"
            
            # Mock Stripe payment intent
            mock_intent = MagicMock()
            mock_intent.id = "pi_test123"
            mock_intent.client_secret = "pi_test123_secret"
            mock_intent.status = "requires_payment_method"
            
            with patch('stripe.Customer.retrieve', return_value=MagicMock(deleted=False)):
                with patch('stripe.PaymentIntent.create', return_value=mock_intent):
                    result = await stripe_service.create_payment_intent(
                        user=test_user,
                        amount_cents=999,
                        points=10,
                        package_type="small",
                        db=db,
                        client_ip="127.0.0.1",
                        user_agent="Test Browser"
                    )
                    
                    assert result["client_secret"] == "pi_test123_secret"
                    assert result["amount"] == 999
                    assert result["currency"] == "usd"
                    
                    # Verify payment record was created
                    payment = db.query(Payment).filter(
                        Payment.user_id == test_user.id
                    ).first()
                    assert payment is not None
                    assert payment.amount == Decimal("9.99")
                    assert payment.status == PaymentStatus.PENDING
                    assert payment.stripe_payment_intent_id == "pi_test123"
    
    @pytest.mark.asyncio
    async def test_price_manipulation_detection(self, stripe_service, test_user, test_db):
        """Test price manipulation detection"""
        async with test_db() as db:
            # Try to create payment with wrong price
            with pytest.raises(Exception) as exc_info:
                await stripe_service.create_payment_intent(
                    user=test_user,
                    amount_cents=100,  # Wrong price for small package
                    points=10,
                    package_type="small",
                    db=db
                )
            
            assert "Invalid price" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_handle_payment_success(self, stripe_service, test_user, test_db):
        """Test successful payment handling"""
        async with test_db() as db:
            # Create a pending payment
            payment = Payment(
                user_id=test_user.id,
                amount=Decimal("9.99"),
                currency="USD",
                status=PaymentStatus.PENDING,
                stripe_payment_intent_id="pi_test123",
                product_type="points",
                product_details={"points": 10, "package": "small"}
            )
            db.add(payment)
            await db.commit()
            
            # Mock Stripe payment intent retrieval
            mock_intent = MagicMock()
            mock_intent.status = "succeeded"
            mock_intent.amount = 999
            
            with patch('stripe.PaymentIntent.retrieve', return_value=mock_intent):
                await stripe_service.handle_payment_success(
                    payment_intent_id="pi_test123",
                    stripe_event_id="evt_test123",
                    db=db
                )
                
                # Verify payment was updated
                await db.refresh(payment)
                assert payment.status == PaymentStatus.SUCCEEDED
                assert payment.completed_at is not None
                assert payment.stripe_event_id == "evt_test123"
                
                # Verify user points were updated
                await db.refresh(test_user)
                assert test_user.points_balance == 10
                
                # Verify points transaction was created
                points_tx = db.query(PointsTransaction).filter(
                    PointsTransaction.user_id == test_user.id
                ).first()
                assert points_tx is not None
                assert points_tx.points == 10
                assert points_tx.transaction_type == "purchase"
    
    @pytest.mark.asyncio
    async def test_webhook_signature_verification(self, stripe_service):
        """Test webhook signature verification"""
        # Test valid signature
        payload = b'{"id": "evt_test", "type": "payment_intent.succeeded"}'
        
        mock_event = {
            "id": "evt_test",
            "type": "payment_intent.succeeded"
        }
        
        with patch('stripe.Webhook.construct_event', return_value=mock_event):
            event = await stripe_service.verify_webhook_signature(
                payload, "valid_signature"
            )
            assert event["id"] == "evt_test"
        
        # Test invalid signature
        with patch('stripe.Webhook.construct_event', 
                  side_effect=stripe.error.SignatureVerificationError("Invalid", "sig")):
            with pytest.raises(Exception) as exc_info:
                await stripe_service.verify_webhook_signature(
                    payload, "invalid_signature"
                )
            assert "Invalid signature" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_duplicate_webhook_handling(self, stripe_service, test_user, test_db):
        """Test duplicate webhook event handling"""
        async with test_db() as db:
            # Create a payment that's already processed
            payment = Payment(
                user_id=test_user.id,
                amount=Decimal("9.99"),
                currency="USD",
                status=PaymentStatus.SUCCEEDED,
                stripe_payment_intent_id="pi_test123",
                stripe_event_id="evt_test123",  # Already processed
                product_type="points"
            )
            db.add(payment)
            await db.commit()
            
            # Try to process the same event again
            mock_intent = MagicMock()
            mock_intent.status = "succeeded"
            mock_intent.amount = 999
            
            with patch('stripe.PaymentIntent.retrieve', return_value=mock_intent):
                # Should not raise an error, but should skip processing
                await stripe_service.handle_payment_success(
                    payment_intent_id="pi_test123",
                    stripe_event_id="evt_test123",  # Same event ID
                    db=db
                )
                
                # User balance should not change
                await db.refresh(test_user)
                assert test_user.points_balance == 0  # No double credit
    
    @pytest.mark.asyncio
    async def test_velocity_limit_check(self, stripe_service, test_user, test_db):
        """Test payment velocity limit checking"""
        async with test_db() as db:
            # Create multiple recent payment attempts
            for i in range(11):
                payment = Payment(
                    user_id=test_user.id,
                    amount=Decimal("9.99"),
                    currency="USD",
                    status=PaymentStatus.PENDING,
                    product_type="points"
                )
                db.add(payment)
            await db.commit()
            
            # Check velocity
            count = await stripe_service._check_velocity_limits(test_user.id, db)
            assert count >= 11
            
            # Should reject new payment attempt
            with pytest.raises(Exception) as exc_info:
                await stripe_service.create_payment_intent(
                    user=test_user,
                    amount_cents=999,
                    points=10,
                    package_type="small",
                    db=db
                )
            assert "Too many payment attempts" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_payment_failure_handling(self, stripe_service, test_user, test_db):
        """Test payment failure handling"""
        async with test_db() as db:
            # Create a pending payment
            payment = Payment(
                user_id=test_user.id,
                amount=Decimal("9.99"),
                currency="USD",
                status=PaymentStatus.PENDING,
                stripe_payment_intent_id="pi_test123",
                product_type="points"
            )
            db.add(payment)
            await db.commit()
            
            # Handle failure
            await stripe_service.handle_payment_failure(
                payment_intent_id="pi_test123",
                stripe_event_id="evt_test456",
                failure_reason="Card declined",
                db=db
            )
            
            # Verify payment was updated
            await db.refresh(payment)
            assert payment.status == PaymentStatus.FAILED
            assert payment.stripe_event_id == "evt_test456"
            assert payment.metadata["failure_reason"] == "Card declined"
            
            # Verify user points were NOT updated
            await db.refresh(test_user)
            assert test_user.points_balance == 0