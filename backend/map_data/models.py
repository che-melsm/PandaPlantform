from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class MapPoint(models.Model):
    """地图数据点模型"""
    latitude = models.FloatField(verbose_name="纬度")
    longitude = models.FloatField(verbose_name="经度")
    title = models.CharField(max_length=255, verbose_name="标题")
    type = models.CharField(max_length=50, verbose_name="数据类型")
    detection = models.CharField(max_length=100, verbose_name="主要检测物种", null=True, blank=True)
    confidence = models.FloatField(verbose_name="置信度", null=True, blank=True)
    timestamp = models.DateTimeField(verbose_name="拍摄时间")
    location = models.CharField(max_length=255, verbose_name="位置描述", null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="上传用户")

    class Meta:
        verbose_name = "地图数据点"
        verbose_name_plural = verbose_name
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.title} ({self.latitude}, {self.longitude})" 