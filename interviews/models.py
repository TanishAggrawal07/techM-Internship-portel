"""
Interviews models — SME Evaluation (Step 6)
"""
from django.db import models
from django.conf import settings


class Interview(models.Model):
    """SME Interview scheduling and result."""

    class Result(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SELECTED = 'SELECTED', 'Selected'
        NOT_SELECTED = 'NOT_SELECTED', 'Not Selected'

    application = models.OneToOneField(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='interview'
    )
    scheduled_date = models.DateTimeField(null=True, blank=True)
    scheduled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='scheduled_interviews'
    )
    interview_mode = models.CharField(max_length=20, choices=[
        ('VIDEO', 'Video Call'),
        ('IN_PERSON', 'In Person'),
        ('PHONE', 'Phone'),
    ], default='VIDEO')
    meeting_link = models.URLField(blank=True)
    meeting_location = models.CharField(max_length=200, blank=True)

    # Panel
    panel_members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True, related_name='interview_panels'
    )

    result = models.CharField(
        max_length=15, choices=Result.choices,
        default=Result.PENDING
    )

    # Assessment scores
    technical_score = models.IntegerField(null=True, blank=True, help_text='0–10')
    functional_score = models.IntegerField(null=True, blank=True, help_text='0–10')
    problem_solving_score = models.IntegerField(null=True, blank=True, help_text='0–10')
    learning_score = models.IntegerField(null=True, blank=True, help_text='0–10')
    communication_score = models.IntegerField(null=True, blank=True, help_text='0–10')
    professionalism_score = models.IntegerField(null=True, blank=True, help_text='0–10')
    overall_feedback = models.TextField(blank=True)
    conducted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='conducted_interviews'
    )
    conducted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Interview'

    def __str__(self):
        return f'Interview: {self.application.requisition_id} — {self.result}'

    @property
    def average_score(self):
        scores = [
            self.technical_score, self.functional_score,
            self.problem_solving_score, self.learning_score,
            self.communication_score, self.professionalism_score
        ]
        valid = [s for s in scores if s is not None]
        return round(sum(valid) / len(valid), 1) if valid else None
