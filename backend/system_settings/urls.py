from django.urls import path
from .views import HealthCheckView, SystemSettingsView

urlpatterns = [
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('settings/', SystemSettingsView.as_view(), name='system-settings'),
] 