# Email and Notification Services - File Reference

## Quick Overview

Two-layer email system:
- **Infrastructure Layer:** GraphEmailClient (handles Graph API)
- **Application Layer:** EmailService + NotificationService (business logic)

Together they provide complete email infrastructure without actually sending emails yet.

---

## File 1: `graph_email_client.py` - Graph API Email Operations

**Location:** `backend/app/infrastructure/external_services/graph_email_client.py`  
**Size:** ~400 lines  
**Purpose:** Low-level Microsoft Graph API email operations

### Key Classes

#### `EmailMessage`
Represents a single email in Graph API format.

**Constructor:**
```python
EmailMessage(
    subject: str,           # Email subject
    body: str,             # Email body (HTML or text)
    to_recipients: List[str],
    cc_recipients: Optional[List[str]] = None,
    bcc_recipients: Optional[List[str]] = None,
    is_html: bool = True   # ContentType: HTML or text
)
```

**Validation:**
- Subject cannot be empty
- Body cannot be empty
- At least one To recipient
- Valid email format for all recipients

**Methods:**
- `to_graph_api_format()` → Returns dict with Graph API message structure
- `_validate()` → Validates message (called on init)

**Graph API Format Example:**
```json
{
  "message": {
    "subject": "Appointment Confirmation",
    "body": {
      "contentType": "HTML",
      "content": "<html>..."
    },
    "toRecipients": [
      {"emailAddress": {"address": "patient@example.com"}}
    ],
    "ccRecipients": [],
    "bccRecipients": []
  },
  "saveToSentItems": true
}
```

---

#### `GraphEmailClient`
Client for Graph API email operations.

**Constructor:**
```python
GraphEmailClient()
# Loads configuration from environment variables
```

**Configuration (Environment):**
```
GRAPH_API_ENDPOINT=https://graph.microsoft.com/v1.0
GRAPH_API_TIMEOUT=30                    # seconds
NOTIFICATION_EMAIL=noreply@example.com  # Default sender
```

**Key Methods:**

**`prepare_email()`**
```python
prepare_email(
    subject: str,
    body: str,
    to_recipients: List[str],
    cc_recipients: Optional[List[str]] = None,
    bcc_recipients: Optional[List[str]] = None,
    is_html: bool = True
) → EmailMessage
```
- Generic email preparation
- Returns EmailMessage object (not sent)
- Raises ValidationException if validation fails

**`prepare_appointment_notification()`**
```python
prepare_appointment_notification(
    recipient_email: str,
    appointment_date: str,      # YYYY-MM-DD
    appointment_time: str,      # HH:MM AM/PM
    provider_name: str,
    appointment_id: str
) → EmailMessage
```
- Generates formatted appointment confirmation
- HTML template with styling
- Includes appointment details
- Returns EmailMessage (not sent)

**`prepare_cancellation_notification()`**
```python
prepare_cancellation_notification(
    recipient_email: str,
    appointment_date: str,
    provider_name: str,
    appointment_id: str,
    reason: Optional[str] = None
) → EmailMessage
```
- Generates cancellation notice
- Optionally includes cancellation reason
- Suggests rebooking
- Returns EmailMessage (not sent)

**`prepare_reminder_notification()`**
```python
prepare_reminder_notification(
    recipient_email: str,
    appointment_date: str,
    appointment_time: str,
    provider_name: str,
    appointment_id: str,
    hours_until: int = 24
) → EmailMessage
```
- Generates appointment reminder
- "X hours until appointment" messaging
- Request to arrive early
- Returns EmailMessage (not sent)

**`get_message_draft_format()`**
```python
get_message_draft_format(message: EmailMessage) → Dict[str, Any]
```
- Returns message in Graph API JSON format
- Useful for preview/validation
- Does not send

**`validate_user_has_mail_scope()`**
```python
validate_user_has_mail_scope(scopes: List[str]) → bool
```
- Checks if user has Mail.Send scope
- Returns True if scope present
- Logs warning if missing

### Usage Example

```python
from app.infrastructure.external_services import get_graph_email_client

client = get_graph_email_client()

# Prepare appointment confirmation
message = client.prepare_appointment_notification(
    recipient_email="patient@example.com",
    appointment_date="2026-07-15",
    appointment_time="2:30 PM",
    provider_name="Dr. Smith",
    appointment_id="apt-123"
)

# Inspect message format
draft = client.get_message_draft_format(message)
print(draft)

# Check user permission
can_send = client.validate_user_has_mail_scope(user.scopes)
```

---

## File 2: `email_service.py` - Email Business Logic

**Location:** `backend/app/application/services/email_service.py`  
**Size:** ~300 lines  
**Purpose:** Business logic for email operations

### Key Classes

#### `AppointmentEmailData`
Data structure for appointment notifications.

