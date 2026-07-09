"""
Presentation Layer - API Routes

This layer defines all HTTP API endpoints and is responsible for:
- Handling HTTP requests and responses
- Input validation and deserialization
- HTTP status code mapping
- Response serialization

The presentation layer delegates all business logic to the application layer.

Blueprint Organization:
- health_routes.py  - Health check and monitoring endpoints
- auth_routes.py    - Authentication endpoints (future)
- users_routes.py   - User management endpoints (future)
- appointments_routes.py - Medical appointment endpoints (future)
- schedules_routes.py - Schedule management endpoints (future)

Each blueprint should be minimal and focused on HTTP concerns only.
Business logic belongs in the application layer.
"""
