# Azure Entra ID Authentication Infrastructure - Complete Overview

## Architecture Overview

The authentication infrastructure is built on three pillars:

```
┌─────────────────────────────────────────────────────────────┐
│                    AUTHENTICATION LAYER                        │
├─────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────┐ │
│  │   JWT Manager    │  │  Azure OAuth2    │  │  Session   │ │
│  │                  │  │  Client          │  │  Manager   │ │
│  │  • Token Create  │  │                  │  │            │ │
│  │  • Token Verify  │  │  • OAuth2 Flow   │  │  • Create  │ │
│  │  • Token Decode  │  │  • Token Exchange│  │  • Get     │ │
│  │  • Refresh Logic │  │  • Graph API     │  │  • Update  │ │
│  │                  │  │  • Profile       │  │  • Expire  │ │
│  └──────────────────┘  └──────────────────┘  └────────────┘ │
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │          Route Protection Decorators                   │  │
│  │  • @require_auth       (JWT validation)               │  │
│  │  • @require_role       (Role-based access)            │  │
│  │  • @require_scope      (OAuth2 scope check)           │  │
│  │  • Helper functions    (get_current_user, etc.)       │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 6-File Infrastructure Breakdown

### File 1: `jwt_manager.py` - Token Management Engine
**Type:** Core business logic  
**Size:** ~300 lines  
**Dependencies:** PyJWT, cryptography

**What It Does:**
- Generates secure JWT tokens with user information
- Validates token signatures (prevents tampering)
- Checks token expiration (prevents replay attacks)
- Manages token claims (user ID, email, roles, scopes)
- Distinguishes between access and refresh tokens

**Why It's Important:**
- Enables stateless authentication (no server session needed)
- Provides cryptographic proof of identity
- Allows frontend to prove authentication without calling server every time

**Key Classes:**
```
TokenPayload
├─ user_id: str              (primary identifier)
├─ email: str                (contact)
├─ display_name: str         (UI display)
├─ azure_object_id: str      (Azure reference)
├─ roles: List[str]          (authorization)
└─ scopes: List[str]         (OAuth2 permissions)

JWTManager
├─ create_access_token()     (short-lived, API access)
├─ create_refresh_token()    (long-lived, get new access token)
├─ verify_access_token()     (validate + decode access)
├─ verify_refresh_token()    (validate + decode refresh)
└─ validate_token()          (signature & expiration check)
```

---

### File 2: `azure_oauth2_client.py` - OAuth2 Protocol Handler
**Type:** External service integration  
**Size:** ~200 lines  
**Dependencies:** requests, MSAL

**What It Does:**
- Implements OAuth2 authorization code flow
- Redirects users to Microsoft Entra ID login
- Exchanges authorization code for Azure tokens
- Calls Microsoft Graph API for user information
- Handles token refresh from Azure

**Why It's Important:**
- Provides SSO (Single Sign-On) with Microsoft accounts
- Securely obtains user permissions (scopes)
- Federates authentication (Azure manages passwords)
- Integrates with organizational directory (Azure Entra ID)

**Key Classes:**
```
AzureEntraIdClient
├─ get_authorization_url()           (redirect user to login)
├─ exchange_code_for_tokens()        (get tokens from Azure)
├─ refresh_access_token()            (renew expired token)
├─ get_user_profile()                (fetch from Graph API)
└─ decode_id_token()                 (extract user claims)
```

**OAuth2 Flow:**
```
User → Frontend → Backend → Azure Login → User Input → 
Azure → Backend → JWT Creation → Frontend → API Requests with JWT
```

---

### File 3: `session_manager.py` - Session Tracking
**Type:** State management  
**Size:** ~150 lines  
**Dependencies:** None

**What It Does:**
- Tracks authenticated users
- Stores user session information
- Detects session expiration (timeout)
- Supports logout (session invalidation)
- Cleans up inactive sessions

**Why It's Important:**
- Maintains user context (who is logged in)
- Detects session hijacking (unusual activity)
- Implements forced logout (security revocation)
- Enables concurrent session management

**Key Classes:**
```
AuthSession
├─ user_id, email, display_name
├─ access_token, refresh_token
├─ roles, scopes
├─ created_at: timestamp
└─ is_expired(): timeout detection

