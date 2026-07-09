"""
Presentation Layer - Routes and HTTP Handlers

The presentation layer is the outermost layer of the application and is responsible
for handling HTTP communication. It bridges the gap between HTTP requests and the
application's business logic.

Responsibilities:
- Route definition and HTTP method mapping
- Request parsing and validation
- Response formatting and serialization
- HTTP status code management
- Error handling (converting exceptions to HTTP responses)

Key Principles:
1. Routes are thin - they parse input and call services
2. Business logic belongs in the application layer, not routes
3. All routes return standardized responses (see shared/response.py)
4. Request validation should be explicit and clear
5. No direct database access - always go through repositories
6. Minimal exception handling (errors bubble up to global handlers)

Blueprint Structure:
Each logical feature area has its own blueprint organized in a separate file.

Examples:
- health_routes.py: Health checks and monitoring
- auth_routes.py: Authentication endpoints
- users_routes.py: User management
- appointments_routes.py: Medical appointment endpoints
- schedules_routes.py: Schedule management

A blueprint is a Flask feature that allows organizing routes into logical modules.
All blueprints are registered in the app factory (__init__.py).
"""
