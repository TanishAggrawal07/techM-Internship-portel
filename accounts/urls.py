from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.candidate_register, name='register'),
    path('login/', views.candidate_login, name='candidate_login'),
    path('staff/login/', views.staff_login, name='staff_login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
]
