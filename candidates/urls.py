from django.urls import path
from . import views

app_name = 'candidates'

urlpatterns = [
    path('apply/', views.caf_create, name='caf_create'),
    path('apply/<int:pk>/step1/', views.caf_step1, name='caf_step1'),
    path('apply/<int:pk>/step2/', views.caf_step2, name='caf_step2'),
    path('apply/<int:pk>/review/', views.caf_review, name='caf_review'),
    path('application/<int:pk>/', views.application_detail, name='application_detail'),
    path('my-applications/', views.my_applications, name='my_applications'),
    path('api/country/<int:country_id>/compliance/', views.country_compliance_api, name='country_compliance_api'),
]
