#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块
Utility functions
"""

import os
import sys
from pathlib import Path
from typing import List, Optional
from colorama import Fore, Style, init

# 初始化 colorama
init(autoreset=True)


def scan_images(directory: Path, exclude_dirs: List[str] = None) -> List[Path]:
    """
    扫描文件夹中的所有图片文件
    
    Args:
        directory: 要扫描的目录
        exclude_dirs: 要排除的子目录列表
        
    Returns:
        图片文件路径列表
    """
    image_extensions = {
        '.jpg', '.jpeg', '.png', '.gif', '.bmp',
        '.webp', '.tiff', '.tif', '.heic', '.heif',
        '.JPG', '.JPEG', '.PNG', '.GIF', '.BMP',
        '.WEBP', '.TIFF', '.TIF', '.HEIC', '.HEIF'
    }
    
    images = []
    exclude_set = set(exclude_dirs) if exclude_dirs else set()
    
    for root, dirs, files in os.walk(directory):
        # 排除指定目录
        dirs[:] = [d for d in dirs if d not in exclude_set]
        
        for file in files:
            ext = Path(file).suffix.lower()
            if ext in image_extensions:
                images.append(Path(root) / file)
    
    return sorted(images)


def format_size(size_bytes: int) -> str:
    """
    格式化文件大小显示
    
    Args:
        size_bytes: 字节数
        
    Returns:
        格式化的字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def print_banner():
    """打印欢迎横幅"""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   {Fore.WHITE}🤖 AI 智能清理重复照片                                   {Fore.CYAN}║
║   {Fore.WHITE}AI-Powered Duplicate Photo Cleaner                   {Fore.CYAN}║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


def confirm_action(prompt: str) -> bool:
    """
    确认用户操作
    
    Args:
        prompt: 提示信息
        
    Returns:
        用户确认返回 True，否则返回 False
    """
    print(f"{Fore.YELLOW}{prompt} (y/n): {Style.RESET_ALL}", end=' ')
    response = input().lower().strip()
    return response in ['y', 'yes', '是', '确认']


def print_progress(current: int, total: int, prefix: str = '', 
                  suffix: str = '', length: int = 50):
    """
    打印进度条
    
    Args:
        current: 当前进度
        total: 总数
        prefix: 前缀
        suffix: 后缀
        length: 进度条长度
    """
    percent = current / total if total > 0 else 0
    filled = int(length * percent)
    bar = '█' * filled + '░' * (length - filled)
    
    print(f'\r{prefix} |{Fore.GREEN}{bar}{Style.RESET_ALL}| {percent:.1%} {suffix}', 
          end='', flush=True)
    
    if current >= total:
        print()


def print_error(message: str):
    """打印错误信息"""
    print(f"{Fore.RED}❌ {message}{Style.RESET_ALL}")


def print_success(message: str):
    """打印成功信息"""
    print(f"{Fore.GREEN}✓ {message}{Style.RESET_ALL}")


def print_warning(message: str):
    """打印警告信息"""
    print(f"{Fore.YELLOW}⚠️ {message}{Style.RESET_ALL}")


def print_info(message: str):
    """打印信息"""
    print(f"{Fore.BLUE}ℹ️ {message}{Style.RESET_ALL}")


def get_duplicate_stats(groups: List[List]) -> dict:
    """
    获取重复照片统计信息
    
    Args:
        groups: 重复照片组列表
        
    Returns:
        统计信息字典
    """
    total_groups = len(groups)
    total_duplicates = sum(len(group) - 1 for group in groups)
    total_size = sum(
        sum(os.path.getsize(img['path']) for img in group[1:])
        for group in groups if len(group) > 1
    )
    
    return {
        'total_groups': total_groups,
        'total_duplicates': total_duplicates,
        'total_size': total_size
    }
