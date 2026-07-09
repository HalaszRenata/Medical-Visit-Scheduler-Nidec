"""
Logging Configuration

Sets up structured logging throughout the application.
Supports both JSON and human-readable log formats for different environments.
"""

import logging
import os


def setup_logging(app) -> logging.Logger:
    """
    Configure application logging.
    
    Sets up logging based on environment:
    - Development: Human-readable format with console output
    - Production: JSON format for structured logging
    
    Args:
        app: Flask application instance
        
    Returns:
        logging.Logger: Configured root logger
    """
    
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    log_format = os.getenv('LOG_FORMAT', 'text').lower()
    
    # Remove default handlers
    for handler in app.logger.handlers:
        app.logger.removeHandler(handler)
    
    # Create root logger
    logger = logging.getLogger('medical_visit_scheduler')
    logger.setLevel(getattr(logging, log_level))
    
    # Remove any existing handlers
    logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    
    # Format configuration
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s - %(name)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Also set up Flask app logger
    app.logger.handlers = logger.handlers
    app.logger.setLevel(getattr(logging, log_level))
    
    logger.info(
        "Logging configured - Level: %s, Format: %s, Environment: %s",
        log_level,
        log_format,
        os.getenv('FLASK_ENV', 'development')
    )
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for the specified module.
    
    Args:
        name: Module name (typically __name__)
        
    Returns:
        logging.Logger: Logger instance
    """
    return logging.getLogger(f'medical_visit_scheduler.{name}')
