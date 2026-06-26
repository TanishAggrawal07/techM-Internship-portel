from django.contrib import admin
from .models import CampusQCRecord


@admin.register(CampusQCRecord)
class CampusQCRecordAdmin(admin.ModelAdmin):
    list_display = ['application', 'screened_by', 'result', 'screened_at']
    list_filter = ['result']
    search_fields = ['application__requisition_id']
