from django.urls import path
from . import views

app_name = 'interviews'

urlpatterns = [
    path('queue/', views.interview_queue, name='queue'),
    path('schedule/<int:pk>/', views.schedule_interview, name='schedule'),
    path('evaluate/<int:pk>/', views.record_evaluation, name='evaluate'),
]
