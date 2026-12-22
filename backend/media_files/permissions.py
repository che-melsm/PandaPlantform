from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    自定义权限类，允许对象的所有者或管理员编辑它
    """
    def has_object_permission(self, request, view, obj):
        import logging
        logger = logging.getLogger(__name__)
        
        # 记录权限检查详情
        logger.info(f"权限检查 - 用户: {request.user.username} (ID: {request.user.id})")
        logger.info(f"权限检查 - 方法: {request.method}")
        logger.info(f"权限检查 - 文件所有者: {obj.user.username} (ID: {obj.user.id})")
        logger.info(f"权限检查 - 用户是否为管理员: {request.user.is_staff}")
        logger.info(f"权限检查 - 用户是否为超级用户: {request.user.is_superuser}")
        
        # 读取权限允许任何请求
        if request.method in permissions.SAFE_METHODS:
            logger.info("权限检查 - 允许读取操作")
            return True

        # 管理员可以删除任何文件
        if request.user.is_staff or request.user.is_superuser:
            logger.info("权限检查 - 管理员权限允许")
            return True
            
        # 或者是文件的所有者
        is_owner = obj.user == request.user
        logger.info(f"权限检查 - 是否为所有者: {is_owner}")
        
        if not is_owner:
            logger.warning(f"权限检查失败 - 用户 {request.user.username} 尝试删除用户 {obj.user.username} 的文件")
        
        return is_owner 