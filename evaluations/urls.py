from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('evaluations/', views.evaluation_list, name='evaluation_list'),
    path('evaluations/new/', views.evaluation_create, name='evaluation_create'),
    path('evaluations/<int:pk>/', views.evaluation_detail, name='evaluation_detail'),
    path('evaluations/<int:pk>/edit/', views.evaluation_edit, name='evaluation_edit'),
    path('evaluations/<int:pk>/submit/', views.evaluation_submit, name='evaluation_submit'),
    path('evaluations/<int:pk>/approve/', views.evaluation_approve, name='evaluation_approve'),
    path('evaluations/<int:pk>/manager-edit/', views.manager_evaluation_edit, name='manager_evaluation_edit'),
    path('team/', views.team_evaluations, name='team_evaluations'),
    path('notifications/', views.notifications_list, name='notifications_list'),
    path('notifications/read/', views.mark_notifications_read, name='mark_notifications_read'),
]
