"""
Database Infrastructure Module

Manages all database operations and abstractions.

Exports:
- db: SQLAlchemy ORM instance
- Base: Declarative base for models
- Session: Database session factory
"""

from .database import (
    DatabaseManager,
    get_db_manager,
    get_db_session,
    init_db,
    shutdown_db
)
from .init import (
    db,
    migrate,
    init_db_with_flask,
    init_db_cli_commands,
    register_db_shutdown
)
from .config import (
    DatabaseConfig,
    get_database_config
)

__all__ = [
    'DatabaseManager',
    'get_db_manager',
    'get_db_session',
    'init_db',
    'shutdown_db',
    'db',
    'migrate',
    'init_db_with_flask',
    'init_db_cli_commands',
    'register_db_shutdown',
    'DatabaseConfig',
    'get_database_config'
]
