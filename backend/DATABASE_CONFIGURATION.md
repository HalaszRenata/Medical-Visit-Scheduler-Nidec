# PostgreSQL Configuration Guide

## Overview

This is the PostgreSQL database configuration for the Medical Visit Scheduler backend using SQLAlchemy ORM.

**Database Configuration is complete - ready to accept models.**

## What Has Been Created

### Core Database Files

#### `app/infrastructure/database/database.py` - Database Manager
**Purpose**: Primary database connection and session management.

**Contains**:
- `DatabaseManager`: Main class managing SQLAlchemy engine and session factory
- `initialize()`: Creates engine with connection pooling based on environment
- `get_session()`: Creates new database sessions for requests
- `dispose()`: Cleans up connections on shutdown
- `_register_event_handlers()`: Sets up PostgreSQL-specific features

**Key Features**:
- Configurable connection pooling (QueuePool for production, NullPool for testing)
- PostgreSQL UUID extension support
- Connection recycling to prevent stale connections
- Event-based connection lifecycle management

**Environment Variables**:
- `DATABASE_URL`: PostgreSQL connection string (required)
- `DATABASE_POOL_SIZE`: Connection pool size (default: 10)
- `DATABASE_MAX_OVERFLOW`: Max overflow connections (default: 20)
- `DATABASE_POOL_RECYCLE`: Recycle connections after N seconds (default: 3600 = 1 hour)
- `SQLALCHEMY_ECHO`: Log all SQL statements (default: False)

---

#### `app/infrastructure/database/config.py` - Database Configuration
**Purpose**: Centralized configuration container for database settings.

**Contains**:
- `DatabaseConfig`: Static class with all database configuration
- `validate()`: Validates that configuration is correct
- `get_database_config()`: Returns validated configuration

**Configuration Parameters**:
- `DATABASE_URL`: Connection string
- `POOL_SIZE`: Max idle connections
- `MAX_OVERFLOW`: Max overflow connections
- `POOL_RECYCLE`: Connection recycle time
- `ECHO`: SQL logging
- `CONNECT_TIMEOUT`: Connection timeout seconds
- `RETRY_ATTEMPTS`: Connection retry count
- `RETRY_DELAY`: Delay between retries

**Why Separate File**: Keeps configuration separate from implementation, making it easy to test and modify.

---

#### `app/infrastructure/database/init.py` - Flask Integration
**Purpose**: Integrates SQLAlchemy and Alembic with Flask application.

**Contains**:
- `db`: SQLAlchemy ORM instance (Flask-SQLAlchemy extension)
- `migrate`: Alembic migration instance (Flask-Migrate extension)
- `init_db_with_flask()`: Initializes extensions on app startup
- `init_db_cli_commands()`: Registers Flask CLI database commands
- `register_db_shutdown()`: Registers shutdown handlers

**Flask Integration Points**:
1. `init_db_with_flask(app)`: Called during app factory initialization
2. `init_db_cli_commands(app)`: Registers CLI commands
3. `register_db_shutdown(app)`: Cleans up on app shutdown

**Available CLI Commands**:
```bash
flask db init             # Initialize migrations (one-time setup)
flask db migrate          # Auto-generate migration script
flask db upgrade          # Apply migrations to database
flask db downgrade        # Revert migrations
flask db current          # Show current migration version
```

**Why Separate File**: Keeps Flask-specific code separate from pure SQLAlchemy code.

---

#### `app/infrastructure/database/__init__.py` - Package Exports
**Purpose**: Clean public API for database module.

**Exports**:
- All classes and functions from database.py
- All classes and functions from init.py
- All classes and functions from config.py

**Usage**:
```python
from app.infrastructure.database import (
    db,              # SQLAlchemy ORM instance
    migrate,         # Alembic migrations
    get_db_session,  # Get new session
    DatabaseConfig   # Configuration
)
```

---

### Configuration Integration

#### `app/config.py` - Application Configuration (Updated)
**Added Database Settings**:
- `SQLALCHEMY_DATABASE_URI`: Connection string from environment
- `SQLALCHEMY_TRACK_MODIFICATIONS`: ORM change tracking (false for performance)
- `SQLALCHEMY_ECHO`: SQL logging in development
- `SQLALCHEMY_ENGINE_OPTIONS`: Connection pooling and health checks

