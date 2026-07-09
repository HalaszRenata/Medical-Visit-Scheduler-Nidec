# Azure Entra ID & OAuth2 Authentication Configuration Guide

## Overview

This guide explains the complete authentication infrastructure for the Medical Visit Scheduler application using Microsoft Entra ID (formerly Azure AD), OAuth2, and JWT tokens.

## Authentication Architecture

### Components

#### 1. **JWT Manager** (`app/infrastructure/auth/jwt_manager.py`)
Manages JSON Web Token creation, validation, and refresh.

**Key Classes:**
- `TokenPayload`: Data structure for JWT claims
  - `user_id`: Application user identifier
  - `email`: User email address
  - `display_name`: User's display name
  - `azure_object_id`: Azure Entra ID object ID
  - `roles`: Array of user roles (admin, staff, user)
  - `scopes`: Array of granted OAuth2 scopes

- `JWTManager`: Token lifecycle management
  - `create_access_token()`: Generate short-lived access tokens (default 1 hour)
  - `create_refresh_token()`: Generate long-lived refresh tokens (default 7 days)
  - `validate_token()`: Check token signature and expiration
  - `verify_access_token()`: Validate and decode access token
  - `verify_refresh_token()`: Validate and decode refresh token

**Token Types:**
- **Access Token**: Short-lived (1 hour default) for API requests
- **Refresh Token**: Long-lived (7 days default) for obtaining new access tokens

**Configuration Environment Variables:**
```
SECRET_KEY=your-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRE=1        # hours
JWT_REFRESH_TOKEN_EXPIRE=7       # days
```

---

#### 2. **Azure OAuth2 Client** (`app/infrastructure/auth/azure_oauth2_client.py`)
Handles OAuth2 flow with Microsoft Entra ID.

**Key Class: `AzureEntraIdClient`**

**OAuth2 Flow:**
```
1. User clicks "Sign in with Microsoft"
   ↓
2. Frontend redirects to: /api/auth/login
   ↓
3. Backend generates authorization URL
   ↓
4. User redirected to Azure login page (authorization_endpoint)
   ↓
5. User logs in and grants permissions
   ↓
6. Azure redirects back to: /api/auth/callback?code=<auth_code>
   ↓
7. Backend exchanges code for tokens
   ↓
8. Backend creates JWT (access + refresh token)
   ↓
9. Backend returns JWT to frontend
   ↓
10. Frontend stores JWT in localStorage/sessionStorage
    ↓
11. Frontend includes JWT in Authorization header for API requests
```

**Key Methods:**
- `get_authorization_url(state)`: Generate login URL with state parameter
- `exchange_code_for_tokens(code)`: Exchange OAuth2 code for tokens
- `refresh_access_token(refresh_token)`: Get new access token using refresh token
- `get_user_profile(access_token)`: Fetch user profile from Microsoft Graph API
- `decode_id_token(id_token)`: Extract claims from ID token

**Configuration Environment Variables:**
```
AZURE_TENANT_ID=your-tenant-id           # Entra ID tenant
AZURE_CLIENT_ID=your-client-id           # App registration client ID
AZURE_CLIENT_SECRET=your-client-secret   # App registration secret
AZURE_REDIRECT_URI=http://localhost:5000/api/auth/callback

# Microsoft Graph API
GRAPH_API_ENDPOINT=https://graph.microsoft.com/v1.0
GRAPH_API_TIMEOUT=30  # seconds
```

**Required OAuth2 Scopes:**
- `openid`: OpenID Connect scope
- `profile`: User profile information
- `email`: Email address
- `User.Read`: Read user profile from Microsoft Graph
- `Mail.Send`: Send emails (for notifications)
- `Calendars.ReadWrite`: Read and write calendar events

---

#### 3. **Session Manager** (`app/infrastructure/auth/session_manager.py`)
Manages authenticated user sessions.

**Key Classes:**
- `AuthSession`: In-memory session storage
  - Stores user information and tokens
  - Tracks session creation and activity time
  - Detects session expiration

- `SessionManager`: Session lifecycle management
  - `create_session()`: Create new session after login
  - `get_session()`: Retrieve session by user ID
  - `update_session()`: Update tokens after refresh
  - `invalidate_session()`: Logout user (delete session)
  - `cleanup_expired_sessions()`: Remove expired sessions

**Configuration Environment Variables:**
```
SESSION_TIMEOUT=60  # minutes
```

**Note:** For production, replace in-memory storage with Redis or database session store.

---

#### 4. **Authentication Decorators** (`app/infrastructure/auth/decorators.py`)
Flask decorators for route protection and authorization.

**Decorators:**

**`@require_auth`**: Validates JWT token on protected routes
```python
from flask import jsonify
from app.infrastructure.auth.decorators import require_auth

@app.route('/api/profile', methods=['GET'])
@require_auth
def get_profile():
    user = g.current_user  # TokenPayload object
    return jsonify({
        'email': user.email,
        'display_name': user.display_name,
        'user_id': user.user_id
    })
```

