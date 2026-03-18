#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度学习特征提取模块
Deep Learning feature extraction using ResNet
"""

import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from pathlib import Path
from typing import Dict, List, Optional
import numpy as np


class DeepLearningDetector:
    """基于深度学习的图片相似度检测器"""
    
    def __init__(self, model_name: str = 'resnet50'):
        """
        初始化深度学习检测器
        
        Args:
            model_name: 模型名称 (resnet18, resnet50, efficientnet_b0)
        """
        print("   🔄 正在加载深度学习模型...")
        
        # 选择模型
        if model_name == 'resnet18':
            self.model = models.resnet18(pretrained=True)
            self.feature_dim = 512
        elif model_name == 'resnet50':
            self.model = models.resnet50(pretrained=True)
            self.feature_dim = 2048
        else:
            self.model = models.resnet50(pretrained=True)
            self.feature_dim = 2048
        
        # 移除最后的分类层
        self.model = torch.nn.Sequential(*list(self.model.children())[:-1])
        self.model.eval()
        
        # 图像预处理
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        print("   ✓ 模型加载完成")
    
    def extract_feature(self, image_path: Path) -> Optional[np.ndarray]:
        """
        提取单张图片的特征向量
        
        Args:
            image_path: 图片路径
            
        Returns:
            特征向量 (numpy array)
        """
        try:
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # 转换为 tensor
                img_tensor = self.transform(img).unsqueeze(0)
                
                # 提取特征
                with torch.no_grad():
                    features = self.model(img_tensor)
                
                # 展平为向量
                return features.squeeze().numpy()
                
        except Exception as e:
            print(f"   ⚠️ 特征提取失败 {image_path.name}: {e}")
            return None
    
    def extract_features_batch(self, image_paths: List[Path]) -> List[Dict]:
        """
        批量提取图片特征
        
        Args:
            image_paths: 图片路径列表
            
        Returns:
            特征信息列表
        """
        results = []
        
        for path in image_paths:
            feature = self.extract_feature(path)
            if feature is not None:
                results.append({
                    'path': str(path),
                    'feature': feature
                })
        
        return results
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        计算余弦相似度
        
        Args:
            vec1: 第一个向量
            vec2: 第二个向量
            
        Returns:
            相似度 (-1 到 1)
        """
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def similarity_to_percent(self, similarity: float) -> float:
        """
        将相似度转换为百分制
        
        Args:
            similarity: -1 到 1 的相似度
            
        Returns:
            0-100 的相似度
        """
        # 将 [-1, 1] 映射到 [0, 100]
        return ((similarity + 1) / 2) * 100
    
    def compute_similarity(self, feature_dict1: Dict, feature_dict2: Dict) -> float:
        """
        计算两个图片的相似度
        
        Args:
            feature_dict1: 第一个图片的特征字典
            feature_dict2: 第二个图片的特征字典
            
        Returns:
            相似度 (0-100)
        """
        if 'feature' not in feature_dict1 or 'feature' not in feature_dict2:
            return 0.0
        
        similarity = self.cosine_similarity(
            feature_dict1['feature'],
            feature_dict2['feature']
        )
        
        return self.similarity_to_percent(similarity)
    
    def find_duplicates(self, feature_dicts: List[Dict], 
                       threshold: float = 90) -> List[List[Dict]]:
        """
        查找重复图片组
        
        Args:
            feature_dicts: 图片特征信息列表
            threshold: 相似度阈值
            
        Returns:
            重复图片组列表
        """
        n = len(feature_dicts)
        groups = []
        processed = set()
        
        for i in range(n):
            if i in processed:
                continue
            
            group = [feature_dicts[i]]
            
            for j in range(i + 1, n):
                if j in processed:
                    continue
                
                similarity = self.compute_similarity(feature_dicts[i], feature_dicts[j])
                
                if similarity >= threshold:
                    group.append(feature_dicts[j])
                    processed.add(j)
            
            if len(group) > 1:
                groups.append(group)
                processed.add(i)
        
        return groups
