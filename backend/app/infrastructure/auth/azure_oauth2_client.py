"""
Azure Entra ID OAuth2 Authentication Client

Handles the OAuth2 flow with Microsoft Entra ID (formerly Azure AD).

OAuth2 Flow:
1. User clicks "Sign in with Microsoft"
2. Redirect to Azure login page
3. User logs in and grants permissions
4. Azure redirects back with authorization code
5. Backend exchanges code for tokens
6. Backend returns JWT to frontend
7. Frontend uses JWT for API requests
"""

import os
import json
from typing import Dict, Any, Optional, Tuple
from msal import PublicClientApplication
import requests
from app.shared.exceptions import (
    AuthenticationException,
    ExternalServiceException
)
from app.shared.logger import get_logger

logger = get_logger(__name__)


class AzureEntraIdClient:
    """
    Client for Azure Entra ID OAuth2 authentication.
    
    Handles:
    - Authorization URL generation
    - Authorization code exchange for tokens
    - Token refresh
    - User profile retrieval
    """
    
    def __init__(self):
        """Initialize Azure Entra ID client with configuration."""
        self.tenant_id = os.getenv('AZURE_TENANT_ID')
        self.client_id = os.getenv('AZURE_CLIENT_ID')
        self.client_secret = os.getenv('AZURE_CLIENT_SECRET')
        self.redirect_uri = os.getenv('AZURE_REDIRECT_URI')
        
        # OAuth2 endpoints
        self.authority_url = f"https://login.microsoftonline.com/{self.tenant_id}"
        self.token_endpoint = f"{self.authority_url}/oauth2/v2.0/token"
        self.authorize_endpoint = f"{self.authority_url}/oauth2/v2.0/authorize"
        
        # Microsoft Graph API
        self.graph_endpoint = os.getenv(
            'GRAPH_API_ENDPOINT',
            'https://graph.microsoft.com/v1.0'
        )
        
        # Required scopes for the application
        self.scopes = [
            'openid',
            'profile',
            'email',
            'User.Read',
            'Mail.Send',
            'Calendars.ReadWrite'
        ]
        
        # Create MSAL application
        self.app = PublicClientApplication(
            client_id=self.client_id,
            authority=self.authority_url
        )
        
        # Validate configuration
        self._validate_configuration()
        
        logger.info("Azure Entra ID client initialized")
    
    def _validate_configuration(self) -> None:
        """
        Validate required configuration is set.
        
        Raises:
            ValueError: If configuration is incomplete
        """
        missing = []
        
        if not self.tenant_id:
            missing.append('AZURE_TENANT_ID')
        if not self.client_id:
            missing.append('AZURE_CLIENT_ID')
        if not self.client_secret:
            missing.append('AZURE_CLIENT_SECRET')
        if not self.redirect_uri:
            missing.append('AZURE_REDIRECT_URI')
        
        if missing:
            logger.warning(
                f"Azure Entra ID configuration incomplete. "
                f"Missing: {', '.join(missing)}"
            )
    
    def get_authorization_url(self, state: str = None) -> str:
        """
        Generate authorization URL for user to sign in.
        
        Args:
            state: Optional state parameter for CSRF protection
            
        Returns:
            Authorization URL to redirect user to
        """
        params = {
            'client_id': self.client_id,
            'response_type': 'code',
            'redirect_uri': self.redirect_uri,
            'scope': ' '.join(self.scopes),
            'response_mode': 'query'
        }
        
        if state:
            params['state'] = state
        
        # Build query string
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        auth_url = f"{self.authorize_endpoint}?{query_string}"
        
        logger.debug("Authorization URL generated")
        return auth_url
    
    def exchange_code_for_tokens(
        self,
        authorization_code: str
    ) -> Dict[str, Any]:
        """
        Exchange authorization code for access and refresh tokens.
        
        This is step 5 in OAuth2 flow - after user authorizes app.
        
        Args:
            authorization_code: Code received from OAuth2 redirect
            
        Returns:
            Dictionary with:
            - access_token: JWT for API access
            - refresh_token: Token to refresh access token
            - expires_in: Seconds until access token expires
            - id_token: ID token with user info
            
        Raises:
            AuthenticationException: If exchange fails
        """
        try:
            # Request tokens from Azure
            token_data = {
                'grant_type': 'authorization_code',
                'code': authorization_code,
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'redirect_uri': self.redirect_uri,
                'scope': ' '.join(self.scopes)
            }
            
            response = requests.post(
                self.token_endpoint,
                data=token_data,
                timeout=10
            )
            
            if response.status_code != 200:
                logger.error(f"Token exchange failed: {response.text}")
                raise AuthenticationException(
                    "Failed to obtain tokens",
                    error_code="TOKEN_EXCHANGE_ERROR"
                )
            
            tokens = response.json()
            logger.info("Authorization code successfully exchanged for tokens")
            return tokens
            
        except requests.RequestException as e:
            logger.error(f"Token exchange request failed: {str(e)}")
            raise ExternalServiceException(
                "Azure authentication service unavailable",
                error_code="AZURE_SERVICE_ERROR"
            )
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh access token using refresh token.
        
        Args:
            refresh_token: Refresh token from previous OAuth2 flow
            
        Returns:
            Dictionary with new tokens
            
        Raises:
            AuthenticationException: If refresh fails
        """
        try:
            token_data = {
                'grant_type': 'refresh_token',
                'refresh_token': refresh_token,
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'scope': ' '.join(self.scopes)
            }
            
            response = requests.post(
                self.token_endpoint,
                data=token_data,
                timeout=10
            )
            
            if response.status_code != 200:
                logger.warning("Token refresh failed")
                raise AuthenticationException(
                    "Failed to refresh token",
                    error_code="REFRESH_FAILED"
                )
            
            tokens = response.json()
            logger.info("Access token refreshed successfully")
            return tokens
            
        except requests.RequestException as e:
            logger.error(f"Token refresh request failed: {str(e)}")
            raise ExternalServiceException(
                "Azure authentication service unavailable",
                error_code="AZURE_SERVICE_ERROR"
            )
    
    def get_user_profile(self, access_token: str) -> Dict[str, Any]:
        """
        Get user profile from Microsoft Graph API.
        
        Args:
            access_token: Azure access token from OAuth2 flow
            
        Returns:
            User profile data:
            - id: Azure object ID
            - mail: Email address
            - displayName: User's display name
            - mailNickname: Email nickname
            
        Raises:
            ExternalServiceException: If API call fails
        """
        try:
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.graph_endpoint}/me",
                headers=headers,
                timeout=10
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to get user profile: {response.text}")
                raise ExternalServiceException(
                    "Failed to retrieve user profile",
                    error_code="GRAPH_API_ERROR"
                )
            
            profile = response.json()
            logger.info(f"User profile retrieved: {profile.get('mail')}")
            return profile
            
        except requests.RequestException as e:
            logger.error(f"Graph API request failed: {str(e)}")
            raise ExternalServiceException(
                "Microsoft Graph API unavailable",
                error_code="GRAPH_API_UNAVAILABLE"
            )
    
    def decode_id_token(self, id_token: str) -> Dict[str, Any]:
        """
        Decode ID token to extract user claims.
        
        The ID token is a JWT containing user information.
        For production, should validate signature against Azure's public key.
        
        Args:
            id_token: ID token from OAuth2 response
            
        Returns:
            Decoded token claims
        """
        try:
            import jwt
            # Note: In production, validate signature against Azure's JWKS
            payload = jwt.decode(
                id_token,
                options={"verify_signature": False}
            )
            return payload
        except Exception as e:
            logger.warning(f"Failed to decode ID token: {str(e)}")
            return {}


# Global Azure Entra ID client instance
_azure_client = AzureEntraIdClient()


def get_azure_client() -> AzureEntraIdClient:
    """
    Get the global Azure Entra ID client.
    
    Returns:
        AzureEntraIdClient instance
    """
    return _azure_client
