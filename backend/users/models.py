from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """
    自定义用户模型
    """
    email = models.EmailField(unique=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('male', '男'), ('female', '女'), ('other', '其他')], null=True, blank=True)
    birthday = models.DateField(null=True, blank=True)
    role = models.CharField(max_length=20, default='user')
    permissions = models.JSONField(default=list, blank=True)
    is_admin = models.BooleanField(default=False, verbose_name='是否为管理员')
    password_reset_token = models.CharField(max_length=100, null=True, blank=True, verbose_name='密码重置令牌')

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'

    def __str__(self):
        return self.username
