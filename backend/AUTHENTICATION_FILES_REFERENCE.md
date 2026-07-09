# Azure Entra ID Authentication Infrastructure - File Reference

## Quick File Guide

This document provides a concise explanation of each authentication infrastructure file.

---

## 1. `jwt_manager.py` - JWT Token Management

**Purpose:** Create, validate, and manage JSON Web Tokens for stateless authentication.

**Key Classes:**
- **`TokenPayload`**: Data structure containing user claims
  - user_id, email, display_name, azure_object_id
  - roles (admin, staff, user)
  - scopes (granted OAuth2 permissions)

- **`JWTManager`**: Token lifecycle management
  - `create_access_token()`: Generate short-lived tokens (1 hour default)
  - `create_refresh_token()`: Generate long-lived tokens (7 days default)
  - `verify_access_token()`: Validate and decode access token
  - `verify_refresh_token()`: Validate and decode refresh token
  - `validate_token()`: Check signature and expiration
  - `decode_token()`: Decode without validation (inspection only)

**How It Works:**
1. Server creates token with user claims
2. Encodes with HS256 algorithm using SECRET_KEY
3. Token sent to frontend
4. Frontend includes in every API request: `Authorization: Bearer <token>`
5. Backend validates signature and expiration
6. Accepts or rejects request based on validation

**Configuration:**
```
SECRET_KEY=your-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRE=1        # hours
JWT_REFRESH_TOKEN_EXPIRE=7       # days
```

**Usage:**
```python
from app.infrastructure.auth import get_jwt_manager, TokenPayload

jwt_mgr = get_jwt_manager()

# Create tokens
payload = TokenPayload(user_id="123", email="user@example.com", ...)
access_token = jwt_mgr.create_access_token(payload)
refresh_token = jwt_mgr.create_refresh_token("123")

# Verify tokens
try:
    payload = jwt_mgr.verify_access_token(access_token)
    print(payload.email)
except AuthenticationException:
    print("Token invalid")
```

---

## 2. `azure_oauth2_client.py` - OAuth2 with Microsoft Entra ID

**Purpose:** Handle complete OAuth2 authentication flow with Azure Entra ID.

**Key Class: `AzureEntraIdClient`**

**OAuth2 Flow Steps:**
1. User clicks "Sign in with Microsoft"
2. Backend redirects to Azure login page (authorization_endpoint)
3. User logs in with credentials
4. User grants application permissions
5. Azure redirects back with authorization code
6. Backend exchanges code for tokens from Azure
7. Backend creates JWT tokens from Azure tokens
8. Frontend receives JWT for subsequent API requests

**Key Methods:**
- `get_authorization_url(state)`: Generate login URL with CSRF protection
- `exchange_code_for_tokens(code)`: Trade authorization code for Azure tokens
- `refresh_access_token(refresh_token)`: Get new Azure access token when expired
- `get_user_profile(access_token)`: Fetch user from Microsoft Graph API
- `decode_id_token(id_token)`: Extract user claims from ID token

**Configuration:**
```
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
AZURE_REDIRECT_URI=http://localhost:5000/api/auth/callback

GRAPH_API_ENDPOINT=https://graph.microsoft.com/v1.0
GRAPH_API_TIMEOUT=30
```

**OAuth2 Scopes Requested:**
- `openid`: OpenID Connect
- `profile`: User profile
- `email`: Email address
- `User.Read`: Read user profile from Graph API
- `Mail.Send`: Send emails for notifications
- `Calendars.ReadWrite`: Access calendar events

**Usage:**
```python
from app.infrastructure.auth import get_azure_client

azure = get_azure_client()

# 1. Get login URL
auth_url = azure.get_authorization_url(state="random_csrf_token")
# Return to frontend to redirect user

# 2. Handle OAuth2 callback
auth_code = request.args.get('code')
azure_tokens = azure.exchange_code_for_tokens(auth_code)

# 3. Get user profile
profile = azure.get_user_profile(azure_tokens['access_token'])
print(profile['mail'], profile['displayName'])
```

---

## 3. `session_manager.py` - User Session Management

**Purpose:** Create and manage authenticated user sessions.

