"""
Repository Pattern Base Classes

Provides abstract base repository classes for data access.
Repositories abstract away the details of data persistence.
"""

from abc import ABC, abstractmethod
from typing import Any, List, Optional, TypeVar, Generic

T = TypeVar('T')


class Repository(ABC, Generic[T]):
    """
    Abstract base repository for data access patterns.
    
    All concrete repositories should inherit from this class
    to ensure consistent data access interface.
    
    Type parameter T represents the entity type managed by this repository.
    """
    
    @abstractmethod
    def create(self, entity: T) -> T:
        """
        Create and persist a new entity.
        
        Args:
            entity: Entity instance to create
            
        Returns:
            Created entity with generated IDs
        """
        pass
    
    @abstractmethod
    def read(self, entity_id: Any) -> Optional[T]:
        """
        Retrieve an entity by ID.
        
        Args:
            entity_id: Unique identifier
            
        Returns:
            Entity instance or None if not found
        """
        pass
    
    @abstractmethod
    def read_all(self, skip: int = 0, limit: int = 10) -> List[T]:
        """
        Retrieve all entities with pagination.
        
        Args:
            skip: Number of entities to skip
            limit: Maximum number of entities to return
            
        Returns:
            List of entity instances
        """
        pass
    
    @abstractmethod
    def update(self, entity_id: Any, entity: T) -> T:
        """
        Update an existing entity.
        
        Args:
            entity_id: Unique identifier
            entity: Updated entity data
            
        Returns:
            Updated entity instance
        """
        pass
    
    @abstractmethod
    def delete(self, entity_id: Any) -> bool:
        """
        Delete an entity by ID.
        
        Args:
            entity_id: Unique identifier
            
        Returns:
            True if deletion was successful, False otherwise
        """
        pass
