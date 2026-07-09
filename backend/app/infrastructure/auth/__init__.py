"""
Authentication Infrastructure Module

Manages all authentication operations:
- OAuth2 with Azure Entra ID
- JWT token management
- User sessions
- Authentication decorators

Exports the public authentication API.
"""

from .jwt_manager import (
    JWTManager,
    TokenPayload,
    get_jwt_manager
)
from .azure_oauth2_client import (
    AzureEntraIdClient,
    get_azure_client
)
from .session_manager import (
    AuthSession,
    SessionManager,
    get_session_manager
)
from .decorators import (
    require_auth,
    require_role,
    require_scope,
    extract_token_from_request,
    get_current_user,
    get_current_user_id
)
from .config import (
    AuthConfig,
    get_auth_config
)

__all__ = [
    # JWT Management
    'JWTManager',
    'TokenPayload',
    'get_jwt_manager',
    
    # OAuth2
    'AzureEntraIdClient',
    'get_azure_client',
    
    # Sessions
    'AuthSession',
    'SessionManager',
    'get_session_manager',
    
    # Decorators
    'require_auth',
    'require_role',
    'require_scope',
    'extract_token_from_request',
    'get_current_user',
    'get_current_user_id',
    
    # Configuration
    'AuthConfig',
    'get_auth_config'
]
