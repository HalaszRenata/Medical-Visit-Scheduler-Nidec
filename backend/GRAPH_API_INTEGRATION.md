# Microsoft Graph API Integration Guide

## Overview

This guide explains the complete Microsoft Graph API integration for the Medical Visit Scheduler, specifically focusing on email service configuration and notification infrastructure.

## What is Microsoft Graph API?

Microsoft Graph is a unified REST API for accessing data and insights in Microsoft 365. For this application, we use it for:

1. **Email Services (`/me/sendMail`)**
   - Sending emails on behalf of the authenticated user
   - Creating email drafts
   - Managing mailbox items

2. **Calendar Services (`/me/calendar`)**
   - Reading and writing calendar events
   - Scheduling appointments
   - Managing availability (future feature)

3. **User Services (`/me`)**
   - Reading user profile information
   - Accessing organization directory

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     APPLICATION LAYER                             │
│  (Email Service, Notification Service, Business Logic)            │
├─────────────────────────────────────────────────────────────────┤
│                                                                    │
│  EmailService                    NotificationService             │
│  ├─ prepare_appointment_*()  ├─ create_and_queue_notification() │
│  ├─ prepare_custom_email()   ├─ get_queue_status()              │
│  └─ check_can_send_emails()  └─ get_notification_status()       │
│                                                                    │
├─────────────────────────────────────────────────────────────────┤
│                INFRASTRUCTURE LAYER (EXTERNAL SERVICES)           │
│                                                                    │
│  GraphEmailClient                                                │
│  ├─ prepare_email()                                              │
│  ├─ prepare_appointment_notification()                           │
│  ├─ prepare_cancellation_notification()                          │
│  ├─ prepare_reminder_notification()                              │
│  ├─ validate_user_has_mail_scope()                               │
│  └─ get_message_draft_format()                                   │
│                                                                    │
├─────────────────────────────────────────────────────────────────┤
│                   EXTERNAL SERVICES (AZURE)                       │
│                                                                    │
│  Microsoft Graph API (graph.microsoft.com/v1.0)                  │
│  ├─ /me/sendMail          (Send emails)                          │
│  ├─ /me/mailFolders       (Access mailbox)                       │
│  ├─ /me/calendar          (Calendar operations)                  │
│  └─ /me                   (User profile)                         │
│                                                                    │
│  Azure Entra ID Token Service (login.microsoftonline.com)        │
│  └─ Provides OAuth2 tokens with Mail.Send scope                 │
│                                                                    │
└─────────────────────────────────────────────────────────────────┘
```

## File Structure

```
backend/app/
├── infrastructure/
│   └── external_services/
│       ├── __init__.py                    # Public API
│       ├── graph_email_client.py          # Graph API email operations
│       ├── graph_api_client.py            # (existing) General Graph API
│       └── azure_auth_client.py           # (existing) Auth client
│
└── application/
    └── services/
        ├── __init__.py                    # Public API
        ├── email_service.py               # Email business logic
        └── notification_service.py        # Notification queue & scheduling