**`@require_role`**: Requires specific role (admin, staff, user)
```python
from app.infrastructure.auth.decorators import require_auth, require_role

@app.route('/api/admin/users', methods=['GET'])
@require_auth
@require_role('admin')  # Only admin role allowed
def get_all_users():
    return jsonify({'users': []})
```

**`@require_scope`**: Requires specific OAuth2 scope
```python
from app.infrastructure.auth.decorators import require_auth, require_scope

@app.route('/api/calendar/events', methods=['GET'])
@require_auth
@require_scope('Calendars.ReadWrite')  # Requires calendar scope
def get_calendar_events():
    return jsonify({'events': []})
```

**Helper Functions:**
- `extract_token_from_request()`: Extract Bearer token from Authorization header
- `get_current_user()`: Get authenticated user in route handler
- `get_current_user_id()`: Get authenticated user ID in route handler

---

#### 5. **Authentication Configuration** (`app/infrastructure/auth/config.py`)
Centralized authentication settings.

**Class: `AuthConfig`**

Loads all authentication settings from environment variables:
- Azure Entra ID credentials
- JWT settings
- Session timeout
- OAuth2 scopes
- Graph API configuration

**Usage:**
```python
from app.infrastructure.auth.config import get_auth_config

config = get_auth_config()
config.validate()  # Raises ValueError if required settings missing
```

---

## Setup Instructions

### 1. Register Application in Azure Entra ID

