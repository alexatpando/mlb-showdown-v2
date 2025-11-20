"""
Tests for authentication utilities (JWT, password hashing).
"""
import pytest
from datetime import datetime, timedelta
from jose import jwt, JWTError

from mlb_showdown.auth.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM,
)


class TestPasswordHashing:
    """Test password hashing functionality."""
    
    def test_get_password_hash_creates_hash(self):
        """Test that password hashing creates a hash."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt format
    
    def test_get_password_hash_different_hashes(self):
        """Test that same password creates different hashes (salt)."""
        password = "testpassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        # Due to salting, hashes should be different
        assert hash1 != hash2
    
    def test_verify_password_correct(self):
        """Test verifying correct password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test verifying incorrect password."""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_verify_password_empty(self):
        """Test verifying empty password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password("", hashed) is False
    
    def test_verify_password_case_sensitive(self):
        """Test that password verification is case-sensitive."""
        password = "TestPassword123"
        hashed = get_password_hash(password)
        
        assert verify_password("testpassword123", hashed) is False
        assert verify_password("TestPassword123", hashed) is True


class TestJWTTokens:
    """Test JWT token creation and validation."""
    
    def test_create_access_token(self):
        """Test creating a JWT access token."""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_access_token_with_expiry(self):
        """Test creating token with custom expiry."""
        data = {"sub": "testuser"}
        expires_delta = timedelta(minutes=15)
        token = create_access_token(data, expires_delta=expires_delta)
        
        # Decode to verify expiry
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        exp_timestamp = decoded["exp"]
        exp_time = datetime.fromtimestamp(exp_timestamp)
        
        # Should expire in about 15 minutes
        expected_exp = datetime.utcnow() + timedelta(minutes=15)
        time_diff = abs((exp_time - expected_exp).total_seconds())
        assert time_diff < 2  # Allow 2 second tolerance
    
    def test_create_access_token_contains_data(self):
        """Test that token contains the provided data."""
        data = {"sub": "testuser", "user_id": 123}
        token = create_access_token(data)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "testuser"
        assert decoded["user_id"] == 123
    
    def test_decode_access_token_valid(self):
        """Test decoding a valid token."""
        data = {"sub": "testuser", "user_id": 123}
        token = create_access_token(data)
        
        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["sub"] == "testuser"
        assert decoded["user_id"] == 123
    
    def test_decode_access_token_expired(self):
        """Test decoding an expired token."""
        data = {"sub": "testuser"}
        # Create token that expires immediately
        expires_delta = timedelta(seconds=-1)
        token = create_access_token(data, expires_delta=expires_delta)
        
        decoded = decode_access_token(token)
        assert decoded is None
    
    def test_decode_access_token_invalid(self):
        """Test decoding an invalid token."""
        invalid_token = "invalid.token.here"
        
        decoded = decode_access_token(invalid_token)
        assert decoded is None
    
    def test_decode_access_token_wrong_signature(self):
        """Test decoding token with wrong signature."""
        data = {"sub": "testuser"}
        # Create token with different secret
        token = jwt.encode(data, "wrong-secret", algorithm=ALGORITHM)
        
        decoded = decode_access_token(token)
        assert decoded is None
    
    def test_token_includes_expiry(self):
        """Test that token includes expiry time."""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert "exp" in decoded
        assert isinstance(decoded["exp"], (int, float))
    
    def test_token_preserves_all_claims(self):
        """Test that token preserves all provided claims."""
        data = {
            "sub": "testuser",
            "user_id": 123,
            "email": "test@example.com",
            "role": "admin"
        }
        token = create_access_token(data)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "testuser"
        assert decoded["user_id"] == 123
        assert decoded["email"] == "test@example.com"
        assert decoded["role"] == "admin"


class TestPasswordSecurity:
    """Test password security best practices."""
    
    def test_password_hash_length(self):
        """Test that password hash has minimum length."""
        password = "test"
        hashed = get_password_hash(password)
        
        # Bcrypt hashes should be at least 60 characters
        assert len(hashed) >= 60
    
    def test_password_hash_not_predictable(self):
        """Test that password hashes are not predictable."""
        passwords = [f"password{i}" for i in range(10)]
        hashes = [get_password_hash(p) for p in passwords]
        
        # All hashes should be unique
        assert len(set(hashes)) == len(hashes)
    
    def test_long_password_handling(self):
        """Test handling of very long passwords."""
        long_password = "a" * 1000
        hashed = get_password_hash(long_password)
        
        assert verify_password(long_password, hashed) is True
    
    def test_special_characters_in_password(self):
        """Test passwords with special characters."""
        special_password = "p@$$w0rd!#%&*()[]{}|\\/<>?~`"
        hashed = get_password_hash(special_password)
        
        assert verify_password(special_password, hashed) is True
    
    def test_unicode_password(self):
        """Test passwords with unicode characters."""
        unicode_password = "пароль密码🔐"
        hashed = get_password_hash(unicode_password)
        
        assert verify_password(unicode_password, hashed) is True

