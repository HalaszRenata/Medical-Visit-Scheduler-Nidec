"""
Authentication Decorators and Middleware

Provides Flask decorators and middleware for:
- Requiring authentication on routes
- Checking user permissions
- Token validation
- Role-based access control
"""

from functools import wraps
from typing import Callable, Any, Optional
from flask import request, g
from app.shared.exceptions import (
    AuthenticationException,
    AuthorizationException
)
from app.shared.logger import get_logger
from app.infrastructure.auth.jwt_manager import get_jwt_manager

logger = get_logger(__name__)


def extract_token_from_request() -> Optional[str]:
    """
    Extract JWT token from request Authorization header.
    
    Expected format: Authorization: Bearer <token>
    
    Returns:
        Token string or None if not found
    """
    auth_header = request.headers.get('Authorization', '')
    
    if not auth_header:
        return None
    
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return None
    
    return parts[1]


def require_auth(f: Callable) -> Callable:
    """
    Decorator to require authentication on a route.
    
    Validates JWT token and extracts user information.
    Sets g.current_user with TokenPayload object.
    
    Usage:
        @app.route('/api/profile')
        @require_auth
        def get_profile():
            user = g.current_user
            return jsonify({'email': user.email})
    
    Raises:
        AuthenticationException: If token is missing, invalid, or expired
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Extract token from Authorization header
        token = extract_token_from_request()
        
        if not token:
            logger.warning("Request missing authorization token")
            raise AuthenticationException(
                "Authorization token required",
                error_code="MISSING_TOKEN"
            )
        
        # Validate and verify token
        jwt_manager = get_jwt_manager()
        try:
            payload = jwt_manager.verify_access_token(token)
            g.current_user = payload
            g.user_id = payload.user_id
            logger.debug(f"Request authenticated for user: {payload.user_id}")
        except AuthenticationException:
            raise
        except Exception as e:
            logger.error(f"Token verification failed: {str(e)}")
            raise AuthenticationException(
                "Invalid token",
                error_code="INVALID_TOKEN"
            )
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_role(*required_roles: str) -> Callable:
    """
    Decorator to require specific role for a route.
    
    Must be used after @require_auth decorator.
    
    Usage:
        @app.route('/api/admin/users')
        @require_auth
        @require_role('admin')
        def get_all_users():
            return jsonify({'users': []})
    
    Args:
        *required_roles: One or more required roles
        
    Raises:
        AuthorizationException: If user lacks required role
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(g, 'current_user'):
                logger.warning("require_role used without require_auth")
                raise AuthenticationException(
                    "Authentication required",
                    error_code="MISSING_AUTH"
                )
            
            user = g.current_user
            user_roles = user.roles or []
            
            # Check if user has any of the required roles
            if not any(role in user_roles for role in required_roles):
                logger.warning(
                    f"User {user.user_id} lacks required role. "
                    f"Required: {required_roles}, Has: {user_roles}"
                )
                raise AuthorizationException(
                    f"Required role not granted: {', '.join(required_roles)}",
                    error_code="INSUFFICIENT_ROLE"
                )
            
            logger.debug(
                f"Role check passed for user {user.user_id}: {required_roles}"
            )
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def require_scope(*required_scopes: str) -> Callable:
    """
    Decorator to require specific OAuth2 scope for a route.
    
    Scopes represent permissions granted by user during authentication.
    
    Usage:
        @app.route('/api/calendar/events')
        @require_auth
        @require_scope('Calendars.ReadWrite')
        def get_calendar_events():
            return jsonify({'events': []})
    
    Args:
        *required_scopes: One or more required OAuth2 scopes
        
    Raises:
        AuthorizationException: If user lacks required scope
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(g, 'current_user'):
                logger.warning("require_scope used without require_auth")
                raise AuthenticationException(
                    "Authentication required",
                    error_code="MISSING_AUTH"
                )
            
            user = g.current_user
            user_scopes = user.scopes or []
            
            # Check if user has all required scopes
            if not all(scope in user_scopes for scope in required_scopes):
                missing_scopes = [
                    s for s in required_scopes if s not in user_scopes
                ]
                logger.warning(
                    f"User {user.user_id} lacks required scopes: {missing_scopes}"
                )
                raise AuthorizationException(
                    f"Required scope not granted: {', '.join(missing_scopes)}",
                    error_code="INSUFFICIENT_SCOPE"
                )
            
            logger.debug(
                f"Scope check passed for user {user.user_id}: {required_scopes}"
            )
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def get_current_user():
    """
    Get current authenticated user.
    
    Must be used inside a route protected with @require_auth.
    
    Returns:
        TokenPayload object with user information
        
    Raises:
        AuthenticationException: If no authenticated user
    """
    if not hasattr(g, 'current_user'):
        raise AuthenticationException(
            "No authenticated user",
            error_code="MISSING_AUTH"
        )
    return g.current_user


def get_current_user_id() -> str:
    """
    Get current authenticated user ID.
    
    Returns:
        User ID string
        
    Raises:
        AuthenticationException: If no authenticated user
    """
    if not hasattr(g, 'user_id'):
        raise AuthenticationException(
            "No authenticated user",
            error_code="MISSING_AUTH"
        )
    return g.user_id
