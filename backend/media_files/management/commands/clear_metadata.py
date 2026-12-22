from django.core.management.base import BaseCommand
from media_files.models import MediaFile
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = '清除所有媒体文件的元数据（经纬度、海拔、相机ID等）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--folder',
            type=str,
            help='只清除指定文件夹的元数据',
        )
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='确认清除操作',
        )

    def handle(self, *args, **options):
        folder_name = options.get('folder')
        confirm = options.get('confirm')

        if not confirm:
            self.stdout.write(self.style.WARNING(
                '⚠️  警告：此操作将清除媒体文件的元数据！'
            ))
            self.stdout.write(self.style.WARNING(
                '请使用 --confirm 参数确认执行此操作'
            ))
            return

        # 获取要清除的媒体文件
        queryset = MediaFile.objects.all()
        if folder_name:
            queryset = queryset.filter(folder_name=folder_name)
            self.stdout.write(f'清除文件夹 "{folder_name}" 的元数据...')
        else:
            self.stdout.write('清除所有媒体文件的元数据...')

        total_count = queryset.count()
        
        if total_count == 0:
            self.stdout.write(self.style.WARNING('没有找到需要清除的媒体文件'))
            return

        self.stdout.write(f'共找到 {total_count} 个媒体文件')

        # 清除元数据
        updated_count = queryset.update(
            latitude=None,
            longitude=None,
            altitude=None,
            camera_id='',
            capture_time=None,
            temperature=None,
            humidity=None,
            weather='',
            panda_count=0,
            panda_behavior='',
            notes='',
            location=''
        )

        self.stdout.write(self.style.SUCCESS(
            f'✅ 成功清除 {updated_count} 个媒体文件的元数据'
        ))
        
        logger.info(f'清除了 {updated_count} 个媒体文件的元数据')






