"""
Session Management

Handles user sessions and authentication state.

Sessions track:
- Current authenticated user
- User permissions and roles  
- Token information
- Session expiration
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from app.shared.logger import get_logger

logger = get_logger(__name__)


class AuthSession:
    """
    Represents an authenticated user session.
    
    Stores user authentication state and token information.
    """
    
    def __init__(
        self,
        user_id: str,
        email: str,
        display_name: str,
        azure_object_id: str,
        access_token: str,
        refresh_token: Optional[str] = None,
        roles: list = None,
        scopes: list = None
    ):
        """Initialize authentication session."""
        self.user_id = user_id
        self.email = email
        self.display_name = display_name
        self.azure_object_id = azure_object_id
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.roles = roles or []
        self.scopes = scopes or []
        self.created_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()
    
    def update_activity(self) -> None:
        """Update last activity timestamp."""
        self.last_activity = datetime.utcnow()
    
    def is_expired(self, timeout_minutes: int = 60) -> bool:
        """
        Check if session is expired.
        
        Args:
            timeout_minutes: Session timeout in minutes
            
        Returns:
            True if session is expired
        """
        expiry_time = self.last_activity + timedelta(minutes=timeout_minutes)
        return datetime.utcnow() > expiry_time
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary."""
        return {
            'user_id': self.user_id,
            'email': self.email,
            'display_name': self.display_name,
            'azure_object_id': self.azure_object_id,
            'roles': self.roles,
            'scopes': self.scopes,
            'created_at': self.created_at.isoformat(),
            'last_activity': self.last_activity.isoformat()
        }


class SessionManager:
    """
    Manages user sessions (in-memory storage).
    
    In production, sessions would be stored in Redis or database.
    For now, uses simple in-memory dictionary.
    """
    
    def __init__(self):
        """Initialize session manager."""
        self._sessions: Dict[str, AuthSession] = {}
        logger.info("Session manager initialized")
    
    def create_session(
        self,
        user_id: str,
        email: str,
        display_name: str,
        azure_object_id: str,
        access_token: str,
        refresh_token: Optional[str] = None,
        roles: list = None,
        scopes: list = None
    ) -> AuthSession:
        """
        Create a new user session.
        
        Args:
            user_id: Application user ID
            email: User email address
            display_name: User display name
            azure_object_id: Azure Entra ID object ID
            access_token: Azure access token
            refresh_token: Azure refresh token (optional)
            roles: User roles
            scopes: Authorized scopes
            
        Returns:
            Created AuthSession
        """
        session = AuthSession(
            user_id=user_id,
            email=email,
            display_name=display_name,
            azure_object_id=azure_object_id,
            access_token=access_token,
            refresh_token=refresh_token,
            roles=roles,
            scopes=scopes
        )
        
        self._sessions[user_id] = session
        logger.info(f"Session created for user: {email}")
        return session
    
    def get_session(self, user_id: str) -> Optional[AuthSession]:
        """
        Get user session by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            AuthSession or None if not found
        """
        return self._sessions.get(user_id)
    
    def update_session(
        self,
        user_id: str,
        access_token: str,
        refresh_token: Optional[str] = None
    ) -> bool:
        """
        Update session tokens (e.g., after refresh).
        
        Args:
            user_id: User ID
            access_token: New access token
            refresh_token: New refresh token (optional)
            
        Returns:
            True if updated, False if session not found
        """
        session = self._sessions.get(user_id)
        if not session:
            return False
        
        session.access_token = access_token
        if refresh_token:
            session.refresh_token = refresh_token
        session.update_activity()
        
        logger.debug(f"Session tokens updated for user: {user_id}")
        return True
    
    def invalidate_session(self, user_id: str) -> bool:
        """
        Invalidate (logout) a session.
        
        Args:
            user_id: User ID
            
        Returns:
            True if invalidated, False if not found
        """
        if user_id in self._sessions:
            del self._sessions[user_id]
            logger.info(f"Session invalidated for user: {user_id}")
            return True
        return False
    
    def cleanup_expired_sessions(self, timeout_minutes: int = 60) -> int:
        """
        Remove expired sessions.
        
        Args:
            timeout_minutes: Session timeout threshold
            
        Returns:
            Number of sessions cleaned up
        """
        expired_users = [
            user_id for user_id, session in self._sessions.items()
            if session.is_expired(timeout_minutes)
        ]
        
        for user_id in expired_users:
            del self._sessions[user_id]
            logger.debug(f"Expired session cleaned up for user: {user_id}")
        
        if expired_users:
            logger.info(f"Cleaned up {len(expired_users)} expired sessions")
        
        return len(expired_users)
    
    def get_session_count(self) -> int:
        """Get number of active sessions."""
        return len(self._sessions)


# Global session manager instance
_session_manager = SessionManager()


def get_session_manager() -> SessionManager:
    """
    Get the global session manager.
    
    Returns:
        SessionManager instance
    """
    return _session_manager