```

## Component Details

### 1. GraphEmailClient (`infrastructure/external_services/graph_email_client.py`)

**Purpose:** Low-level Microsoft Graph API operations for email.

**Key Classes:**

#### `EmailMessage`
Data structure for emails, stores:
- subject: Email subject line
- body: Email HTML or text content
- to_recipients: List of recipient emails
- cc_recipients: Optional CC recipients
- bcc_recipients: Optional BCC recipients
- is_html: Whether body is HTML formatted

**Validation:**
- Subject not empty
- Body not empty
- At least one recipient
- Valid email address format

**Methods:**
- `to_graph_api_format()`: Converts to Microsoft Graph API JSON structure

#### `GraphEmailClient`
Handles Graph API email preparation (no actual sending yet).

**Key Methods:**
- `prepare_email()`: Create generic email message
- `prepare_appointment_notification()`: Create formatted appointment confirmation
- `prepare_cancellation_notification()`: Create appointment cancellation email
- `prepare_reminder_notification()`: Create appointment reminder email
- `get_message_draft_format()`: Get message in Graph API format
- `validate_user_has_mail_scope()`: Check Mail.Send permission

**Email Templates:**
- **Appointment Confirmation**
  - Contains appointment date, time, provider name
  - HTML formatted with styling
  - Includes reference ID

- **Cancellation Notification**
  - Notifies of cancelled appointment
  - Optional cancellation reason
  - Suggests rebooking

- **Reminder Notification**
  - "X hours until appointment" messaging
  - Appointment details
  - Request to arrive early

### 2. EmailService (`application/services/email_service.py`)

**Purpose:** Business logic layer for email operations.

**Key Classes:**

#### `AppointmentEmailData`
Data structure for appointment-related emails:
- appointment_id
- appointment_date
- appointment_time
- provider_name
- patient_email

#### `EmailService`
High-level email operations.

**Key Methods:**
- `prepare_appointment_confirmation()`: Business logic for sending confirmation
- `prepare_appointment_cancellation()`: Handle cancellation email
- `prepare_appointment_reminder()`: Handle reminder email
- `prepare_custom_email()`: Send arbitrary email
- `check_can_send_emails()`: Verify Mail.Send scope
- `get_email_draft()`: Preview email before sending

**Orchestration:**
- Validates input
- Delegates to GraphEmailClient
- Handles errors and logging
- Returns EmailMessage objects

### 3. NotificationService (`application/services/notification_service.py`)

**Purpose:** Manage email notification queue and scheduling.

**Key Classes:**

#### `NotificationType` (Enum)
- APPOINTMENT_CONFIRMATION
- APPOINTMENT_CANCELLATION
- APPOINTMENT_REMINDER
- APPOINTMENT_RESCHEDULED
- CUSTOM

#### `NotificationStatus` (Enum)
- PENDING: Waiting to be processed
- QUEUED: In queue for sending
- SENT: Successfully delivered
- FAILED: Failed to send
- RETRYING: Retrying after failure
- BOUNCED: Invalid recipient

#### `EmailNotification`
Represents a queued email with metadata:
- notification_id: UUID
- notification_type: Type of notification
- recipient_email: Recipient
- subject, body: Email content
- scheduled_time: When to send
- status: Current delivery status
- attempt_count: Number of retry attempts
- last_error: Error message if failed

**Methods:**
- `mark_queued()`: Move to pending queue
- `mark_sent()`: Mark successfully sent
- `mark_failed()`: Mark failed with error
- `mark_retrying()`: Retry attempt
- `mark_bounced()`: Invalid recipient

#### `NotificationQueue`
In-memory queue for pending notifications.

**Methods:**
- `enqueue()`: Add notification to queue
- `dequeue()`: Get next notification to process
- `get_pending_count()`: Queue size
- `get_notification()`: Retrieve by ID
- `get_pending_notifications()`: All pending
- `clear_old_notifications()`: Cleanup old records

**Development:** In-memory dict  
**Production:** Replace with message queue (RabbitMQ, Azure Queue Storage, etc.)

#### `NotificationService`
Manages notifications (does not send).

**Methods:**
- `create_and_queue_notification()`: Create and queue email
- `get_queue_status()`: Status overview
- `get_notification_status()`: Status of specific notification

## Setup Instructions

### 1. Azure App Registration Configuration

1. Go to [Azure Portal](https://portal.azure.com)
2. Search for "App registrations"
3. Click "New registration"
4. Configuration:
   - Name: Medical Visit Scheduler
   - Supported accounts: Single tenant

### 2. API Permissions (Required Scopes)

1. In app registration → "API permissions"
2. Add Microsoft Graph permissions:
   - **Mail.Send** (Delegated)
     - Required to send emails
     - Presented to user during login
   - **User.Read** (Delegated)
     - Read user profile
   - **Calendars.ReadWrite** (Delegated)
     - Read/write calendar (future feature)

3. Click "Grant admin consent"

### 3. Environment Variables

```
# Set in .env file
GRAPH_API_ENDPOINT=https://graph.microsoft.com/v1.0
GRAPH_API_TIMEOUT=30
NOTIFICATION_EMAIL=noreply@example.com
```

### 4. Token Requirements

For sending emails, the access token must include:
- Scope: `Mail.Send`
- Token obtained from OAuth2 flow
- User must grant permission during login

**Key Point:** The application sends emails on behalf of the logged-in user, not from a service account.

## How It Works

### Email Preparation Flow

```
STEP 1: PREPARE EMAIL
┌────────────────────────────────────────────────────────┐
Application code calls:
  email_service.prepare_appointment_confirmation(data)
         ↓
