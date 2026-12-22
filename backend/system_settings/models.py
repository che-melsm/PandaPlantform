from django.db import models

class SystemSetting(models.Model):
    """系统设置模型"""
    system_name = models.CharField("系统名称", max_length=100, default="熊猫数据平台")
    default_model = models.CharField("默认分析模型", max_length=100, default="yolov8")
    auto_analysis = models.BooleanField("自动分析", default=False)
    logo_url = models.CharField("系统Logo URL", max_length=255, blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "系统设置"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.system_name

    @classmethod
    def get_settings(cls):
        """获取系统设置，如果不存在则创建默认设置"""
        settings = cls.objects.first()
        if not settings:
            settings = cls.objects.create()
        return settings 