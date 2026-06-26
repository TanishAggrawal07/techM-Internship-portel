from django.urls import path
from . import views

app_name = 'offers'

urlpatterns = [
    path('queue/', views.offer_queue, name='queue'),
    path('generate/<int:pk>/', views.generate_offer, name='generate_offer'),
    path('view/<int:pk>/', views.view_offer, name='view_offer'),
    path('accept/<int:pk>/', views.accept_offer, name='accept_offer'),
]
