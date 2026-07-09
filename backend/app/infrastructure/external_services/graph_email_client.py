"""
Microsoft Graph API Email Client

Handles low-level Microsoft Graph API operations for email management.

Microsoft Graph is Microsoft's unified API for Office 365 services.
This module specifically handles email operations through the /me/sendMail endpoint.

Does NOT actually send emails yet - infrastructure setup only.
"""

import os
import json
from typing import Dict, Any, List, Optional
import requests
from app.shared.exceptions import (
    ExternalServiceException,
    ValidationException
)
from app.shared.logger import get_logger

logger = get_logger(__name__)


class EmailMessage:
    """
    Represents an email message to be sent via Graph API.
    
    Follows Microsoft Graph email message schema.
    """
    
    def __init__(
        self,
        subject: str,
        body: str,
        to_recipients: List[str],
        cc_recipients: Optional[List[str]] = None,
        bcc_recipients: Optional[List[str]] = None,
        is_html: bool = True
    ):
        """
        Initialize email message.
        
        Args:
            subject: Email subject line
            body: Email body content
            to_recipients: List of recipient email addresses
            cc_recipients: List of CC recipient emails (optional)
            bcc_recipients: List of BCC recipient emails (optional)
            is_html: Whether body is HTML (default True)
        """
        self.subject = subject
        self.body = body
        self.to_recipients = to_recipients
        self.cc_recipients = cc_recipients or []
        self.bcc_recipients = bcc_recipients or []
        self.is_html = is_html
        
        # Validate email addresses
        self._validate()
    
    def _validate(self) -> None:
        """
        Validate email message fields.
        
        Raises:
            ValidationException: If validation fails
        """
        if not self.subject or len(self.subject.strip()) == 0:
            raise ValidationException(
                "Email subject cannot be empty",
                error_code="INVALID_EMAIL_SUBJECT"
            )
        
        if not self.body or len(self.body.strip()) == 0:
            raise ValidationException(
                "Email body cannot be empty",
                error_code="INVALID_EMAIL_BODY"
            )
        
        if not self.to_recipients or len(self.to_recipients) == 0:
            raise ValidationException(
                "At least one recipient is required",
                error_code="NO_RECIPIENTS"
            )
        
        # Validate email address format (basic)
        all_recipients = (
            self.to_recipients + self.cc_recipients + self.bcc_recipients
        )
        for email in all_recipients:
            if '@' not in email or '.' not in email:
                raise ValidationException(
                    f"Invalid email address: {email}",
                    error_code="INVALID_EMAIL_FORMAT"
                )
    
    def to_graph_api_format(self) -> Dict[str, Any]:
        """
        Convert to Microsoft Graph API message format.
        
        Returns:
            Dictionary formatted for Graph API /me/sendMail endpoint
        """
        # Build recipient objects
        to_recipients_objs = [
            {"emailAddress": {"address": email}}
            for email in self.to_recipients
        ]
        
        cc_recipients_objs = [
            {"emailAddress": {"address": email}}
            for email in self.cc_recipients
        ]
        
        bcc_recipients_objs = [
            {"emailAddress": {"address": email}}
            for email in self.bcc_recipients
        ]
        
        return {
            "message": {
                "subject": self.subject,
                "body": {
                    "contentType": "HTML" if self.is_html else "text",
                    "content": self.body
                },
                "toRecipients": to_recipients_objs,
                "ccRecipients": cc_recipients_objs,
                "bccRecipients": bcc_recipients_objs
            },
            "saveToSentItems": True
        }


