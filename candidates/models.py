"""
Candidates models — CAF, Compliance, Application Requisition
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class Country(models.Model):
    """Country master with internship compliance rules."""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=3, unique=True)
    region = models.CharField(max_length=50, choices=[
        ('APAC', 'Asia Pacific'),
        ('EMEA', 'Europe, Middle East & Africa'),
        ('AMERICAS', 'Americas'),
        ('INDIA', 'India'),
    ])
    paid_allowed = models.BooleanField(default=True)
    unpaid_allowed = models.BooleanField(default=True)
    requires_visa = models.BooleanField(default=False)
    requires_noc = models.BooleanField(default=True)
    compliance_notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = 'Countries'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'

    def get_internship_model(self):
        if self.paid_allowed and self.unpaid_allowed:
            return 'BOTH'
        elif self.paid_allowed:
            return 'PAID_ONLY'
        return 'UNPAID_ONLY'


class ApplicationWindow(models.Model):
    """Defines when applications can be submitted."""
    class WindowType(models.TextChoices):
        APRIL = 'APRIL', 'April Window'
        OCTOBER = 'OCTOBER', 'October Window'

    window_type = models.CharField(max_length=10, choices=WindowType.choices)
    year = models.IntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['window_type', 'year']
        ordering = ['-year', 'window_type']

    def __str__(self):
        return f'{self.get_window_type_display()} {self.year}'

    def is_open(self):
        today = timezone.now().date()
        return self.start_date <= today <= self.end_date and self.is_active

    @classmethod
    def get_current_window(cls):
        today = timezone.now().date()
        return cls.objects.filter(
            start_date__lte=today,
            end_date__gte=today,
            is_active=True
        ).first()


class CandidateApplication(models.Model):
    """
    Core application model — tracks the full SOP lifecycle.
    Every status change is logged in ApplicationStatusLog.
    """

    class InternshipType(models.TextChoices):
        TECHNICAL = 'TECHNICAL', 'Technical'
        NON_TECHNICAL = 'NON_TECHNICAL', 'Non-Technical'

    class InternshipModel(models.TextChoices):
        PAID = 'PAID', 'Paid'
        UNPAID = 'UNPAID', 'Unpaid'

    class LocationType(models.TextChoices):
        ONSHORE = 'ONSHORE', 'Onshore (India)'
        OFFSHORE = 'OFFSHORE', 'Offshore (International)'

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        SUBMITTED = 'SUBMITTED', 'Submitted'
        COMPLIANCE_PENDING = 'COMPLIANCE_PENDING', 'Compliance Pending'
        COMPLIANCE_VALIDATED = 'COMPLIANCE_VALIDATED', 'Compliance Validated'
        ROUTED = 'ROUTED', 'Routed to WFM SPOC'
        WFM_REVIEW = 'WFM_REVIEW', 'Under WFM Review'
        WFM_APPROVED = 'WFM_APPROVED', 'WFM Approved'
        WFM_HELD = 'WFM_HELD', 'On Hold'
        WFM_REJECTED = 'WFM_REJECTED', 'WFM Rejected'
        SL_HEAD_APPROVED = 'SL_HEAD_APPROVED', 'SL Head Approved'
        SL_HEAD_REJECTED = 'SL_HEAD_REJECTED', 'SL Head Rejected'
        CAMPUS_HEAD_APPROVED = 'CAMPUS_HEAD_APPROVED', 'Campus Head Approved'
        CAMPUS_HEAD_REJECTED = 'CAMPUS_HEAD_REJECTED', 'Campus Head Rejected'
        COO_APPROVED = 'COO_APPROVED', 'COO Approved'
        COO_REJECTED = 'COO_REJECTED', 'COO Rejected'
        CPO_APPROVED = 'CPO_APPROVED', 'CPO Approved'
        CPO_REJECTED = 'CPO_REJECTED', 'CPO Rejected'
        FULLY_APPROVED = 'FULLY_APPROVED', 'Fully Approved'
        INTERVIEW_SCHEDULED = 'INTERVIEW_SCHEDULED', 'Interview Scheduled'
        INTERVIEW_SELECTED = 'INTERVIEW_SELECTED', 'Interview Selected'
        INTERVIEW_REJECTED = 'INTERVIEW_REJECTED', 'Interview Not Selected'
        QC_PENDING = 'QC_PENDING', 'Campus QC Pending'
        QC_CLEARED = 'QC_CLEARED', 'Campus QC Cleared'
        QC_FAILED = 'QC_FAILED', 'Campus QC Failed'
        OFFER_GENERATED = 'OFFER_GENERATED', 'Offer Generated'
        OFFER_RELEASED = 'OFFER_RELEASED', 'Offer Released'
        OFFER_ACCEPTED = 'OFFER_ACCEPTED', 'Offer Accepted'
        OFFER_DECLINED = 'OFFER_DECLINED', 'Offer Declined'
        ONBOARDING = 'ONBOARDING', 'Onboarding in Progress'
        ACTIVE = 'ACTIVE', 'Active Intern'
        COMPLETED = 'COMPLETED', 'Internship Completed'
        CLOSED = 'CLOSED', 'Closed'
        WITHDRAWN = 'WITHDRAWN', 'Withdrawn'

    # ---- Core identifiers ----
    requisition_id = models.CharField(max_length=20, unique=True, editable=False)
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name='applications'
    )
    application_window = models.ForeignKey(
        ApplicationWindow, on_delete=models.PROTECT,
        null=True, blank=True
    )

    # ---- Internship Classification ----
    internship_type = models.CharField(max_length=20, choices=InternshipType.choices)
    internship_model = models.CharField(
        max_length=10, choices=InternshipModel.choices,
        default=InternshipModel.UNPAID
    )
    location_type = models.CharField(max_length=10, choices=LocationType.choices)

    # ---- Personal Details ----
    title = models.CharField(max_length=10, choices=[
        ('Mr.', 'Mr.'), ('Mrs.', 'Mrs.'), ('Ms.', 'Ms.'), ('Dr.', 'Dr.')
    ])
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    date_of_birth = models.DateField()
    birth_location = models.CharField(max_length=100, blank=True)
    birth_country = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pin_code = models.CharField(max_length=10, blank=True)

    # ---- Academic Details ----
    education_pursuing = models.CharField(max_length=200)
    college_name = models.CharField(max_length=200)
    college_location = models.CharField(max_length=100)
    current_academic_status = models.CharField(max_length=20, choices=[
        ('ONGOING', 'Ongoing'), ('COMPLETED', 'Completed')
    ])
    academic_year_of_passing = models.CharField(max_length=10)
    specialization = models.CharField(max_length=200, blank=True)

    # ---- Internship Preferences ----
    preferred_location = models.CharField(max_length=200, blank=True)
    internship_duration_weeks = models.IntegerField(
        null=True, blank=True,
        help_text='Duration in weeks (4–26 weeks)'
    )
    about = models.TextField(blank=True, help_text='Candidate profile/about (1500–2000 chars)')
    skills = models.TextField(blank=True, help_text='Comma-separated skills')

    # ---- Compliance ----
    region = models.CharField(max_length=50, blank=True)
    country = models.ForeignKey(
        Country, on_delete=models.PROTECT, null=True, blank=True
    )
    visa_status = models.CharField(max_length=100, blank=True)
    compliance_flag = models.CharField(max_length=20, blank=True)
    compliance_validated = models.BooleanField(default=False)
    compliance_notes = models.TextField(blank=True)

    # ---- Relative Details (Optional) ----
    relative_emp_id = models.CharField(max_length=20, blank=True)
    relative_name = models.CharField(max_length=100, blank=True)
    relative_designation = models.CharField(max_length=100, blank=True)
    relative_location = models.CharField(max_length=100, blank=True)

    # ---- Workflow Assignments ----
    assigned_wfm_spoc = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='assigned_applications'
    )
    reporting_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='managed_interns'
    )
    mentor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='mentored_interns'
    )

    # ---- Status & Timestamps ----
    status = models.CharField(
        max_length=30, choices=Status.choices,
        default=Status.DRAFT, db_index=True
    )
    submitted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ---- GID ----
    gid = models.CharField(max_length=50, blank=True, null=True, unique=True)
    onboarding_date = models.DateField(null=True, blank=True)
    completion_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Candidate Application'
        verbose_name_plural = 'Candidate Applications'

    def __str__(self):
        return f'{self.requisition_id} - {self.first_name} {self.last_name}'

    def save(self, *args, **kwargs):
        if not self.requisition_id:
            self.requisition_id = self._generate_requisition_id()
        super().save(*args, **kwargs)

    def _generate_requisition_id(self):
        from datetime import date
        today = date.today()
        prefix = 'TM'
        type_code = 'T' if self.internship_type == self.InternshipType.TECHNICAL else 'N'
        year_code = str(today.year)[2:]
        month_code = f'{today.month:02d}'
        # Get next sequence
        last = CandidateApplication.objects.filter(
            requisition_id__startswith=f'{prefix}{type_code}{year_code}{month_code}'
        ).count() + 1
        return f'{prefix}{type_code}{year_code}{month_code}{last:04d}'

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    @property
    def duration_months(self):
        return round(self.internship_duration_weeks / 4.33, 1)

    def get_status_badge_class(self):
        badge_map = {
            'DRAFT': 'secondary',
            'SUBMITTED': 'info',
            'WFM_REVIEW': 'primary',
            'WFM_APPROVED': 'success',
            'WFM_HELD': 'warning',
            'WFM_REJECTED': 'danger',
            'FULLY_APPROVED': 'success',
            'INTERVIEW_SELECTED': 'success',
            'INTERVIEW_REJECTED': 'danger',
            'QC_CLEARED': 'success',
            'QC_FAILED': 'danger',
            'OFFER_ACCEPTED': 'success',
            'OFFER_DECLINED': 'danger',
            'ACTIVE': 'success',
            'COMPLETED': 'dark',
        }
        return badge_map.get(self.status, 'secondary')

    def is_paid_internship(self):
        return self.internship_model == self.InternshipModel.PAID

    def requires_coo_approval(self):
        return (self.is_paid_internship() and
                self.internship_type == self.InternshipType.TECHNICAL)

    def requires_cpo_approval(self):
        return (self.is_paid_internship() and
                self.internship_type == self.InternshipType.NON_TECHNICAL)


class ApplicationDocument(models.Model):
    """Documents uploaded against an application."""

    class DocType(models.TextChoices):
        RESUME = 'RESUME', 'Resume'
        AADHAAR = 'AADHAAR', 'Aadhaar Card'
        VISA = 'VISA', 'Visa / Citizenship'
        NOC = 'NOC', 'NOC from College'
        MARKSHEET_10 = 'MARKSHEET_10', '10th Marksheet'
        MARKSHEET_12 = 'MARKSHEET_12', '12th Marksheet'
        GRADUATION = 'GRADUATION', 'Graduation Certificate'
        PG = 'PG', 'Post-Graduation Certificate'
        OTHER = 'OTHER', 'Other'

    application = models.ForeignKey(
        CandidateApplication, on_delete=models.CASCADE,
        related_name='documents'
    )
    doc_type = models.CharField(max_length=20, choices=DocType.choices)
    file = models.FileField(upload_to='application_docs/%Y/%m/')
    original_filename = models.CharField(max_length=255)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='verified_docs'
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ['doc_type', '-uploaded_at']

    def __str__(self):
        return f'{self.get_doc_type_display()} — {self.application.requisition_id}'


class ApplicationStatusLog(models.Model):
    """Immutable audit log of every status transition."""
    application = models.ForeignKey(
        CandidateApplication, on_delete=models.CASCADE,
        related_name='status_logs'
    )
    from_status = models.CharField(max_length=30, blank=True)
    to_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    remarks = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']

    def __str__(self):
        return (f'{self.application.requisition_id}: '
                f'{self.from_status} → {self.to_status}')
