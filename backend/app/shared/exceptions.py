"""
Custom Exception Classes

Defines all application-specific exceptions used throughout the backend.
These exceptions are caught and converted to appropriate HTTP responses by error handlers.
"""


class ApplicationException(Exception):
    """Base application exception."""
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR"
    ):
        """
        Initialize application exception.
        
        Args:
            message: Human-readable error message
            status_code: HTTP status code (default 500)
            error_code: Machine-readable error code for API responses
        """
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)


class ValidationException(ApplicationException):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, error_code: str = "VALIDATION_ERROR"):
        super().__init__(message, status_code=400, error_code=error_code)


class AuthenticationException(ApplicationException):
    """Raised when authentication fails."""
    
    def __init__(self, message: str, error_code: str = "AUTHENTICATION_ERROR"):
        super().__init__(message, status_code=401, error_code=error_code)


class AuthorizationException(ApplicationException):
    """Raised when user lacks required permissions."""
    
    def __init__(self, message: str, error_code: str = "AUTHORIZATION_ERROR"):
        super().__init__(message, status_code=403, error_code=error_code)


class ResourceNotFoundException(ApplicationException):
    """Raised when a requested resource is not found."""
    
    def __init__(self, message: str, error_code: str = "RESOURCE_NOT_FOUND"):
        super().__init__(message, status_code=404, error_code=error_code)


class ConflictException(ApplicationException):
    """Raised when there's a conflict with existing resource."""
    
    def __init__(self, message: str, error_code: str = "CONFLICT"):
        super().__init__(message, status_code=409, error_code=error_code)


class ExternalServiceException(ApplicationException):
    """Raised when external service integration fails."""
    
    def __init__(self, message: str, error_code: str = "EXTERNAL_SERVICE_ERROR"):
        super().__init__(message, status_code=502, error_code=error_code)


class DatabaseException(ApplicationException):
    """Raised when database operations fail."""
    
    def __init__(self, message: str, error_code: str = "DATABASE_ERROR"):
        super().__init__(message, status_code=500, error_code=error_code)