**Constructor:**
```python
AppointmentEmailData(
    appointment_id: str,
    appointment_date: str,      # YYYY-MM-DD
    appointment_time: str,      # HH:MM AM/PM
    provider_name: str,
    patient_email: str
)
```

**Attributes:**
- All appointment details for email generation
- Passed to email templates
- Validated by EmailMessage class

---

#### `EmailService`
High-level email service for business logic.

**Constructor:**
```python
EmailService()
# Initializes GraphEmailClient internally
```

**Key Methods:**

**`prepare_appointment_confirmation()`**
```python
prepare_appointment_confirmation(data: AppointmentEmailData) → EmailMessage
```
- Validates appointment data
- Delegates to GraphEmailClient
- Returns EmailMessage (not sent)
- Raises ValidationException if invalid
- Raises ExternalServiceException on error
- Logs all operations

**`prepare_appointment_cancellation()`**
```python
prepare_appointment_cancellation(
    data: AppointmentEmailData,
    reason: Optional[str] = None
) → EmailMessage
```
- Prepares cancellation email
- Optional cancellation reason included
- Returns EmailMessage (not sent)

**`prepare_appointment_reminder()`**
```python
prepare_appointment_reminder(
    data: AppointmentEmailData,
    hours_until: int = 24
) → EmailMessage
```
- Prepares reminder email
- Customize messaging based on hours until appointment
- Returns EmailMessage (not sent)

**`prepare_custom_email()`**
```python
prepare_custom_email(
    subject: str,
    body: str,
    to_recipients: List[str],
    cc_recipients: Optional[List[str]] = None,
    bcc_recipients: Optional[List[str]] = None,
    is_html: bool = True
) → EmailMessage
```
- Generic email creation
- Any recipient, subject, body
- Returns EmailMessage (not sent)

**`check_can_send_emails()`**
```python
check_can_send_emails(user_scopes: List[str]) → bool
```
- Checks user has Mail.Send scope
- Use before attempting send
- Returns True if scopes included

**`get_email_draft()`**
```python
get_email_draft(message: EmailMessage) → Dict[str, Any]
```
- Returns email in Graph API format
- Preview before sending
- Returns JSON structure for /me/sendMail endpoint

### Usage Example

```python
from app.application.services import (
    EmailService,
    AppointmentEmailData
)

service = EmailService()

# Create appointment data
email_data = AppointmentEmailData(
    appointment_id="apt-123",
    appointment_date="2026-07-15",
    appointment_time="2:30 PM",
    provider_name="Dr. Smith",
    patient_email="patient@example.com"
)

# Prepare confirmation email
message = service.prepare_appointment_confirmation(email_data)

# Optionally preview
draft = service.get_email_draft(message)

# Check if can send
if service.check_can_send_emails(current_user.scopes):
    print("Ready to send emails")
```

---

## File 3: `notification_service.py` - Notification Queue & Management

**Location:** `backend/app/application/services/notification_service.py`  
**Size:** ~350 lines  
**Purpose:** Queue management and notification lifecycle tracking

### Key Classes

#### `NotificationType` (Enum)
Email notification types.

**Values:**
- `APPOINTMENT_CONFIRMATION` - New appointment created
- `APPOINTMENT_CANCELLATION` - Appointment cancelled
- `APPOINTMENT_REMINDER` - Reminder before appointment
- `APPOINTMENT_RESCHEDULED` - Appointment changed
- `CUSTOM` - Custom/generic email

---

#### `NotificationStatus` (Enum)
Email delivery status.

**Values:**
- `PENDING` - Created, not yet processed
- `QUEUED` - In queue, ready to send
- `SENT` - Successfully delivered
- `FAILED` - Send attempt failed
- `RETRYING` - Retrying after failure
- `BOUNCED` - Invalid recipient address

---

#### `EmailNotification`
Represents a queued email with delivery tracking.

**Constructor:**
```python
EmailNotification(
    notification_id: str,           # UUID
    notification_type: NotificationType,
    recipient_email: str,
    subject: str,
    body: str,                      # HTML content
    scheduled_time: Optional[datetime] = None,
    context: Optional[Dict[str, Any]] = None
)
```

**Attributes:**
- notification_id: UUID from NotificationService.create_and_queue_notification()
- notification_type: Type of notification
- recipient_email: Recipient address
- subject: Email subject
- body: HTML email body
- scheduled_time: When to send (None = immediately)
- context: Application-specific data (appointment_id, etc.)
- status: Current delivery status
- created_at: Timestamp
- sent_at: When successfully sent (None if not sent)
- attempt_count: Number of retry attempts
- last_error: Error message if failed

**Methods:**

- `mark_queued()` → Set status to QUEUED
- `mark_sent()` → Set status to SENT, set sent_at timestamp
- `mark_failed(error)` → Set status to FAILED, store error message
- `mark_retrying()` → Set status to RETRYING, increment attempt_count
- `mark_bounced(error)` → Set status to BOUNCED (invalid recipient)
- `to_dict()` → Convert to dictionary representation

