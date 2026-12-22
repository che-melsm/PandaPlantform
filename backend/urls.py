"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from users.views import UploadAvatarView
from rest_framework.routers import DefaultRouter
from log_management.views import SystemLogViewSet

router = DefaultRouter()
router.register('logs', SystemLogViewSet, basename='logs')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),
    path('api/media/', include('media_files.urls')),
    path('api/', include('system_settings.urls')),
    path('api/tasks/', include('tasks.urls')),
    path('api/upload/avatar/', UploadAvatarView.as_view(), name='upload-avatar'),
    path('api/', include('map_data.urls')),
    path('api/', include('statistics_api.urls')),
    path('api/', include('models_api.urls')),
    path('api/', include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
