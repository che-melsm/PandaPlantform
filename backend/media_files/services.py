import os
import cv2
import numpy as np
from PIL import Image
from django.conf import settings

class MediaFileAnalyzer:
    """媒体文件分析器"""

    def analyze_media_file(self, media_file):
        """分析媒体文件"""
        try:
            if media_file.file_type == 'image':
                return self.analyze_image(media_file)
            elif media_file.file_type == 'video':
                return self.analyze_video(media_file)
            else:
                return {'status': 'error', 'message': '不支持的文件类型'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def analyze_image(self, media_file):
        """分析图片"""
        try:
            image_path = os.path.join(settings.MEDIA_ROOT, media_file.file.name)
            image = Image.open(image_path)
            
            # 获取基本信息
            width, height = image.size
            format_type = image.format
            mode = image.mode
            
            # 计算平均颜色
            img_array = np.array(image)
            average_color = np.mean(img_array, axis=(0, 1)).tolist()
            
            result = {
                'status': 'success',
                'width': width,
                'height': height,
                'format': format_type,
                'mode': mode,
                'average_color': average_color,
            }
            
            # 保存分析结果
            media_file.analysis_result = result
            media_file.save()
            
            return result
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def analyze_video(self, media_file):
        """分析视频"""
        try:
            video_path = os.path.join(settings.MEDIA_ROOT, media_file.file.name)
            cap = cv2.VideoCapture(video_path)
            
            # 获取基本信息
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = frame_count / fps if fps > 0 else 0
            
            cap.release()
            
            result = {
                'status': 'success',
                'frame_count': frame_count,
                'fps': fps,
                'width': width,
                'height': height,
                'duration': duration,
            }
            
            # 保存分析结果
            media_file.analysis_result = result
            media_file.save()
            
            return result
        except Exception as e:
            return {'status': 'error', 'message': str(e)} 