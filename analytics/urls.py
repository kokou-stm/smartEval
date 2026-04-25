from django.urls import path
from . import views

urlpatterns = [
    path('', views.analytics_dashboard, name='analytics_dashboard'),
    path('api/status/', views.chart_status_json, name='chart_status_json'),
    path('api/rating/', views.chart_rating_json, name='chart_rating_json'),
]
