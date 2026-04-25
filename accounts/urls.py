from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('register/success/', views.register_success, name='register_success'),
    path('profile/', views.profile, name='profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('org-chart/', views.org_chart, name='org_chart'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/new/', views.employee_create, name='employee_create'),
    path('employees/<int:pk>/edit/', views.employee_edit, name='employee_edit'),
    path('registrations/', views.registration_requests, name='registration_requests'),
    path('registrations/<int:pk>/approve/', views.approve_registration, name='approve_registration'),
    path('registrations/<int:pk>/reject/', views.reject_registration, name='reject_registration'),
]
