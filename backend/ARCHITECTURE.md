"""
Application Architecture Documentation

CLEAN ARCHITECTURE PATTERN:

Medical Visit Scheduler Backend follows Clean Architecture principles,
organizing code into concentric layers where each layer is independent
and depends only on layers deeper toward the core.


LAYERS (from outer to inner):


1. PRESENTATION LAYER (app/presentation/)
═════════════════════════════════════════════════════════════════════
   - Responsibility: HTTP API endpoints and request/response handling
   - Framework-specific: Flask blueprints, routes, request parsing
   - Files: routes/*.py
   - Independence: Must not contain business logic
   - Dependencies: Only calls application layer
   
   Key Components:
   - Blueprints: Organize related routes
   - Controllers: Parse requests, call use cases, format responses
   - Request/Response DTOs: Input validation and serialization
   
   Examples to implement:
   - auth_routes.py: Authentication endpoints
   - users_routes.py: User management
   - appointments_routes.py: Medical appointments
   - schedules_routes.py: Schedule management


2. APPLICATION LAYER (app/application/)
═════════════════════════════════════════════════════════════════════
   - Responsibility: Use cases and business logic orchestration
   - Framework-independent: Pure business logic
   - Files: use_cases/*.py, services/*.py
   - Independence: Does not depend on frameworks or databases
   - Dependencies: Only calls domain layer and repository interfaces
   
   Key Components:
   - Use Cases: Business operations (e.g., ScheduleMedicalVisit)
   - Services: Orchestrate domain and infrastructure
   - DTOs: Data Transfer Objects for layer communication
   
   Examples to implement:
   - ScheduleVisitUseCase: Handle appointment scheduling workflow
   - CancelVisitUseCase: Cancel appointments
   - NotificationService: Orchestrate email/calendar updates
   - UserService: User-related business operations


3. DOMAIN LAYER (app/domain/)
═════════════════════════════════════════════════════════════════════
   - Responsibility: Core business entities and rules
   - Framework-independent: Pure Python, no external dependencies
   - Files: entities/*.py, value_objects/*.py, exceptions.py
   - Independence: Completely independent, no outgoing dependencies
   - Dependencies: None (only standard library)
   
   Key Components:
   - Entities: Core business objects (User, Visit, Appointment, etc.)
   - Value Objects: Immutable business values (Duration, Time, Date, etc.)
   - Domain Services: Pure business logic that spans entities
   - Domain Exceptions: Business rule violations
   
   Current State: Ready for entity and value object definitions
   
   Examples to implement:
   - User Entity: Medical staff and patients
   - MedicalVisit Entity: Appointment core data
   - Appointment Entity: Scheduling and rescheduling
   - TimeSlot Value Object: Time range abstraction
   - Schedule Entity: Doctor's availability


4. INFRASTRUCTURE LAYER (app/infrastructure/)
═════════════════════════════════════════════════════════════════════
   - Responsibility: External systems and technical details
   - Framework-specific: Database, APIs, file systems
   - Files: repositories/*, external_services/*, database/*
   - Independence: Implements repository interfaces from domain/application
   - Dependencies: May depend on domain and application
   
   Key Components:
   - Repositories: Database access implementation
   - External Service Clients: APIs (Graph API, Azure Auth)
   - Database Models: SQLAlchemy ORM models
   - Mappers: Convert between domain entities and database models
   
   Current State:
   - Base repository interface created
   - Graph API client stub
   - Azure Auth client stub
   
   Examples to implement:
   - UserRepository: User data persistence
   - AppointmentRepository: Appointment data persistence
   - GraphApiClient: Microsoft Graph integration
   - AzureAuthClient: Azure authentication


5. SHARED LAYER (app/shared/)
═════════════════════════════════════════════════════════════════════
   - Responsibility: Cross-layer utilities and helpers
   - Usage: Referenced by all other layers when needed
   - Framework-independent: Generic utilities
   - Files: exceptions.py, logger.py, dependencies.py, etc.
   - Independence: No dependencies on domain, application, or infrastructure
   
   Key Components:
   - Exceptions: Application-specific exception hierarchy
   - Logger: Structured logging utility
   - Dependencies: Dependency injection container
   - Response: Standardized API response helper
   - Middleware: Request/response processing
   - Error Handlers: Global exception to HTTP response mapping
   
   Current State: Fully implemented with extensible design


DEPENDENCY FLOW:
════════════════════════════════════════════════════════════════════

Presentation Layer
       ↓ depends on
Application Layer
       ↓ depends on
Domain Layer
       ↘
Infrastructure Layer (implements interfaces from Domain/Application)
       ↓ depends on
Shared Layer (available to all)

Key Rule: Never import from outer layers to inner layers!
          Presentation → App → Domain is OK
          Domain → App → Presentation is NOT OK (violates Clean Architecture)


COUPLING & INDEPENDENCE:
════════════════════════════════════════════════════════════════════

✓ Domain layer: Completely decoupled (testable in isolation)
✓ Application layer: Only knows about domain concepts
✓ Infrastructure layer: Can be swapped/mocked for testing
✓ Presentation layer: Minimal, delegates to application
✗ Coupling reduced to minimum (tests don't need Flask/Database)


TESTING STRATEGY:
════════════════════════════════════════════════════════════════════

Unit Tests (fastest, most isolated):
- Domain entities and value objects
- Application use cases (mock repositories)
- Shared utilities

Integration Tests (medium speed):
- Repository implementations with database
- External service clients

End-to-End Tests (slowest):
- Full API endpoints including presentation layer


FILE ORGANIZATION:
════════════════════════════════════════════════════════════════════

app/
├── __init__.py              # Application factory
├── main.py                  # Entry point
├── wsgi.py                  # WSGI entry point for production
├── config.py                # Configuration classes
│
├── domain/                  # Domain layer (business entities)
│   ├── __init__.py
│   ├── entities/            # Domain entities (will add)
│   ├── value_objects/       # Value objects (will add)
│   └── exceptions.py        # Domain exceptions (will add)
│
├── application/             # Application layer (use cases)
│   ├── __init__.py
│   ├── use_cases/          # Use case implementations (will add)
│   ├── services/           # Domain services (will add)
│   └── dtos/               # Data Transfer Objects (will add)
│
├── infrastructure/          # Infrastructure layer (external systems)
│   ├── __init__.py
│   ├── repositories/       # Data persistence implementations
│   ├── external_services/  # External API clients
│   └── database/           # Database configuration (will add)
│
├── presentation/            # Presentation layer (HTTP API)
│   ├── __init__.py
│   └── routes/
│       ├── __init__.py
│       ├── health_routes.py
│       └── *.py            # Future API routes
│
└── shared/                  # Shared utilities (all layers)
    ├── __init__.py
    ├── exceptions.py        # Application exceptions
    ├── logger.py            # Logging configuration
    ├── dependencies.py      # Dependency injection
    ├── response.py          # API response standardization
    ├── middleware.py        # Request/response processing
    └── error_handlers.py    # Global error handling


NEXT STEPS FOR DEVELOPMENT:
════════════════════════════════════════════════════════════════════

Step 3: Implement Domain Entities and Value Objects
- Create User, MedicalVisit, Appointment entities
- Create TimeSlot, Duration, Date value objects
- Define domain exceptions and value validations

Step 4: Implement Database Models and Repositories
- Create SQLAlchemy models
- Implement repository pattern
- Add database migrations

Step 5: Implement Application Use Cases
- Create scheduling use cases
- Implement notification orchestration
- Add service layer

Step 6: Implement Authentication & Authorization
- Azure Entra ID integration
- JWT token management
- Permission checking

Step 7: Implement API Endpoints
- Create route handlers
- Add request validation
- Implement response formatting
"""