**Environment-Specific Configuration**:

**Development**:
- `SQLALCHEMY_ECHO = True` (see all SQL)
- Standard pool size (10)
- Localhost by default

**Production**:
- `SQLALCHEMY_ECHO = False` (optimal performance)
- Larger pool size (20)
- Pool pre-ping enabled (detects stale connections)
- Higher max_overflow (40)
- HTTPS enforced

**Testing**:
- Uses in-memory SQLite (fast, isolated)
- No pooling needed
- CSRF disabled for easier testing

---

#### `app/__init__.py` - App Factory (Updated)
**Changes**:
- Imports database module from infrastructure
- Calls `init_db_with_flask()` to initialize SQLAlchemy
- Calls `init_db_cli_commands()` to register CLI commands
- Calls `register_db_shutdown()` to handle shutdown

**Wiring Order**:
1. Load configuration
2. Setup logging
3. **Initialize database** ← Added
4. Register middleware
5. Register error handlers
6. Register blueprints

---

## Database Structure

```
app/infrastructure/database/
├── __init__.py           # Package exports
├── config.py             # Configuration container
├── database.py           # Connection & session management
└── init.py               # Flask integration & CLI commands
```

## Connection Flow

```
1. Application starts
   ↓
2. create_app() called
   ↓
3. _initialize_extensions() called
   ↓
4. init_db_with_flask(app) called
   ↓
5. db.init_app(app)
   migrate.init_app(app, db)
   ↓
6. Database engine created with connection pool
   ↓
7. Application ready to use database
   ↓
8. On request: get_db_session() creates a new session
   ↓
9. On shutdown: register_db_shutdown() closes connections
```

## Environment Variables

### Required
```bash
# PostgreSQL connection string (required)
DATABASE_URL=postgresql://username:password@localhost:5432/dbname
```

### Optional (with defaults)
```bash
# Connection pooling
DATABASE_POOL_SIZE=10           # Number of connections to keep
DATABASE_MAX_OVERFLOW=20        # Extra connections when needed
DATABASE_POOL_RECYCLE=3600      # Recycle connection after 1 hour

# SQLAlchemy configuration
SQLALCHEMY_ECHO=False           # Log SQL statements
DATABASE_CONNECT_TIMEOUT=10     # Connection timeout seconds
DATABASE_RETRY_ATTEMPTS=3       # Retry attempts on failure
DATABASE_RETRY_DELAY=1          # Delay between retries
```

## PostgreSQL Connection String Format

```
postgresql://[user[:password]@][netloc][:port][/dbname][?param1=value1&...]

Examples:
postgresql://mvs_user:mvs_password@localhost:5432/medical_visit_scheduler
postgresql://admin:secure_pass@db.example.com:5432/mvs_prod
postgresql://app_user:pass@database:5432/mvs_dev?sslmode=require
```

## Connection Pooling Explained

### What is Connection Pooling?
Instead of creating/destroying database connections for each request, a pool maintains a set of pre-created connections that can be reused.

### Configuration Options

**Pool Size** (default: 10)
- Number of connections to keep in the pool
- Too low: Performance degradation (waiting for connections)
- Too high: Wasted database resource connections
- Typical: 5-20 for most applications

**Max Overflow** (default: 20)
- How many extra connections can be created beyond pool_size when needed
- Allows handling traffic spikes
- Typical: 0-40

**Pool Recycle** (default: 3600)
- Recycle connections after N seconds
- Prevents "connection lost" errors from long-disconnected connections
- PostgreSQL often closes idle connections after 9 hours
- Set to something less (e.g., 3600 = 1 hour)

**Pool Pre-Ping** (enabled in production)
- Pings connections before using them
- Detects and discards stale connections
- Small performance cost, prevents errors

### Example Configurations

**Development** (single user):
```python
POOL_SIZE = 5
MAX_OVERFLOW = 10
```

**Production** (many users):
```python
POOL_SIZE = 20
MAX_OVERFLOW = 40
POOL_RECYCLE = 3600
POOL_PRE_PING = True
```

**Testing** (isolated):
```python
POOL_CLASS = NullPool  # No pooling
```

## Using Database Sessions

