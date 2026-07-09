# Medical Visit Scheduler - Backend Configuration Guide

## Overview

This is Step 2: Flask Backend Configuration. The backend is a Python Flask application that implements a RESTful API following Clean Architecture principles.

**Notable: No API endpoints have been implemented yet - only the infrastructure and configuration layer.**

## What Has Been Created

### Core Application Factory & Configuration

#### `app/__init__.py` - Application Factory
**Purpose**: Creates and wires together the entire Flask application.

**Contains**:
- `create_app()`: Factory function that orchestrates application initialization
- `_load_configuration()`: Loads environment-specific config
- `_setup_logging()`: Initializes logging system
- `_initialize_extensions()`: Initializes Flask extensions (SQLAlchemy, CORS, Migrate)
- `_register_middleware()`: Registers request/response processing middleware
- `_register_error_handlers()`: Registers global exception handlers
- `_register_blueprints()`: Registers all API route blueprints
- `_register_cli_commands()`: Registers Flask CLI commands
- `_register_dependencies()`: Initializes dependency injection container

**Why**: The factory pattern allows creating multiple app instances for different environments and makes the code modular and testable.

---

#### `app/main.py` - Application Entry Point
**Purpose**: Entry point for development and running the application directly.

**Contains**:
- Flask app instantiation
- Health check endpoints
- Application startup code

**Usage**:
```bash
python -m app.main
# or
flask run
```

---

#### `app/wsgi.py` - WSGI Application Entry Point
**Purpose**: Entry point for production deployments using WSGI servers.

**Contains**:
- WSGI application object (`app.wsgi:app`)
- Production configuration validation

**Usage with Gunicorn**:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app.wsgi:app
```

**Why**: WSGI is the standard Python web application interface. Production servers like Gunicorn, Waitress, and uWSGI use WSGI.

---

#### `app/config.py` - Configuration Management
**Purpose**: Centralized configuration management for different environments.

**Contains**:
- `Config`: Base configuration class with common settings
- `DevelopmentConfig`: Developer settings
- `ProductionConfig`: Production settings (HTTPS, no debugging, etc.)
- `TestingConfig`: Test settings (in-memory database)
- Configuration dictionary for selecting by environment

**Key Settings**:
- Database connection
- Security (CORS, JWT, session cookies)
- Azure/Entra ID credentials
- Logging configuration
- API endpoints

**How it works**:
- Reads from environment variables via `.env` file
- Provides sensible defaults for each environment
- Development uses easier settings for local development
- Production enables security features

---

### Shared Layer - Cross-Cutting Concerns

#### `app/shared/exceptions.py` - Exception Hierarchy
**Purpose**: Defines all custom exceptions used throughout the application.

**Exceptions**:
- `ApplicationException`: Base exception with HTTP status code
- `ValidationException`: 400 Bad Request
- `AuthenticationException`: 401 Unauthorized
- `AuthorizationException`: 403 Forbidden
- `ResourceNotFoundException`: 404 Not Found
- `ConflictException`: 409 Conflict
- `ExternalServiceException`: 502 Bad Gateway (external API failure)
- `DatabaseException`: 500 Internal Server Error

**Why**: Standardized exceptions ensure consistent error handling and HTTP responses across the application.

---

#### `app/shared/logger.py` - Logging Configuration
**Purpose**: Sets up application-wide logging with consistent formatting.

**Contains**:
- `setup_logging()`: Configures root logger for the application
- `get_logger()`: Creates logger instances for modules

**Features**:
- Human-readable console output in development
- Configurable log levels (DEBUG, INFO, WARNING, ERROR)
- Modules use `get_logger(__name__)` to get their logger
- All logs go through the same formatter for consistency

**Usage**:
```python
from app.shared.logger import get_logger

logger = get_logger(__name__)
logger.info("User logged in", extra={'user_id': user.id})
```

---

#### `app/shared/dependencies.py` - Dependency Injection Container
**Purpose**: Manages application dependencies and services.

**Contains**:
- `Container`: Simple DI container for registering and retrieving services
- `get_container()`: Gets the global container instance
- `register_dependencies()`: Registers all application services

**Pattern**: Service Locator / Dependency Injection

**Why**: Decouples components and makes testing easier (can inject mocks).

**Example Usage** (will be used in future steps):
```python
from app.shared.dependencies import get_container

