from django.urls import path
from . import views

app_name = 'onboarding'

urlpatterns = [
    path('upload/<int:pk>/', views.upload_docs, name='upload_docs'),
    path('queue/', views.onboarding_queue, name='queue'),
    path('checklist/<int:pk>/', views.onboarding_checklist, name='checklist'),
]
