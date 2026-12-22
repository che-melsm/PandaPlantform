from rest_framework import serializers
from .models import AIModel

class AIModelSerializer(serializers.ModelSerializer):
    """AI模型列表序列化器"""
    label = serializers.CharField(source='name')
    value = serializers.CharField(source='identifier')

    class Meta:
        model = AIModel
        fields = ['id', 'label', 'value', 'description', 'type', 'version']

class AIModelDetailSerializer(serializers.ModelSerializer):
    """AI模型详情序列化器"""
    class Meta:
        model = AIModel
        fields = ['id', 'name', 'description', 'type', 'version', 'supported_tasks', 'parameters', 'performance'] 