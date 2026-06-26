"""
Notifications model
"""
from django.db import models
from django.conf import settings


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=500, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.recipient.username}: {self.title}'


class MockEmailLog(models.Model):
    """Logs simulated email notifications for audit and dashboard simulation."""
    recipient_email = models.CharField(max_length=255)
    subject = models.CharField(max_length=255)
    body = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default='SENT')

    class Meta:
        ordering = ['-sent_at']
        verbose_name = 'Mock Email Log'
        verbose_name_plural = 'Mock Email Logs'

    def __str__(self):
        return f'Mock Email to {self.recipient_email}: {self.subject}'
