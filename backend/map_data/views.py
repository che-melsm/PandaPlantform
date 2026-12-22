from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from .models import MapPoint
from .serializers import MapPointSerializer

class MapDataViewSet(viewsets.ReadOnlyModelViewSet):
    """地图数据视图集"""
    serializer_class = MapPointSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """获取查询集，支持地理范围和其他过滤条件"""
        queryset = MapPoint.objects.all()

        # 获取查询参数
        north = self.request.query_params.get('north')
        south = self.request.query_params.get('south')
        east = self.request.query_params.get('east')
        west = self.request.query_params.get('west')
        data_type = self.request.query_params.get('dataType')
        species = self.request.query_params.get('species')
        user_id = self.request.query_params.get('userId')

        # 应用地理范围过滤
        if all([north, south, east, west]):
            queryset = queryset.filter(
                latitude__lte=float(north),
                latitude__gte=float(south),
                longitude__lte=float(east),
                longitude__gte=float(west)
            )

        # 应用数据类型过滤
        if data_type:
            queryset = queryset.filter(type=data_type)

        # 应用物种过滤
        if species:
            queryset = queryset.filter(detection=species)

        # 应用用户过滤
        if user_id:
            queryset = queryset.filter(user_id=user_id)

        return queryset 