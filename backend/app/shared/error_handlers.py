"""
Error Handlers

Global error handlers for the Flask application.
Converts exceptions to standardized JSON responses.
"""

from flask import Flask, jsonify
from app.shared.exceptions import (
    ApplicationException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    ResourceNotFoundException,
    ConflictException,
    ExternalServiceException,
    DatabaseException
)
from app.shared.logger import get_logger

logger = get_logger(__name__)


def register_error_handlers(app: Flask) -> None:
    """
    Register global error handlers for the Flask application.
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(ApplicationException)
    def handle_application_exception(error: ApplicationException):
        """Handle custom application exceptions."""
        logger.warning(
            f"ApplicationException: {error.error_code} - {error.message}"
        )
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), error.status_code
    
    @app.errorhandler(ValidationException)
    def handle_validation_exception(error: ValidationException):
        """Handle validation exceptions."""
        logger.warning(
            f"ValidationException: {error.message}"
        )
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), 400
    
    @app.errorhandler(AuthenticationException)
    def handle_authentication_exception(error: AuthenticationException):
        """Handle authentication exceptions."""
        logger.warning(f"AuthenticationException: {error.message}")
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), 401
    
    @app.errorhandler(AuthorizationException)
    def handle_authorization_exception(error: AuthorizationException):
        """Handle authorization exceptions."""
        logger.warning(f"AuthorizationException: {error.message}")
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), 403
    
    @app.errorhandler(ResourceNotFoundException)
    def handle_not_found_exception(error: ResourceNotFoundException):
        """Handle resource not found exceptions."""
        logger.debug(f"ResourceNotFoundException: {error.message}")
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), 404
    
    @app.errorhandler(ConflictException)
    def handle_conflict_exception(error: ConflictException):
        """Handle conflict exceptions."""
        logger.warning(f"ConflictException: {error.message}")
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), 409
    
    @app.errorhandler(ExternalServiceException)
    def handle_external_service_exception(error: ExternalServiceException):
        """Handle external service exceptions."""
        logger.error(f"ExternalServiceException: {error.message}")
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), 502
    
    @app.errorhandler(DatabaseException)
    def handle_database_exception(error: DatabaseException):
        """Handle database exceptions."""
        logger.error(f"DatabaseException: {error.message}")
        response = {
            'success': False,
            'message': 'Database operation failed',
            'error_code': error.error_code
        }
        return jsonify(response), 500
    
    @app.errorhandler(400)
    def handle_bad_request(error):
        """Handle bad request errors."""
        logger.warning(f"BadRequest: {error}")
        response = {
            'success': False,
            'message': 'Bad request',
            'error_code': 'BAD_REQUEST'
        }
        return jsonify(response), 400
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle 404 not found errors."""
        logger.debug(f"NotFound: {error}")
        response = {
            'success': False,
            'message': 'Resource not found',
            'error_code': 'NOT_FOUND'
        }
        return jsonify(response), 404
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle internal server errors."""
        logger.error(f"InternalServerError: {error}", exc_info=True)
        response = {
            'success': False,
            'message': 'Internal server error',
            'error_code': 'INTERNAL_SERVER_ERROR'
        }
        return jsonify(response), 500
    
    logger.info("Global error handlers registered")
