"""
Flask Application Factory

This module contains the application factory function that creates and configures
the Flask application instance with all necessary extensions, blueprints, middleware,
logging, and error handlers.

The factory pattern allows creating multiple app instances for different purposes
(development, testing, production).
"""

from flask import Flask
from flask_cors import CORS

# Database extensions (imported from infrastructure module)
from app.infrastructure.database import db, migrate


def create_app(config_name='development'):
    """
    Application factory function.
    
    Creates and configures the Flask application with all necessary extensions,
    blueprints, error handlers, middleware, and logging.
    
    This is the central place where all application components are wired together.
    
    Args:
        config_name (str): Configuration environment name 
                          (development, production, testing)
        
    Returns:
        Flask: Fully configured Flask application instance
    """
    # Create Flask application instance
    app = Flask(__name__)
    
    # 1. Load and apply configuration
    _load_configuration(app, config_name)
    
    # 2. Initialize logging
    _setup_logging(app)
    
    # 3. Initialize database and migration extensions
    _initialize_extensions(app)
    
    # 4. Register middleware
    _register_middleware(app)
    
    # 5. Register error handlers
    _register_error_handlers(app)
    
    # 6. Register API blueprints
    _register_blueprints(app)
    
    # 7. Register CLI commands
    _register_cli_commands(app)
    
    # 8. Register dependencies
    _register_dependencies(app)
    
    return app


def _load_configuration(app: Flask, config_name: str) -> None:
    """
    Load and apply configuration to the Flask app.
    
    Args:
        app: Flask application instance
        config_name: Environment name (development, production, testing)
    """
    from app.config import config
    app.config.from_object(config.get(config_name, config['development']))


def _setup_logging(app: Flask) -> None:
    """
    Configure application logging.
    
    Args:
        app: Flask application instance
    """
    from app.shared.logger import setup_logging
    setup_logging(app)


def _initialize_extensions(app: Flask) -> None:
    """
    Initialize Flask extensions.
    
    Args:
        app: Flask application instance
    """
    from app.infrastructure.database import (
        init_db_with_flask,
        init_db_cli_commands,
        register_db_shutdown
    )
    
    # Initialize SQLAlchemy ORM and Alembic for database migrations
    init_db_with_flask(app)
    
    # Register database management CLI commands
    init_db_cli_commands(app)
    
    # Register database shutdown handlers
    register_db_shutdown(app)
    
    # Configure CORS (Cross-Origin Resource Sharing)
    CORS(
        app,
        origins=app.config.get('CORS_ORIGINS', ['http://localhost:5173']),
        supports_credentials=True,
        allow_headers=['Content-Type', 'Authorization'],
        methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS']
    )


def _register_middleware(app: Flask) -> None:
    """
    Register custom middleware for request/response processing.
    
    Middleware handles cross-cutting concerns like:
    - Request logging and tracing
    - Security headers
    - Request timing
    - Exception cleanup
    
    Args:
        app: Flask application instance
    """
    from app.shared.middleware import register_middlewares
    register_middlewares(app)


def _register_error_handlers(app: Flask) -> None:
    """
    Register global error handlers.
    
    Converts all exceptions (custom and standard) to standardized JSON responses
    and logs them appropriately.
    
    Args:
        app: Flask application instance
    """
    from app.shared.error_handlers import register_error_handlers
    register_error_handlers(app)


def _register_blueprints(app: Flask) -> None:
    """
    Register Flask blueprints for API routes.
    
    Blueprints organize related routes and are the presentation layer
    where HTTP requests are handled.
    
    Args:
        app: Flask application instance
    """
    from app.presentation.routes.health_routes import health_bp
    
    # Register health check routes
    app.register_blueprint(health_bp)
    
    # Additional blueprints will be registered here
    # Examples: users_bp, appointments_bp, schedules_bp, etc.


def _register_cli_commands(app: Flask) -> None:
    """
    Register Flask CLI commands.
    
    CLI commands are utility functions that can be run from the terminal
    using `flask <command>`.
    
    Args:
        app: Flask application instance
    """
    # Example: Database seeding, data cleanup, etc.
    pass


def _register_dependencies(app: Flask) -> None:
    """
    Register application dependencies and services.
    
    This sets up the dependency injection container and registers
    all services, repositories, and other dependencies.
    
    Args:
        app: Flask application instance
    """
    from app.shared.dependencies import register_dependencies
    register_dependencies(app)
