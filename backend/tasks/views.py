from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q
from .models import Task
from .serializers import TaskListSerializer, TaskDetailSerializer, TaskSerializer
from ml_models.services import ModelService
from media_files.models import MediaFile
import os
import logging

# 配置日志
logger = logging.getLogger(__name__)

class TaskViewSet(viewsets.ModelViewSet):
    """任务视图集"""
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    
    
    def get_queryset(self):
        """获取任务列表"""
        queryset = Task.objects.all()
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        return queryset
    
    def create(self, request, *args, **kwargs):
        """创建分析任务"""
        try:
            logger.info(f"请求数据: {request.data}")
            
            # 获取媒体文件
            media_file_id = request.data.get('media_file_id')
            logger.info(f"媒体文件ID: {media_file_id}")
            
            if not media_file_id:
                raise ValueError("缺少媒体文件ID")
            
            media_file = MediaFile.objects.get(id=media_file_id)
            logger.info(f"处理媒体文件: {media_file.file.name}, 路径: {media_file.file.path}")
            
            # 检查文件是否存在
            import os
            if not os.path.exists(media_file.file.path):
                raise FileNotFoundError(f"媒体文件不存在: {media_file.file.path}")
            
            # 创建任务
            task = Task.objects.create(
                media_file_id=media_file_id,
                task_type=request.data.get('task_type', 'detection'),
                user=request.user,
                status='pending',
                progress=0
            )
            
            logger.info(f"任务创建成功，ID: {task.id}")
            
            # 更新媒体文件状态
            media_file.analysis_status = 'processing'
            media_file.save()
            logger.info(f"媒体文件状态已更新为processing")
            
            # 异步执行分析任务
            logger.info(f"开始处理任务 {task.id}")
            self._process_task(task)
            
            return Response({
                'success': True,
                'task': TaskSerializer(task).data,
                'message': '任务创建成功'
            })
            
        except MediaFile.DoesNotExist:
            error_msg = f"媒体文件不存在: {media_file_id}"
            logger.error(error_msg)
            return Response({
                'success': False,
                'message': error_msg
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            import traceback
            error_msg = f"任务创建失败: {str(e)}"
            logger.error(error_msg)
            logger.error(f"错误堆栈: {traceback.format_exc()}")
            return Response({
                'success': False,
                'message': error_msg
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _process_task(self, task):
        """处理分析任务"""
        try:
            logger.info(f"开始处理任务 {task.id}")
            
            # 更新任务状态
            task.status = 'processing'
            task.progress = 10
            task.save()
            logger.info(f"任务 {task.id} 状态已更新为processing，进度: 10%")
            
            # 获取媒体文件
            media_file = MediaFile.objects.get(id=task.media_file_id)
            file_path = media_file.file.path
            logger.info(f"媒体文件路径: {file_path}")
            
            # 检查文件是否存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            logger.info(f"开始加载模型服务")
            try:
                # 初始化模型服务
                from ml_models.services import ModelService
                model_service = ModelService()
                logger.info(f"模型服务加载成功")
            except Exception as model_error:
                logger.error(f"模型服务加载失败: {str(model_error)}")
                raise model_error
            
            # 更新进度
            task.progress = 30
            task.save()
            logger.info(f"任务 {task.id} 进度更新到: 30%")
            
            logger.info(f"开始执行图像分析，文件: {file_path}")
            try:
                # 执行分析
                result = model_service.analyze_image(file_path)
                logger.info(f"图像分析完成，结果: {result}")
            except Exception as analysis_error:
                logger.error(f"图像分析失败: {str(analysis_error)}")
                raise analysis_error
            
            # 更新任务结果
            task.result = result
            task.status = 'completed'
            task.completed_at = timezone.now()
            task.progress = 100
            task.save()
            logger.info(f"任务 {task.id} 已完成，进度: 100%")
            
            # 更新媒体文件状态 - 使用update确保更新生效
            MediaFile.objects.filter(id=task.media_file_id).update(
                analysis_status='completed',
                analysis_result=result
            )
            logger.info(f"任务 {task.id} 处理完成，媒体文件状态已更新为completed")
            
            # 验证更新是否成功
            updated_media_file = MediaFile.objects.get(id=task.media_file_id)
            logger.info(f"验证媒体文件 {task.media_file_id} 状态: {updated_media_file.analysis_status}")
            
        except Exception as e:
            import traceback
            error_msg = f"任务处理失败: {str(e)}"
            logger.error(error_msg)
            logger.error(f"错误堆栈: {traceback.format_exc()}")
            
            # 更新任务状态为失败
            try:
                task.status = 'failed'
                task.save()
                logger.info(f"任务 {task.id} 状态已更新为failed")
            except Exception as task_update_error:
                logger.error(f"更新任务状态失败: {str(task_update_error)}")
            
            # 更新媒体文件状态 - 使用update确保更新生效
            try:
                MediaFile.objects.filter(id=task.media_file_id).update(
                    analysis_status='failed'
                )
                logger.info(f"媒体文件 {task.media_file_id} 状态已更新为failed")
            except Exception as update_error:
                logger.error(f"更新媒体文件状态失败: {str(update_error)}")
            
            # 重新抛出异常以便上层捕获
            raise e
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """取消任务"""
        try:
            task = self.get_object()
            if task.status == 'processing':
                logger.info(f"取消任务 {task.id}")
                task.status = 'cancelled'
                task.save()
                
                # 更新媒体文件状态
                media_file = MediaFile.objects.get(id=task.media_file_id)
                media_file.analysis_status = 'pending'
                media_file.save()
                
                return Response({
                    'success': True,
                    'message': '任务已取消'
                })
            else:
                logger.warning(f"无法取消非处理中的任务 {task.id}")
                return Response({
                    'success': False,
                    'message': '只能取消处理中的任务'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"取消任务失败: {str(e)}")
            return Response({
                'success': False,
                'message': f'取消任务失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def result(self, request, pk=None):
        """获取任务结果"""
        task = self.get_object()
        
        if task.status != 'completed':
            logger.warning(f"尝试获取未完成任务 {task.id} 的结果")
            return Response(
                {'error': '任务尚未完成，无法获取结果'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        logger.info(f"获取任务 {task.id} 的结果")
        return Response({'result': task.result})
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def fix_media_status(self, request):
        """修复已完成任务对应的媒体文件状态"""
        try:
            logger.info("开始修复媒体文件状态")
            
            # 获取所有已完成的任务
            completed_tasks = Task.objects.filter(status='completed')
            fixed_count = 0
            error_count = 0
            fixed_details = []
            
            for task in completed_tasks:
                try:
                    # 获取对应的媒体文件
                    media_file = MediaFile.objects.get(id=task.media_file_id)
                    
                    # 如果媒体文件状态不是completed，则更新
                    if media_file.analysis_status != 'completed':
                        old_status = media_file.analysis_status
                        logger.info(f"修复媒体文件 {media_file.id} ({media_file.title}) 的状态: {old_status} -> completed")
                        
                        # 使用update确保更新生效
                        MediaFile.objects.filter(id=media_file.id).update(
                            analysis_status='completed',
                            analysis_result=task.result
                        )
                        
                        # 验证更新
                        updated_file = MediaFile.objects.get(id=media_file.id)
                        if updated_file.analysis_status == 'completed':
                            fixed_count += 1
                            fixed_details.append({
                                'id': media_file.id,
                                'title': media_file.title,
                                'old_status': old_status,
                                'new_status': 'completed'
                            })
                            logger.info(f"✅ 成功修复媒体文件 {media_file.id}")
                        else:
                            error_count += 1
                            logger.error(f"❌ 修复失败，状态仍为: {updated_file.analysis_status}")
                        
                except MediaFile.DoesNotExist:
                    logger.warning(f"任务 {task.id} 对应的媒体文件 {task.media_file_id} 不存在")
                    error_count += 1
                    continue
                except Exception as e:
                    logger.error(f"修复媒体文件状态时出错: {str(e)}")
                    error_count += 1
                    continue
            
            logger.info(f"状态修复完成，共修复 {fixed_count} 个媒体文件，{error_count} 个失败")
            
            return Response({
                'success': True,
                'message': f'成功修复 {fixed_count} 个媒体文件的状态' + (f'，{error_count} 个失败' if error_count > 0 else ''),
                'fixed_count': fixed_count,
                'error_count': error_count,
                'total_completed_tasks': completed_tasks.count(),
                'fixed_details': fixed_details[:10]  # 只返回前10个详情
            })
            
        except Exception as e:
            logger.error(f"修复媒体文件状态失败: {str(e)}")
            return Response({
                'success': False,
                'message': f'修复失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def fix_stuck_tasks(self, request):
        """修复卡在processing状态的任务"""
        try:
            logger.info("开始修复卡住的任务")
            
            # 获取所有处理中的任务（超过10分钟的视为卡住）
            from datetime import timedelta
            stuck_threshold = timezone.now() - timedelta(minutes=10)
            
            stuck_tasks = Task.objects.filter(
                status='processing',
                created_at__lt=stuck_threshold
            )
            
            fixed_count = 0
            failed_details = []
            
            for task in stuck_tasks:
                try:
                    logger.info(f"修复任务 {task.id}，创建时间: {task.created_at}")
                    
                    # 将任务标记为失败
                    task.status = 'failed'
                    task.save()
                    
                    # 更新对应媒体文件状态
                    MediaFile.objects.filter(id=task.media_file_id).update(
                        analysis_status='failed'
                    )
                    
                    fixed_count += 1
                    failed_details.append({
                        'task_id': task.id,
                        'media_file_id': task.media_file_id,
                        'created_at': str(task.created_at)
                    })
                    
                except Exception as e:
                    logger.error(f"修复任务 {task.id} 时出错: {str(e)}")
                    continue
            
            logger.info(f"任务修复完成，共修复 {fixed_count} 个卡住的任务")
            
            return Response({
                'success': True,
                'message': f'成功修复 {fixed_count} 个卡住的任务',
                'fixed_count': fixed_count,
                'total_stuck_tasks': stuck_tasks.count(),
                'failed_details': failed_details[:10]
            })
            
        except Exception as e:
            logger.error(f"修复卡住的任务失败: {str(e)}")
            return Response({
                'success': False,
                'message': f'修复失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def bulk_delete(self, request):
        """批量删除任务"""
        try:
            task_ids = request.data.get('ids', [])
            if not task_ids:
                return Response({
                    'success': False,
                    'message': '请提供要删除的任务ID列表'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            logger.info(f"开始批量删除任务: {task_ids}")
            
            # 获取要删除的任务（权限检查）
            if request.user.is_staff:
                # 管理员可以删除所有任务
                tasks_to_delete = Task.objects.filter(id__in=task_ids)
            else:
                # 普通用户只能删除自己的任务
                tasks_to_delete = Task.objects.filter(id__in=task_ids, user=request.user)
            
            deleted_count = tasks_to_delete.count()
            if deleted_count == 0:
                return Response({
                    'success': False,
                    'message': '没有找到可删除的任务'
                }, status=status.HTTP_404_NOT_FOUND)
            
            # 执行删除
            tasks_to_delete.delete()
            
            logger.info(f"成功删除 {deleted_count} 个任务")
            
            return Response({
                'success': True,
                'message': f'成功删除 {deleted_count} 个任务',
                'deleted_count': deleted_count
            })
            
        except Exception as e:
            logger.error(f"批量删除任务失败: {str(e)}")
            return Response({
                'success': False,
                'message': f'删除失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR) 