from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404
from .models import MediaFile
from .serializers import MediaFileSerializer
from .services import MediaFileAnalyzer
from django.http import FileResponse, JsonResponse
from django.conf import settings
import os
from datetime import datetime
import logging
from django.core.exceptions import ValidationError
from .permissions import IsOwnerOrReadOnly
import json
from pathlib import Path
import pandas as pd
import tempfile
import exifread
from django.utils import timezone
import math
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import numpy as np
from datetime import datetime, timedelta
import csv
from collections import defaultdict

logger = logging.getLogger(__name__)

class MediaFileViewSet(viewsets.ModelViewSet):
    """媒体文件视图集"""
    serializer_class = MediaFileSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        """获取媒体文件"""
        # 如果是管理员，显示所有文件；否则只显示自己的文件
        if self.request.user.is_staff or self.request.user.is_superuser:
            return MediaFile.objects.all()
        return MediaFile.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """创建媒体文件时自动设置用户"""
        serializer.save(user=self.request.user)
        logger.info(f"创建媒体文件记录: id={serializer.instance.id}")

    def _process_excel_to_metadata(self, excel_file):
        """处理Excel文件生成元数据"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
                tmp.write(excel_file.read())
                tmp_path = tmp.name

            # 读取Excel文件
            df = pd.read_excel(tmp_path)
            
            # 字段映射
            col_map = {
                '拍摄相机的名字': 'camera_id',
                '经度': 'longitude',
                '纬度': 'latitude',
                '海拔': 'altitude',
                '照片名称': 'file_name',
                '拍摄时间': 'capture_time'
            }

            # 生成元数据字典
            metadata = {}
            for index, row in df.iterrows():
                try:
                    file_name = str(row['照片名称'])
                    if not file_name.lower().endswith('.jpg'):
                        file_name += '.jpg'
                    
                    # 处理经纬度为浮点型
                    try:
                        longitude = float(row['经度'])
                        latitude = float(row['纬度'])
                    except Exception as e:
                        logger.warning(f'经纬度转换失败: {str(e)}')
                        longitude = None
                        latitude = None
                    
                    # 处理海拔
                    try:
                        altitude = float(row['海拔'])
                    except Exception as e:
                        logger.warning(f'海拔转换失败: {str(e)}')
                        altitude = None
                    
                    # 处理拍摄时间
                    capture_time_str = str(row['拍摄时间'])
                    
                    metadata[file_name] = {
                        'camera_id': str(row['拍摄相机的名字']),
                        'longitude': longitude,
                        'latitude': latitude,
                        'altitude': altitude,
                        'capture_time': capture_time_str,
                        'file_type': 'image',
                        'folder_name': str(row['拍摄相机的名字'])
                    }
                except Exception as e:
                    logger.error(f'处理第 {index+1} 行时出错: {str(e)}')
                    continue

            # 清理临时文件
            os.unlink(tmp_path)
            return metadata

        except Exception as e:
            logger.error(f'处理Excel文件时出错: {str(e)}')
            if 'tmp_path' in locals():
                os.unlink(tmp_path)
            raise

    @action(detail=False, methods=['post'])
    def upload_folder(self, request):
        """上传文件夹和Excel文件"""
        try:
            # 获取上传的文件
            folder = request.FILES.getlist('folder')
            excel_file = request.FILES.get('excel')
            metadata_file = request.FILES.get('metadata')
            folder_name = request.data.get('folder_name', '')

            if not folder_name:
                return Response({
                    'code': 400,
                    'message': '请提供文件夹名称'
                }, status=400)

            # 处理元数据文件
            metadata = {}
            if metadata_file:
                try:
                    metadata = json.loads(metadata_file.read().decode('utf-8'))
                    logger.info(f'成功加载元数据文件，包含 {len(metadata)} 条记录')
                except Exception as e:
                    logger.error(f'处理元数据文件失败: {str(e)}')
                    return Response({
                        'code': 400,
                        'message': f'处理元数据文件失败: {str(e)}'
                    }, status=400)
            elif excel_file:
                try:
                    metadata = self._process_excel_to_metadata(excel_file)
                except Exception as e:
                    logger.error(f'处理Excel文件失败: {str(e)}')
                    return Response({
                        'code': 400,
                        'message': f'处理Excel文件失败: {str(e)}'
                    }, status=400)

            # 处理上传的文件
            uploaded_files = []
            for file in folder:
                try:
                    # 检查文件类型
                    if not self._is_valid_file_type(file):
                        logger.warning(f'跳过不支持的文件类型: {file.name}')
                        continue

                    # 获取文件名（作为元数据的键）
                    file_name = os.path.basename(file.name)
                    
                    # 获取文件元数据
                    file_metadata = metadata.get(file_name, {})
                    logger.info(f'文件 {file_name} 的元数据: {file_metadata}')
                    
                    # 处理拍摄时间
                    capture_time_str = file_metadata.get('capture_time')
                    logger.info(f'从JSON中解析到的拍摄时间: {capture_time_str}')
                    logger.info(f'拍摄时间的类型: {type(capture_time_str)}')
                    capture_time = None
                    if capture_time_str:
                        try:
                            # 解析时间字符串
                            naive_time = datetime.strptime(capture_time_str, '%Y-%m-%d %H:%M:%S')
                            logger.info(f'解析后的naive时间: {naive_time}')
                            # 将naive时间转换为aware时间（使用UTC时区）
                            capture_time = timezone.make_aware(naive_time, timezone.utc)
                            logger.info(f'转换后的aware时间: {capture_time}')
                        except ValueError as e:
                            logger.warning(f'无法解析拍摄时间 {capture_time_str}: {str(e)}')
                    
                    # 处理经纬度和海拔
                    try:
                        # 获取原始值
                        raw_latitude = file_metadata.get('latitude')
                        raw_longitude = file_metadata.get('longitude')
                        raw_altitude = file_metadata.get('altitude')
                        
                        # 直接使用标准经纬度，不进行任何转换
                        if raw_latitude is not None and raw_longitude is not None:
                            latitude = float(raw_latitude)
                            longitude = float(raw_longitude)
                        else:
                            latitude = None
                            longitude = None
                        
                        # 转换海拔
                        if raw_altitude is not None:
                            altitude = float(raw_altitude)
                        else:
                            altitude = None
                            
                    except (ValueError, TypeError) as e:
                        logger.warning(f'数值转换失败: {str(e)}')
                        latitude = None
                        longitude = None
                        altitude = None
                    
                    # 创建媒体文件记录
                    media_file = MediaFile.objects.create(
                        title=file_name,
                        file=file,
                        file_type=self._get_file_type(file),
                        size=file.size,
                        folder_name=folder_name,
                        user=request.user,
                        camera_id=file_metadata.get('camera_id', ''),
                        latitude=latitude,
                        longitude=longitude,
                        altitude=altitude,
                        capture_time=capture_time,
                        location=f"{longitude},{latitude}" if longitude is not None and latitude is not None else "",
                        analysis_status='pending'
                    )
                    
                    uploaded_files.append(media_file)
                    logger.info(f'成功上传文件: {file_name}')
                    
                except Exception as e:
                    logger.error(f'处理文件 {file.name} 时出错: {str(e)}')
                    continue

            if not uploaded_files:
                return Response({
                    'code': 400,
                    'message': '没有成功上传任何文件'
                }, status=400)

            return Response({
                'code': 200,
                'message': f'成功上传 {len(uploaded_files)} 个文件',
                'data': MediaFileSerializer(uploaded_files, many=True).data
            })

        except Exception as e:
            logger.error(f'文件夹上传失败: {str(e)}')
            return Response({
                'code': 500,
                'message': f'文件夹上传失败: {str(e)}'
            }, status=500)

    def _is_valid_file_type(self, file):
        """检查文件类型是否有效"""
        allowed_types = ['image/jpeg', 'image/png', 'video/mp4', 'video/quicktime', 'video/x-msvideo']
        return file.content_type in allowed_types

    def _get_file_type(self, file):
        """获取文件类型"""
        if file.content_type.startswith('image/'):
            return 'image'
        elif file.content_type.startswith('video/'):
            return 'video'
        return 'other'

    def _extract_file_metadata(self, file, metadata):
        """从metadata.json中提取文件元数据"""
        file_name = os.path.basename(file.name)
        return metadata.get(file_name, {})

    @action(detail=True, methods=['post'])
    def analyze(self, request, pk=None):
        """分析媒体文件"""
        media_file = self.get_object()
        logger.info(f"开始分析媒体文件: id={media_file.id}")
        analyzer = MediaFileAnalyzer()
        result = analyzer.analyze_media_file(media_file)
        logger.info(f"文件分析完成: id={media_file.id}")
        return Response(result)

    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        """预览媒体文件"""
        media_file = self.get_object()
        return Response({
            'url': request.build_absolute_uri(media_file.file.url),
            'type': media_file.file_type
        })

    @action(detail=False, methods=['post'])
    def upload_files_only(self, request):
        """仅上传文件，不包含元数据"""
        try:
            files = request.FILES.getlist('files')
            folder_name = request.data.get('folder_name', '')
            
            if not files:
                return Response({
                    'code': 400,
                    'message': '请选择要上传的文件'
                }, status=400)
            
            if not folder_name:
                return Response({
                    'code': 400,
                    'message': '请提供文件夹名称'
                }, status=400)
            
            uploaded_files = []
            for file in files:
                try:
                    # 检查文件类型
                    if not self._is_valid_file_type(file):
                        logger.warning(f'跳过不支持的文件类型: {file.name}')
                        continue
                    
                    # 获取文件名
                    file_name = os.path.basename(file.name)
                    
                    # 创建媒体文件记录（仅包含基本信息）
                    media_file = MediaFile.objects.create(
                        title=file_name,
                        file=file,
                        file_type=self._get_file_type(file),
                        size=file.size,
                        folder_name=folder_name,
                        user=request.user,
                        analysis_status='pending'
                    )
                    
                    uploaded_files.append(media_file)
                    logger.info(f'成功上传文件（仅文件）: {file_name}')
                    
                except Exception as e:
                    logger.error(f'处理文件 {file.name} 时出错: {str(e)}')
                    continue
            
            if not uploaded_files:
                return Response({
                    'code': 400,
                    'message': '没有成功上传任何文件'
                }, status=400)
            
            return Response({
                'code': 200,
                'message': f'成功上传 {len(uploaded_files)} 个文件，等待元数据补充',
                'data': MediaFileSerializer(uploaded_files, many=True).data
            })
            
        except Exception as e:
            logger.error(f'仅文件上传失败: {str(e)}')
            return Response({
                'code': 500,
                'message': f'仅文件上传失败: {str(e)}'
            }, status=500)

    @action(detail=False, methods=['post'])
    def upload_metadata_and_match(self, request):
        """上传元数据并自动匹配已存在的文件"""
        try:
            metadata_file = request.FILES.get('metadata')
            excel_file = request.FILES.get('excel')
            folder_name = request.data.get('folder_name', '')
            
            if not folder_name:
                return Response({
                    'code': 400,
                    'message': '请提供文件夹名称'
                }, status=400)
            
            if not metadata_file and not excel_file:
                return Response({
                    'code': 400,
                    'message': '请提供元数据文件（JSON或Excel）'
                }, status=400)
            
            # 处理元数据文件
            metadata = {}
            if metadata_file:
                try:
                    metadata = json.loads(metadata_file.read().decode('utf-8'))
                    logger.info(f'成功加载元数据文件，包含 {len(metadata)} 条记录')
                except Exception as e:
                    logger.error(f'处理元数据文件失败: {str(e)}')
                    return Response({
                        'code': 400,
                        'message': f'处理元数据文件失败: {str(e)}'
                    }, status=400)
            elif excel_file:
                try:
                    metadata = self._process_excel_to_metadata(excel_file)
                except Exception as e:
                    logger.error(f'处理Excel文件失败: {str(e)}')
                    return Response({
                        'code': 400,
                        'message': f'处理Excel文件失败: {str(e)}'
                    }, status=400)
            
            # 查找指定文件夹中还没有元数据的文件
            files_without_metadata = MediaFile.objects.filter(
                folder_name=folder_name,
                user=request.user,
                latitude__isnull=True,  # 假设latitude为空表示没有元数据
                longitude__isnull=True
            )
            
            if not files_without_metadata.exists():
                return Response({
                    'code': 400,
                    'message': f'在文件夹 "{folder_name}" 中没有找到需要补充元数据的文件'
                }, status=400)
            
            matched_files = []
            unmatched_metadata = list(metadata.keys())
            
            for media_file in files_without_metadata:
                file_name = media_file.title
                
                # 尝试精确匹配文件名
                if file_name in metadata:
                    file_metadata = metadata[file_name]
                    self._update_media_file_with_metadata(media_file, file_metadata)
                    matched_files.append(media_file)
                    unmatched_metadata.remove(file_name)
                    logger.info(f'成功匹配文件: {file_name}')
                    continue
                
                # 尝试模糊匹配（去除扩展名）
                file_name_without_ext = os.path.splitext(file_name)[0]
                matched = False
                for meta_key in list(unmatched_metadata):
                    meta_key_without_ext = os.path.splitext(meta_key)[0]
                    if file_name_without_ext == meta_key_without_ext:
                        file_metadata = metadata[meta_key]
                        self._update_media_file_with_metadata(media_file, file_metadata)
                        matched_files.append(media_file)
                        unmatched_metadata.remove(meta_key)
                        logger.info(f'模糊匹配成功: {file_name} <-> {meta_key}')
                        matched = True
                        break
                
                if not matched:
                    logger.warning(f'未找到匹配的元数据: {file_name}')
            
            return Response({
                'code': 200,
                'message': f'成功为 {len(matched_files)} 个文件补充元数据',
                'data': {
                    'matched_files': MediaFileSerializer(matched_files, many=True).data,
                    'matched_count': len(matched_files),
                    'unmatched_metadata': unmatched_metadata,
                    'total_metadata': len(metadata)
                }
            })
            
        except Exception as e:
            logger.error(f'元数据匹配失败: {str(e)}')
            return Response({
                'code': 500,
                'message': f'元数据匹配失败: {str(e)}'
            }, status=500)

    def _update_media_file_with_metadata(self, media_file, file_metadata):
        """用元数据更新媒体文件"""
        try:
            # 处理拍摄时间
            capture_time_str = file_metadata.get('capture_time')
            capture_time = None
            if capture_time_str:
                try:
                    naive_time = datetime.strptime(capture_time_str, '%Y-%m-%d %H:%M:%S')
                    capture_time = timezone.make_aware(naive_time, timezone.utc)
                except ValueError as e:
                    logger.warning(f'无法解析拍摄时间 {capture_time_str}: {str(e)}')
            
            # 处理经纬度和海拔
            try:
                raw_latitude = file_metadata.get('latitude')
                raw_longitude = file_metadata.get('longitude')
                raw_altitude = file_metadata.get('altitude')
                
                # 直接使用标准经纬度，不进行任何转换
                if raw_latitude is not None and raw_longitude is not None:
                    latitude = float(raw_latitude)
                    longitude = float(raw_longitude)
                else:
                    latitude = None
                    longitude = None
                
                if raw_altitude is not None:
                    altitude = float(raw_altitude)
                else:
                    altitude = None
                    
            except (ValueError, TypeError) as e:
                logger.warning(f'数值转换失败: {str(e)}')
                latitude = None
                longitude = None
                altitude = None
            
            # 更新媒体文件
            media_file.camera_id = file_metadata.get('camera_id', '')
            media_file.latitude = latitude
            media_file.longitude = longitude
            media_file.altitude = altitude
            media_file.capture_time = capture_time
            media_file.temperature = file_metadata.get('temperature')
            media_file.humidity = file_metadata.get('humidity')
            media_file.weather = file_metadata.get('weather', '')
            media_file.panda_count = file_metadata.get('panda_count', 0)
            media_file.panda_behavior = file_metadata.get('panda_behavior', '')
            media_file.notes = file_metadata.get('notes', '')
            media_file.location = f"{longitude},{latitude}" if longitude is not None and latitude is not None else ""
            media_file.save()
            
        except Exception as e:
            logger.error(f'更新媒体文件元数据失败: {str(e)}')
            raise

    @action(detail=False, methods=['post'], parser_classes=[JSONParser])
    def bulk_delete(self, request):
        """批量删除媒体文件及其相关数据"""
        ids = request.data.get('ids', [])
        if not ids:
            return Response({'error': '未提供要删除的ID列表'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # 获取要删除的媒体文件
            media_files = MediaFile.objects.filter(id__in=ids, user=request.user)
            deleted_count = 0
            
            for media_file in media_files:
                # 使用perform_destroy方法进行级联删除
                self.perform_destroy(media_file)
                deleted_count += 1
            
            logger.info(f"批量删除完成，共删除 {deleted_count} 个媒体文件及其相关数据")
            return Response({
                'message': f'成功删除 {deleted_count} 个文件及其相关数据'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"批量删除失败: {str(e)}")
            return Response({
                'error': f'批量删除失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def search(self, request):
        """搜索媒体文件"""
        query = request.query_params.get('q', '')
        queryset = self.get_queryset().filter(
            Q(title__icontains=query) |
            Q(location__icontains=query) |
            Q(description__icontains=query)
        )
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取统计信息"""
        queryset = self.get_queryset()
        total_count = queryset.count()
        type_count = queryset.values('file_type').annotate(count=Count('id'))
        return Response({
            'total_count': total_count,
            'type_count': type_count
        })

    @action(detail=False, methods=['get'])
    def debug_auth(self, request):
        """调试认证状态"""
        logger.info("=== 认证调试信息 ===")
        logger.info(f"用户: {request.user}")
        logger.info(f"用户名: {request.user.username if request.user.is_authenticated else 'Anonymous'}")
        logger.info(f"用户ID: {request.user.id if request.user.is_authenticated else 'None'}")
        logger.info(f"是否认证: {request.user.is_authenticated}")
        logger.info(f"是否为管理员: {request.user.is_staff if request.user.is_authenticated else False}")
        logger.info(f"Authorization头: {request.headers.get('Authorization', 'Not found')}")
        
        return Response({
            'user': request.user.username if request.user.is_authenticated else 'Anonymous',
            'user_id': request.user.id if request.user.is_authenticated else None,
            'is_authenticated': request.user.is_authenticated,
            'is_staff': request.user.is_staff if request.user.is_authenticated else False,
            'auth_header': request.headers.get('Authorization', 'Not found')
        })

    @action(detail=False, methods=['post'])
    def analyze_distances(self, request):
        """分析数据点距离"""
        try:
            # 获取参数
            min_distance = float(request.data.get('min_distance', 2.5))
            max_distance = float(request.data.get('max_distance', 3.0))
            output_dir = request.data.get('output_dir', 'distance_analysis')
            
            logger.info(f"开始距离分析: min={min_distance}km, max={max_distance}km")
            
            # 导入命令类
            from django.core.management import call_command
            from io import StringIO
            
            # 捕获命令输出
            output = StringIO()
            
            # 调用管理命令
            call_command(
                'analyze_distances',
                output_dir=output_dir,
                min_distance=min_distance,
                max_distance=max_distance,
                stdout=output
            )
            
            command_output = output.getvalue()
            logger.info(f"距离分析完成: {command_output}")
            
            return Response({
                'success': True,
                'message': '距离分析完成',
                'output_dir': output_dir,
                'parameters': {
                    'min_distance': min_distance,
                    'max_distance': max_distance
                },
                'command_output': command_output
            })
            
        except Exception as e:
            logger.error(f"距离分析失败: {str(e)}")
            return Response({
                'success': False,
                'message': f'距离分析失败: {str(e)}'
            }, status=500)

    @action(detail=False, methods=['post'])
    def upload_media_file(self, request):
        try:
            # 检查文件是否存在
            if 'file' not in request.FILES:
                logger.error('未找到上传的文件')
                return Response({
                    'code': 400,
                    'message': '请选择要上传的文件'
                }, status=400)

            file = request.FILES['file']
            
            # 检查文件大小
            if file.size > 10 * 1024 * 1024:  # 10MB
                logger.error(f'文件大小超过限制: {file.size} bytes')
                return Response({
                    'code': 413,
                    'message': '文件大小不能超过10MB'
                }, status=413)

            # 检查文件类型
            allowed_types = ['image/jpeg', 'image/png', 'video/mp4', 'video/quicktime', 'video/x-msvideo']
            if file.content_type not in allowed_types:
                logger.error(f'不支持的文件类型: {file.content_type}')
                return Response({
                    'code': 415,
                    'message': '不支持的文件类型'
                }, status=415)

            # 创建媒体文件记录
            media_file = MediaFile.objects.create(
                title=request.data.get('title', file.name),
                file=file,
                file_type=file.content_type,
                size=file.size,
                location=request.data.get('location', ''),
                description=request.data.get('description', ''),
                user=request.user,
                analysis_status='pending'
            )

            logger.info(f'文件上传成功: {media_file.id}')
            return Response({
                'code': 200,
                'message': '文件上传成功',
                'data': {
                    'id': media_file.id,
                    'title': media_file.title,
                    'file_type': media_file.file_type,
                    'size': media_file.size,
                    'created_at': media_file.created_at
                }
            })

        except Exception as e:
            logger.error(f'文件上传失败: {str(e)}')
            return Response({
                'code': 500,
                'message': f'文件上传失败: {str(e)}'
            }, status=500)

    def perform_update(self, serializer):
        serializer.save()
        logger.info(f"更新媒体文件记录: id={serializer.instance.id}")

    def perform_destroy(self, instance):
        """删除媒体文件及其相关数据"""
        instance_id = instance.id
        logger.info(f"开始删除媒体文件及相关数据: id={instance_id}")
        logger.info(f"删除请求用户: {self.request.user.username} (ID: {self.request.user.id})")
        logger.info(f"文件所有者: {instance.user.username} (ID: {instance.user.id})")
        logger.info(f"用户认证状态: {self.request.user.is_authenticated}")
        logger.info(f"用户是否为管理员: {self.request.user.is_staff}")
        logger.info(f"请求Headers: {dict(self.request.headers)}")
        
        # 检查认证token
        auth_header = self.request.headers.get('Authorization', '')
        logger.info(f"认证头: {auth_header}")
        
        try:
            # 删除相关的分析任务
            from tasks.models import Task
            tasks = Task.objects.filter(media_file_id=instance_id)
            task_count = tasks.count()
            if task_count > 0:
                tasks.delete()
                logger.info(f"删除了 {task_count} 个相关分析任务")
            
            # 删除相关的地图数据点
            from map_data.models import MapPoint
            map_points = MapPoint.objects.filter(
                Q(title=instance.title) | 
                Q(latitude=instance.latitude, longitude=instance.longitude)
            )
            map_point_count = map_points.count()
            if map_point_count > 0:
                map_points.delete()
                logger.info(f"删除了 {map_point_count} 个相关地图数据点")
            
            # 删除媒体文件本身
            instance.delete()
            logger.info(f"成功删除媒体文件记录: id={instance_id}")
            
        except Exception as e:
            logger.error(f"删除媒体文件时发生错误: {str(e)}")
            raise

    @action(detail=False, methods=['post'], permission_classes=[AllowAny], parser_classes=[JSONParser])
    def distance_analysis(self, request):
        """距离分析：计算数据点之间的距离并生成可视化"""
        try:
            min_distance = float(request.data.get('minDistance', 2.5))
            max_distance = float(request.data.get('maxDistance', 3.0))
            output_dir = request.data.get('outputDir', 'distance_analysis')
            
            logger.info(f"开始距离分析: min={min_distance}km, max={max_distance}km, output={output_dir}")
            
            # 获取所有数据进行诊断
            all_files = self.get_queryset()
            total_count = all_files.count()
            with_coords = all_files.filter(latitude__isnull=False, longitude__isnull=False).count()
            completed = all_files.filter(analysis_status='completed').count()
            
            logger.info(f"数据统计: 总数={total_count}, 有坐标={with_coords}, 已分析={completed}")
            
            # 只获取已分析且有坐标的数据（与地图显示逻辑一致）
            media_files = self.get_queryset().filter(
                analysis_status='completed',
                latitude__isnull=False,
                longitude__isnull=False
            ).order_by('capture_time')
            
            valid_count = media_files.count()
            logger.info(f"符合条件的数据点: {valid_count} 个（已分析且有坐标）")
            
            if valid_count < 2:
                return Response({
                    'success': False,
                    'message': f'至少需要2个已分析且有坐标的数据点才能进行距离分析。当前状态：总数{total_count}个，有坐标{with_coords}个，已分析{completed}个，符合条件{valid_count}个。请先对数据执行AI分析。',
                    'debug_info': {
                        'total': total_count,
                        'with_coordinates': with_coords,
                        'analyzed': completed,
                        'valid_for_distance_analysis': valid_count
                    }
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 按月份分组数据
            monthly_data = self._group_data_by_month(media_files)
            
            # 创建输出目录
            output_path = os.path.join(settings.MEDIA_ROOT, 'analysis', output_dir)
            os.makedirs(output_path, exist_ok=True)
            
            results = []
            skipped_months = []
            
            for month_key, month_files in monthly_data.items():
                if len(month_files) < 2:
                    logger.info(f"跳过 {month_key}：只有 {len(month_files)} 个数据点（需要至少2个）")
                    skipped_months.append({
                        'month': month_key,
                        'data_points': len(month_files),
                        'reason': '数据点不足（需要至少2个点才能计算距离）'
                    })
                    continue
                    
                logger.info(f"处理 {month_key} 的 {len(month_files)} 个数据点")
                
                # 计算距离矩阵
                distances = self._calculate_distance_matrix(month_files)
                
                # 生成CSV文件（包含范围过滤）
                csv_file = self._generate_csv_file(month_key, distances, output_path, min_distance, max_distance)
                
                # 生成可视化图片
                png_file = self._generate_visualization(
                    month_key, month_files, distances, 
                    min_distance, max_distance, output_path
                )
                
                results.append({
                    'month': month_key,
                    'data_points': len(month_files),
                    'csv_file': csv_file,
                    'png_file': png_file,
                    'valid_connections': sum(1 for d in distances if min_distance <= d['distance'] <= max_distance)
                })
            
            return Response({
                'success': True,
                'message': f'距离分析完成，处理了 {len(results)} 个月的数据' + (f'，跳过 {len(skipped_months)} 个月（数据点不足）' if skipped_months else ''),
                'output_dir': output_dir,
                'parameters': {
                    'min_distance': min_distance,
                    'max_distance': max_distance
                },
                'data': {
                    'output_directory': output_dir,
                    'min_distance': min_distance,
                    'max_distance': max_distance,
                    'results': results,
                    'skipped_months': skipped_months,
                    'total_months': len(monthly_data),
                    'processed_months': len(results),
                    'skipped_months_count': len(skipped_months),
                    'total_data_points': media_files.count(),
                    'processed_data_points': sum(r['data_points'] for r in results)
                }
            })
            
        except Exception as e:
            logger.error(f"距离分析失败: {str(e)}", exc_info=True)
            return Response({
                'success': False,
                'message': f'距离分析失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _group_data_by_month(self, media_files):
        """按月份分组数据"""
        monthly_data = defaultdict(list)
        
        for media_file in media_files:
            # 使用拍摄时间，如果没有则使用创建时间
            date = media_file.capture_time or media_file.created_at
            month_key = date.strftime('%Y-%m')
            monthly_data[month_key].append(media_file)
        
        return dict(monthly_data)
    
    def _calculate_distance_matrix(self, media_files):
        """计算距离矩阵"""
        distances = []
        
        for i, file1 in enumerate(media_files):
            for j, file2 in enumerate(media_files[i+1:], i+1):
                distance = self._haversine_distance(
                    float(file1.latitude), float(file1.longitude),
                    float(file2.latitude), float(file2.longitude)
                )
                
                distances.append({
                    'point1_id': file1.id,
                    'point1_title': file1.title,
                    'point1_lat': float(file1.latitude),
                    'point1_lng': float(file1.longitude),
                    'point2_id': file2.id,
                    'point2_title': file2.title,
                    'point2_lat': float(file2.latitude),
                    'point2_lng': float(file2.longitude),
                    'distance': distance
                })
        
        return distances
    
    def _haversine_distance(self, lat1, lon1, lat2, lon2):
        """使用Haversine公式计算两点间距离（单位：km）"""
        R = 6371  # 地球半径（公里）
        
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def _generate_csv_file(self, month_key, distances, output_path, min_distance=0, max_distance=float('inf')):
        """生成CSV文件（可选择是否过滤距离范围）"""
        # 生成两个文件：完整数据 + 过滤后数据
        csv_filename_all = f"{month_key}_distances_all.csv"
        csv_filename_filtered = f"{month_key}_distances_filtered.csv"
        
        csv_filepath_all = os.path.join(output_path, csv_filename_all)
        csv_filepath_filtered = os.path.join(output_path, csv_filename_filtered)
        
        fieldnames = [
            'point1_id', 'point1_title', 'point1_lat', 'point1_lng',
            'point2_id', 'point2_title', 'point2_lat', 'point2_lng',
            'distance_km'
        ]
        
        # 生成完整数据CSV
        with open(csv_filepath_all, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for d in distances:
                writer.writerow({
                    'point1_id': d['point1_id'],
                    'point1_title': d['point1_title'],
                    'point1_lat': d['point1_lat'],
                    'point1_lng': d['point1_lng'],
                    'point2_id': d['point2_id'],
                    'point2_title': d['point2_title'],
                    'point2_lat': d['point2_lat'],
                    'point2_lng': d['point2_lng'],
                    'distance_km': round(d['distance'], 3)
                })
        
        # 生成过滤后数据CSV（只包含指定范围内的距离）
        filtered_distances = [d for d in distances if min_distance <= d['distance'] <= max_distance]
        
        with open(csv_filepath_filtered, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for d in filtered_distances:
                writer.writerow({
                    'point1_id': d['point1_id'],
                    'point1_title': d['point1_title'],
                    'point1_lat': d['point1_lat'],
                    'point1_lng': d['point1_lng'],
                    'point2_id': d['point2_id'],
                    'point2_title': d['point2_title'],
                    'point2_lat': d['point2_lat'],
                    'point2_lng': d['point2_lng'],
                    'distance_km': round(d['distance'], 3)
                })
        
        # 返回过滤后的文件名作为主要结果
        return csv_filename_filtered
    
    def _generate_visualization(self, month_key, media_files, distances, min_distance, max_distance, output_path):
        """生成地图可视化图片"""
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial']  # 支持中文
        plt.rcParams['axes.unicode_minus'] = False
        
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # 提取所有坐标
        lats = [float(f.latitude) for f in media_files]
        lngs = [float(f.longitude) for f in media_files]
        
        # 绘制数据点
        ax.scatter(lngs, lats, c='blue', s=50, alpha=0.7, zorder=5)
        
        # 为每个点添加海拔标签
        for i, media_file in enumerate(media_files):
            # 显示海拔，如果海拔为空则显示"N/A"
            altitude_text = f'{float(media_file.altitude):.1f}m' if media_file.altitude is not None else 'N/A'
            ax.annotate(altitude_text, 
                       (float(media_file.longitude), float(media_file.latitude)),
                       xytext=(5, 5), textcoords='offset points', fontsize=8,
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
        
        # 绘制连线
        connection_count = 0
        for d in distances:
            distance = d['distance']
            
            # 只显示在指定范围内的连线
            if min_distance <= distance <= max_distance:
                # 动态计算颜色阈值（基于用户设置的范围）
                range_size = max_distance - min_distance
                mid_point = min_distance + range_size * 0.6  # 60%作为分界点
                
                # 根据距离在用户范围内的位置选择颜色
                if distance >= mid_point:
                    color = 'red'      # 较远距离用红色
                    alpha = 0.8
                else:
                    color = 'orange'   # 较近距离用橙色
                    alpha = 0.6
                
                ax.plot([d['point1_lng'], d['point2_lng']], 
                       [d['point1_lat'], d['point2_lat']], 
                       color=color, alpha=alpha, linewidth=1.5, zorder=3)
                connection_count += 1
        
        # 设置标题和标签（动态显示用户设置的范围）
        range_size = max_distance - min_distance
        mid_point = min_distance + range_size * 0.6
        ax.set_title(f'{month_key} 数据点距离分析\n'
                    f'数据点: {len(media_files)}个, 有效连线: {connection_count}条\n'
                    f'距离范围: {min_distance}-{max_distance}km (红色: ≥{mid_point:.1f}km, 橙色: {min_distance}-{mid_point:.1f}km)', 
                    fontsize=14, pad=20)
        ax.set_xlabel('经度', fontsize=12)
        ax.set_ylabel('纬度', fontsize=12)
        
        # 设置网格
        ax.grid(True, alpha=0.3)
        
        # 自动调整坐标轴范围
        if lngs and lats:
            margin_lng = (max(lngs) - min(lngs)) * 0.1 or 0.001
            margin_lat = (max(lats) - min(lats)) * 0.1 or 0.001
            ax.set_xlim(min(lngs) - margin_lng, max(lngs) + margin_lng)
            ax.set_ylim(min(lats) - margin_lat, max(lats) + margin_lat)
        
        # 保存图片
        png_filename = f"{month_key}_visualization.png"
        png_filepath = os.path.join(output_path, png_filename)
        plt.tight_layout()
        plt.savefig(png_filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        return png_filename

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def upload_media_file(request):
    """
    处理媒体文件上传
    """
    try:
        print('开始处理文件上传请求...')
        print('请求头:', request.headers)
        print('请求数据:', request.data)
        print('请求文件:', request.FILES)

        # 获取上传的文件
        file = request.FILES.get('file')
        if not file:
            print('错误：没有文件被上传')
            return Response({'error': '没有文件被上传'}, status=status.HTTP_400_BAD_REQUEST)

        # 检查文件大小
        max_size = 500 * 1024 * 1024  # 500MB
        if file.size > max_size:
            print(f'错误：文件大小超出限制，当前大小: {file.size}，限制大小: {max_size}')
            return Response({'error': '文件大小超出限制'}, status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)

        # 检查文件类型
        allowed_types = ['image/jpeg', 'image/png', 'video/mp4']
        if file.content_type not in allowed_types:
            print(f'错误：不支持的文件类型: {file.content_type}')
            return Response({'error': '不支持的文件类型'}, status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

        # 获取其他表单数据
        title = request.data.get('title', file.name)
        file_type = request.data.get('type', 'image' if file.content_type.startswith('image/') else 'video')
        latitude = request.data.get('latitude')
        longitude = request.data.get('longitude')
        timestamp = request.data.get('timestamp', datetime.now().isoformat())

        print('文件信息:', {
            'name': file.name,
            'size': file.size,
            'content_type': file.content_type,
            'title': title,
            'file_type': file_type,
            'location': f"{latitude},{longitude}" if latitude and longitude else ""
        })

        # 创建媒体文件记录
        media_file = MediaFile.objects.create(
            title=title,
            file=file,
            file_type=file_type,
            size=file.size,
            location=f"{latitude},{longitude}" if latitude and longitude else "",
            user=request.user,
            analysis_status='pending'
        )

        print(f'文件上传成功，ID: {media_file.id}')

        # 返回创建的文件信息
        serializer = MediaFileSerializer(media_file, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    except Exception as e:
        print(f'上传过程中发生错误: {str(e)}')
        print(f'错误类型: {type(e)}')
        import traceback
        print(f'错误堆栈: {traceback.format_exc()}')
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def serve_media_file(request, filename, media_type):
    """
    提供媒体文件服务
    :param request: HTTP请求
    :param filename: 文件名
    :param media_type: 媒体类型（images或videos）
    :return: FileResponse
    """
    file_path = os.path.join(settings.MEDIA_ROOT, media_type, filename)
    
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'))
    else:
        return FileResponse(open(os.path.join(settings.MEDIA_ROOT, 'images', 'default.jpg'), 'rb'))
