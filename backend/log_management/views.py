from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django_filters import rest_framework as filters
from .models import SystemLog
from .serializers import SystemLogSerializer

# Create your views here.

class SystemLogFilter(filters.FilterSet):
    startDate = filters.DateTimeFilter(field_name='timestamp', lookup_expr='gte')
    endDate = filters.DateTimeFilter(field_name='timestamp', lookup_expr='lte')
    level = filters.CharFilter(field_name='level')
    type = filters.CharFilter(field_name='type')

    class Meta:
        model = SystemLog
        fields = ['startDate', 'endDate', 'level', 'type']

class SystemLogViewSet(viewsets.ModelViewSet):
    """
    系统日志视图集
    支持按时间范围、日志级别和类型过滤
    """
    queryset = SystemLog.objects.all()
    serializer_class = SystemLogSerializer
    permission_classes = [IsAuthenticated]
    filterset_class = SystemLogFilter
    
    def get_queryset(self):
        return super().get_queryset().order_by('-timestamp')
