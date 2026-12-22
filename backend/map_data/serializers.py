from rest_framework import serializers
from .models import MapPoint

class MapPointSerializer(serializers.ModelSerializer):
    """地图数据点序列化器"""
    analysisResult = serializers.SerializerMethodField()

    class Meta:
        model = MapPoint
        fields = ['id', 'latitude', 'longitude', 'title', 'type', 'analysisResult', 'timestamp', 'location']

    def get_analysisResult(self, obj):
        """获取分析结果"""
        return {
            'detection': obj.detection,
            'confidence': obj.confidence
        } if obj.detection else None 