container = get_container()
user_service = container.get('user_service')
```

---

#### `app/shared/response.py` - Response Standardization
**Purpose**: Ensures all API responses follow a consistent format.

**Contains**:
- `ApiResponse.success()`: Creates successful responses
- `ApiResponse.error()`: Creates error responses
- `ApiResponse.paginated()`: Creates paginated list responses

**Response Format**:
```json
{
  "success": true/false,
  "message": "Human-readable message",
  "data": {...},
  "error_code": "MACHINE_READABLE_CODE"
}
```

---

#### `app/shared/middleware.py` - Request/Response Processing
**Purpose**: Middleware that runs before and after each request.

**Contains**:
- `before_request()`: Runs before each request (logging, request ID, timing)
- `after_request()`: Runs after each request (security headers, logging)
- `teardown_request()`: Cleanup on request completion or error

**Security Headers Added**:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`

**Request Tracking**:
- Generates unique request IDs for tracing
- Measures request duration
- Logs all requests and responses

---

#### `app/shared/error_handlers.py` - Global Error Handling
**Purpose**: Converts all exceptions to standardized JSON error responses.

**Handles**:
- All custom `ApplicationException` subclasses
- Flask default HTTP errors (400, 404, 500)
- Generic Python exceptions

**Example**: When a domain validation fails, the exception handler automatically returns:
```json
{
  "success": false,
  "message": "Invalid input",
  "error_code": "VALIDATION_ERROR"
}
```

With HTTP status 400.

---

### Presentation Layer - API Routes

#### `app/presentation/__init__.py` - Presentation Layer Documentation
**Purpose**: Explains the role and patterns of the presentation layer.

---

#### `app/presentation/routes/__init__.py` - Routes Package
**Purpose**: Package containing all API route blueprints.

---

#### `app/presentation/routes/health_routes.py` - Health Check Endpoints
**Purpose**: Simple monitoring endpoints for health checks.

**Endpoints**:
- `GET /api/health` - General health status
- `GET /api/health/ready` - Readiness probe (is app ready for traffic?)
- `GET /api/health/live` - Liveness probe (is app process alive?)

**Why**: Used by container orchestration (Kubernetes), load balancers, and monitoring tools.

---

### Infrastructure Layer

#### `app/infrastructure/repositories/base_repository.py` - Repository Base Class
**Purpose**: Defines the interface all repositories must implement.

**Interface**:
- `create()`: Create a new entity
- `read()`: Get entity by ID
- `read_all()`: List entities with pagination
- `update()`: Update entity
- `delete()`: Delete entity

**Why**: Ensures all data access follows the same pattern. Repositories will be implemented for User, Visit, Appointment, etc.

---

#### `app/infrastructure/repositories/__init__.py` - Repositories Package
**Purpose**: Package for all data repository implementations.

---

#### `app/infrastructure/external_services/graph_api_client.py` - Microsoft Graph API Client
**Purpose**: Handles Microsoft Graph API integration for:
- Sending emails
- Managing calendars
- User operations

**Contains**:
- `GraphApiClient`: Client for Graph API
- Stub methods ready for implementation
- Proper error handling via `ExternalServiceException`

**Why**: Centralizes external API integration, making it easy to mock for testing.

---

#### `app/infrastructure/external_services/azure_auth_client.py` - Azure Authentication
**Purpose**: Handles Azure Entra ID authentication via OAuth 2.0.

**Contains**:
- `AzureAuthClient`: Client for Azure auth
- Authorization code exchange
- Token refresh logic
- Stub methods ready for implementation

**Why**: Centralizes authentication logic, making it testable and swappable.

---

### Documentation

#### `ARCHITECTURE.md` - Complete Architecture Guide
**Purpose**: Comprehensive documentation of the Clean Architecture implementation.

**Contains**:
- Overview of all layers
- Dependency flow diagram
- File organization explanation
- Testing strategy
- Next development steps

---

## Project Structure

```
backend/
├── app/
│   ├── __init__.py              # Application factory
│   ├── main.py                  # Development entry point
│   ├── wsgi.py                  # Production entry point
│   ├── config.py                # Configuration management
│   │
│   ├── domain/                  # Domain layer (business logic)
│   │   ├── __init__.py
│   │   └── examples.py          # Entity examples (to delete)
│   │
│   ├── application/             # Application layer (use cases)
│   │   ├── __init__.py
│   │   └── examples.py          # Service examples (to delete)
│   │
│   ├── infrastructure/          # Infrastructure layer
│   │   ├── __init__.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── base_repository.py
│   │   └── external_services/
│   │       ├── __init__.py
│   │       ├── graph_api_client.py
│   │       └── azure_auth_client.py
│   │
│   ├── presentation/            # Presentation layer (HTTP)
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── health_routes.py
│   │
│   └── shared/                  # Shared utilities
│       ├── __init__.py
│       ├── exceptions.py        # Custom exceptions
│       ├── logger.py            # Logging setup
│       ├── dependencies.py      # DI container
│       ├── response.py          # Response formatting
│       ├── middleware.py        # Request/response processing
│       └── error_handlers.py    # Global error handling
│
├── tests/                        # Test suite
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Container image
└── ARCHITECTURE.md              # Architecture documentation
```

