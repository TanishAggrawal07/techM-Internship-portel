"""
TechM Internship Portal — Root URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls', namespace='dashboard')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('candidates/', include('candidates.urls', namespace='candidates')),
    path('approvals/', include('approvals.urls', namespace='approvals')),
    path('interviews/', include('interviews.urls', namespace='interviews')),
    path('campus-qc/', include('campus_qc.urls', namespace='campus_qc')),
    path('offers/', include('offers.urls', namespace='offers')),
    path('onboarding/', include('onboarding.urls', namespace='onboarding')),
    path('feedback/', include('feedback.urls', namespace='feedback')),
    path('notifications/', include('notifications.urls', namespace='notifications')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Admin site branding
admin.site.site_header = 'TechM Internship Portal Admin'
admin.site.site_title = 'TechM Admin'
admin.site.index_title = 'Portal Administration'