### In Flask Request Context

```python
from app.infrastructure.database import db
from flask_sqlalchemy import Session

@app.route('/api/users')
def get_users():
    # Session automatically created for request
    # Use db.session in route handlers
    user = db.session.execute(...).scalar()
    return jsonify(user)
    # Session automatically cleaned up after response

```

### Explicit Session Management

```python
from app.infrastructure.database import get_db_session

# Create explicit session
session = get_db_session()

try:
    # Use session
    result = session.execute(...)
    session.commit()
finally:
    session.close()
```

### In Application Services

```python
from app.infrastructure.database import db

class UserService:
    def get_user(self, user_id):
        # Inside Flask request context
        return db.session.get(User, user_id)
```

## Database Initialization

### First Time Setup

```bash
# 1. Create .env from template
cp .env.example .env

# 2. Edit .env with your database credentials
POSTGRES_USER=mvs_user
POSTGRES_PASSWORD=mvs_password
POSTGRES_DB=medical_visit_scheduler
DATABASE_URL=postgresql://mvs_user:mvs_password@localhost:5432/medical_visit_scheduler

# 3. Start PostgreSQL (via Docker Compose)
docker-compose up -d postgres

# 4. Initialize database schema (models will be added later)
flask db init      # One-time only
flask db migrate   # Create initial migration
flask db upgrade   # Apply migration to database
```

### Adding a New Model (in future steps)

```bash
# 1. Define model in domain layer
# 2. Create SQLAlchemy mapping in infrastructure layer
# 3. Generate migration
flask db migrate -m "Add User model"

# 4. Review generated migration (migrations/versions/*.py)
# 5. Apply migration
flask db upgrade

# 6. Run tests to verify
```

### Resetting Database (Development Only)

```bash
# Drop all tables and recreate empty schema
flask db downgrade base    # Revert all migrations
flask db upgrade           # Reapply all migrations

# Or use the convenience command when available
flask init-db              # Recreates schema from scratch
```

## Troubleshooting

### Connection Refused
```
Error: connection refused
Reason: PostgreSQL server not running
Solution: docker-compose up -d postgres
```

### Authentication Failed
```
Error: password authentication failed
Reason: Wrong credentials in DATABASE_URL
Solution: Check .env file, verify PostgreSQL user/password
```

### Connection Pool Exhausted
```
Error: QueuePool timeout, could not get a connection
Reason: All connections in use, no overflow available
Solution: Increase POOL_SIZE or MAX_OVERFLOW in .env
```

### Stale Connection
```
Error: connection already closed
Reason: Connection recycled or timed out
Solution: POOL_PRE_PING is enabled (should be handled automatically)
```

## What's NOT Yet Implemented

❌ **Database Models**: No SQLAlchemy models created yet (next step)
❌ **Repositories**: Data access layer (comes after models)
❌ **Migrations**: Initial migration schema (after models added)
❌ **Fixtures**: Test data (after models working)

## Next Steps

### Step 4: Domain Entities
- Create domain entities (User, MedicalVisit, Appointment)
- Create value objects (TimeSlot, Duration)
- Document business rules

### Step 5: Database Models & Repositories
- Create SQLAlchemy ORM models mapping to domain entities
- Implement repository pattern for data access
- Create initial database migration
- Add model validation and constraints

### Step 6: Database Migrations
- Set up Alembic for schema versioning
- Create test fixtures and seed data
- Document migration procedures

## Files Summary

| File | Purpose | Status |
|------|---------|--------|
| `database.py` | Connection manager | ✅ Complete |
| `config.py` | Configuration | ✅ Complete |
| `init.py` | Flask integration | ✅ Complete |
| `__init__.py` | Package exports | ✅ Complete |
| `app/config.py` | App configuration | ✅ Updated |
| `app/__init__.py` | App factory | ✅ Updated |

## Key Takeaways

✅ **SQLAlchemy ORM**: All models will inherit from `db.Model`
✅ **Connection Pooling**: Automatic, configured via environment
✅ **Migrations**: Alembic tracks schema changes
✅ **Environment-Based**: Different config for dev/prod/test
✅ **Clean API**: `from app.infrastructure.database import db, get_db_session`
✅ **Production Ready**: Security, pooling, and health checks built-in
