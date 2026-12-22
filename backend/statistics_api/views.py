from rest_framework import views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils import timezone
from datetime import datetime
from map_data.models import MapPoint

class StatisticsView(views.APIView):
    """统计数据视图"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """获取统计数据"""
        # 获取查询参数
        stat_type = request.query_params.get('type', 'species')
        start_date = request.query_params.get('startDate')
        end_date = request.query_params.get('endDate')
        user_id = request.query_params.get('userId')

        # 基础查询集
        queryset = MapPoint.objects.all()

        # 应用日期过滤
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
            queryset = queryset.filter(timestamp__lte=end_date)

        # 应用用户过滤
        if user_id:
            queryset = queryset.filter(user_id=user_id)

        # 根据统计类型进行不同的统计
        if stat_type == 'species':
            stats = queryset.values('detection').annotate(
                value=Count('id')
            ).order_by('-value')
            total = sum(item['value'] for item in stats)
            data = [{
                'label': item['detection'] or '未知',
                'value': item['value'],
                'percentage': round(item['value'] / total * 100, 2) if total > 0 else 0
            } for item in stats]

        elif stat_type == 'time':
            stats = queryset.values('timestamp__date').annotate(
                value=Count('id')
            ).order_by('timestamp__date')
            total = sum(item['value'] for item in stats)
            data = [{
                'label': item['timestamp__date'].strftime('%Y-%m-%d'),
                'value': item['value'],
                'percentage': round(item['value'] / total * 100, 2) if total > 0 else 0
            } for item in stats]

        else:  # region
            stats = queryset.values('location').annotate(
                value=Count('id')
            ).order_by('-value')
            total = sum(item['value'] for item in stats)
            data = [{
                'label': item['location'] or '未知位置',
                'value': item['value'],
                'percentage': round(item['value'] / total * 100, 2) if total > 0 else 0
            } for item in stats]

        return Response({
            'type': stat_type,
            'data': data,
            'total': total
        }) 