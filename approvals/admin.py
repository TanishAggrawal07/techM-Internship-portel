from django.contrib import admin
from .models import WFMReview, ApprovalRecord


@admin.register(WFMReview)
class WFMReviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'reviewed_by', 'decision', 'reviewed_at']
    list_filter = ['decision']


@admin.register(ApprovalRecord)
class ApprovalRecordAdmin(admin.ModelAdmin):
    list_display = ['application', 'level', 'approver', 'decision', 'decided_at']
    list_filter = ['level', 'decision']
    search_fields = ['application__requisition_id']