---

## Running the Backend

### Development Mode
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your settings

# Run the development server
python -m app.main
# or
flask run
```

### Production Mode (with Gunicorn)
```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn (4 workers, port 5000)
gunicorn -w 4 -b 0.0.0.0:5000 app.wsgi:app
```

### Docker
```bash
# Build and run with Docker Compose
docker-compose up --build backend

# Or customize with environment file
docker-compose -f docker-compose.yml up backend
```

---

## Key Files Summary

| File | Purpose | Status |
|------|---------|--------|
| `app/__init__.py` | Application factory | ✅ Complete |
| `app/config.py` | Configuration | ✅ Complete |
| `app/main.py` | Entry point | ✅ Complete |
| `app/wsgi.py` | WSGI entry | ✅ Complete |
| `app/shared/exceptions.py` | Custom exceptions | ✅ Complete |
| `app/shared/logger.py` | Logging | ✅ Complete |
| `app/shared/dependencies.py` | DI container | ✅ Complete |
| `app/shared/response.py` | Response format | ✅ Complete |
| `app/shared/middleware.py` | Request/response | ✅ Complete |
| `app/shared/error_handlers.py` | Error handling | ✅ Complete |
| `app/presentation/routes/health_routes.py` | Health checks | ✅ Complete |
| `app/infrastructure/repositories/base_repository.py` | Base repository | ✅ Complete |
| `app/infrastructure/external_services/graph_api_client.py` | Graph API client | ✅ Stub |
| `app/infrastructure/external_services/azure_auth_client.py` | Azure Auth client | ✅ Stub |
| Domain entities | Business objects | ⏭️ Next step |
| Application services | Use cases | ⏳ Next step |
| API endpoints | Routes | ⏳ Future step |

---

## Next Steps

### Step 3: Domain Layer
- Implement User, MedicalVisit, Appointment entities
- Create TimeSlot, Duration value objects
- Add domain validation and business rules
- Document domain concepts

### Step 4: Infrastructure / Database
- Create SQLAlchemy ORM models
- Implement repositories
- Set up database migrations

### Step 5: Application Layer
- Implement use cases (ScheduleVisit, CancelVisit, etc.)
- Create services that orchestrate domain and infrastructure
- Define DTOs for inter-layer communication

### Step 6: Authentication
- Integrate Azure Entra ID
- Implement JWT token handling
- Add authorization checks

### Step 7: API Endpoints
- Implement route handlers
- Add request validation
- Wire up all the layers

---

## Configuration Files Explained

### `.env.example`
Contains all environment variables needed. Copy to `.env` and fill in actual values.

**Key variables**:
- `DATABASE_URL`: PostgreSQL connection
- `FLASK_ENV`: Environment (development, production)
- `AZURE_*`: Azure credentials
- `SECRET_KEY`: Flask session/JWT secret

---

## Testing Structure (Ready for Development)

```
backend/tests/
├── unit/
│   ├── domain/           # Entity/value object tests
│   ├── application/      # Use case tests
│   └── shared/           # Utility tests
├── integration/          # Repository/API tests
└── conftest.py           # Pytest fixtures
```

---

## Security Notes

✅ **Implemented**:
- CORS configuration
- Security headers (X-Frame-Options, X-Content-Type, etc.)
- Secure session configuration
- Exception sanitization (don't leak internal errors)
- Environment-based configuration

⏳ **To Implement**:
- HTTPS/TLS in production
- CSRF protection
- Rate limiting
- Input sanitization
- SQL injection prevention (SQLAlchemy handles this)

---

## Architecture Benefits

✅ **Testability**: Layers are independent, easy to unit test  
✅ **Maintainability**: Clear separation of concerns  
✅ **Scalability**: Easy to add new features without breaking existing code  
✅ **Flexibility**: Infrastructure can be swapped (e.g., different databases)  
✅ **Clarity**: Domain logic is in one place, not scattered
