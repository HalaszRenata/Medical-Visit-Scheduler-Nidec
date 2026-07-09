"""
Application Services Module

Business logic layer for application features.

Services orchestrate:
- Domain entities
- Infrastructure (repositories, external services)
- Cross-cutting concerns (validation, logging)

Exports the public service API.
"""

from .email_service import (
    EmailService,
    AppointmentEmailData,
    get_email_service
)
from .notification_service import (
    NotificationService,
    EmailNotification,
    NotificationType,
    NotificationStatus,
    get_notification_service
)

__all__ = [
    # Email Service
    'EmailService',
    'AppointmentEmailData',
    'get_email_service',
    
    # Notification Service
    'NotificationService',
    'EmailNotification',
    'NotificationType',
    'NotificationStatus',
    'get_notification_service'
]
