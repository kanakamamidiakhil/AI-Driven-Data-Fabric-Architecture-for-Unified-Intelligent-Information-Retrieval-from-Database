from django.urls import path
from . import views

app_name = 'datafabric'

urlpatterns = [
    path('', views.analytics_dashboard, name='dashboard'),
    path('analyze/', views.analyze_query, name='analyze'),
]