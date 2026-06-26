"""
Offers models — Offer generation, release, acceptance (Steps 8–9)
"""
from django.db import models
from django.conf import settings


class OfferLetter(models.Model):
    """Internship offer letter."""

    class OfferStatus(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        GENERATED = 'GENERATED', 'Generated'
        RELEASED = 'RELEASED', 'Released'
        ACCEPTED = 'ACCEPTED', 'Accepted'
        DECLINED = 'DECLINED', 'Declined'
        EXPIRED = 'EXPIRED', 'Expired'

    application = models.OneToOneField(
        'candidates.CandidateApplication',
        on_delete=models.CASCADE,
        related_name='offer_letter'
    )
    offer_number = models.CharField(max_length=30, unique=True)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='generated_offers'
    )
    offer_date = models.DateField(null=True, blank=True)
    joining_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    reporting_location = models.CharField(max_length=200, blank=True)
    stipend_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stipend_currency = models.CharField(max_length=5, default='INR')
    terms_and_conditions = models.TextField(blank=True)
    status = models.CharField(
        max_length=10, choices=OfferStatus.choices,
        default=OfferStatus.DRAFT
    )
    offer_file = models.FileField(upload_to='offer_letters/%Y/%m/', blank=True, null=True)
    released_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    declined_at = models.DateTimeField(null=True, blank=True)
    acceptance_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Offer Letter'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.offer_number} — {self.application.full_name} ({self.status})'

    def save(self, *args, **kwargs):
        if not self.offer_number:
            self.offer_number = self._generate_offer_number()
        super().save(*args, **kwargs)

    def _generate_offer_number(self):
        from datetime import date
        today = date.today()
        last = OfferLetter.objects.filter(
            offer_number__startswith=f'TM-OL-{today.year}{today.month:02d}'
        ).count() + 1
        return f'TM-OL-{today.year}{today.month:02d}{last:04d}'
