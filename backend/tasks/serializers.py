from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    """任务序列化器"""
    user = serializers.SerializerMethodField()
    
    class Meta:
        model = Task
        fields = ['id', 'media_file_id', 'task_type', 'status', 'progress', 
                 'created_at', 'completed_at', 'user', 'result']
        read_only_fields = ['status', 'progress', 'created_at', 'completed_at', 'result']
    
    def get_user(self, obj):
        """获取用户信息"""
        return {
            'id': obj.user.id,
            'username': obj.user.username
        }

class TaskListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'media_file_id', 'task_type', 'status', 'progress', 'created_at', 'completed_at', 'user']

class TaskDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'media_file_id', 'task_type', 'status', 'progress', 'created_at', 'completed_at', 'user', 'result'] 