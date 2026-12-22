from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import SystemSetting
from datetime import datetime
import platform
import django

class HealthCheckView(APIView):
    """健康检查接口"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """获取系统健康状态"""
        return Response({
            "status": "success",
            "message": "服务器运行正常",
            "timestamp": datetime.now().isoformat(),
            "version": django.get_version(),
            "system_info": {
                "os": platform.system(),
                "python": platform.python_version(),
            }
        })

class SystemSettingsView(APIView):
    """系统设置接口"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """获取系统设置"""
        settings = SystemSetting.get_settings()
        return Response({
            "systemName": settings.system_name,
            "defaultModel": settings.default_model,
            "autoAnalysis": settings.auto_analysis,
            "logoUrl": settings.logo_url
        })
    
    def put(self, request):
        """更新系统设置"""
        settings = SystemSetting.get_settings()
        
        # 更新设置
        if 'systemName' in request.data:
            settings.system_name = request.data['systemName']
        if 'defaultModel' in request.data:
            settings.default_model = request.data['defaultModel']
        if 'autoAnalysis' in request.data:
            settings.auto_analysis = request.data['autoAnalysis']
        if 'logoUrl' in request.data:
            settings.logo_url = request.data['logoUrl']
            
        settings.save()
        
        return Response({
            "success": True,
            "message": "系统设置更新成功",
            "data": {
                "systemName": settings.system_name,
                "defaultModel": settings.default_model,
                "autoAnalysis": settings.auto_analysis,
                "logoUrl": settings.logo_url
            }
        }) 