from django.contrib import admin
from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'scheduled_date', 'result', 'average_score', 'conducted_by']
    list_filter = ['result', 'interview_mode']
    search_fields = ['application__requisition_id']
