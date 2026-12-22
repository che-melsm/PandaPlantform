from rest_framework import serializers
from .models import SystemLog

class SystemLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemLog
        fields = ['id', 'timestamp', 'level', 'type', 'message', 'user', 'details']
        read_only_fields = ['id', 'timestamp'] 