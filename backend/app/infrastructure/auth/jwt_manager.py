"""
JWT Token Management

Handles creation, validation, and refresh of JWT tokens for API authentication.

JWT (JSON Web Token) is a stateless authentication mechanism where:
- Server creates a signed token with user information
- Token is sent with each request in Authorization header
- Server validates token signature and expiration
- No server-side session storage needed
"""

import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple
import jwt
from app.shared.exceptions import AuthenticationException
from app.shared.logger import get_logger

logger = get_logger(__name__)


class TokenPayload:
    """
    JWT token payload data structure.
    
    Contains user information and Azure-specific claims.
    """
    
    def __init__(
        self,
        user_id: str,
        email: str,
        display_name: str,
        azure_object_id: str,
        roles: list = None,
        scopes: list = None
    ):
        """Initialize token payload."""
        self.user_id = user_id
        self.email = email
        self.display_name = display_name
        self.azure_object_id = azure_object_id
        self.roles = roles or []
        self.scopes = scopes or []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert payload to dictionary for JWT encoding."""
        return {
            'user_id': self.user_id,
            'email': self.email,
            'display_name': self.display_name,
            'azure_object_id': self.azure_object_id,
            'roles': self.roles,
            'scopes': self.scopes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TokenPayload':
        """Create payload from dictionary (from decoded JWT)."""
        return cls(
            user_id=data.get('user_id'),
            email=data.get('email'),
            display_name=data.get('display_name'),
            azure_object_id=data.get('azure_object_id'),
            roles=data.get('roles', []),
            scopes=data.get('scopes', [])
        )


class JWTManager:
    """
    Manages JWT token creation, validation, and refresh.
    
    Handles:
    - Token generation with custom claims
    - Token validation and signature verification
    - Token refresh logic
    - Token expiration and revocation
    """
    
    def __init__(self):
        """Initialize JWT manager with configuration."""
        self.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')
        self.algorithm = 'HS256'
        self.access_token_expire_hours = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE', 1))
        self.refresh_token_expire_days = int(os.getenv('JWT_REFRESH_TOKEN_EXPIRE', 7))
        
        if self.secret_key == 'dev-secret-key':
            logger.warning(
                "Using default JWT secret key. "
                "Set SECRET_KEY in environment for production."
            )
    
    def create_access_token(
        self,
        payload: TokenPayload,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a JWT access token.
        
        Args:
            payload: Token payload with user information
            expires_delta: Custom expiration time (default: configured hours)
            
        Returns:
            Encoded JWT token
            
        Raises:
            Exception: If token creation fails
        """
        if expires_delta is None:
            expires_delta = timedelta(hours=self.access_token_expire_hours)
        
        expire = datetime.utcnow() + expires_delta
        
        # Create claims
        claims = payload.to_dict()
        claims.update({
            'exp': expire,
            'iat': datetime.utcnow(),
            'type': 'access'
        })
        
        try:
            token = jwt.encode(
                claims,
                self.secret_key,
                algorithm=self.algorithm
            )
            logger.debug(f"Access token created for user: {payload.user_id}")
            return token
        except Exception as e:
            logger.error(f"Failed to create access token: {str(e)}")
            raise AuthenticationException(
                "Failed to create token",
                error_code="TOKEN_CREATION_ERROR"
            )
    
    def create_refresh_token(
        self,
        user_id: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a JWT refresh token.
        
        Refresh tokens have longer expiration and are used to get new access tokens.
        
        Args:
            user_id: User identifier
            expires_delta: Custom expiration time (default: configured days)
            
        Returns:
            Encoded refresh token
        """
        if expires_delta is None:
            expires_delta = timedelta(days=self.refresh_token_expire_days)
        
        expire = datetime.utcnow() + expires_delta
        
        claims = {
            'user_id': user_id,
            'exp': expire,
            'iat': datetime.utcnow(),
            'type': 'refresh'
        }
        
        try:
            token = jwt.encode(
                claims,
                self.secret_key,
                algorithm=self.algorithm
            )
            logger.debug(f"Refresh token created for user: {user_id}")
            return token
        except Exception as e:
            logger.error(f"Failed to create refresh token: {str(e)}")
            raise AuthenticationException(
                "Failed to create refresh token",
                error_code="REFRESH_TOKEN_ERROR"
            )
    
    def validate_token(self, token: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate JWT token and return payload if valid.
        
        Args:
            token: JWT token to validate
            
        Returns:
            Tuple of (is_valid, payload_or_none)
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            logger.debug(f"Token validated successfully")
            return True, payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token validation failed: Expired")
            return False, None
        except jwt.InvalidSignatureError:
            logger.warning("Token validation failed: Invalid signature")
            return False, None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Token validation failed: {str(e)}")
            return False, None
        except Exception as e:
            logger.error(f"Unexpected error validating token: {str(e)}")
            return False, None
    
    def verify_access_token(self, token: str) -> TokenPayload:
        """
        Verify and decode an access token.
        
        Args:
            token: Access token to verify
            
        Returns:
            TokenPayload object with user information
            
        Raises:
            AuthenticationException: If token is invalid or expired
        """
        is_valid, payload = self.validate_token(token)
        
        if not is_valid:
            raise AuthenticationException(
                "Invalid or expired token",
                error_code="INVALID_TOKEN"
            )
        
        if payload.get('type') != 'access':
            raise AuthenticationException(
                "Not an access token",
                error_code="INVALID_TOKEN_TYPE"
            )
        
        return TokenPayload.from_dict(payload)
    
    def verify_refresh_token(self, token: str) -> str:
        """
        Verify and decode a refresh token.
        
        Args:
            token: Refresh token to verify
            
        Returns:
            User ID from token
            
        Raises:
            AuthenticationException: If token is invalid or expired
        """
        is_valid, payload = self.validate_token(token)
        
        if not is_valid:
            raise AuthenticationException(
                "Invalid or expired refresh token",
                error_code="INVALID_REFRESH_TOKEN"
            )
        
        if payload.get('type') != 'refresh':
            raise AuthenticationException(
                "Not a refresh token",
                error_code="INVALID_TOKEN_TYPE"
            )
        
        return payload.get('user_id')
    
    def decode_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Decode token without validation (for inspection).
        
        WARNING: Only use for inspection, always validate first.
        
        Args:
            token: Token to decode
            
        Returns:
            Decoded payload or None if decode fails
        """
        try:
            return jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                options={"verify_signature": False}
            )
        except Exception:
            return None


# Global JWT manager instance
_jwt_manager = JWTManager()


def get_jwt_manager() -> JWTManager:
    """
    Get the global JWT manager.
    
    Returns:
        JWTManager instance
    """
    return _jwt_manager
