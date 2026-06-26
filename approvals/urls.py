from django.urls import path
from . import views

app_name = 'approvals'

urlpatterns = [
    path('wfm/queue/', views.wfm_queue, name='wfm_queue'),
    path('wfm/review/<int:pk>/', views.wfm_review, name='wfm_review'),
    path('queue/', views.approval_queue, name='approval_queue'),
    path('action/<int:pk>/', views.approval_action, name='approval_action'),
]
