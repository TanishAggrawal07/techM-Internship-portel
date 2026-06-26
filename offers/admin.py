from django.contrib import admin
from .models import OfferLetter


@admin.register(OfferLetter)
class OfferLetterAdmin(admin.ModelAdmin):
    list_display = ['offer_number', 'application', 'status', 'offer_date', 'released_at']
    list_filter = ['status']
    search_fields = ['offer_number', 'application__requisition_id']
