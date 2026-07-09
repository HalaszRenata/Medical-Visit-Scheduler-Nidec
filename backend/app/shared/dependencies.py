"""
Dependency Injection Container

Manages application dependencies and their lifecycle.
Provides a central location for registering and resolving dependencies.

This implements a simple service locator pattern using a dictionary-based container.
For more complex dependency management, consider using a framework like 'dependency-injector'.
"""

from typing import Any, Callable, Dict, Optional
from app.shared.logger import get_logger

logger = get_logger(__name__)


class Container:
    """
    Simple dependency injection container.
    
    Stores singleton instances and factory functions for creating instances.
    """
    
    def __init__(self):
        """Initialize the container."""
        self._singletons: Dict[str, Any] = {}
        self._factories: Dict[str, Callable] = {}
    
    def register_singleton(self, name: str, instance: Any) -> None:
        """
        Register a singleton instance.
        
        Args:
            name: Service name identifier
            instance: Service instance
        """
        self._singletons[name] = instance
        logger.debug(f"Registered singleton: {name}")
    
    def register_factory(self, name: str, factory: Callable) -> None:
        """
        Register a factory function for creating instances.
        
        Args:
            name: Service name identifier
            factory: Callable that creates the service
        """
        self._factories[name] = factory
        logger.debug(f"Registered factory: {name}")
    
    def get(self, name: str) -> Any:
        """
        Retrieve a service instance.
        
        First checks for registered singletons, then calls factories.
        
        Args:
            name: Service name identifier
            
        Returns:
            Service instance
            
        Raises:
            KeyError: If service is not registered
        """
        # Check singletons first
        if name in self._singletons:
            return self._singletons[name]
        
        # Check factories
        if name in self._factories:
            instance = self._factories[name]()
            # Some factories may want to cache their result as singleton
            return instance
        
        raise KeyError(f"Service '{name}' not registered in container")
    
    def has(self, name: str) -> bool:
        """
        Check if a service is registered.
        
        Args:
            name: Service name identifier
            
        Returns:
            True if service is registered, False otherwise
        """
        return name in self._singletons or name in self._factories
    
    def clear(self) -> None:
        """Clear all registered services."""
        self._singletons.clear()
        self._factories.clear()
        logger.debug("Container cleared")


# Global container instance
container = Container()


def get_container() -> Container:
    """
    Get the global container instance.
    
    Returns:
        Container: Global dependency injection container
    """
    return container


def register_dependencies(app) -> None:
    """
    Register all application dependencies.
    
    This function is called during application factory initialization
    to register all services that the application needs.
    
    Args:
        app: Flask application instance
    """
    # Services will be registered here in future development
    logger.info("Dependencies initialized")