**Key Classes:**
- **`AuthSession`**: Represents one authenticated user
  - Stores user info, tokens, roles, scopes
  - Tracks session creation and last activity time
  - Provides expiration detection

- **`SessionManager`**: Session lifecycle management
  - `create_session()`: Start new session after login
  - `get_session(user_id)`: Retrieve active session
  - `update_session()`: Update tokens (after refresh)
  - `invalidate_session(user_id)`: Logout (delete session)
  - `cleanup_expired_sessions()`: Remove inactive sessions

**How It Works:**
1. After OAuth2 login, create session
2. Store user info and tokens
3. Track activity for timeout detection
4. Clean up expired sessions periodically

**Configuration:**
```
SESSION_TIMEOUT=60  # minutes
```

**Current Implementation:** In-memory dictionary (development only)
**Production Implementation:** Use Redis or database session store

**Usage:**
```python
from app.infrastructure.auth import get_session_manager

session_mgr = get_session_manager()

# Create session after login
session = session_mgr.create_session(
    user_id="123",
    email="user@example.com",
    display_name="John Doe",
    azure_object_id="azure-obj-id-123",
    access_token="token123",
    refresh_token="refresh123"
)

# Get session
session = session_mgr.get_session("123")
if session and not session.is_expired(timeout_minutes=60):
    print("Session valid")

# Logout
session_mgr.invalidate_session("123")

# Cleanup expired
cleaned = session_mgr.cleanup_expired_sessions(timeout_minutes=60)
```

---

## 4. `decorators.py` - Route Protection Decorators

**Purpose:** Protect Flask routes with authentication and authorization checks.

**Decorators:**

**`@require_auth`** - Validates JWT token on route
```python
@app.route('/api/profile')
@require_auth
def get_profile():
    user = g.current_user  # TokenPayload
    return jsonify({'email': user.email})
```

**`@require_role`** - Checks user has specific role(s)
```python
@app.route('/api/admin/users')
@require_auth
@require_role('admin')  # Only admin role
def list_all_users():
    return jsonify({'users': []})

# Multiple roles
@require_role('admin', 'manager')  # Either admin OR manager
def get_reports():
    pass
```

**`@require_scope`** - Checks user granted specific OAuth2 scope(s)
```python
@app.route('/api/mail/send')
@require_auth
@require_scope('Mail.Send')  # Must have Mail.Send scope
def send_email():
    return jsonify({'sent': True})
```

**Helper Functions:**
- `extract_token_from_request()`: Parse `Authorization: Bearer <token>` header
- `get_current_user()`: Get TokenPayload in route handler
- `get_current_user_id()`: Get user ID as string

**How It Works:**
1. Extract Bearer token from Authorization header
2. Validate signature and expiration with JWT manager
3. Extract claims and set `g.current_user`
4. Check roles/scopes if required
5. Raise AuthenticationException if validation fails
6. Global error handler converts to 401/403 JSON response

**Usage:**
```python
from app.infrastructure.auth import require_auth, require_role, get_current_user

@app.route('/api/my-visits')
@require_auth
def get_my_visits():
    user = get_current_user()
    return jsonify({'user_id': user.user_id, 'visits': []})
```

---

## 5. `config.py` - Authentication Configuration

**Purpose:** Centralized authentication settings loaded from environment variables.

**Key Class: `AuthConfig`**

Contains all constants:
- Azure Entra ID: tenant_id, client_id, client_secret, redirect_uri
- JWT: secret_key, algorithm, token expiration times
- Session: timeout minutes
- OAuth2: scopes list
- Graph API: endpoint, timeout

**Validation:**
- `validate()`: Checks all required settings are present
- Raises ValueError if missing required configuration

**Usage:**
```python
from app.infrastructure.auth import get_auth_config

config = get_auth_config()
config.validate()  # Raises if incomplete

# Access settings
print(config.JWT_ACCESS_TOKEN_EXPIRE)       # 1
print(config.AZURE_TENANT_ID)               # your-tenant-id
print(config.OAUTH2_SCOPES)                 # [list of scopes]
```

---

## 6. `__init__.py` - Module Exports

**Purpose:** Public API for authentication infrastructure.

**Exports All Public Classes and Functions:**

