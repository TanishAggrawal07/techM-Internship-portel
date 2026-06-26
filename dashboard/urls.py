from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.candidate_dashboard, name='candidate'),
    path('dashboard/staff/', views.staff_dashboard, name='staff'),
]
