from django.db import models

class AIModel(models.Model):
    """深度学习模型"""
    name = models.CharField(max_length=100, verbose_name="模型名称")
    identifier = models.CharField(max_length=100, unique=True, verbose_name="模型标识符")
    description = models.TextField(verbose_name="模型描述")
    type = models.CharField(max_length=50, verbose_name="模型类型")
    version = models.CharField(max_length=20, verbose_name="模型版本")
    supported_tasks = models.JSONField(verbose_name="支持的任务类型")
    parameters = models.JSONField(verbose_name="模型参数")
    performance = models.JSONField(verbose_name="性能指标")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "AI模型"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.version})" 