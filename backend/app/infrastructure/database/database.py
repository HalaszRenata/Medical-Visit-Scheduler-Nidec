"""
Database Module

Manages all database connections, initialization, and lifecycle.

This module provides:
- Database connection management via SQLAlchemy
- Session factory and context management
- Initialization and cleanup
- Migration support via Alembic

SQLAlchemy is an ORM (Object-Relational Mapping) framework that:
- Maps Python objects to database tables
- Handles SQL generation
- Manages connections and transactions
- Provides query interface
"""

import os
from sqlalchemy import create_engine, event, Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool, QueuePool
from app.shared.logger import get_logger

logger = get_logger(__name__)


class DatabaseManager:
    """
    Manages database connection and session lifecycle.
    
    Provides:
    - Engine creation with environment-based configuration
    - Session factory for creating database sessions
    - Connection pooling configuration
    - Event handlers for connection management
    """
    
    def __init__(self):
        """Initialize database manager."""
        self.engine = None
        self.SessionLocal = None
    
    def initialize(self, app=None):
        """
        Initialize database connection.
        
        Creates SQLAlchemy engine with configuration from environment variables
        and sets up session factory.
        
        Args:
            app: Flask application instance (optional, for app context)
        """
        db_url = os.getenv(
            'DATABASE_URL',
            'postgresql://mvs_user:mvs_password@localhost:5432/medical_visit_scheduler'
        )
        
        # Validate database URL
        if not db_url:
            raise ValueError("DATABASE_URL environment variable is not set")
        
        logger.info(
            f"Initializing database connection to PostgreSQL",
            extra={'database_url': self._mask_credentials(db_url)}
        )
        
        # Engine configuration
        engine_config = {
            'echo': os.getenv('SQLALCHEMY_ECHO', 'False').lower() == 'true',
            'future': True,  # Use SQLAlchemy 2.0 style
        }
        
        # Connection pooling configuration
        environment = os.getenv('FLASK_ENV', 'development')
        
        if environment == 'testing':
            # Testing: No pooling, new connection per session
            engine_config['poolclass'] = NullPool
            logger.info("Using NullPool for testing (no connection pooling)")
        else:
            # Production/Development: Connection pooling
            pool_size = int(os.getenv('DATABASE_POOL_SIZE', 10))
            max_overflow = int(os.getenv('DATABASE_MAX_OVERFLOW', 20))
            pool_recycle = int(os.getenv('DATABASE_POOL_RECYCLE', 3600))
            
            engine_config['pool_size'] = pool_size
            engine_config['max_overflow'] = max_overflow
            engine_config['pool_recycle'] = pool_recycle
            engine_config['poolclass'] = QueuePool
            
            logger.info(
                f"Using QueuePool with size={pool_size}, "
                f"overflow={max_overflow}, recycle={pool_recycle}s"
            )
        
        # Create engine
        self.engine = create_engine(db_url, **engine_config)
        
        # Set up session factory
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            class_=Session,
            expire_on_commit=False
        )
        
        # Register event handlers
        self._register_event_handlers()
        
        logger.info("Database connection initialized successfully")
    
    def _register_event_handlers(self):
        """
        Register SQLAlchemy event handlers.
        
        Handles connection lifecycle events and pool events.
        """
        @event.listens_for(Engine, "connect")
        def receive_connect(dbapi_conn, connection_record):
            """Handle new database connection."""
            # Enable PostgreSQL-specific features
            cursor = dbapi_conn.cursor()
            
            # Enable UUID extension if available
            try:
                cursor.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
                dbapi_conn.commit()
            except Exception:
                pass  # Extension may already exist
            
            cursor.close()
            logger.debug("Database connection established")
        
        @event.listens_for(Engine, "dispose")
        def receive_dispose(dbapi_pool):
            """Handle connection pool disposal."""
            logger.debug("Database connection pool disposed")
    
    def get_session(self) -> Session:
        """
        Get a new database session.
        
        Returns:
            SQLAlchemy Session instance
        """
        if self.SessionLocal is None:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self.SessionLocal()
    
    def dispose(self):
        """
        Close all database connections and dispose pool.
        
        Should be called on application shutdown.
        """
        if self.engine:
            self.engine.dispose()
            logger.info("Database connections disposed")
    
    @staticmethod
    def _mask_credentials(url: str) -> str:
        """
        Mask credentials in database URL for logging.
        
        Args:
            url: Database URL
            
        Returns:
            URL with masked credentials
        """
        # Replace password with asterisks
        if '@' in url:
            scheme_and_user, host = url.rsplit('@', 1)
            if ':' in scheme_and_user:
                scheme, user_part = scheme_and_user.split('://', 1)
                user, _ = user_part.rsplit(':', 1)
                return f"{scheme}://{user}:***@{host}"
        return url


# Global database manager instance
_db_manager = DatabaseManager()


def get_db_manager() -> DatabaseManager:
    """
    Get the global database manager.
    
    Returns:
        DatabaseManager instance
    """
    return _db_manager


def get_db_session() -> Session:
    """
    Get a new database session.
    
    Convenient shortcut to _db_manager.get_session().
    
    Returns:
        SQLAlchemy Session
    """
    return _db_manager.get_session()


def init_db(app=None):
    """
    Initialize database for the application.
    
    Should be called during application startup.
    
    Args:
        app: Flask application instance (optional)
    """
    logger.info("Initializing database...")
    _db_manager.initialize(app)


def shutdown_db():
    """
    Shutdown database connections.
    
    Should be called on application shutdown.
    """
    logger.info("Shutting down database...")
    _db_manager.dispose()
