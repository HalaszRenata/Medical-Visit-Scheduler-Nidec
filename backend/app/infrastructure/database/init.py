"""
Database Initialization

Initializes SQLAlchemy ORM and Alembic migrations on application startup.

This module integrates with Flask to:
1. Create SQLAlchemy engine on startup
2. Initialize Alembic migration environment
3. Clean up connections on shutdown
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from app.shared.logger import get_logger

logger = get_logger(__name__)

# SQLAlchemy ORM - declarative base and session management
db = SQLAlchemy()

# Alembic migration management
migrate = Migrate()


def init_db_with_flask(app: Flask) -> None:
    """
    Initialize database extensions with Flask app.
    
    Called during application factory initialization.
    
    Args:
        app: Flask application instance
    """
    logger.info("Initializing Flask-SQLAlchemy and Alembic...")
    
    # Initialize Flask-SQLAlchemy
    # This binds SQLAlchemy to the Flask app
    # All models will use this db instance
    db.init_app(app)
    
    # Initialize Alembic for database migrations
    # This allows versioning the database schema
    migrate.init_app(app, db)
    
    logger.info("Database extensions initialized")


def init_db_cli_commands(app: Flask) -> None:
    """
    Initialize database CLI commands.
    
    Registers Flask CLI commands for database operations:
    - flask db init
    - flask db migrate
    - flask db upgrade
    - flask db downgrade
    
    Args:
        app: Flask application instance
    """
    
    @app.cli.command()
    def init_db_command():
        """Initialize the database schema."""
        logger.info("Initializing database schema...")
        db.create_all()
        logger.info("Database schema initialized")
    
    @app.cli.command()
    def drop_db_command():
        """Drop all database tables (USE WITH CAUTION)."""
        logger.warning("Dropping all database tables...")
        response = input("Are you sure? Type 'yes' to confirm: ")
        if response.lower() == 'yes':
            db.drop_all()
            logger.warning("All database tables dropped")
        else:
            logger.info("Drop cancelled")
    
    logger.info("Database CLI commands registered")


def register_db_shutdown(app: Flask) -> None:
    """
    Register database shutdown handlers.
    
    Ensures connections are properly closed when application terminates.
    
    Args:
        app: Flask application instance
    """
    
    @app.teardown_appcontext
    def shutdown_db_session(exception=None):
        """Close database session on application shutdown."""
        if exception:
            logger.error(f"Database shutdown due to exception: {exception}")
        logger.info("Closing database connections")
