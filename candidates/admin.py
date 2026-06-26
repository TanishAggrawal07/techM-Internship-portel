from django.contrib import admin
from .models import CandidateApplication, ApplicationDocument, ApplicationStatusLog, Country, ApplicationWindow


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'region', 'paid_allowed', 'unpaid_allowed', 'requires_visa', 'is_active']
    list_filter = ['region', 'paid_allowed', 'unpaid_allowed', 'is_active']
    search_fields = ['name', 'code']


@admin.register(ApplicationWindow)
class ApplicationWindowAdmin(admin.ModelAdmin):
    list_display = ['window_type', 'year', 'start_date', 'end_date', 'is_active']
    list_filter = ['window_type', 'year', 'is_active']


class DocumentInline(admin.TabularInline):
    model = ApplicationDocument
    extra = 0
    readonly_fields = ['uploaded_at', 'uploaded_by']


class StatusLogInline(admin.TabularInline):
    model = ApplicationStatusLog
    extra = 0
    readonly_fields = ['from_status', 'to_status', 'changed_by', 'changed_at', 'remarks']
    can_delete = False


@admin.register(CandidateApplication)
class CandidateApplicationAdmin(admin.ModelAdmin):
    list_display = [
        'requisition_id', 'full_name', 'internship_type',
        'internship_model', 'status', 'submitted_at', 'assigned_wfm_spoc'
    ]
    list_filter = ['status', 'internship_type', 'internship_model', 'location_type']
    search_fields = ['requisition_id', 'first_name', 'last_name', 'email']
    readonly_fields = ['requisition_id', 'submitted_at', 'created_at', 'updated_at']
    inlines = [DocumentInline, StatusLogInline]

    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Candidate'
