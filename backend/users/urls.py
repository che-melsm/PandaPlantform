from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet,
    RegisterView,
    ChangePasswordView,
    ForgotPasswordView,
    ResetPasswordView,
    UploadAvatarView,
    CsrfTokenView
)

app_name = 'users'

router = DefaultRouter()
router.register(r'', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', RegisterView.as_view(), name='register'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    path('upload/avatar/', UploadAvatarView.as_view(), name='upload-avatar'),
    path('csrf-token/', CsrfTokenView.as_view(), name='csrf-token'),
] 