"""
Campus QC models — Compliance Screening (Step 7)
"""
from django.db import models
from django.conf import settings


class CampusQCRecord(models.Model):
    """Campus team compliance screening record."""

    class Result(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        CLEARED = 'CLEARED', 'Cleared'
        NOT_CLEARED = 'NOT_CLEARED', 'Not Cleared'

    application = models.OneToOneField(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='campus_qc'
    )
    screened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='qc_screenings'
    )

    # Verification checklist
    resume_verified = models.BooleanField(default=False)
    aadhaar_verified = models.BooleanField(default=False)
    educational_docs_verified = models.BooleanField(default=False)
    noc_verified = models.BooleanField(default=False)
    visa_citizenship_verified = models.BooleanField(default=False)
    eligibility_validated = models.BooleanField(default=False)
    duration_validated = models.BooleanField(default=False)
    compensation_validated = models.BooleanField(default=False)
    policy_compliant = models.BooleanField(default=False)

    # Results
    result = models.CharField(
        max_length=15, choices=Result.choices,
        default=Result.PENDING
    )
    remarks = models.TextField(blank=True)
    screened_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Campus QC Record'

    def __str__(self):
        return f'Campus QC: {self.application.requisition_id} — {self.result}'

    @property
    def checklist_complete(self):
        checks = [
            self.resume_verified, self.educational_docs_verified,
            self.eligibility_validated, self.duration_validated,
            self.compensation_validated, self.policy_compliant,
        ]
        app = self.application
        if app.location_type == 'OFFSHORE':
            checks.append(self.aadhaar_verified)
        if app.location_type == 'ONSHORE':
            checks.append(self.visa_citizenship_verified)
        if app.country and app.country.requires_noc:
            checks.append(self.noc_verified)
        return all(checks)