SessionManager
├─ create_session()          (login)
├─ get_session()             (retrieve)
├─ update_session()          (token refresh)
├─ invalidate_session()      (logout)
└─ cleanup_expired_sessions()
```

**Note:** Current implementation uses in-memory dict. Production uses Redis/database.

---

### File 4: `decorators.py` - Route Protection
**Type:** Middleware/aspect  
**Size:** ~150 lines  
**Dependencies:** Flask

**What It Does:**
- Protects routes with authentication checks
- Enforces role-based access control
- Validates OAuth2 scopes
- Sets authenticated user context (g.current_user)
- Converts auth failures to 401/403 responses

**Why It's Important:**
- Declarative security (add @require_auth to routes)
- DRY principle (no repeated auth checks)
- Standardized auth errors (consistent 401/403)
- Authority enforcement (roles/scopes)

**Key Decorators:**
```
@require_auth
├─ Validates JWT token
├─ Checks expiration
├─ Sets g.current_user
└─ Raises AuthenticationException if invalid

@require_role(*roles)
├─ Checks user has at least one role
└─ Raises AuthorizationException if missing

@require_scope(*scopes)
├─ Checks user granted all scopes
└─ Raises AuthorizationException if missing

Helper Functions:
├─ extract_token_from_request()  (parse header)
├─ get_current_user()            (current TokenPayload)
└─ get_current_user_id()         (current user ID)
```

**Example Usage:**
```python
@app.route('/api/admin/users')
@require_auth                  # Must be authenticated
@require_role('admin')         # Must be admin
def list_users():
    user = get_current_user()
    return jsonify({'users': []})
```

---

### File 5: `config.py` - Configuration Container
**Type:** Configuration  
**Size:** ~80 lines  
**Dependencies:** os

**What It Does:**
- Loads all auth settings from environment variables
- Validates all required settings are present
- Provides single source of truth for configuration
- Prevents hardcoding secrets in code

**Why It's Important:**
- Security: Secrets not in source code
- Flexibility: Different configs per environment (dev/prod)
- Validation: Catches missing settings at startup
- Centralization: All auth config in one place

**Key Class:**
```
AuthConfig
├─ AZURE_TENANT_ID
├─ AZURE_CLIENT_ID
├─ AZURE_CLIENT_SECRET
├─ AZURE_REDIRECT_URI
├─ JWT_SECRET_KEY
├─ JWT_ACCESS_TOKEN_EXPIRE
├─ JWT_REFRESH_TOKEN_EXPIRE
├─ SESSION_TIMEOUT
├─ OAUTH2_SCOPES
├─ GRAPH_API_ENDPOINT
└─ validate()  (checks all required vars present)
```

---

### File 6: `__init__.py` - Public API
**Type:** Package interface  
**Size:** ~50 lines  
**Dependencies:** None (imports from other files)

**What It Does:**
- Exports all public classes and functions
- Hides internal implementation details
- Provides clean API for importing
- Enables `from app.infrastructure.auth import ...`

**Why It's Important:**
- Clean imports: `from app.infrastructure.auth import require_auth`
- Encapsulation: Internal structure can change without breaking imports
- Documentation: Shows what's available to use
- Consistency: Single import pattern for all modules

**Exports:**
```
JWT Management:     JWTManager, TokenPayload, get_jwt_manager()
OAuth2:            AzureEntraIdClient, get_azure_client()
Sessions:          AuthSession, SessionManager, get_session_manager()
Decorators:        require_auth, require_role, require_scope, ...
Configuration:     AuthConfig, get_auth_config()
```

---

## Complete Authentication Flow

### Scenario: User Logs In and Accesses Protected API

```
STEP 1: USER LOGIN REQUEST
┌─────────────────────────────────────────────────────────────┐
User clicks "Sign in with Microsoft"
       ↓
Frontend calls: GET /api/auth/login
       ↓
Backend:
  ├─ Create state parameter (CSRF token)
  ├─ Call azure_oauth2_client.get_authorization_url(state)
  ├─ Returns: https://login.microsoftonline.com/...
  └─ Returns authorization URL to frontend
       ↓
Frontend redirects user to authorization URL
└─────────────────────────────────────────────────────────────┘

STEP 2: USER AUTHENTICATES WITH AZURE
┌─────────────────────────────────────────────────────────────┐
User logs in with credentials (Microsoft account)
       ↓
User sees permissions request (Email, Calendar, etc.)
       ↓
User clicks "Accept"
       ↓
Azure Entra ID redirects to callback URL with authorization code
└─────────────────────────────────────────────────────────────┘

STEP 3: BACKEND EXCHANGES CODE FOR TOKENS
┌─────────────────────────────────────────────────────────────┐
Frontend receives authorization code in URL
       ↓
Frontend forwards code to: POST /api/auth/callback?code=...
       ↓
