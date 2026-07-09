"""
Email Service

Application layer service for email operations.

Orchestrates:
- Email preparation
- Template rendering
- Notification scheduling
- Email delivery (infrastructure layer)

Does NOT send emails yet - infrastructure setup only.
Service provides the interface for future email sending functionality.
"""

from typing import List, Optional
from app.infrastructure.external_services import get_graph_email_client, EmailMessage
from app.shared.exceptions import (
    ValidationException,
    ExternalServiceException
)
from app.shared.logger import get_logger

logger = get_logger(__name__)


class AppointmentEmailData:
    """Data structure for appointment-related emails."""
    
    def __init__(
        self,
        appointment_id: str,
        appointment_date: str,
        appointment_time: str,
        provider_name: str,
        patient_email: str
    ):
        """
        Initialize appointment email data.
        
        Args:
            appointment_id: System appointment ID
            appointment_date: Appointment date (YYYY-MM-DD)
            appointment_time: Appointment time (HH:MM AM/PM)
            provider_name: Healthcare provider name
            patient_email: Patient email address
        """
        self.appointment_id = appointment_id
        self.appointment_date = appointment_date
        self.appointment_time = appointment_time
        self.provider_name = provider_name
        self.patient_email = patient_email


class EmailService:
    """
    Application layer email service.
    
    Provides high-level email operations:
    - Appointment notifications (confirmation, cancellation, reminder)
    - Custom emails
    
    Delegates to Graph API client for low-level operations.
    Does NOT send emails - prepares messages only.
    """
    
    def __init__(self):
        """Initialize email service."""
        self.graph_client = get_graph_email_client()
        logger.info("Email service initialized")
    
    def prepare_appointment_confirmation(
        self,
        data: AppointmentEmailData
    ) -> EmailMessage:
        """
        Prepare appointment confirmation email.
        
        Called when appointment is created.
        
        Args:
            data: AppointmentEmailData with appointment details
            
        Returns:
            EmailMessage ready for sending (not sent yet)
        """
        try:
            message = self.graph_client.prepare_appointment_notification(
                recipient_email=data.patient_email,
                appointment_date=data.appointment_date,
                appointment_time=data.appointment_time,
                provider_name=data.provider_name,
                appointment_id=data.appointment_id
            )
            
            logger.info(
                f"Appointment confirmation email prepared "
                f"for appointment {data.appointment_id}"
            )
            return message
            
        except ValidationException:
            raise
        except Exception as e:
            logger.error(f"Failed to prepare confirmation email: {str(e)}")
            raise ExternalServiceException(
                "Failed to prepare email",
                error_code="EMAIL_PREPARATION_ERROR"
            )
    
    def prepare_appointment_cancellation(
        self,
        data: AppointmentEmailData,
        reason: Optional[str] = None
    ) -> EmailMessage:
        """
        Prepare appointment cancellation email.
        
        Called when appointment is cancelled.
        
        Args:
            data: AppointmentEmailData with appointment details
            reason: Optional cancellation reason to include in email
            
        Returns:
            EmailMessage ready for sending (not sent yet)
        """
        try:
            message = self.graph_client.prepare_cancellation_notification(
                recipient_email=data.patient_email,
                appointment_date=data.appointment_date,
                provider_name=data.provider_name,
                appointment_id=data.appointment_id,
                reason=reason
            )
            
            logger.info(
                f"Appointment cancellation email prepared "
                f"for appointment {data.appointment_id}"
            )
            return message
            
        except ValidationException:
            raise
        except Exception as e:
            logger.error(f"Failed to prepare cancellation email: {str(e)}")
            raise ExternalServiceException(
                "Failed to prepare email",
                error_code="EMAIL_PREPARATION_ERROR"
            )
    
    def prepare_appointment_reminder(
        self,
        data: AppointmentEmailData,
        hours_until: int = 24
    ) -> EmailMessage:
        """
        Prepare appointment reminder email.
        
        Called by scheduled task before appointment.
        
        Args:
            data: AppointmentEmailData with appointment details
            hours_until: Hours until appointment (affects messaging)
            
        Returns:
            EmailMessage ready for sending (not sent yet)
        """
        try:
            message = self.graph_client.prepare_reminder_notification(
                recipient_email=data.patient_email,
                appointment_date=data.appointment_date,
                appointment_time=data.appointment_time,
                provider_name=data.provider_name,
                appointment_id=data.appointment_id,
                hours_until=hours_until
            )
            
            logger.info(
                f"Appointment reminder email prepared "
                f"for appointment {data.appointment_id} ({hours_until}h before)"
            )
            return message
            
        except ValidationException:
            raise
        except Exception as e:
            logger.error(f"Failed to prepare reminder email: {str(e)}")
            raise ExternalServiceException(
                "Failed to prepare email",
                error_code="EMAIL_PREPARATION_ERROR"
            )
    
    def prepare_custom_email(
        self,
        subject: str,
        body: str,
        to_recipients: List[str],
        cc_recipients: Optional[List[str]] = None,
        bcc_recipients: Optional[List[str]] = None,
        is_html: bool = True
    ) -> EmailMessage:
        """
        Prepare custom email for arbitrary recipients.
        
        Args:
            subject: Email subject
            body: Email body content
            to_recipients: List of recipient emails
            cc_recipients: CC recipients (optional)
            bcc_recipients: BCC recipients (optional)
            is_html: Whether body is HTML formatted
            
        Returns:
            EmailMessage ready for sending (not sent yet)
        """
        try:
            message = self.graph_client.prepare_email(
                subject=subject,
                body=body,
                to_recipients=to_recipients,
                cc_recipients=cc_recipients,
                bcc_recipients=bcc_recipients,
                is_html=is_html
            )
            
            logger.info(
                f"Custom email prepared: '{subject}' "
                f"for {len(to_recipients)} recipient(s)"
            )
            return message
            
        except ValidationException:
            raise
        except Exception as e:
            logger.error(f"Failed to prepare custom email: {str(e)}")
            raise ExternalServiceException(
                "Failed to prepare email",
                error_code="EMAIL_PREPARATION_ERROR"
            )
    
    def check_can_send_emails(self, user_scopes: List[str]) -> bool:
        """
        Check if user has permission to send emails.
        
        Verifies user has Mail.Send OAuth2 scope granted.
        
        Args:
            user_scopes: List of granted OAuth2 scopes
            
        Returns:
            True if user can send emails
        """
        return self.graph_client.validate_user_has_mail_scope(user_scopes)
    
    def get_email_draft(self, message: EmailMessage) -> dict:
        """
        Get email message in Graph API format.
        
        Returns the draft format that will be used for sending.
        Useful for preview/validation before sending.
        
        Args:
            message: EmailMessage to format
            
        Returns:
            Dictionary in Microsoft Graph API format
        """
        return self.graph_client.get_message_draft_format(message)


# Global email service instance
_email_service = EmailService()


def get_email_service() -> EmailService:
    """
    Get the global email service.
    
    Returns:
        EmailService instance
    """
    return _email_service
