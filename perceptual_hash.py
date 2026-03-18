#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
感知哈希算法实现
Perceptual Hashing algorithms for image similarity detection
"""

import os
import imagehash
from PIL import Image
from pathlib import Path
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed


class PerceptualHashDetector:
    """感知哈希检测器"""
    
    def __init__(self, hash_size: int = 8):
        """
        初始化检测器
        
        Args:
            hash_size: 哈希大小，默认 8x8
        """
        self.hash_size = hash_size
    
    def compute_hashes(self, image_path: Path) -> Dict[str, any]:
        """
        计算图片的各种感知哈希
        
        Args:
            image_path: 图片路径
            
        Returns:
            包含各种哈希值的字典
        """
        try:
            with Image.open(image_path) as img:
                # 转换为 RGB 模式
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                return {
                    'path': str(image_path),
                    'phash': str(imagehash.phash(img, hash_size=self.hash_size)),
                    'ahash': str(imagehash.ahash(img, hash_size=self.hash_size)),
                    'dhash': str(imagehash.dhash(img, hash_size=self.hash_size)),
                    'whash': str(imagehash.whash(img, hash_size=self.hash_size)),
                    'size': os.path.getsize(image_path),
                    'resolution': img.size
                }
        except Exception as e:
            print(f"   ⚠️ 处理失败 {image_path.name}: {e}")
            return None
    
    def compute_hashes_batch(self, image_paths: List[Path], 
                            workers: int = 4) -> List[Dict]:
        """
        批量计算图片哈希
        
        Args:
            image_paths: 图片路径列表
            workers: 并行线程数
            
        Returns:
            哈希信息列表
        """
        results = []
        
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {
                executor.submit(self.compute_hashes, path): path 
                for path in image_paths
            }
            
            for future in as_completed(futures):
                result = future.result()
                if result:
                    results.append(result)
        
        return results
    
    def hamming_distance(self, hash1: str, hash2: str) -> int:
        """
        计算两个哈希值的汉明距离
        
        Args:
            hash1: 第一个哈希值
            hash2: 第二个哈希值
            
        Returns:
            汉明距离
        """
        if len(hash1) != len(hash2):
            return float('inf')
        
        distance = sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
        return distance
    
    def similarity(self, hash1: str, hash2: str) -> float:
        """
        计算两个哈希值的相似度 (0-100)
        
        Args:
            hash1: 第一个哈希值
            hash2: 第二个哈希值
            
        Returns:
            相似度百分比
        """
        if not hash1 or not hash2:
            return 0.0
        
        max_len = max(len(hash1), len(hash2))
        if max_len == 0:
            return 0.0
        
        distance = self.hamming_distance(hash1, hash2)
        similarity = (1 - distance / max_len) * 100
        
        return round(similarity, 2)
    
    def compute_similarity(self, hash_dict1: Dict, hash_dict2: Dict) -> float:
        """
        计算两个图片的相似度（综合多种哈希）
        
        Args:
            hash_dict1: 第一个图片的哈希字典
            hash_dict2: 第二个图片的哈希字典
            
        Returns:
            综合相似度
        """
        similarities = []
        
        # 各种哈希的相似度
        for hash_type in ['phash', 'ahash', 'dhash', 'whash']:
            if hash_type in hash_dict1 and hash_type in hash_dict2:
                sim = self.similarity(hash_dict1[hash_type], hash_dict2[hash_type])
                similarities.append(sim)
        
        if not similarities:
            return 0.0
        
        # 返回平均相似度
        return sum(similarities) / len(similarities)
    
    def find_duplicates(self, hash_dicts: List[Dict], 
                       threshold: float = 90) -> List[List[Dict]]:
        """
        查找重复图片组
        
        Args:
            hash_dicts: 图片哈希信息列表
            threshold: 相似度阈值
            
        Returns:
            重复图片组列表
        """
        n = len(hash_dicts)
        groups = []
        processed = set()
        
        for i in range(n):
            if i in processed:
                continue
            
            group = [hash_dicts[i]]
            
            for j in range(i + 1, n):
                if j in processed:
                    continue
                
                similarity = self.compute_similarity(hash_dicts[i], hash_dicts[j])
                
                if similarity >= threshold:
                    group.append(hash_dicts[j])
                    processed.add(j)
            
            if len(group) > 1:
                groups.append(group)
                processed.add(i)
        
        return groups
    
    def exact_hash(self, image_path: Path) -> Optional[str]:
        """
        计算文件的 MD5 哈希（用于完全相同文件检测）
        
        Args:
            image_path: 图片路径
            
        Returns:
            MD5 哈希字符串
        """
        import hashlib
        
        try:
            with open(image_path, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except Exception:
            return None
