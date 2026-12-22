from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import AIModel
from .serializers import AIModelSerializer, AIModelDetailSerializer

class AIModelViewSet(viewsets.ReadOnlyModelViewSet):
    """AI模型视图集"""
    permission_classes = [IsAuthenticated]
    queryset = AIModel.objects.all()

    def get_serializer_class(self):
        """根据动作选择序列化器"""
        if self.action == 'retrieve':
            return AIModelDetailSerializer
        return AIModelSerializer 