"""
Notification Service

Handles scheduled and event-driven notifications.

Manages:
- Email scheduling
- Notification queue
- Retry logic
- Delivery tracking

Infrastructure only - no actual notifications sent yet.
"""

from typing import Dict, Any, Optional, List
from enum import Enum
from datetime import datetime
from app.shared.logger import get_logger

logger = get_logger(__name__)


class NotificationType(Enum):
    """Email notification types."""
    APPOINTMENT_CONFIRMATION = "appointment_confirmation"
    APPOINTMENT_CANCELLATION = "appointment_cancellation"
    APPOINTMENT_REMINDER = "appointment_reminder"
    APPOINTMENT_RESCHEDULED = "appointment_rescheduled"
    CUSTOM = "custom"


class NotificationStatus(Enum):
    """Email delivery status."""
    PENDING = "pending"      # Waiting to be processed
    QUEUED = "queued"        # In queue for sending
    SENT = "sent"            # Successfully sent
    FAILED = "failed"        # Failed to send
    RETRYING = "retrying"    # Retrying after failure
    BOUNCED = "bounced"      # Recipient address invalid


class EmailNotification:
    """
    Represents a queued email notification.
    
    Tracks notification state and delivery attempts.
    """
    
    def __init__(
        self,
        notification_id: str,
        notification_type: NotificationType,
        recipient_email: str,
        subject: str,
        body: str,
        scheduled_time: Optional[datetime] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize email notification.
        
        Args:
            notification_id: Unique notification ID
            notification_type: Type of notification
            recipient_email: Recipient email address
            subject: Email subject
            body: Email body
            scheduled_time: When to send (if None, send immediately)
            context: Additional context data for the notification
        """
        self.notification_id = notification_id
        self.notification_type = notification_type
        self.recipient_email = recipient_email
        self.subject = subject
        self.body = body
        self.scheduled_time = scheduled_time
        self.context = context or {}
        
        self.status = NotificationStatus.PENDING
        self.created_at = datetime.utcnow()
        self.sent_at: Optional[datetime] = None
        self.attempt_count = 0
        self.last_error: Optional[str] = None
        
        logger.debug(
            f"Email notification created: {notification_id} "
            f"({notification_type.value})"
        )
    
    def mark_queued(self) -> None:
        """Mark notification as queued for sending."""
        self.status = NotificationStatus.QUEUED
        logger.debug(f"Notification {self.notification_id} queued for sending")
    
    def mark_sent(self) -> None:
        """Mark notification as successfully sent."""
        self.status = NotificationStatus.SENT
        self.sent_at = datetime.utcnow()
        logger.info(f"Notification {self.notification_id} marked as sent")
    
    def mark_failed(self, error: str) -> None:
        """
        Mark notification as failed.
        
        Args:
            error: Error message
        """
        self.status = NotificationStatus.FAILED
        self.last_error = error
        logger.warning(
            f"Notification {self.notification_id} failed: {error}"
        )
    
    def mark_retrying(self) -> None:
        """Mark notification as retrying after failure."""
        self.status = NotificationStatus.RETRYING
        self.attempt_count += 1
        logger.info(
            f"Notification {self.notification_id} retrying "
            f"(attempt {self.attempt_count})"
        )
    
    def mark_bounced(self, error: str) -> None:
        """
        Mark notification as bounced (invalid recipient).
        
        Args:
            error: Bounce reason
        """
        self.status = NotificationStatus.BOUNCED
        self.last_error = error
        logger.warning(
            f"Notification {self.notification_id} bounced: {error}"
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert notification to dictionary."""
        return {
            'notification_id': self.notification_id,
            'type': self.notification_type.value,
            'recipient': self.recipient_email,
            'subject': self.subject,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'attempt_count': self.attempt_count,
            'last_error': self.last_error
        }


class NotificationQueue:
    """
    In-memory notification queue (development).
    
    Stores pending notifications waiting to be sent.
    Production: Move to message queue (RabbitMQ, Azure Queue, etc.)
    """
    
    def __init__(self):
        """Initialize notification queue."""
        self._notifications: Dict[str, EmailNotification] = {}
        self._pending_queue: List[str] = []
        logger.info("Notification queue initialized")
    
    def enqueue(self, notification: EmailNotification) -> None:
        """
        Add notification to queue.
        
        Args:
            notification: EmailNotification to queue
        """
        self._notifications[notification.notification_id] = notification
        self._pending_queue.append(notification.notification_id)
        notification.mark_queued()
        logger.debug(
            f"Notification enqueued: {notification.notification_id} "
            f"(Queue size: {len(self._pending_queue)})"
        )
    
    def dequeue(self) -> Optional[EmailNotification]:
        """
        Get next notification from queue.
        
        Returns:
            EmailNotification or None if queue empty
        """
        if not self._pending_queue:
            return None
        
        notification_id = self._pending_queue.pop(0)
        return self._notifications.get(notification_id)
    
    def get_pending_count(self) -> int:
        """Get number of pending notifications."""
        return len(self._pending_queue)
    
    def get_notification(self, notification_id: str) -> Optional[EmailNotification]:
        """
        Get notification by ID.
        
        Args:
            notification_id: Notification ID to retrieve
            
        Returns:
            EmailNotification or None if not found
        """
        return self._notifications.get(notification_id)
    
    def get_pending_notifications(self) -> List[EmailNotification]:
        """
        Get all pending notifications.
        
        Returns:
            List of pending EmailNotifications
        """
        return [
            self._notifications[nid] for nid in self._pending_queue
            if nid in self._notifications
        ]
    
    def clear_old_notifications(self, keep_days: int = 30) -> int:
        """
        Remove sent/failed notifications older than specified days.
        
        Args:
            keep_days: Keep notifications from last N days
            
        Returns:
            Number of notifications deleted
        """
        from datetime import timedelta
        
        cutoff_time = datetime.utcnow() - timedelta(days=keep_days)
        to_delete = []
        
        for notif_id, notification in self._notifications.items():
            if notification.created_at < cutoff_time:
                if notification.status in [
                    NotificationStatus.SENT,
                    NotificationStatus.FAILED,
                    NotificationStatus.BOUNCED
                ]:
                    to_delete.append(notif_id)
        
        for notif_id in to_delete:
            del self._notifications[notif_id]
            if notif_id in self._pending_queue:
                self._pending_queue.remove(notif_id)
        
        if to_delete:
            logger.info(f"Cleaned up {len(to_delete)} old notifications")
        
        return len(to_delete)


class NotificationService:
    """
    Application layer notification service.
    
    Manages:
    - Notification queue
    - Scheduled notifications
    - Notification status tracking
    
    Does NOT send notifications - infrastructure only.
    """
    
    def __init__(self):
        """Initialize notification service."""
        self.queue = NotificationQueue()
        logger.info("Notification service initialized")
    
    def create_and_queue_notification(
        self,
        notification_type: NotificationType,
        recipient_email: str,
        subject: str,
        body: str,
        scheduled_time: Optional[datetime] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create notification and add to queue.
        
        Does NOT send - adds to queue for later processing.
        
        Args:
            notification_type: Type of notification
            recipient_email: Recipient email address
            subject: Email subject
            body: Email body HTML
            scheduled_time: When to send (None = immediately)
            context: Additional context data
            
        Returns:
            Notification ID
        """
        import uuid
        notification_id = str(uuid.uuid4())
        
        notification = EmailNotification(
            notification_id=notification_id,
            notification_type=notification_type,
            recipient_email=recipient_email,
            subject=subject,
            body=body,
            scheduled_time=scheduled_time,
            context=context
        )
        
        self.queue.enqueue(notification)
        
        logger.info(
            f"Notification queued: {notification_id} "
            f"({notification_type.value}) → {recipient_email}"
        )
        
        return notification_id
    
    def get_queue_status(self) -> Dict[str, Any]:
        """
        Get current queue status.
        
        Returns:
            Dictionary with queue statistics
        """
        return {
            'pending_count': self.queue.get_pending_count(),
            'total_notifications': len(self.queue._notifications)
        }
    
    def get_notification_status(self, notification_id: str) -> Optional[Dict[str, Any]]:
        """
        Get notification status.
        
        Args:
            notification_id: Notification ID
            
        Returns:
            Notification data or None if not found
        """
        notification = self.queue.get_notification(notification_id)
        if notification:
            return notification.to_dict()
        return None


# Global notification service instance
_notification_service = NotificationService()


def get_notification_service() -> NotificationService:
    """
    Get the global notification service.
    
    Returns:
        NotificationService instance
    """
    return _notification_service
