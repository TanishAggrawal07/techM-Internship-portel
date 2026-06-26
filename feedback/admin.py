from django.contrib import admin
from .models import PerformanceReview, InternshipExit


@admin.register(PerformanceReview)
class PerformanceReviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'review_period', 'overall_rating', 'employment_recommendation', 'reviewed_at']
    list_filter = ['review_period', 'employment_recommendation', 'overall_rating']
    search_fields = ['application__requisition_id']


@admin.register(InternshipExit)
class InternshipExitAdmin(admin.ModelAdmin):
    list_display = ['application', 'exit_date', 'exit_reason', 'certificate_issued', 'processed_by']
    list_filter = ['exit_reason', 'certificate_issued']
    search_fields = ['application__requisition_id']
