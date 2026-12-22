from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MapDataViewSet

router = DefaultRouter()
router.register('map-data', MapDataViewSet, basename='map-data')

urlpatterns = [
    path('', include(router.urls)),
] 