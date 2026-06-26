"""
Onboarding models — GID creation, asset allocation, induction (Step 10)
"""
from django.db import models
from django.conf import settings


class OnboardingRecord(models.Model):
    """Complete onboarding checklist for an intern."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        COMPLETED = 'COMPLETED', 'Completed'

    application = models.OneToOneField(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='onboarding'
    )

    # HRAS Tasks
    docs_verified = models.BooleanField(default=False)
    gid_requested = models.BooleanField(default=False)
    gid_created = models.BooleanField(default=False)
    gid_value = models.CharField(max_length=50, blank=True)

    # Manager/Mentor
    manager_allocated = models.BooleanField(default=False)
    mentor_allocated = models.BooleanField(default=False)
    project_assigned = models.BooleanField(default=False)
    project_name = models.CharField(max_length=200, blank=True)

    # HUB/TIM
    asset_allocated = models.BooleanField(default=False)
    asset_details = models.TextField(blank=True)
    access_provisioned = models.BooleanField(default=False)
    induction_completed = models.BooleanField(default=False)
    induction_date = models.DateField(null=True, blank=True)
    duration_validated = models.BooleanField(default=False)

    # Ownership
    hras_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='onboarding_hras'
    )
    hub_tim_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='onboarding_hub_tim'
    )

    status = models.CharField(
        max_length=15, choices=Status.choices,
        default=Status.PENDING
    )
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Onboarding Record'

    def __str__(self):
        return f'Onboarding: {self.application.requisition_id} — {self.status}'

    @property
    def is_complete(self):
        return all([
            self.docs_verified, self.gid_created, self.manager_allocated,
            self.mentor_allocated, self.project_assigned, self.asset_allocated,
            self.access_provisioned, self.induction_completed, self.duration_validated
        ])
