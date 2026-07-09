"""
Database Configuration

Centralized database configuration based on environment variables.

Configuration includes:
- Connection string
- Connection pooling
- SQLAlchemy behavior
- PostgreSQL-specific settings
"""

import os
from typing import Optional


class DatabaseConfig:
    """
    Database configuration container.
    
    Provides a centralized place for all database-related configuration
    loaded from environment variables with sensible defaults.
    """
    
    # Connection
    DATABASE_URL: str = os.getenv(
        'DATABASE_URL',
        'postgresql://mvs_user:mvs_password@localhost:5432/medical_visit_scheduler'
    )
    
    # Connection Pooling
    # Pool size: Number of connections to keep in the pool
    # Max overflow: Maximum number of overflow connections
    # Pool recycle: Recycle connections after this many seconds (prevents stale connections)
    POOL_SIZE: int = int(os.getenv('DATABASE_POOL_SIZE', 10))
    MAX_OVERFLOW: int = int(os.getenv('DATABASE_MAX_OVERFLOW', 20))
    POOL_RECYCLE: int = int(os.getenv('DATABASE_POOL_RECYCLE', 3600))  # 1 hour
    
    # SQLAlchemy Configuration
    # ECHO: Log all SQL statements (verbose, use in development only)
    # FUTURE: Use SQLAlchemy 2.0 style behavior
    ECHO: bool = os.getenv('SQLALCHEMY_ECHO', 'False').lower() == 'true'
    FUTURE: bool = True
    
    # Connection Timeout
    CONNECT_TIMEOUT: int = int(os.getenv('DATABASE_CONNECT_TIMEOUT', 10))
    
    # Connection Retry
    RETRY_ATTEMPTS: int = int(os.getenv('DATABASE_RETRY_ATTEMPTS', 3))
    RETRY_DELAY: int = int(os.getenv('DATABASE_RETRY_DELAY', 1))  # seconds
    
    @staticmethod
    def validate():
        """
        Validate database configuration.
        
        Raises:
            ValueError: If critical configuration is missing
        """
        if not DatabaseConfig.DATABASE_URL:
            raise ValueError(
                "DATABASE_URL environment variable is required but not set"
            )
        
        if not DatabaseConfig.DATABASE_URL.startswith('postgresql'):
            raise ValueError(
                "DATABASE_URL must be a PostgreSQL connection string. "
                "Got: " + DatabaseConfig.DATABASE_URL[:20] + "..."
            )


def get_database_config() -> DatabaseConfig:
    """
    Get the database configuration.
    
    Validates configuration before returning.
    
    Returns:
        DatabaseConfig instance
        
    Raises:
        ValueError: If configuration is invalid
    """
    DatabaseConfig.validate()
    return DatabaseConfig
