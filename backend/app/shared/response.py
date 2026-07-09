"""
Response Standardization

Provides utilities for creating standardized API responses.
Ensures consistent response format across all endpoints.
"""

from typing import Any, Dict, Optional, List


class ApiResponse:
    """Helper class for creating standardized API responses."""
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "Success",
        status_code: int = 200
    ) -> tuple:
        """
        Create a successful API response.
        
        Args:
            data: Response payload
            message: Success message
            status_code: HTTP status code
            
        Returns:
            Tuple of (response_dict, status_code)
        """
        response = {
            'success': True,
            'message': message,
            'data': data
        }
        return response, status_code
    
    @staticmethod
    def error(
        message: str,
        error_code: str = "ERROR",
        status_code: int = 400,
        details: Optional[Dict[str, Any]] = None
    ) -> tuple:
        """
        Create an error API response.
        
        Args:
            message: Error message
            error_code: Machine-readable error code
            status_code: HTTP status code
            details: Additional error details
            
        Returns:
            Tuple of (response_dict, status_code)
        """
        response = {
            'success': False,
            'message': message,
            'error_code': error_code,
            'details': details or {}
        }
        return response, status_code
    
    @staticmethod
    def paginated(
        items: List[Any],
        total: int,
        page: int,
        page_size: int,
        message: str = "Success"
    ) -> tuple:
        """
        Create a paginated response.
        
        Args:
            items: List of items for current page
            total: Total number of items
            page: Current page number (1-based)
            page_size: Number of items per page
            message: Response message
            
        Returns:
            Tuple of (response_dict, status_code)
        """
        total_pages = (total + page_size - 1) // page_size
        
        response = {
            'success': True,
            'message': message,
            'data': items,
            'pagination': {
                'total': total,
                'page': page,
                'page_size': page_size,
                'total_pages': total_pages
            }
        }
        return response, 200
