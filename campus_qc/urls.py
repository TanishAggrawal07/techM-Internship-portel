from django.urls import path
from . import views

app_name = 'campus_qc'

urlpatterns = [
    path('queue/', views.qc_queue, name='queue'),
    path('screen/<int:pk>/', views.qc_screen, name='screen'),
]