1. Go to [Azure Portal](https://portal.azure.com)
2. Search for "App registrations"
3. Click "New registration"
4. Fill in:
   - **Name**: Medical Visit Scheduler
   - **Supported account types**: Single tenant (for your organization)
5. Click "Register"

### 2. Obtain Credentials

After registration, you'll see:
- **Application (client) ID** → Set as `AZURE_CLIENT_ID`
- **Directory (tenant) ID** → Set as `AZURE_TENANT_ID`

### 3. Create Client Secret

1. In app registration, go to "Certificates & secrets"
2. Click "New client secret"
3. Copy the secret value → Set as `AZURE_CLIENT_SECRET`

### 4. Configure Redirect URI

1. Go to "Authentication" in app registration
2. Under "Redirect URIs", add:
   - Development: `http://localhost:5000/api/auth/callback`
   - Production: `https://yourdomain.com/api/auth/callback`

### 5. Grant API Permissions

1. Go to "API permissions" in app registration
2. Click "Add a permission"
3. Select "Microsoft Graph"
4. Add delegated permissions:
   - `openid`
   - `profile`
   - `email`
   - `User.Read`
   - `Mail.Send`
   - `Calendars.ReadWrite`
5. Click "Grant admin consent"

### 6. Set Environment Variables

Create `.env` file in `backend/` directory:
```
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
AZURE_REDIRECT_URI=http://localhost:5000/api/auth/callback

SECRET_KEY=generate-strong-random-key-here
```

---

## Implementation Examples

### Example 1: OAuth2 Login Flow (Backend)

```python
from flask import Blueprint, request, jsonify
from app.infrastructure.auth.azure_oauth2_client import get_azure_client
from app.infrastructure.auth.jwt_manager import get_jwt_manager, TokenPayload
from app.infrastructure.auth.session_manager import get_session_manager

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/login', methods=['GET'])
def login():
    """Initiate OAuth2 flow"""
    azure = get_azure_client()
    auth_url = azure.get_authorization_url(state=request.args.get('state'))
    return jsonify({'auth_url': auth_url})

@auth_bp.route('/callback', methods=['GET'])
def callback():
    """Handle OAuth2 redirect after user login"""
    auth_code = request.args.get('code')
    state = request.args.get('state')
    
    if not auth_code:
        return jsonify({'error': 'Missing authorization code'}), 400
    
    # Exchange code for Azure tokens
    azure = get_azure_client()
    azure_tokens = azure.exchange_code_for_tokens(auth_code)
    
    # Get user profile from Graph API
    user_profile = azure.get_user_profile(azure_tokens['access_token'])
    
    # Extract claims from ID token
    id_token_claims = azure.decode_id_token(azure_tokens['id_token'])
    
    # Create JWT token payload
    jwt_manager = get_jwt_manager()
    payload = TokenPayload(
        user_id=user_profile['id'],
        email=user_profile['mail'],
        display_name=user_profile['displayName'],
        azure_object_id=user_profile['id'],
        roles=['user'],  # Load from database
        scopes=azure.scopes
    )
    
    # Create JWT tokens
    access_token = jwt_manager.create_access_token(payload)
    refresh_token = jwt_manager.create_refresh_token(user_profile['id'])
    
    # Create user session
    session_manager = get_session_manager()
    session_manager.create_session(
        user_id=user_profile['id'],
        email=user_profile['mail'],
        display_name=user_profile['displayName'],
        azure_object_id=user_profile['id'],
        access_token=access_token,
        refresh_token=refresh_token
    )
    
    # Return tokens to frontend
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': {
            'email': user_profile['mail'],
            'display_name': user_profile['displayName']
        }
    })
```

### Example 2: Protected Route with @require_auth

```python
from flask import Blueprint, jsonify, g
from app.infrastructure.auth.decorators import require_auth, get_current_user

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/profile', methods=['GET'])
@require_auth
def get_profile():
    """Get authenticated user's profile"""
    user = get_current_user()
    return jsonify({
        'user_id': user.user_id,
        'email': user.email,
        'display_name': user.display_name,
        'roles': user.roles
    })
```

### Example 3: Role-Based Route

```python
from app.infrastructure.auth.decorators import require_auth, require_role

@api_bp.route('/admin/settings', methods=['POST'])
@require_auth
@require_role('admin')
def update_settings():
    """Only admins can update settings"""
    return jsonify({'status': 'settings updated'})
```

### Example 4: Token Refresh

```python
@auth_bp.route('/refresh', methods=['POST'])
def refresh_access_token():
    """Refresh expired access token"""
    data = request.get_json()
    refresh_token = data.get('refresh_token')
    
    if not refresh_token:
        return jsonify({'error': 'Missing refresh token'}), 400
    
    # Verify refresh token
    jwt_manager = get_jwt_manager()
    try:
        user_id = jwt_manager.verify_refresh_token(refresh_token)
    except AuthenticationException as e:
        return jsonify({'error': e.message}), 401
    
    # Create new access token
    session_manager = get_session_manager()
    session = session_manager.get_session(user_id)
    
    if not session:
        return jsonify({'error': 'Session not found'}), 401
    
    # Create new access token
    payload = TokenPayload(
        user_id=session.user_id,
        email=session.email,
        display_name=session.display_name,
        azure_object_id=session.azure_object_id,
        roles=session.roles,
        scopes=session.scopes
    )
    
    new_access_token = jwt_manager.create_access_token(payload)
    
    return jsonify({'access_token': new_access_token})
```

---

## Security Considerations

### Best Practices

1. **Secret Key Generation**
   ```python
   import secrets
   secret_key = secrets.token_urlsafe(32)  # Use in production
   ```

2. **HTTPS Only**
   - Always use HTTPS in production
   - Never transmit tokens over HTTP

3. **Token Storage**
   - Frontend: Store in httpOnly cookies (more secure than localStorage)
   - Backend: JWT is stateless, no server storage needed

4. **Token Expiration**
   - Access tokens: Short-lived (15 minutes to 1 hour)
   - Refresh tokens: Longer-lived (7-30 days)
   - Refresh token rotation: Issue new refresh token with each refresh

5. **CORS Configuration**
   ```
   CORS_ORIGINS=https://yourdomain.com  # Specific domain, not *
   ```

6. **Token Validation**
   - Always verify signature
   - Always check expiration
   - Always validate issuer

7. **Rate Limiting**
   - Implement rate limiting on auth endpoints
   - Prevent brute force attacks

8. **ID Token Validation**
   - For production, validate ID token signature against Azure's JWKS endpoint
   - Current implementation skips signature verification

---

## Testing Authentication

### Manual Testing with curl

**1. Get authorization URL:**
```bash
curl http://localhost:5000/api/auth/login
```

**2. Open returned URL in browser to login**

**3. Use returned access token:**
```bash
curl -H "Authorization: Bearer <access_token>" \
  http://localhost:5000/api/profile
```

**4. Refresh token:**
```bash
curl -X POST http://localhost:5000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
```

### Testing with Postman

1. Create environment variables:
   - `access_token`
   - `refresh_token`

2. Use Bearer token in Authorization tab

3. Save response values to environment

---

## Troubleshooting

### Issue: "Missing required authentication configuration"
**Solution:** Ensure all required environment variables are set:
- AZURE_TENANT_ID
- AZURE_CLIENT_ID
- AZURE_CLIENT_SECRET
- AZURE_REDIRECT_URI

### Issue: "Invalid authorization code"
**Solution:** 
- Code expires quickly (usually 10 minutes)
- Ensure code is used immediately
- Verify AZURE_REDIRECT_URI matches registration

### Issue: "Invalid access token"
**Solution:**
- Check token hasn't expired
- Verify token format (should include "Bearer " prefix)
- Ensure SECRET_KEY hasn't changed

### Issue: Graph API returns 403 (Forbidden)
**Solution:**
- Verify required scopes are granted
- Click "Grant admin consent" in Azure portal
- Check user has appropriate permissions

---

## Next Steps

1. **Implement Auth Endpoints:** Create login, callback, and refresh routes
2. **Add User Management:** Create user entity and profile routes
3. **Implement Role Management:** Define roles and permissions
4. **Add Audit Logging:** Log all authentication events
5. **Setup token revocation:** Implement token blacklist for logout
6. **Session persistence:** Move from in-memory to Redis/database
7. **MFA Support:** Add multi-factor authentication
8. **API Key Management:** Support API keys for service accounts

---

## File Map

```
backend/app/infrastructure/auth/
├── __init__.py                  # Public API exports
├── jwt_manager.py              # JWT token management
├── azure_oauth2_client.py       # OAuth2 flow with Azure
├── session_manager.py          # User session management
├── decorators.py               # Route protection decorators
└── config.py                   # Authentication configuration
```

## Related Files

- `app/__init__.py`: Application factory
- `app/config.py`: Application configuration
- `.env.example`: Environment variable template
- `requirements.txt`: Python dependencies
