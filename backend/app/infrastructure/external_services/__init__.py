"""
External Services Infrastructure Module

Manages all external service integrations:
- Microsoft Graph API (Email, Calendar, User data)
- Azure authentication

Exports the public API for external services.
"""

from .graph_email_client import (
    EmailMessage,
    GraphEmailClient,
    get_graph_email_client
)

__all__ = [
    # Graph API Email
    'EmailMessage',
    'GraphEmailClient',
    'get_graph_email_client'
]
