"""
Feedback models — 30-day review, performance, exit (Steps 11–12)
"""
from django.db import models
from django.conf import settings


class PerformanceReview(models.Model):
    """30-day mandatory performance feedback (Step 11)."""

    class Rating(models.IntegerChoices):
        POOR = 1, 'Poor'
        BELOW_AVERAGE = 2, 'Below Average'
        AVERAGE = 3, 'Average'
        GOOD = 4, 'Good'
        EXCELLENT = 5, 'Excellent'

    class Recommendation(models.TextChoices):
        HIRE = 'HIRE', 'Recommend for Hire'
        EXTEND = 'EXTEND', 'Extend Internship'
        COMPLETE = 'COMPLETE', 'Complete as Planned'
        DISCONTINUE = 'DISCONTINUE', 'Recommend Discontinue'

    application = models.ForeignKey(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='performance_reviews'
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='conducted_reviews'
    )
    review_period = models.CharField(max_length=50, help_text='e.g. "30-Day", "Mid-Term", "Final"')

    # Performance dimensions
    performance_rating = models.IntegerField(choices=Rating.choices, null=True, blank=True)
    learning_progress_rating = models.IntegerField(choices=Rating.choices, null=True, blank=True)
    utilization_rating = models.IntegerField(choices=Rating.choices, null=True, blank=True)
    engagement_rating = models.IntegerField(choices=Rating.choices, null=True, blank=True)
    professional_behaviour_rating = models.IntegerField(choices=Rating.choices, null=True, blank=True)

    overall_rating = models.IntegerField(choices=Rating.choices, null=True, blank=True)
    learning_path_assigned = models.CharField(max_length=200, blank=True)
    project_assignment = models.CharField(max_length=200, blank=True)
    assessment_type = models.CharField(max_length=100, blank=True)
    employment_recommendation = models.CharField(
        max_length=15, choices=Recommendation.choices, blank=True
    )
    additional_remarks = models.TextField(blank=True)

    reviewed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-reviewed_at']
        verbose_name = 'Performance Review'

    def __str__(self):
        return f'{self.application.requisition_id} — {self.review_period} Review'


class InternshipExit(models.Model):
    """Internship completion and exit (Step 12)."""

    class ExitReason(models.TextChoices):
        COMPLETED = 'COMPLETED', 'Successfully Completed'
        EARLY_CANDIDATE = 'EARLY_CANDIDATE', 'Early Exit — Candidate'
        EARLY_BUSINESS = 'EARLY_BUSINESS', 'Early Exit — Business'
        DISCONTINUED = 'DISCONTINUED', 'Discontinued'

    application = models.OneToOneField(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='exit_record'
    )
    exit_date = models.DateField()
    exit_reason = models.CharField(max_length=20, choices=ExitReason.choices)
    final_evaluation_done = models.BooleanField(default=False)
    assets_returned = models.BooleanField(default=False)
    access_revoked = models.BooleanField(default=False)
    certificate_issued = models.BooleanField(default=False)
    certificate_file = models.FileField(upload_to='certificates/%Y/', blank=True, null=True)
    exit_remarks = models.TextField(blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='processed_exits'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Internship Exit'

    def __str__(self):
        return f'Exit: {self.application.requisition_id} — {self.exit_reason}'