---

#### `NotificationQueue`
In-memory queue for notification storage and retrieval.

**Architecture:**
```
Internal:
├─ _notifications: Dict[str, EmailNotification]  # All notifications
└─ _pending_queue: List[str]                     # Pending IDs in order
```

**Note:** Development only. Production should use message queue (RabbitMQ, Azure Service Bus).

**Methods:**

**`enqueue()`**
```python
enqueue(notification: EmailNotification) → None
```
- Add notification to queue
- Stores in _notifications dict
- Adds ID to _pending_queue
- Sets status to QUEUED

**`dequeue()`**
```python
dequeue() → Optional[EmailNotification]
```
- Get next notification from queue
- Removes from _pending_queue
- Returns EmailNotification or None if empty
- FIFO order

**`get_pending_count()`**
```python
get_pending_count() → int
```
- Number of notifications waiting to send
- Does not include sent/failed

**`get_notification()`**
```python
get_notification(notification_id: str) → Optional[EmailNotification]
```
- Retrieve notification by ID
- Works for any status
- Returns notification or None

**`get_pending_notifications()`**
```python
get_pending_notifications() → List[EmailNotification]
```
- Get all pending notifications
- Excludes sent/failed
- For bulk operations

**`clear_old_notifications()`**
```python
clear_old_notifications(keep_days: int = 30) → int
```
- Delete notifications older than N days
- Only removes sent/failed/bounced
- Keeps pending for retry
- Returns count deleted

---

#### `NotificationService`
High-level notification management service.

**Constructor:**
```python
NotificationService()
# Creates internal NotificationQueue
```

**Key Methods:**

**`create_and_queue_notification()`**
```python
create_and_queue_notification(
    notification_type: NotificationType,
    recipient_email: str,
    subject: str,
    body: str,
    scheduled_time: Optional[datetime] = None,
    context: Optional[Dict[str, Any]] = None
) → str
```
- Create EmailNotification with UUID
- Add to internal queue
- Set status to QUEUED
- Returns notification_id
- Does NOT send email

**`get_queue_status()`**
```python
get_queue_status() → Dict[str, Any]
```
- Returns: `{'pending_count': int, 'total_notifications': int}`
- Use for monitoring

**`get_notification_status()`**
```python
get_notification_status(notification_id: str) → Optional[Dict[str, Any]]
```
- Get notification as dictionary
- Returns None if not found
- Includes all notification fields

### Usage Example

```python
from app.application.services import (
    NotificationService,
    NotificationType
)

service = NotificationService()

# Queue a notification
notification_id = service.create_and_queue_notification(
    notification_type=NotificationType.APPOINTMENT_CONFIRMATION,
    recipient_email="patient@example.com",
    subject="Appointment Confirmed",
    body="<html>Your appointment is confirmed...</html>",
    context={
        'appointment_id': 'apt-123',
        'appointment_date': '2026-07-15'
    }
)

print(f"Queued: {notification_id}")

# Check queue
status = service.get_queue_status()
print(f"Pending: {status['pending_count']}")

# Get specific notification
notif = service.get_notification_status(notification_id)
print(notif)
```

---

## Integration Flow Diagram

```
APPLICATION CODE
    ↓
    ├→ EmailService.prepare_appointment_confirmation()
    │   ├→ Validates AppointmentEmailData
    │   ├→ Calls GraphEmailClient.prepare_appointment_notification()
    │   └→ Returns EmailMessage
    │
    └→ NotificationService.create_and_queue_notification()
        ├→ Creates EmailNotification
        ├→ Assigns UUID (notification_id)
        ├→ Adds to NotificationQueue
        └→ Returns notification_id

IN-MEMORY QUEUE (Development)
    notif_id1 → EmailNotification (PENDING)
    notif_id2 → EmailNotification (QUEUED)
    notif_id3 → EmailNotification (SENT)

FUTURE: BACKGROUND WORKER (Not Yet Implemented)
    Dequeue → Call Graph API → Update Status
```

---

## Configuration Required

```env
# Graph API
GRAPH_API_ENDPOINT=https://graph.microsoft.com/v1.0
GRAPH_API_TIMEOUT=30

# Email
NOTIFICATION_EMAIL=noreply@example.com
```

---

## Current Status

**✅ Implemented:**
- Email message validation and formatting
- Three email templates (confirmation, cancellation, reminder)
- Notification queue and status tracking
- OAuth2 scope validation
- Graph API message formatting

**❌ NOT Yet Implemented:**
- Actual email sending (Graph API call)
- Background worker
- Message queue (RabbitMQ, Azure Service Bus)
- Email routes/endpoints
- Scheduled sending
- Attachment support

---

## Next Steps

1. Create auth routes to verify OAuth2 setup
2. Create email routes for queuing notifications
3. Implement background worker to send queued mails
4. Add message queue for production
5. Add monitoring and alerts
6. Implement calendar integration