EmailService validation:
  ├─ Check data structure
  ├─ Validate email addresses
  └─ Verify required fields
         ↓
Call GraphEmailClient:
  └─ prepare_appointment_notification()
         ↓
Create EmailMessage:
  ├─ HTML template with appointment details
  ├─ Set subject, to_recipients, etc.
  └─ Validate message
         ↓
Return EmailMessage object (not sent yet)
└────────────────────────────────────────────────────────┘

STEP 2: PREVIEW MESSAGE
┌────────────────────────────────────────────────────────┐
Application can inspect email before sending:
  draft = email_service.get_email_draft(message)
         ↓
Returns Graph API JSON format:
{
  "message": {
    "subject": "Medical Appointment Confirmation - 2026-07-10",
    "body": {
      "contentType": "HTML",
      "content": "<html>...</html>"
    },
    "toRecipients": [
      {"emailAddress": {"address": "patient@example.com"}}
    ],
    "ccRecipients": [],
    "bccRecipients": []
  },
  "saveToSentItems": true
}
└────────────────────────────────────────────────────────┘

STEP 3: QUEUE NOTIFICATION
┌────────────────────────────────────────────────────────┐
Application calls:
  notification_id = notification_service.create_and_queue_notification(
    notification_type=NotificationType.APPOINTMENT_CONFIRMATION,
    recipient_email="patient@example.com",
    subject="Medical Appointment Confirmation",
    body=html_content,
    context={'appointment_id': '123'}
  )
         ↓
NotificationService:
  ├─ Create EmailNotification object
  ├─ Generate UUID for notification_id
  ├─ Add to NotificationQueue
  ├─ Set status to QUEUED
  └─ Return notification_id
         ↓
Notification stored in in-memory queue, ready for background worker
└────────────────────────────────────────────────────────┘

STEP 4: BACKGROUND WORKER SENDS (NOT YET IMPLEMENTED)
┌────────────────────────────────────────────────────────┐
When background job runs (future):
  notification = queue.dequeue()
         ↓
Call Graph API:
  response = graph_api.send_mail(notification.to_graph_api_format())
         ↓
Update notification status:
  ├─ If success: notification.mark_sent()
  ├─ If failure: notification.mark_failed(error)
  └─ If temporary: notification.mark_retrying()
└────────────────────────────────────────────────────────┘
```

## Usage Examples

### Example 1: Send Appointment Confirmation

```python
from app.application.services import EmailService, AppointmentEmailData

email_service = EmailService()

# Prepare appointment data
email_data = AppointmentEmailData(
    appointment_id="apt-123",
    appointment_date="2026-07-15",
    appointment_time="2:30 PM",
    provider_name="Dr. Smith",
    patient_email="patient@example.com"
)

# Prepare email (does not send yet)
message = email_service.prepare_appointment_confirmation(email_data)

# Inspect message before sending
draft = email_service.get_email_draft(message)
print(draft)

# Later: External system sends the email via Graph API
# (Not implemented yet)
```

### Example 2: Queue Notification

```python
from app.application.services import (
    NotificationService,
    NotificationType
)

notif_service = NotificationService()

# Queue notification for later sending
notification_id = notif_service.create_and_queue_notification(
    notification_type=NotificationType.APPOINTMENT_CONFIRMATION,
    recipient_email="patient@example.com",
    subject="Your Appointment is Confirmed",
    body="<html>...</html>",
    context={'appointment_id': 'apt-123'}
)

print(f"Notification queued with ID: {notification_id}")

# Check queue status
status = notif_service.get_queue_status()
print(f"Pending emails: {status['pending_count']}")

# Check specific notification
notif_status = notif_service.get_notification_status(notification_id)
print(notif_status)
```

### Example 3: Custom Email

```python
# Send custom email to multiple recipients
message = email_service.prepare_custom_email(
    subject="Important System Announcement",
    body="<html><body>System maintenance scheduled...</body></html>",
    to_recipients=["admin@example.com"],
    cc_recipients=["manager@example.com"],
    is_html=True
)
```

### Example 4: Check Email Permission

```python
# Check if user has Mail.Send scope
user_scopes = g.current_user.scopes
can_send = email_service.check_can_send_emails(user_scopes)

