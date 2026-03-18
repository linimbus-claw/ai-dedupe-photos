#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件
Configuration for AI Dedupe Photos
"""

from typing import List


class Config:
    """配置类"""
    
    def __init__(
        self,
        similarity_threshold: int = 90,
        use_deep_learning: bool = False,
        delete_mode: str = 'trash',
        exclude_dirs: List[str] = None,
        exact_only: bool = False
    ):
        """
        初始化配置
        
        Args:
            similarity_threshold: 相似度阈值 (0-100)
            use_deep_learning: 是否使用深度学习模式
            delete_mode: 删除模式 ('trash' 或 'permanent')
            exclude_dirs: 排除的文件夹列表
            exact_only: 是否仅检测完全相同的文件
        """
        self.similarity_threshold = similarity_threshold
        self.use_deep_learning = use_deep_learning
        self.delete_mode = delete_mode
        self.exclude_dirs = exclude_dirs or []
        self.exact_only = exact_only
        
        # 支持的图片格式
        self.supported_formats = {
            '.jpg', '.jpeg', '.png', '.gif', '.bmp', 
            '.webp', '.tiff', '.tif', '.heic', '.heif'
        }
        
        # 质量评估权重
        self.quality_weights = {
            'resolution': 0.4,
            'filesize': 0.3,
            'exif': 0.3
        }
    
    def to_dict(self):
        """转换为字典"""
        return {
            'similarity_threshold': self.similarity_threshold,
            'use_deep_learning': self.use_deep_learning,
            'delete_mode': self.delete_mode,
            'exclude_dirs': self.exclude_dirs,
            'exact_only': self.exact_only
        }


# 默认配置实例
default_config = Config()
