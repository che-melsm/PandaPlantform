from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class MediaFile(models.Model):
    """媒体文件模型"""
    FILE_TYPES = (
        ('image', '图片'),
        ('video', '视频'),
        ('audio', '音频'),
        ('document', '文档'),
        ('other', '其他'),
    )

    ANALYSIS_STATUS = (
        ('pending', '待分析'),
        ('processing', '分析中'),
        ('completed', '已完成'),
        ('failed', '分析失败'),
    )

    title = models.CharField(_('标题'), max_length=255)
    file = models.FileField(_('文件'), upload_to='media_files/%Y/%m/%d/')
    file_type = models.CharField(_('文件类型'), max_length=20, choices=FILE_TYPES)
    size = models.BigIntegerField(_('文件大小'), help_text='以字节为单位')
    duration = models.DurationField(_('时长'), null=True, blank=True)
    analysis_status = models.CharField(_('分析状态'), max_length=20, choices=ANALYSIS_STATUS, default='pending')
    
    # 新增字段
    folder_name = models.CharField(_('文件夹名称'), max_length=255, blank=True)
    camera_id = models.CharField(_('相机ID'), max_length=50, blank=True)
    latitude = models.DecimalField(_('纬度'), max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(_('经度'), max_digits=9, decimal_places=6, null=True, blank=True)
    altitude = models.DecimalField(_('海拔'), max_digits=6, decimal_places=2, null=True, blank=True)
    capture_time = models.DateTimeField(_('拍摄时间'), null=True, blank=True)
    temperature = models.DecimalField(_('温度'), max_digits=4, decimal_places=2, null=True, blank=True)
    humidity = models.DecimalField(_('湿度'), max_digits=4, decimal_places=2, null=True, blank=True)
    weather = models.CharField(_('天气'), max_length=50, blank=True)
    panda_count = models.IntegerField(_('大熊猫数量'), default=0)
    panda_behavior = models.CharField(_('大熊猫行为'), max_length=255, blank=True)
    notes = models.TextField(_('备注'), blank=True)
    
    location = models.CharField(_('位置'), max_length=255, blank=True)
    description = models.TextField(_('描述'), blank=True)
    analysis_result = models.JSONField(_('分析结果'), null=True, blank=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='media_files',
        verbose_name=_('用户')
    )

    class Meta:
        verbose_name = _('媒体文件')
        verbose_name_plural = _('媒体文件')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['folder_name']),
            models.Index(fields=['camera_id']),
            models.Index(fields=['capture_time']),
            models.Index(fields=['latitude', 'longitude']),
        ]

    def __str__(self):
        return self.title 