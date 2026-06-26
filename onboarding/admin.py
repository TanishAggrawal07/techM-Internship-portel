from django.contrib import admin
from .models import OnboardingRecord


@admin.register(OnboardingRecord)
class OnboardingRecordAdmin(admin.ModelAdmin):
    list_display = ['application', 'gid_value', 'status', 'induction_completed', 'updated_at']
    list_filter = ['status', 'gid_created', 'induction_completed']
    search_fields = ['application__requisition_id', 'gid_value']
