from .models import Notification, MockEmailLog
import logging

logger = logging.getLogger(__name__)


def send_notification(recipient, title, message, link=''):
    """Create an in-app notification."""
    Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        link=link
    )
    # Automatically send a mock email notification as well!
    if recipient.email:
        send_mock_email(
            recipient_email=recipient.email,
            subject=title,
            body=message
        )


def send_mock_email(recipient_email, subject, body):
    """Simulate sending an email by writing to the database log."""
    MockEmailLog.objects.create(
        recipient_email=recipient_email,
        subject=subject,
        body=body,
        status='SENT'
    )
    logger.info(f"[MOCK EMAIL] Sent to {recipient_email} | Subject: {subject}")

