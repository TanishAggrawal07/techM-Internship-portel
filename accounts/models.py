"""
Accounts models — Custom User with role-based access
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Extended user model with portal roles."""

    class Role(models.TextChoices):
        CANDIDATE = 'CANDIDATE', 'Candidate'
        WFM_SPOC = 'WFM_SPOC', 'WFM SPOC'
        WFM_SL_HEAD = 'WFM_SL_HEAD', 'WFM Service Line Head'
        CAMPUS_HEAD = 'CAMPUS_HEAD', 'Campus Head'
        CAMPUS_TEAM = 'CAMPUS_TEAM', 'Campus Team'
        COO = 'COO', 'COO'
        CPO = 'CPO', 'CPO'
        OFFER_DESK = 'OFFER_DESK', 'Offer Desk'
        HRAS = 'HRAS', 'HR Associate Services'
        RPA_TEAM = 'RPA_TEAM', 'RPA Team'
        REPORTING_MANAGER = 'REPORTING_MANAGER', 'Reporting Manager'
        HUB_TIM = 'HUB_TIM', 'HUB/TIM Team'

    role = models.CharField(
        max_length=30, choices=Role.choices,
        default=Role.CANDIDATE, db_index=True
    )
    employee_id = models.CharField(max_length=20, blank=True, null=True, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=100, blank=True)
    profile_picture = models.ImageField(
        upload_to='profile_pics/', blank=True, null=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'

    @property
    def is_candidate(self):
        return self.role == self.Role.CANDIDATE

    @property
    def is_wfm_spoc(self):
        return self.role == self.Role.WFM_SPOC

    @property
    def is_approver(self):
        return self.role in [
            self.Role.WFM_SL_HEAD, self.Role.CAMPUS_HEAD,
            self.Role.COO, self.Role.CPO
        ]

    @property
    def is_staff_role(self):
        return not self.is_candidate

    def get_dashboard_url(self):
        from django.urls import reverse
        if self.role == self.Role.CANDIDATE:
            return reverse('dashboard:candidate')
        return reverse('dashboard:staff')
