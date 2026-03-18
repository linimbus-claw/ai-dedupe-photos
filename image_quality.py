#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图像质量评估模块
Image quality evaluation
"""

import os
from pathlib import Path
from typing import Dict, List
from PIL import Image
from PIL.ExifTags import TAGS


class ImageQualityEvaluator:
    """图像质量评估器"""
    
    def __init__(self):
        """初始化评估器"""
        pass
    
    def evaluate(self, image_path: Path) -> Dict:
        """
        评估单张图片的质量
        
        Args:
            image_path: 图片路径
            
        Returns:
            质量评估结果
        """
        quality = {
            'path': image_path,
            'size': os.path.getsize(image_path),
            'resolution': (0, 0),
            'pixel_count': 0,
            'has_exif': False,
            'exif_count': 0,
            'score': 0
        }
        
        try:
            with Image.open(image_path) as img:
                quality['resolution'] = img.size
                quality['pixel_count'] = img.size[0] * img.size[1]
                
                # 检查 EXIF
                try:
                    exif = img._getexif()
                    if exif:
                        quality['has_exif'] = True
                        quality['exif_count'] = len(exif)
                except:
                    pass
        except:
            pass
        
        # 计算综合质量分数
        quality['score'] = self._calculate_score(quality)
        
        return quality
    
    def _calculate_score(self, quality: Dict) -> float:
        """
        计算综合质量分数
        
        Args:
            quality: 质量评估结果
            
        Returns:
            质量分数
        """
        score = 0
        
        # 分辨率权重 (40%)
        resolution_score = min(quality['pixel_count'] / (1920 * 1080), 1.0) * 40
        score += resolution_score
        
        # 文件大小权重 (30%)
        size_score = min(quality['size'] / (1024 * 1024), 1.0) * 30  # 1MB 为满分
        score += size_score
        
        # EXIF 完整性权重 (30%)
        exif_score = 30 if quality['has_exif'] else 0
        score += exif_score
        
        return score
    
    def rank_by_quality(self, image_infos: List[Dict]) -> List[Dict]:
        """
        按质量对图片进行排序
        
        Args:
            image_infos: 图片信息列表
            
        Returns:
            按质量排序后的列表（质量好的在前）
        """
        # 为每个图片评估质量
        evaluated = []
        for info in image_infos:
            quality = self.evaluate(info['path'])
            evaluated.append({**info, **quality})
        
        # 按质量分数降序排序
        evaluated.sort(key=lambda x: x['score'], reverse=True)
        
        return evaluated
    
    def get_best_image(self, image_infos: List[Dict]) -> Dict:
        """
        获取质量最好的图片
        
        Args:
            image_infos: 图片信息列表
            
        Returns:
            质量最好的图片信息
        """
        ranked = self.rank_by_quality(image_infos)
        return ranked[0] if ranked else None
    
    def format_resolution(self, resolution: tuple) -> str:
        """
        格式化分辨率显示
        
        Args:
            resolution: (宽, 高) 元组
            
        Returns:
            格式化的分辨率字符串
        """
        width, height = resolution
        
        # 常见分辨率命名
        resolutions = {
            (3840, 2160): '4K',
            (2560, 1440): '2K',
            (1920, 1080): '1080p',
            (1280, 720): '720p',
            (640, 480): '480p',
        }
        
        for res, name in resolutions.items():
            if width >= res[0] and height >= res[1]:
                return name
        
        return f"{width}x{height}"
