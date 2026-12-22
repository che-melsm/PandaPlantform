import os
import csv
import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.db.models import Q
from media_files.models import MediaFile
import numpy as np
from collections import defaultdict

class Command(BaseCommand):
    help = '分析数据点之间的距离并生成可视化'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            type=str,
            default='distance_analysis',
            help='输出目录路径'
        )
        parser.add_argument(
            '--min-distance',
            type=float,
            default=2.5,
            help='最小显示距离(km)'
        )
        parser.add_argument(
            '--max-distance',
            type=float,
            default=3.0,
            help='最大显示距离(km)'
        )

    def handle(self, *args, **options):
        output_dir = options['output_dir']
        min_distance = options['min_distance']
        max_distance = options['max_distance']
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'csv'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'visualizations'), exist_ok=True)
        
        self.stdout.write("开始分析数据点距离...")
        
        # 获取所有有位置信息的数据点
        data_points = MediaFile.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False,
            capture_time__isnull=False
        ).order_by('capture_time')
        
        if not data_points.exists():
            self.stdout.write(self.style.ERROR('没有找到包含位置信息的数据点'))
            return
        
        self.stdout.write(f"找到 {data_points.count()} 个数据点")
        
        # 按月份分组数据
        monthly_data = self.group_by_month(data_points)
        
        self.stdout.write(f"数据覆盖 {len(monthly_data)} 个月份")
        
        # 为每个月生成CSV和可视化
        for month_key, points in monthly_data.items():
            self.stdout.write(f"处理 {month_key} 的数据 ({len(points)} 个点)")
            
            # 计算距离矩阵
            distances = self.calculate_distance_matrix(points)
            
            # 生成CSV文件
            csv_path = os.path.join(output_dir, 'csv', f'distances_{month_key}.csv')
            self.generate_csv(points, distances, csv_path, min_distance, max_distance)
            
            # 生成可视化
            png_path = os.path.join(output_dir, 'visualizations', f'map_{month_key}.png')
            self.generate_visualization(points, distances, png_path, month_key, min_distance, max_distance)
        
        self.stdout.write(self.style.SUCCESS(f'分析完成！输出目录: {output_dir}'))

    def group_by_month(self, data_points):
        """按月份分组数据点"""
        monthly_data = defaultdict(list)
        
        for point in data_points:
            if point.capture_time:
                month_key = point.capture_time.strftime('%Y-%m')
                monthly_data[month_key].append({
                    'id': point.id,
                    'title': point.title,
                    'latitude': float(point.latitude),
                    'longitude': float(point.longitude),
                    'capture_time': point.capture_time,
                    'camera_id': point.camera_id or '',
                    'panda_count': point.panda_count or 0
                })
        
        return dict(monthly_data)

    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """
        计算两点间的大圆距离（米）
        使用Haversine公式
        """
        # 转换为弧度
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        
        # Haversine公式
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # 地球半径（米）
        r = 6371000
        
        return c * r

    def calculate_distance_matrix(self, points):
        """计算所有点之间的距离矩阵"""
        n = len(points)
        distances = []
        
        for i in range(n):
            for j in range(i + 1, n):
                p1, p2 = points[i], points[j]
                dist_meters = self.haversine_distance(
                    p1['latitude'], p1['longitude'],
                    p2['latitude'], p2['longitude']
                )
                dist_km = dist_meters / 1000.0
                
                distances.append({
                    'point1_id': p1['id'],
                    'point1_title': p1['title'],
                    'point1_lat': p1['latitude'],
                    'point1_lon': p1['longitude'],
                    'point1_camera': p1['camera_id'],
                    'point1_time': p1['capture_time'].strftime('%Y-%m-%d %H:%M:%S'),
                    'point2_id': p2['id'],
                    'point2_title': p2['title'],
                    'point2_lat': p2['latitude'],
                    'point2_lon': p2['longitude'],
                    'point2_camera': p2['camera_id'],
                    'point2_time': p2['capture_time'].strftime('%Y-%m-%d %H:%M:%S'),
                    'distance_km': round(dist_km, 3),
                    'distance_meters': round(dist_meters, 2)
                })
        
        return distances

    def generate_csv(self, points, distances, csv_path, min_distance, max_distance):
        """生成CSV文件"""
        # 过滤符合距离条件的数据
        filtered_distances = [
            d for d in distances 
            if min_distance <= d['distance_km'] <= max_distance
        ]
        
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'point1_id', 'point1_title', 'point1_lat', 'point1_lon', 'point1_camera', 'point1_time',
                'point2_id', 'point2_title', 'point2_lat', 'point2_lon', 'point2_camera', 'point2_time',
                'distance_km', 'distance_meters'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(filtered_distances)
        
        self.stdout.write(f"  CSV生成完成: {csv_path} ({len(filtered_distances)} 条记录)")

    def generate_visualization(self, points, distances, png_path, month_key, min_distance, max_distance):
        """生成地图可视化"""
        # 过滤符合距离条件的数据
        filtered_distances = [
            d for d in distances 
            if min_distance <= d['distance_km'] <= max_distance
        ]
        
        if not filtered_distances:
            self.stdout.write(f"  {month_key}: 没有符合条件的距离数据，跳过可视化")
            return
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 创建图形
        fig, ax = plt.subplots(1, 1, figsize=(12, 10))
        
        # 获取所有点的坐标范围
        lats = [p['latitude'] for p in points]
        lons = [p['longitude'] for p in points]
        
        lat_min, lat_max = min(lats), max(lats)
        lon_min, lon_max = min(lons), max(lons)
        
        # 添加边距
        lat_margin = (lat_max - lat_min) * 0.1
        lon_margin = (lon_max - lon_min) * 0.1
        
        ax.set_xlim(lon_min - lon_margin, lon_max + lon_margin)
        ax.set_ylim(lat_min - lat_margin, lat_max + lat_margin)
        
        # 绘制所有数据点
        for point in points:
            ax.scatter(point['longitude'], point['latitude'], 
                      c='blue', s=50, alpha=0.7, zorder=5)
            
            # 添加点标签
            ax.annotate(f"{point['camera_id']}", 
                       (point['longitude'], point['latitude']),
                       xytext=(5, 5), textcoords='offset points',
                       fontsize=8, alpha=0.8)
        
        # 绘制符合条件的连线
        for dist in filtered_distances:
            # 根据距离设置线条颜色
            if dist['distance_km'] >= 3.0:
                color = 'red'
                linewidth = 2
                alpha = 0.8
            else:  # 2.5-3.0km
                color = 'orange'
                linewidth = 1.5
                alpha = 0.6
            
            ax.plot([dist['point1_lon'], dist['point2_lon']], 
                   [dist['point1_lat'], dist['point2_lat']],
                   color=color, linewidth=linewidth, alpha=alpha, zorder=3)
            
            # 在连线中点添加距离标签
            mid_lon = (dist['point1_lon'] + dist['point2_lon']) / 2
            mid_lat = (dist['point1_lat'] + dist['point2_lat']) / 2
            ax.annotate(f"{dist['distance_km']:.1f}km", 
                       (mid_lon, mid_lat),
                       fontsize=8, ha='center', va='center',
                       bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.7),
                       zorder=4)
        
        # 设置标题和标签
        ax.set_title(f'{month_key} 数据点距离分析\n'
                    f'显示距离: {min_distance}-{max_distance}km '
                    f'(红色≥3km, 橙色2.5-3km)', 
                    fontsize=14, pad=20)
        ax.set_xlabel('经度', fontsize=12)
        ax.set_ylabel('纬度', fontsize=12)
        
        # 添加网格
        ax.grid(True, alpha=0.3)
        
        # 添加图例
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', 
                      markersize=8, label='数据点'),
            plt.Line2D([0], [0], color='red', linewidth=2, label='距离 ≥ 3km'),
            plt.Line2D([0], [0], color='orange', linewidth=1.5, label='距离 2.5-3km')
        ]
        ax.legend(handles=legend_elements, loc='upper right')
        
        # 添加统计信息
        stats_text = f'总点数: {len(points)}\n符合条件连线: {len(filtered_distances)}'
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
               verticalalignment='top', bbox=dict(boxstyle="round,pad=0.3", 
               facecolor='lightblue', alpha=0.8))
        
        # 保存图片
        plt.tight_layout()
        plt.savefig(png_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.stdout.write(f"  可视化生成完成: {png_path}")
