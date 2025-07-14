"""
Tests for authentication module
"""
import pytest
from datetime import datetime, timedelta
from app.core.auth import (
    create_access_token, 
    decode_access_token, 
    generate_api_key, 
    hash_api_key,
    verify_password,
    get_password_hash
)
from app.core.exceptions import AuthenticationError


class TestJWTTokens:
    """Test JWT token operations"""
    
    def test_create_access_token(self):
        """Test creating access token"""
        data = {"sub": "test@example.com", "role": "user"}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 50  # JWT tokens are typically long
    
    def test_create_access_token_with_expiry(self):
        """Test creating access token with custom expiry"""
        data = {"sub": "test@example.com"}
        expires_delta = timedelta(minutes=5)
        token = create_access_token(data, expires_delta)
        
        # Decode and check expiry
        payload = decode_access_token(token)
        assert "exp" in payload
        assert payload["sub"] == "test@example.com"
    
    def test_decode_valid_token(self):
        """Test decoding valid token"""
        data = {"sub": "test@example.com", "role": "admin"}
        token = create_access_token(data)
        
        decoded = decode_access_token(token)
        assert decoded["sub"] == "test@example.com"
        assert decoded["role"] == "admin"
        assert "exp" in decoded
    
    def test_decode_invalid_token(self):
        """Test decoding invalid token"""
        with pytest.raises(AuthenticationError):
            decode_access_token("invalid.token.here")
    
    def test_decode_expired_token(self):
        """Test decoding expired token"""
        data = {"sub": "test@example.com"}
        # Create token that expires immediately
        expires_delta = timedelta(seconds=-1)
        token = create_access_token(data, expires_delta)
        
        with pytest.raises(AuthenticationError):
            decode_access_token(token)


class TestPasswordHashing:
    """Test password hashing operations"""
    
    def test_hash_password(self):
        """Test password hashing"""
        password = "my_secure_password"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 50  # Bcrypt hashes are long
        assert hashed.startswith("$2b$")  # Bcrypt prefix
    
    def test_verify_correct_password(self):
        """Test verifying correct password"""
        password = "my_secure_password"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_incorrect_password(self):
        """Test verifying incorrect password"""
        password = "my_secure_password"
        wrong_password = "wrong_password"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False


class TestAPIKeys:
    """Test API key operations"""
    
    def test_generate_api_key(self):
        """Test API key generation"""
        key = generate_api_key()
        
        assert isinstance(key, str)
        assert key.startswith("ik_")
        assert len(key) > 40  # Should be long enough
    
    def test_generate_unique_api_keys(self):
        """Test that generated API keys are unique"""
        key1 = generate_api_key()
        key2 = generate_api_key()
        
        assert key1 != key2
    
    def test_hash_api_key(self):
        """Test API key hashing"""
        key = "ik_test_key_12345678901234567890"
        hashed = hash_api_key(key)
        
        assert hashed != key
        assert len(hashed) == 64  # SHA256 hex digest length
        assert isinstance(hashed, str)
    
    def test_hash_api_key_consistent(self):
        """Test that hashing the same key produces same result"""
        key = "ik_test_key_12345678901234567890"
        hash1 = hash_api_key(key)
        hash2 = hash_api_key(key)
        
        assert hash1 == hash2