"""
Domain Entity and Value Object Examples

This file demonstrates patterns for implementing domain entities and value objects.
Delete this file when real entities are implemented.

Entity Pattern:
- Entities have identity (ID)
- They contain business logic and rules
- They validate their own state
- They raise domain exceptions for violations

Value Object Pattern:
- Value objects have no identity
- They are immutable
- They represent business concepts
- Examples: TimeSlot, Duration, Date, Money
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional
from app.shared.logger import get_logger

logger = get_logger(__name__)


# VALUE OBJECTS (Immutable business concepts)
# ============================================

@dataclass(frozen=True)
class TimeSlot:
    """
    Value object representing a time slot for medical visits.
    
    Immutable - once created, cannot be changed.
    Can be used as dictionary key or in sets.
    
    Real implementation would include:
    - Validation (start < end)
    - Business rules (minimum duration, etc.)
    - Comparison operations
    """
    start_time: datetime
    end_time: datetime
    
    def __post_init__(self):
        """Validate time slot after creation."""
        if self.start_time >= self.end_time:
            raise ValueError("Start time must be before end time")


@dataclass(frozen=True)
class Duration:
    """
    Value object representing duration.
    
    Examples:
    - Duration(minutes=30)
    - Duration(hours=1)
    """
    minutes: int
    
    def __post_init__(self):
        """Validate duration."""
        if self.minutes <= 0:
            raise ValueError("Duration must be positive")


# ENTITIES (Have identity, can change over time)
# =============================================

class User:
    """
    Example domain entity for User.
    
    Note: This is a domain entity, NOT a database model.
    The domain entity should not know anything about SQLAlchemy or databases.
    
    Real implementation would include:
    - User identity and properties
    - Role and permission logic
    - Validation of business rules
    - Methods for business operations
    
    Database model would be separate (in infrastructure layer).
    """
    
    def __init__(
        self,
        id: str,
        email: str,
        full_name: str,
        role: str
    ):
        """Initialize user entity."""
        self.id = id
        self.email = email
        self.full_name = full_name
        self.role = role
        logger.debug(f"User entity created: {id}")
    
    def is_medical_professional(self) -> bool:
        """Check if user is a medical professional (domain rule)."""
        return self.role in ['doctor', 'nurse', 'admin']
    
    def is_patient(self) -> bool:
        """Check if user is a patient (domain rule)."""
        return self.role == 'patient'


class MedicalVisit:
    """
    Example domain entity for Medical Visit.
    
    Real implementation would include:
    - Visit scheduling logic
    - Cancellation and rescheduling rules
    - Status management
    - Notification logic
    - Validation of business constraints
    """
    
    def __init__(
        self,
        id: str,
        patient_id: str,
        doctor_id: str,
        time_slot: TimeSlot,
        visit_type: str
    ):
        """Initialize medical visit entity."""
        self.id = id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.time_slot = time_slot
        self.visit_type = visit_type
        self.status = 'scheduled'
        logger.debug(f"MedicalVisit entity created: {id}")
    
    def can_be_cancelled(self) -> bool:
        """
        Check if visit can be cancelled (business rule).
        
        Example rule: Cannot cancel within 24 hours of visit time.
        """
        if self.status != 'scheduled':
            return False
        
        hours_until_visit = (
            (self.time_slot.start_time - datetime.now()).total_seconds() / 3600
        )
        return hours_until_visit >= 24
    
    def cancel(self, reason: str = None) -> None:
        """Cancel the visit if allowed."""
        if not self.can_be_cancelled():
            raise ValueError("Visit cannot be cancelled")
        
        self.status = 'cancelled'
        logger.info(f"Visit {self.id} cancelled. Reason: {reason}")
    
    def reschedule(self, new_time_slot: TimeSlot) -> None:
        """Reschedule visit to a new time slot."""
        if self.status != 'scheduled':
            raise ValueError("Only scheduled visits can be rescheduled")
        
        self.time_slot = new_time_slot
        logger.info(f"Visit {self.id} rescheduled to {new_time_slot}")


# Domain Services (Business logic that spans entities)
# ===================================================

class SchedulingService:
    """
    Domain service for scheduling logic.
    
    When business logic involves multiple entities or is not clearly
    the responsibility of any single entity, we use a domain service.
    
    Example: Checking for scheduling conflicts might involve
    checking the doctor's schedule, patient's schedule, etc.
    """
    
    @staticmethod
    def check_schedule_conflict(
        user_id: str,
        time_slot: TimeSlot
    ) -> bool:
        """
        Check if a user has conflicts with a proposed time slot.
        
        This would involve checking existing appointments.
        In the real app, this would be called from the application service.
        """
        # Implementation would check against existing schedules
        return False
