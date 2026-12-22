from rest_framework import serializers
from .models import MediaFile
import logging

logger = logging.getLogger(__name__)

class MediaFileSerializer(serializers.ModelSerializer):
    """媒体文件序列化器"""
    file_url = serializers.SerializerMethodField()
    file_name = serializers.SerializerMethodField()
    upload_time = serializers.DateTimeField(source='created_at')
    # 直接使用模型字段，不使用SerializerMethodField
    # analysis_status = serializers.SerializerMethodField()
    owner = serializers.SerializerMethodField()
    capture_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False, allow_null=True)
    location = serializers.SerializerMethodField()

    class Meta:
        model = MediaFile
        fields = [
            'id', 'title', 'file', 'file_type', 'size', 'duration',
            'location', 'description', 'analysis_result', 'created_at',
            'updated_at', 'user', 'file_url', 'file_name', 'upload_time',
            'analysis_status', 'owner', 'capture_time', 'latitude', 'longitude',
            'camera_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'user']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if request and obj.file:
            return request.build_absolute_uri(obj.file.url)
        return None

    def get_file_name(self, obj):
        return obj.file.name.split('/')[-1] if obj.file else None

    def get_owner(self, obj):
        return obj.user.username

    def get_location(self, obj):
        if obj.latitude and obj.longitude:
            return {
                'latitude': float(obj.latitude),
                'longitude': float(obj.longitude)
            }
        return None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        logger.info(f'序列化capture_time: {instance.capture_time}, 类型: {type(instance.capture_time)}')
        logger.info(f'序列化后的数据: {data}')
        return data

class FolderUploadSerializer(serializers.Serializer):
    folder = serializers.ListField(
        child=serializers.FileField(),
        write_only=True
    )
    folder_name = serializers.CharField(required=False, allow_blank=True)
    metadata = serializers.FileField(required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)

    def validate_folder(self, value):
        """验证上传的文件"""
        allowed_types = ['image/jpeg', 'image/png', 'video/mp4', 'video/quicktime', 'video/x-msvideo']
        for file in value:
            if file.content_type not in allowed_types:
                raise serializers.ValidationError(f'不支持的文件类型: {file.content_type}')
        return value

    def validate_metadata(self, value):
        """验证元数据文件"""
        if value:
            try:
                import json
                metadata = json.loads(value.read().decode('utf-8'))
                if not isinstance(metadata, dict):
                    raise serializers.ValidationError('元数据必须是一个JSON对象')
                value.seek(0)  # 重置文件指针
            except json.JSONDecodeError:
                raise serializers.ValidationError('元数据文件必须是有效的JSON格式')
        return value