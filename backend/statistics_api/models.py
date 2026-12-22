from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Statistics(models.Model):
    """统计数据模型"""
    type = models.CharField(max_length=50, verbose_name="统计类型")
    date = models.DateField(verbose_name="统计日期")
    value = models.JSONField(verbose_name="统计值")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "统计数据"
        verbose_name_plural = verbose_name
        ordering = ['-date']

    def __str__(self):
        return f"{self.type} - {self.date}" 