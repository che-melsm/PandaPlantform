import os
import torch
import cv2
import numpy as np
from PIL import Image
from django.conf import settings
from pathlib import Path
from ultralytics import YOLO

class ModelService:
    """深度学习模型服务类"""
    
    def __init__(self):
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_path = os.path.join(settings.BASE_DIR, 'ml_models', 'model_files', 'best.pt')
        self.load_model()
    
    def load_model(self):
        """加载YOLOv11模型"""
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"模型文件不存在: {self.model_path}")
            
            # 使用ultralytics加载YOLOv11模型
            self.model = YOLO(self.model_path)
            # print(f"YOLOv11模型加载成功，使用设备: {self.device}")
        except Exception as e:
            # print(f"模型加载失败: {str(e)}")
            raise
    
    def preprocess_image(self, image_path):
        """预处理图像"""
        try:
            # 读取图像
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"无法读取图像: {image_path}")
            
            # 转换为RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            return image
        except Exception as e:
            # print(f"图像预处理失败: {str(e)}")
            raise
    
    def detect_objects(self, image_path):
        """使用YOLOv11进行目标检测"""
        try:
            # 预处理图像
            image = self.preprocess_image(image_path)
            
            # 执行推理
            results = self.model(image)
            
            # 处理结果
            detections = []
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = box.conf[0].cpu().numpy()
                    cls = box.cls[0].cpu().numpy()
                    cls_name = result.names[int(cls)]
                    
                    detection = {
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'confidence': float(conf),
                        'class': int(cls),
                        'class_name': cls_name
                    }
                    detections.append(detection)
            
            # 生成标注后的图像
            annotated_image = results[0].plot()
            annotated_image = cv2.cvtColor(annotated_image, cv2.COLOR_RGB2BGR)
            
            # 保存标注后的图像
            output_dir = os.path.join(settings.MEDIA_ROOT, 'annotated_images')
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"annotated_{Path(image_path).stem}.jpg")
            cv2.imwrite(output_path, annotated_image)
            
            # 返回相对于MEDIA_ROOT的路径，方便前端构建URL
            relative_path = os.path.relpath(output_path, settings.MEDIA_ROOT).replace('\\', '/')
            
            return {
                'detections': detections,
                'annotated_image': relative_path
            }
            
        except Exception as e:
            # print(f"目标检测失败: {str(e)}")
            raise
    
    def analyze_image(self, image_path):
        """使用YOLOv11分析图像"""
        try:
            # 执行目标检测
            detection_results = self.detect_objects(image_path)
            
            # 统计检测结果
            class_counts = {}
            for det in detection_results['detections']:
                class_name = det['class_name']
                class_counts[class_name] = class_counts.get(class_name, 0) + 1
            
            # 计算平均置信度，避免NaN
            detections = detection_results['detections']
            if detections:
                confidence_avg = float(np.mean([det['confidence'] for det in detections]))
            else:
                confidence_avg = 0.0
            
            # 生成分析报告
            # 确保annotated_image是相对路径
            annotated_image_path = detection_results['annotated_image']
            if os.path.isabs(annotated_image_path):
                # 如果是绝对路径，转换为相对路径
                annotated_image_path = os.path.relpath(annotated_image_path, settings.MEDIA_ROOT).replace('\\', '/')
            
            analysis_result = {
                'detection': {
                    'boxes': detections,
                    'class_counts': class_counts
                },
                'annotated_image': annotated_image_path,
                'summary': {
                    'total_objects': len(detections),
                    'classes_detected': list(class_counts.keys()),
                    'confidence_avg': confidence_avg
                }
            }
            
            return analysis_result
            
        except Exception as e:
            # print(f"图像分析失败: {str(e)}")
            raise 