class GraphEmailClient:
    """
    Client for Microsoft Graph API email operations.
    
    Handles:
    - Email message preparation
    - Draft creation
    - Email sending (not implemented yet)
    - Email retrieval
    - Templates and notifications
    
    Does NOT send emails - infrastructure only.
    """
    
    def __init__(self):
        """Initialize Graph API email client with configuration."""
        self.graph_endpoint = os.getenv(
            'GRAPH_API_ENDPOINT',
            'https://graph.microsoft.com/v1.0'
        )
        self.timeout = int(os.getenv('GRAPH_API_TIMEOUT', 30))
        self.notification_email = os.getenv('NOTIFICATION_EMAIL')
        
        logger.info("Graph API email client initialized")
    
    def prepare_email(
        self,
        subject: str,
        body: str,
        to_recipients: List[str],
        cc_recipients: Optional[List[str]] = None,
        bcc_recipients: Optional[List[str]] = None,
        is_html: bool = True
    ) -> EmailMessage:
        """
        Prepare email message (does not send).
        
        This is the infrastructure setup - preparing messages for later sending.
        
        Args:
            subject: Email subject
            body: Email body
            to_recipients: Recipient list
            cc_recipients: CC recipients (optional)
            bcc_recipients: BCC recipients (optional)
            is_html: HTML format flag
            
        Returns:
            EmailMessage object ready for sending
            
        Raises:
            ValidationException: If validation fails
        """
        message = EmailMessage(
            subject=subject,
            body=body,
            to_recipients=to_recipients,
            cc_recipients=cc_recipients,
            bcc_recipients=bcc_recipients,
            is_html=is_html
        )
        
        logger.debug(
            f"Email prepared (not sent): "
            f"subject='{subject}', recipients={to_recipients}"
        )
        return message
    
    def prepare_appointment_notification(
        self,
        recipient_email: str,
        appointment_date: str,
        appointment_time: str,
        provider_name: str,
        appointment_id: str
    ) -> EmailMessage:
        """
        Prepare appointment notification email.
        
        Creates formatted email for appointment notifications.
        Does NOT send - infrastructure only.
        
        Args:
            recipient_email: Patient/provider email
            appointment_date: Date of appointment (YYYY-MM-DD)
            appointment_time: Time of appointment (HH:MM AM/PM)
            provider_name: Healthcare provider name
            appointment_id: System appointment ID
            
        Returns:
            EmailMessage ready for sending
        """
        subject = f"Medical Appointment Confirmation - {appointment_date}"
        
        # HTML email template
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2c3e50;">Appointment Confirmation</h2>
                    
                    <p>Dear Patient,</p>
                    
                    <p>Your medical appointment has been scheduled with <strong>{provider_name}</strong>.</p>
                    
                    <div style="background-color: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <p><strong>Appointment Details:</strong></p>
                        <p>📅 Date: {appointment_date}</p>
                        <p>🕐 Time: {appointment_time}</p>
                        <p>👨‍⚕️ Provider: {provider_name}</p>
                        <p>🔖 Reference: {appointment_id}</p>
                    </div>
                    
                    <p>If you need to reschedule or cancel, please visit our portal or call us.</p>
                    
                    <p>Best regards,<br/>Medical Visit Scheduler</p>
                </div>
            </body>
        </html>
        """
        
        message = EmailMessage(
            subject=subject,
            body=body,
            to_recipients=[recipient_email],
            is_html=True
        )
        
        logger.info(
            f"Appointment notification prepared for {recipient_email} "
            f"(Date: {appointment_date}, Time: {appointment_time})"
        )
        return message
    
    def prepare_cancellation_notification(
        self,
        recipient_email: str,
        appointment_date: str,
        provider_name: str,
        appointment_id: str,
        reason: Optional[str] = None
    ) -> EmailMessage:
        """
        Prepare appointment cancellation notification email.
        
        Does NOT send - infrastructure only.
        
        Args:
            recipient_email: Recipient email
            appointment_date: Cancelled appointment date
            provider_name: Healthcare provider
            appointment_id: System appointment ID
            reason: Optional cancellation reason
            
        Returns:
            EmailMessage ready for sending
        """
        subject = f"Appointment Cancelled - {appointment_date}"
        
        reason_text = f"<p><strong>Reason:</strong> {reason}</p>" if reason else ""
        
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #e74c3c;">Appointment Cancellation Notice</h2>
                    
                    <p>Dear Patient,</p>
                    
                    <p>Your appointment with <strong>{provider_name}</strong> on <strong>{appointment_date}</strong> 
                    has been cancelled.</p>
                    
                    {reason_text}
                    
                    <p>You can reschedule another appointment through our portal.</p>
                    
                    <p>Reference ID: {appointment_id}</p>
                    
                    <p>Best regards,<br/>Medical Visit Scheduler</p>
                </div>
            </body>
        </html>
        """
        
        message = EmailMessage(
            subject=subject,
            body=body,
            to_recipients=[recipient_email],
            is_html=True
        )
        
        logger.info(
            f"Cancellation notification prepared for {recipient_email} "
            f"(Appointment: {appointment_id})"
        )
        return message
    
    def prepare_reminder_notification(
        self,
        recipient_email: str,
        appointment_date: str,
        appointment_time: str,
        provider_name: str,
        appointment_id: str,
        hours_until: int = 24
    ) -> EmailMessage:
        """
        Prepare appointment reminder email.
        
        Does NOT send - infrastructure only.
        
        Args:
            recipient_email: Recipient email
            appointment_date: Appointment date
            appointment_time: Appointment time
            provider_name: Healthcare provider
            appointment_id: System appointment ID
            hours_until: Hours until appointment (for messaging)
            
        Returns:
            EmailMessage ready for sending
        """
        subject = f"Reminder: Your appointment is tomorrow with {provider_name}"
        
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #3498db;">Appointment Reminder</h2>
                    
                    <p>Dear Patient,</p>
                    
                    <p>This is a reminder that you have an appointment scheduled 
                    <strong>{hours_until} hours</strong> from now.</p>
                    
                    <div style="background-color: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <p>📅 Date: {appointment_date}</p>
                        <p>🕐 Time: {appointment_time}</p>
                        <p>👨‍⚕️ Provider: {provider_name}</p>
                    </div>
                    
                    <p>Please arrive 10-15 minutes early. If you cannot attend, 
                    please cancel through our portal to free up the slot for others.</p>
                    
                    <p>Best regards,<br/>Medical Visit Scheduler</p>
                </div>
            </body>
        </html>
        """
        
        message = EmailMessage(
            subject=subject,
            body=body,
            to_recipients=[recipient_email],
            is_html=True
        )
        
        logger.info(
            f"Reminder notification prepared for {recipient_email} "
            f"({hours_until} hours before appointment)"
        )
        return message
    
    def get_message_draft_format(self, message: EmailMessage) -> Dict[str, Any]:
        """
        Get email message in format ready for Graph API.
        
        Returns the message structure that will be used when sending.
        
        Args:
            message: EmailMessage object
            
        Returns:
            Dictionary in Microsoft Graph API format
        """
        return message.to_graph_api_format()
    
    def validate_user_has_mail_scope(self, scopes: List[str]) -> bool:
        """
        Check if user has Mail.Send scope granted.
        
        Args:
            scopes: List of granted OAuth2 scopes
            
        Returns:
            True if Mail.Send scope is present
        """
        has_mail_send = 'Mail.Send' in scopes
        
        if not has_mail_send:
            logger.warning("User does not have Mail.Send scope - cannot send emails")
        
        return has_mail_send


# Global Graph API email client instance
_graph_email_client = GraphEmailClient()


def get_graph_email_client() -> GraphEmailClient:
    """
    Get the global Graph API email client.
    
    Returns:
        GraphEmailClient instance
    """
    return _graph_email_client
