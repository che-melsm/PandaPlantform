from django.shortcuts import render
from django.contrib.auth import authenticate, get_user_model, login, logout
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.core.mail import send_mail
from django.conf import settings
from django.utils.crypto import get_random_string
from rest_framework.views import APIView
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.utils.decorators import method_decorator
import uuid
from datetime import datetime, timedelta
import secrets
import os
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from .serializers import (
    UserSerializer,
    UserRegisterSerializer,
    UserLoginSerializer,
    UserDetailSerializer,
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer
)

User = get_user_model()

class UserViewSet(viewsets.ModelViewSet):
    """用户视图集"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'login', 'forgot_password', 'reset_password', 'user_info', 'me']:
            return [AllowAny()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'update':
            return UserDetailSerializer
        elif self.action == 'change_password':
            return ChangePasswordSerializer
        elif self.action == 'forgot_password':
            return ForgotPasswordSerializer
        elif self.action == 'reset_password':
            return ResetPasswordSerializer
        return self.serializer_class

    @action(detail=False, methods=['post'])
    def login(self, request):
        """用户登录"""
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )
            if user:
                login(request, user)
                token, _ = Token.objects.get_or_create(user=user)
                return Response({
                    'token': token.key,
                    'data': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'isAdmin': user.is_staff,
                        'permissions': user.permissions
                    }
                })
            return Response({'error': '用户名或密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def logout(self, request):
        """用户登出"""
        logout(request)
        return Response({'message': '登出成功'})

    @action(detail=False, methods=['get'])
    def user_info(self, request):
        """获取用户信息"""
        if not request.user.is_authenticated:
            return Response({'error': '用户未认证'}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """修改密码"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if user.check_password(serializer.validated_data['current_password']):
                user.set_password(serializer.validated_data['new_password'])
                user.save()
                return Response({'message': '密码修改成功'})
            return Response(
                {'error': '当前密码错误'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def forgot_password(self, request):
        """忘记密码"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = User.objects.get(email=email)
                token = get_random_string(32)
                user.password_reset_token = token
                user.save()

                reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
                send_mail(
                    '重置密码',
                    f'请点击以下链接重置密码：{reset_url}',
                    settings.EMAIL_HOST_USER,
                    [email],
                    fail_silently=False,
                )
                return Response({'message': '重置密码邮件已发送'})
            except User.DoesNotExist:
                return Response(
                    {'error': '该邮箱未注册'},
                    status=status.HTTP_404_NOT_FOUND
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def reset_password(self, request):
        """重置密码"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data['token']
            try:
                user = User.objects.get(password_reset_token=token)
                user.set_password(serializer.validated_data['new_password'])
                user.password_reset_token = None
                user.save()
                return Response({'message': '密码重置成功'})
            except User.DoesNotExist:
                return Response(
                    {'error': '无效的重置令牌'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """获取当前用户信息"""
        if not request.user.is_authenticated:
            return Response({
                'code': 401,
                'message': '用户未认证',
                'data': None
            }, status=status.HTTP_401_UNAUTHORIZED)
            
        serializer = UserDetailSerializer(request.user)
        return Response({
            'code': 200,
            'message': '获取用户信息成功',
            'data': serializer.data
        })

    def get_queryset(self):
        if self.action == 'list':
            return User.objects.none()
        return super().get_queryset()

class RegisterView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'success': True,
                'message': '注册成功',
                'data': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email
                }
            })
        return Response({
            'success': False,
            'message': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class UserView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response({'data': serializer.data})
    
    def put(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'data': serializer.data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            if not request.user.check_password(serializer.validated_data['current_password']):
                return Response({
                    'success': False,
                    'message': '当前密码错误'
                }, status=status.HTTP_400_BAD_REQUEST)
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()
            return Response({
                'success': True,
                'message': '密码修改成功'
            })
        return Response({
            'success': False,
            'message': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user = User.objects.get(email=serializer.validated_data['email'])
                token = secrets.token_urlsafe(32)
                user.password_reset_token = token
                user.save()
                
                reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
                send_mail(
                    '重置密码',
                    f'请点击以下链接重置密码：{reset_url}',
                    settings.EMAIL_HOST_USER,
                    [user.email],
                    fail_silently=False,
                )
                return Response({
                    'success': True,
                    'message': '重置密码邮件已发送'
                })
            except User.DoesNotExist:
                return Response({
                    'success': False,
                    'message': '该邮箱未注册'
                }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            'success': False,
            'message': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class ResetPasswordView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user = User.objects.get(password_reset_token=serializer.validated_data['token'])
                user.set_password(serializer.validated_data['new_password'])
                user.password_reset_token = None
                user.save()
                return Response({
                    'success': True,
                    'message': '密码重置成功'
                })
            except User.DoesNotExist:
                return Response({
                    'success': False,
                    'message': '无效的重置令牌'
                }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            'success': False,
            'message': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class UploadAvatarView(APIView):
    """上传用户头像的视图"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """处理头像上传"""
        if 'avatar' not in request.FILES:
            return Response({
                'success': False,
                'message': '没有提供头像文件'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        avatar = request.FILES['avatar']
        
        # 验证文件类型
        allowed_types = ['image/jpeg', 'image/png', 'image/gif']
        if avatar.content_type not in allowed_types:
            return Response({
                'success': False,
                'message': '不支持的文件类型，请上传 JPEG, PNG 或 GIF 格式图片'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # 验证文件大小（限制为5MB）
        if avatar.size > 5 * 1024 * 1024:
            return Response({
                'success': False,
                'message': '文件大小超出限制，最大支持5MB'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # 生成唯一文件名
        file_ext = os.path.splitext(avatar.name)[1]
        unique_filename = f"avatar_{request.user.id}_{uuid.uuid4().hex}{file_ext}"
        
        # 保存文件
        avatar_path = f'avatars/{unique_filename}'
        path = default_storage.save(avatar_path, ContentFile(avatar.read()))
        file_url = settings.MEDIA_URL + path
        
        # 更新用户的头像
        user = request.user
        # 删除旧头像
        if user.avatar and os.path.exists(os.path.join(settings.MEDIA_ROOT, str(user.avatar))):
            os.remove(os.path.join(settings.MEDIA_ROOT, str(user.avatar)))
            
        user.avatar = avatar_path
        user.save()
        
        return Response({
            'success': True,
            'message': '头像上传成功',
            'data': {
                'avatarUrl': file_url
            }
        })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_user(request):
    """获取当前登录用户信息"""
    serializer = UserDetailSerializer(request.user)
    return Response({
        'code': 200,
        'message': '获取用户信息成功',
        'data': serializer.data
    })

@method_decorator(csrf_exempt, name='dispatch')
class CsrfTokenView(APIView):
    """获取CSRF token"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """获取CSRF token"""
        token = get_token(request)
        return Response({'csrfToken': token})