Backend:
  ├─ Extract authorization code from query parameter
  ├─ Call azure_oauth2_client.exchange_code_for_tokens(code)
  │  └─ Makes HTTPS request to Azure token endpoint
  │     └─ Sends: client_id, client_secret, authorization_code
  │        └─ Receives: access_token, refresh_token, id_token
  │
  ├─ Call azure_oauth2_client.get_user_profile(azure_access_token)
  │  └─ Calls Microsoft Graph API
  │     └─ Returns: user profile (email, name, id)
  │
  ├─ Call jwt_manager.create_access_token(TokenPayload)
  │  └─ Creates JWT with user info, signed with SECRET_KEY
  │     └─ Includes claims: user_id, email, roles, scopes
  │
  ├─ Call jwt_manager.create_refresh_token(user_id)
  │  └─ Creates long-lived refresh token
  │
  ├─ Call session_manager.create_session(...)
  │  └─ Stores user session in memory
  │
  └─ Returns JWT tokens to frontend
       ↓
Frontend stores JWT in localStorage/sessionStorage
└─────────────────────────────────────────────────────────────┘

STEP 4: FRONTEND MAKES API REQUEST WITH JWT
┌─────────────────────────────────────────────────────────────┐
Frontend: GET /api/profile
Header: Authorization: Bearer eyJhbGc... (JWT token)
       ↓