if can_send:
    # Safe to send emails
    pass
else:
    # User did not grant Mail.Send permission
    # Need to re-authenticate with additional scopes
    pass
```

## Scope Requirements

### Required Scopes for Email

```
Mail.Send
├─ Allows sending emails on behalf of user
├─ Presented during OAuth2 login
├─ User must explicitly grant
└─ Stored in access token
```

### Checking Scope

```python
from app.infrastructure.auth import get_current_user

@app.route('/api/email/status')
@require_auth
def email_status():
    user = get_current_user()
    
    email_service = EmailService()
    can_send = email_service.check_can_send_emails(user.scopes)
    
    return jsonify({
        'can_send_email': can_send,
        'granted_scopes': user.scopes
    })
```

## Security Considerations

### 1. Scope Validation
- Always check Mail.Send scope before sending
- Handle gracefully if user did not grant permission
- Re-authenticate with proper scope if needed

### 2. Access Token
- All emails sent on behalf of authenticated user
- Token contains user's identity
- Sent emails appear in user's "Sent Items"
- User can track all emails sent through the application

### 3. Email Validation
- Validate recipient email addresses
- Check subject and body not empty
- Prevent email injection attacks

### 4. Rate Limiting
- Implement rate limiting on email endpoints
- Prevent spam/abuse
- Monitor quota usage

### 5. Audit Logging
- Log all email operations
- Track who sent what email
- Retain for compliance

## Production Considerations

### 1. Message Queue

**Development:** In-memory queue (NotificationQueue)

**Production:** Message broker needed
- Azure Service Bus
- RabbitMQ
- Redis
- AWS SQS

Allows:
- Reliable delivery
- Retry logic
- Horizontal scaling
- Background workers on separate service

### 2. Background Workers

Create scheduled job to:
1. Poll notification queue
2. Dequeue pending notifications
3. Send via Graph API
4. Handle failures and retries
5. Update notification status

```python
# Example (not yet implemented)
def send_pending_emails():
    notif_service = get_notification_service()
    
    while True:
        notification = notif_service.queue.dequeue()
        if not notification:
            break
        
        try:
            # Call Graph API to send
            graph_client.send_mail(notification.get_draft())
            notification.mark_sent()
        except Exception as e:
            notification.mark_failed(str(e))
            # Re-queue for retry
```

### 3. Monitoring

Track:
- Emails queued vs sent
- Success rate
- Average delivery time
- Failed/bounced emails
- Graph API quota usage

### 4. Error Handling

Handle scenarios:
- Invalid email address → mark_bounced()
- Temporary API failure → mark_retrying()
- Quota exceeded → queue for later
- Authentication expired → re-authenticate

## What's NOT Implemented Yet

- ❌ Actual email sending (Graph API /me/sendMail call)
- ❌ Background worker to process queue
- ❌ Email routes/endpoints
- ❌ Message queue (RabbitMQ, Azure Service Bus)
- ❌ Email templates database
- ❌ Calendar integration
- ❌ Bounce handling and address validation
- ❌ Attachments
- ❌ Scheduled email sending

## What IS Implemented

- ✅ Email message validation
- ✅ Email templates (appointment, cancellation, reminder)
- ✅ Notification queue
- ✅ Notification status tracking
- ✅ OAuth2 scope validation
- ✅ Graph API message formatting
- ✅ Email service business logic

## Next Steps

1. **Create Email Routes** - Endpoints for queuing emails
2. **Implement Background Worker** - Process notification queue
3. **Add Message Queue** - Replace in-memory queue
4. **Setup Scheduled Tasks** - Send reminders, cleanup
5. **Add Email Templates** - Database-driven templates
6. **Monitor and Alerts** - Track email delivery
7. **Implement Calendar** - Sync appointments to calendar
8. **Add Bounce Handling** - Track invalid addresses

## Related Files

- `.env.example` - Email configuration variables
- `AUTHENTICATION_CONFIGURATION.md` - OAuth2 scope setup
- `app/infrastructure/auth/azure_oauth2_client.py` - Token exchange
- `app/application/services/email_service.py` - Email logic
- `app/application/services/notification_service.py` - Queue management
- `app/infrastructure/external_services/graph_email_client.py` - Graph API client
