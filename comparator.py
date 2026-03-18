#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图像相似度比较器
Image similarity comparator
"""

import os
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from tqdm import tqdm

from config import Config
from perceptual_hash import PerceptualHashDetector
from deep_learning import DeepLearningDetector


class ImageComparator:
    """图像相似度比较器"""
    
    def __init__(self, detectors: List, config: Config):
        """
        初始化比较器
        
        Args:
            detectors: 检测器列表
            config: 配置对象
        """
        self.detectors = detectors
        self.config = config
    
    def extract_features(self, image_paths: List[Path]) -> List[Dict]:
        """
        提取所有图片的特征
        
        Args:
            image_paths: 图片路径列表
            
        Returns:
            特征信息列表
        """
        features = []
        
        # 使用进度条显示处理进度
        for path in tqdm(image_paths, desc="   提取特征", unit="张"):
            feature = self._extract_single_feature(path)
            if feature:
                features.append(feature)
        
        return features
    
    def _extract_single_feature(self, image_path: Path) -> Optional[Dict]:
        """
        提取单张图片的完整特征
        
        Args:
            image_path: 图片路径
            
        Returns:
            特征字典
        """
        try:
            # 基础信息
            feature = {
                'path': image_path,
                'size': os.path.getsize(image_path),
                'md5': self._compute_md5(image_path)
            }
            
            # 使用每个检测器提取特征
            for detector in self.detectors:
                if isinstance(detector, PerceptualHashDetector):
                    hashes = detector.compute_hashes(image_path)
                    if hashes:
                        feature['phash'] = hashes['phash']
                        feature['ahash'] = hashes['ahash']
                        feature['dhash'] = hashes['dhash']
                        feature['whash'] = hashes['whash']
                        feature['resolution'] = hashes['resolution']
                
                elif isinstance(detector, DeepLearningDetector):
                    dl_feature = detector.extract_feature(image_path)
                    if dl_feature is not None:
                        feature['dl_feature'] = dl_feature
            
            return feature
            
        except Exception as e:
            print(f"   ⚠️ 特征提取失败 {image_path.name}: {e}")
            return None
    
    def _compute_md5(self, file_path: Path) -> str:
        """
        计算文件 MD5
        
        Args:
            file_path: 文件路径
            
        Returns:
            MD5 哈希
        """
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def find_duplicates(self, features: List[Dict]) -> List[List[Dict]]:
        """
        查找重复图片组
        
        Args:
            features: 特征信息列表
            
        Returns:
            重复图片组列表
        """
        if self.config.exact_only:
            return self._find_exact_duplicates(features)
        else:
            return self._find_similar_duplicates(features)
    
    def _find_exact_duplicates(self, features: List[Dict]) -> List[List[Dict]]:
        """
        查找完全相同的文件（基于 MD5）
        
        Args:
            features: 特征信息列表
            
        Returns:
            重复文件组列表
        """
        md5_groups = {}
        
        for feature in features:
            md5 = feature.get('md5')
            if md5:
                if md5 not in md5_groups:
                    md5_groups[md5] = []
                md5_groups[md5].append(feature)
        
        # 返回有重复的文件组
        return [group for group in md5_groups.values() if len(group) > 1]
    
    def _find_similar_duplicates(self, features: List[Dict]) -> List[List[Dict]]:
        """
        查找相似图片组
        
        Args:
            features: 特征信息列表
            
        Returns:
            相似图片组列表
        """
        n = len(features)
        groups = []
        processed = set()
        threshold = self.config.similarity_threshold
        
        # 首先检查完全相同的文件
        exact_groups = self._find_exact_duplicates(features)
        for group in exact_groups:
            for f in group:
                processed.add(id(f))
            groups.append(group)
        
        # 然后查找相似的文件
        for i in range(n):
            if id(features[i]) in processed:
                continue
            
            group = [features[i]]
            
            for j in range(i + 1, n):
                if id(features[j]) in processed:
                    continue
                
                similarity = self._compute_combined_similarity(
                    features[i], features[j]
                )
                
                if similarity >= threshold:
                    group.append(features[j])
                    processed.add(id(features[j]))
            
            if len(group) > 1:
                groups.append(group)
                processed.add(id(features[i]))
        
        return groups
    
    def _compute_combined_similarity(self, feature1: Dict, feature2: Dict) -> float:
        """
        计算综合相似度
        
        Args:
            feature1: 第一个图片的特征
            feature2: 第二个图片的特征
            
        Returns:
            综合相似度 (0-100)
        """
        similarities = []
        
        # 1. 检查 MD5（完全相同）
        if feature1.get('md5') == feature2.get('md5'):
            return 100.0
        
        # 2. 感知哈希相似度
        ph_sim = self._compute_phash_similarity(feature1, feature2)
        if ph_sim > 0:
            similarities.append(('phash', ph_sim, 0.5))
        
        # 3. 深度学习特征相似度
        dl_sim = self._compute_dl_similarity(feature1, feature2)
        if dl_sim > 0:
            similarities.append(('dl', dl_sim, 0.5))
        
        if not similarities:
            return 0.0
        
        # 加权平均
        total_weight = sum(weight for _, _, weight in similarities)
        weighted_sum = sum(sim * weight for _, sim, weight in similarities)
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _compute_phash_similarity(self, feature1: Dict, feature2: Dict) -> float:
        """
        计算感知哈希相似度
        
        Args:
            feature1: 第一个图片的特征
            feature2: 第二个图片的特征
            
        Returns:
            相似度 (0-100)
        """
        detector = PerceptualHashDetector()
        similarities = []
        
        for hash_type in ['phash', 'ahash', 'dhash', 'whash']:
            h1 = feature1.get(hash_type)
            h2 = feature2.get(hash_type)
            if h1 and h2:
                sim = detector.similarity(h1, h2)
                similarities.append(sim)
        
        return sum(similarities) / len(similarities) if similarities else 0.0
    
    def _compute_dl_similarity(self, feature1: Dict, feature2: Dict) -> float:
        """
        计算深度学习特征相似度
        
        Args:
            feature1: 第一个图片的特征
            feature2: 第二个图片的特征
            
        Returns:
            相似度 (0-100)
        """
        f1 = feature1.get('dl_feature')
        f2 = feature2.get('dl_feature')
        
        if f1 is None or f2 is None:
            return 0.0
        
        detector = DeepLearningDetector.__new__(DeepLearningDetector)
        similarity = detector.cosine_similarity(f1, f2)
        return detector.similarity_to_percent(similarity)
