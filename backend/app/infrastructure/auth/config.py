"""
Authentication Configuration

Centralized configuration for authentication and OAuth2 settings.

Loads from environment variables with validation.
"""

import os
from typing import List


class AuthConfig:
    """
    Authentication configuration container.
    
    Loads OAuth2 and JWT settings from environment.
    """
    
    # Azure Entra ID Configuration
    AZURE_TENANT_ID: str = os.getenv('AZURE_TENANT_ID', '')
    AZURE_CLIENT_ID: str = os.getenv('AZURE_CLIENT_ID', '')
    AZURE_CLIENT_SECRET: str = os.getenv('AZURE_CLIENT_SECRET', '')
    AZURE_REDIRECT_URI: str = os.getenv('AZURE_REDIRECT_URI', '')
    
    # JWT Configuration
    JWT_SECRET_KEY: str = os.getenv('SECRET_KEY', 'dev-secret-key')
    JWT_ALGORITHM: str = 'HS256'
    JWT_ACCESS_TOKEN_EXPIRE: int = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE', 1))  # hours
    JWT_REFRESH_TOKEN_EXPIRE: int = int(os.getenv('JWT_REFRESH_TOKEN_EXPIRE', 7))  # days
    
    # Session Configuration
    SESSION_TIMEOUT: int = int(os.getenv('SESSION_TIMEOUT', 60))  # minutes
    
    # OAuth2 Scopes
    OAUTH2_SCOPES: List[str] = [
        'openid',
        'profile',
        'email',
        'User.Read',
        'Mail.Send',
        'Calendars.ReadWrite'
    ]
    
    # Graph API Configuration
    GRAPH_API_ENDPOINT: str = os.getenv(
        'GRAPH_API_ENDPOINT',
        'https://graph.microsoft.com/v1.0'
    )
    GRAPH_API_TIMEOUT: int = int(os.getenv('GRAPH_API_TIMEOUT', 30))
    
    @staticmethod
    def validate() -> None:
        """
        Validate authentication configuration.
        
        Raises:
            ValueError: If required configuration is missing
        """
        required_env_vars = [
            'AZURE_TENANT_ID',
            'AZURE_CLIENT_ID',
            'AZURE_CLIENT_SECRET',
            'AZURE_REDIRECT_URI'
        ]
        
        missing = []
        for var in required_env_vars:
            if not os.getenv(var):
                missing.append(var)
        
        if missing:
            raise ValueError(
                f"Missing required authentication configuration: {', '.join(missing)}"
            )


def get_auth_config() -> AuthConfig:
    """
    Get authentication configuration.
    
    Validates configuration before returning.
    
    Returns:
        AuthConfig instance
        
    Raises:
        ValueError: If configuration is invalid
    """
    AuthConfig.validate()
    return AuthConfig
