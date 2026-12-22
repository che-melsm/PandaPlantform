from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MediaFileViewSet, serve_media_file, upload_media_file

router = DefaultRouter()
router.register(r'media-files', MediaFileViewSet, basename='media-file')

urlpatterns = [
    path('', include(router.urls)),
    path('upload/', upload_media_file, name='upload-media-file'),
    path('images/<path:filename>', serve_media_file, {'media_type': 'images'}, name='serve_image'),
    path('videos/<path:filename>', serve_media_file, {'media_type': 'videos'}, name='serve_video'),
] 