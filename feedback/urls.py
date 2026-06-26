from django.urls import path
from . import views

app_name = 'feedback'

urlpatterns = [
    path('queue/', views.performance_queue, name='queue'),
    path('review/<int:pk>/', views.add_review, name='add_review'),
    path('exit/<int:pk>/', views.exit_management, name='exit_management'),
]