Backend Flask app:
  ├─ Route has @require_auth decorator
  │
  ├─ @require_auth decorator executes:
  │  ├─ Call extract_token_from_request()
  │  │  └─ Parses "Authorization: Bearer <token>" header
  │  │     └─ Extracts token: eyJhbGc...
  │  │
  │  ├─ Call jwt_manager.verify_access_token(token)
  │  │  ├─ jwt.decode(token, SECRET_KEY, HS256)
  │  │  ├─ Verifies signature (token wasn't tampered)
  │  │  ├─ Checks expiration timestamp
  │  │  ├─ Checks token type is "access"
  │  │  └─ Returns TokenPayload
  │  │
  │  └─ Sets g.current_user = TokenPayload
  │
  ├─ Route handler executes:
  │  ├─ user = get_current_user()
  │  │  └─ Returns g.current_user
  │  │
  │  ├─ Accesses user.email, user.roles, user.user_id
  │  │
  │  └─ Executes business logic
  │
  ├─ Returns response with user data
  │
  └─ Response sent to frontend
       ↓
Frontend receives user profile data
└─────────────────────────────────────────────────────────────┘

STEP 5: ACCESS TOKEN EXPIRES
┌─────────────────────────────────────────────────────────────┐
1 hour later...
       ↓
Frontend attempts: GET /api/calendar
Header: Authorization: Bearer eyJhbGc...
       ↓
Backend @require_auth decorator:
  ├─ Calls jwt_manager.verify_access_token(token)
  ├─ jwt.decode() raises jwt.ExpiredSignatureError
  ├─ Decorator catches exception
  ├─ Raises AuthenticationException("Token expired")
  │
  └─ Global error handler converts to:
     {
       "success": false,
       "message": "Unauthorized",
       "error_code": "INVALID_TOKEN",
       "status": 401
     }
       ↓
Frontend receives 401 error
       ↓
Frontend calls: POST /api/auth/refresh
Body: {"refresh_token": "longer-token-value"}
       ↓
Backend:
  ├─ Extract refresh token from request
  ├─ Call jwt_manager.verify_refresh_token(refresh_token)
  │  └─ Validates signature and checks expiration
  │     └─ Returns user_id from token
  │
  ├─ Call session_manager.get_session(user_id)
  │  └─ Retrieves stored session
  │
  ├─ Create new access token (same payload)
  ├─ Call session_manager.update_session(new_access_token)
  │  └─ Updates session with new token
  │
  └─ Returns: {"access_token": "new-jwt-token"}
       ↓
Frontend stores new JWT
       ↓
Frontend retries: GET /api/calendar
Header: Authorization: Bearer new-jwt-token
       ↓
Request succeeds with new token
└─────────────────────────────────────────────────────────────┘

STEP 6: USER LOGS OUT
┌─────────────────────────────────────────────────────────────┐
User clicks "Logout"
       ↓
Frontend: POST /api/auth/logout
Header: Authorization: Bearer jwt-token
       ↓
Backend:
  ├─ @require_auth validates JWT (user confirmed)
  ├─ Call session_manager.invalidate_session(user_id)
  │  └─ Deletes session from in-memory storage
  │
  └─ Returns: {"status": "logged out"}
       ↓
Frontend:
  ├─ Clears JWT from localStorage
  ├─ Redirects to login page
  └─ User is logged out
└─────────────────────────────────────────────────────────────┘
```

---

## Security Architecture

### Threat Protection

| Threat | Prevention |
|--------|-----------|
| Password exposure | OAuth2 (passwords on Azure side only) |
| Token tampering | JWT signature with SECRET_KEY |
| Token replay | JWT expiration timestamp |
| Session hijacking | HTTPS only + httpOnly cookies |
| CSRF attacks | State parameter in OAuth2 flow |
| Unauthorized access | @require_role, @require_scope decorators |
| Brute force login | Rate limiting (not yet implemented) |
| Token leakage | JWT stored in httpOnly cookie (frontend impl.) |

### Token Lifecycle

```
Create                   Use                    Expire
├─ User login           ├─ Each API request    ├─ Access: ~1 hour
├─ Sign with SECRET_KEY │  in Authorization   │  Refresh: ~7 days
├─ Include claims       │  header             │
├─ Set expiration       │  Verified by        │
└─ Return to frontend   │  @require_auth      │
                        │                     │
                        ├─ If expired:       │
                        │  Refresh with↓      │
                        │  refresh token      │
                        │  Get new access↓    │
                        │  token             │
                        └─────────────────────┘
```

---

## Environment Integration

### Required Environment Variables

**Development Setup:**
```bash
# .env file
AZURE_TENANT_ID=xxxxx
AZURE_CLIENT_ID=xxxxx
AZURE_CLIENT_SECRET=xxxxx
AZURE_REDIRECT_URI=http://localhost:5000/api/auth/callback
SECRET_KEY=dev-secret-key-change-for-production
```

**Azure App Registration Setup:**
1. Azure Portal → App registrations → New registration
2. Name: Medical Visit Scheduler
3. Copy Application (client) ID → AZURE_CLIENT_ID
4. Copy Directory (tenant) ID → AZURE_TENANT_ID
5. Certificates & secrets → New client secret → Copy value → AZURE_CLIENT_SECRET
6. Authentication → Add Redirect URI → Add http://localhost:5000/api/auth/callback
7. API permissions → Add Microsoft Graph permissions

---

## Implementation Checklist

- [x] **JWT Manager** - Create, validate, refresh tokens
- [x] **Azure OAuth2 Client** - Implement OAuth2 flow
- [x] **Session Manager** - Track authenticated users
- [x] **Route Decorators** - Protect routes with @require_auth
- [x] **Configuration** - Load auth settings from environment
- [ ] **Auth Routes** - Implement /api/auth/login, /callback, /refresh
- [ ] **User Model** - SQLAlchemy User entity
- [ ] **Auth Service** - Business logic layer
- [ ] **Audit Logging** - Log auth events
- [ ] **Error Handling** - Proper error messages
- [ ] **Token Revocation** - Logout blacklist
- [ ] **Redis Sessions** - Replace in-memory sessions
- [ ] **Rate Limiting** - Prevent brute force
- [ ] **MFA Support** - Multi-factor authentication

---

## Files Summary Table

| File | Purpose | Lines | Status |
|------|---------|-------|--------|
| jwt_manager.py | Token creation & validation | ~300 | ✅ Complete |
| azure_oauth2_client.py | OAuth2 protocol | ~200 | ✅ Complete |
| session_manager.py | Session management | ~150 | ✅ Complete |
| decorators.py | Route protection | ~150 | ✅ Complete |
| config.py | Configuration loading | ~80 | ✅ Complete |
| __init__.py | Public API | ~50 | ✅ Complete |
| **TOTAL** | **Authentication Infrastructure** | **~930** | **✅** |

---

## Next: Creating Auth Routes

After this infrastructure, the next step is creating actual authentication endpoints:

```python
# app/presentation/routes/auth_routes.py

@auth_bp.route('/login', methods=['GET'])
def login():
    """Initiate OAuth2 flow"""
    
@auth_bp.route('/callback', methods=['GET'])
def callback():
    """Handle OAuth2 callback"""
    
@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """Refresh access token"""
    
@auth_bp.route('/logout', methods=['POST'])
@require_auth
def logout():
    """Invalidate session"""
```

These routes will USE the infrastructure created in these 6 files.

---

## Related Documentation

- See `AUTHENTICATION_CONFIGURATION.md` for complete setup guide
- See `AUTHENTICATION_FILES_REFERENCE.md` for file-by-file reference
- See `.env.example` for environment variable template
- See `ARCHITECTURE.md` for overall application structure
