"""
Approvals models — WFM SPOC review, SL Head, Campus Head, COO/CPO
"""
from django.db import models
from django.conf import settings


class WFMReview(models.Model):
    """WFM SPOC department review (Step 4)."""

    class Decision(models.TextChoices):
        APPROVED = 'APPROVED', 'Approved'
        HELD = 'HELD', 'On Hold'
        REJECTED = 'REJECTED', 'Rejected'

    application = models.OneToOneField(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='wfm_review'
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='wfm_reviews'
    )
    demand_verified = models.BooleanField(default=False)
    role_fit_verified = models.BooleanField(default=False)
    timeline_verified = models.BooleanField(default=False)
    capacity_available = models.BooleanField(default=False)
    resume_reviewed = models.BooleanField(default=False)
    review_comments = models.TextField(blank=True)
    decision = models.CharField(
        max_length=10, choices=Decision.choices, null=True, blank=True
    )
    decision_remarks = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'WFM Review'

    def __str__(self):
        return f'WFM Review: {self.application.requisition_id} — {self.decision}'


class ApprovalRecord(models.Model):
    """Individual approval at each level in the hierarchy."""

    class Level(models.TextChoices):
        WFM_SL_HEAD = 'WFM_SL_HEAD', 'WFM Service Line Head'
        CAMPUS_HEAD = 'CAMPUS_HEAD', 'Campus Head'
        COO = 'COO', 'COO (Paid Technical)'
        CPO = 'CPO', 'CPO (Paid Non-Technical)'

    class Decision(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    application = models.ForeignKey(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='approval_records'
    )
    level = models.CharField(max_length=20, choices=Level.choices)
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='approval_decisions'
    )
    decision = models.CharField(
        max_length=10, choices=Decision.choices,
        default=Decision.PENDING
    )
    remarks = models.TextField(blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['application', 'level']
        ordering = ['created_at']
        verbose_name = 'Approval Record'

    def __str__(self):
        return f'{self.application.requisition_id} — {self.get_level_display()} — {self.decision}'
