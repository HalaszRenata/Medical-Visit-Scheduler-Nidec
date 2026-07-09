"""
Middleware Configuration

Sets up Flask middleware for request/response processing.
Handles cross-cutting concerns like logging, CORS, and request tracing.
"""

from flask import Flask, request, g
from datetime import datetime
from app.shared.logger import get_logger

logger = get_logger(__name__)


def register_middlewares(app: Flask) -> None:
    """
    Register all application middleware.
    
    Args:
        app: Flask application instance
    """
    
    @app.before_request
    def before_request():
        """
        Executed before each request.
        
        Sets up request context, logging, and tracing.
        """
        # Set request start time for timing
        g.request_start_time = datetime.utcnow()
        
        # Generate or retrieve request ID for tracing
        g.request_id = request.headers.get(
            'X-Request-ID',
            request.path + '-' + str(datetime.utcnow().timestamp())
        )
        
        # Log incoming request
        logger.debug(
            f"Incoming request: {request.method} {request.path}",
            extra={
                'request_id': g.request_id,
                'method': request.method,
                'path': request.path,
                'remote_addr': request.remote_addr
            }
        )
    
    @app.after_request
    def after_request(response):
        """
        Executed after each request.
        
        Logs response details and adds security headers.
        """
        # Calculate request duration
        if hasattr(g, 'request_start_time'):
            duration = (datetime.utcnow() - g.request_start_time).total_seconds()
        else:
            duration = 0
        
        # Add security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
        # Add request ID to response
        if hasattr(g, 'request_id'):
            response.headers['X-Request-ID'] = g.request_id
        
        # Log outgoing response
        logger.debug(
            f"Outgoing response: {response.status_code}",
            extra={
                'request_id': getattr(g, 'request_id', 'unknown'),
                'status_code': response.status_code,
                'duration_seconds': duration
            }
        )
        
        return response
    
    @app.teardown_request
    def teardown_request(exception=None):
        """
        Executed after each request, even if an exception occurred.
        
        Cleans up request context.
        """
        if exception:
            logger.error(
                f"Request failed: {str(exception)}",
                extra={
                    'request_id': getattr(g, 'request_id', 'unknown'),
                    'exception': str(exception)
                },
                exc_info=True
            )
    
    logger.info("Middleware registered")
