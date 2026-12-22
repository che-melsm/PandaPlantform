from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class SystemLog(models.Model):
    """系统日志模型"""
    LEVEL_CHOICES = [
        ('info', '信息'),
        ('warning', '警告'),
        ('error', '错误'),
    ]

    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="时间戳")
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, verbose_name="日志级别")
    type = models.CharField(max_length=50, verbose_name="日志类型")
    message = models.TextField(verbose_name="日志消息")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="相关用户")
    details = models.JSONField(null=True, blank=True, verbose_name="详细信息")

    class Meta:
        verbose_name = "系统日志"
        verbose_name_plural = verbose_name
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.get_level_display()} - {self.type} - {self.timestamp}" 