```python
# JWT Management
from .jwt_manager import JWTManager, TokenPayload, get_jwt_manager

# OAuth2
from .azure_oauth2_client import AzureEntraIdClient, get_azure_client

# Sessions
from .session_manager import AuthSession, SessionManager, get_session_manager

# Decorators
from .decorators import (
    require_auth,
    require_role,
    require_scope,
    get_current_user,
    get_current_user_id
)

# Configuration
from .config import AuthConfig, get_auth_config
```

**Usage - Single Import:**
```python
# Import what you need
from app.infrastructure.auth import (
    require_auth,
    require_role,
    get_current_user,
    get_jwt_manager,
    get_azure_client,
    get_session_manager
)
```

---

## Authentication Flow Diagram

```
LOGIN FLOW:
├─ Frontend: "Sign in with Microsoft"
├─ Backend: GET /api/auth/login
│  └─ Return: Authorization URL (get_authorization_url)
├─ Frontend: Redirect to Azure login
├─ User: Login & grant permissions
├─ Azure: Redirect to /api/auth/callback?code=...
├─ Backend: POST /api/auth/callback
│  ├─ Exchange code for Azure tokens (exchange_code_for_tokens)
│  ├─ Get user profile (get_user_profile)
│  ├─ Create JWT token (create_access_token)
│  ├─ Create session (create_session)
│  └─ Return: JWT tokens
└─ Frontend: Store JWT

API REQUEST FLOW:
├─ Frontend: GET /api/profile with Authorization: Bearer <jwt>
├─ @require_auth decorator:
│  ├─ Extract token (extract_token_from_request)
│  ├─ Verify token (verify_access_token)
│  └─ Set g.current_user
├─ Route handler: Access g.current_user or get_current_user()
└─ Response: User data

LOGOUT FLOW:
├─ Frontend: POST /api/auth/logout
├─ Backend:
│  └─ Invalidate session (invalidate_session)
└─ Frontend: Clear JWT from storage
```

---

## Environment Variables Required

```
# Azure Entra ID (from app registration)
AZURE_TENANT_ID=xxxxxxxxxxxxx
AZURE_CLIENT_ID=xxxxxxxxxxxxx
AZURE_CLIENT_SECRET=xxxxxxxxxxxxx

# OAuth2 Callback (must match app registration)
AZURE_REDIRECT_URI=http://localhost:5000/api/auth/callback

# JWT Secret (generate strong key for production)
SECRET_KEY=xxxxxxxxxxxxx

# Token Expiration
JWT_ACCESS_TOKEN_EXPIRE=1          # hours
JWT_REFRESH_TOKEN_EXPIRE=7         # days

# Session
SESSION_TIMEOUT=60                 # minutes

# Microsoft Graph API
GRAPH_API_ENDPOINT=https://graph.microsoft.com/v1.0
GRAPH_API_TIMEOUT=30              # seconds
```

---

## Dependencies

```
PyJWT==2.8.1           # JWT library
msal==1.25.0           # Microsoft authentication library
requests==2.31.0       # HTTP requests (for Graph API)
cryptography==41.0.7   # For JWT signing
```

---

## Next Steps to Complete Authentication

1. **Create Auth Routes** - Implement `/api/auth/login`, `/api/auth/callback`, `/api/auth/refresh`
2. **Create Auth Service** - Business logic layer for authentication
3. **Create User Model** - SQLAlchemy model for storing users
4. **Create User Repository** - Data access layer for users
5. **Integrate with Existing Routes** - Add @require_auth to protected endpoints
6. **Add Token Introspection** - Inspect token claims in routes
7. **Add Audit Logging** - Log all auth events
8. **Add Token Revocation** - Logout and token blacklist support
9. **Add Session Cleanup** - Periodic cleanup of expired sessions
10. **Move to Redis** - Replace in-memory sessions for production

---

## Security Checklist

- [ ] HTTPS enabled in production
- [ ] SECRET_KEY is strong and unique
- [ ] All Azure app registration settings correct
- [ ] OAuth2 scopes follow principle of least privilege
- [ ] Token expiration times appropriate
- [ ] CORS origins restricted (not wildcard)
- [ ] Rate limiting on auth endpoints
- [ ] Audit logging of auth events
- [ ] Token refresh rotation implemented
- [ ] ID token signature validation in production
