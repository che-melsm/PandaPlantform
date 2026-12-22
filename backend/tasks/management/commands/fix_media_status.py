from django.core.management.base import BaseCommand
from tasks.models import Task
from media_files.models import MediaFile
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = '修复已完成任务对应的媒体文件状态'

    def handle(self, *args, **options):
        self.stdout.write('开始修复媒体文件状态...')
        
        # 获取所有已完成的任务
        completed_tasks = Task.objects.filter(status='completed')
        self.stdout.write(f'找到 {completed_tasks.count()} 个已完成的任务')
        
        fixed_count = 0
        
        for task in completed_tasks:
            try:
                # 获取对应的媒体文件
                media_file = MediaFile.objects.get(id=task.media_file_id)
                
                # 如果媒体文件状态不是completed，则更新
                if media_file.analysis_status != 'completed':
                    self.stdout.write(f'修复媒体文件 {media_file.id} ({media_file.title}) 的状态: {media_file.analysis_status} -> completed')
                    media_file.analysis_status = 'completed'
                    media_file.save()
                    fixed_count += 1
                    
            except MediaFile.DoesNotExist:
                self.stdout.write(f'警告: 任务 {task.id} 对应的媒体文件 {task.media_file_id} 不存在')
                continue
            except Exception as e:
                self.stdout.write(f'错误: 修复媒体文件状态时出错: {str(e)}')
                continue
        
        self.stdout.write(self.style.SUCCESS(f'状态修复完成！共修复 {fixed_count} 个媒体文件'))
        
        # 显示修复后的统计信息
        total_media = MediaFile.objects.count()
        completed_media = MediaFile.objects.filter(analysis_status='completed').count()
        self.stdout.write(f'媒体文件状态统计: {completed_media}/{total_media} 已完成分析')
