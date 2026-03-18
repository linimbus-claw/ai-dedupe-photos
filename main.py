#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 智能清理重复照片 - 主程序入口
Main entry point for AI-powered duplicate photo cleaner
"""

import os
import sys
import argparse
from pathlib import Path
from typing import List, Optional

from config import Config
from perceptual_hash import PerceptualHashDetector
from deep_learning import DeepLearningDetector
from comparator import ImageComparator
from image_quality import ImageQualityEvaluator
from utils import (
    scan_images,
    format_size,
    print_banner,
    confirm_action
)


def main():
    """主程序入口"""
    parser = argparse.ArgumentParser(
        description='AI 智能清理重复照片 - 基于感知哈希和深度学习的重复照片检测工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python main.py --path /path/to/photos                    # 扫描重复照片
  python main.py --path /path/to/photos --preview          # 预览重复照片
  python main.py --path /path/to/photos --delete           # 删除重复照片
  python main.py --path /path/to/photos --deep-learning    # 使用深度学习模式
  python main.py --path /path/to/photos --threshold 85     # 设置相似度阈值
        '''
    )
    
    parser.add_argument('--path', '-p', type=str, required=True,
                        help='要扫描的照片文件夹路径')
    parser.add_argument('--preview', action='store_true',
                        help='仅预览重复照片，不执行删除')
    parser.add_argument('--delete', '-d', action='store_true',
                        help='删除重复照片（默认移动到回收站）')
    parser.add_argument('--deep-learning', '-dl', action='store_true',
                        help='使用深度学习模式（更精确但较慢）')
    parser.add_argument('--threshold', '-t', type=int, default=90,
                        help='相似度阈值 (0-100, 默认 90)')
    parser.add_argument('--output', '-o', type=str,
                        help='输出目录（用于移动重复照片）')
    parser.add_argument('--exclude', type=str,
                        help='排除的文件夹名称，逗号分隔（如: screenshots,temp）')
    parser.add_argument('--report', '-r', type=str,
                        help='生成详细报告文件路径（JSON格式）')
    parser.add_argument('--exact-only', action='store_true',
                        help='仅检测完全相同的文件（快速模式）')
    parser.add_argument('--permanent', action='store_true',
                        help='永久删除（不移动到回收站）')
    
    args = parser.parse_args()
    
    # 打印欢迎横幅
    print_banner()
    
    # 验证路径
    target_path = Path(args.path)
    if not target_path.exists():
        print(f"❌ 错误: 路径不存在: {args.path}")
        sys.exit(1)
    
    if not target_path.is_dir():
        print(f"❌ 错误: 路径不是文件夹: {args.path}")
        sys.exit(1)
    
    # 解析排除项
    exclude_dirs = []
    if args.exclude:
        exclude_dirs = [d.strip() for d in args.exclude.split(',')]
    
    # 初始化配置
    config = Config(
        similarity_threshold=args.threshold,
        use_deep_learning=args.deep_learning,
        delete_mode='permanent' if args.permanent else 'trash',
        exclude_dirs=exclude_dirs,
        exact_only=args.exact_only
    )
    
    print(f"🔍 正在扫描文件夹: {target_path.absolute()}")
    print(f"   相似度阈值: {args.threshold}%")
    print(f"   深度学习模式: {'开启' if args.deep_learning else '关闭'}")
    if exclude_dirs:
        print(f"   排除文件夹: {', '.join(exclude_dirs)}")
    print()
    
    # 扫描图片
    images = scan_images(target_path, exclude_dirs)
    if not images:
        print("⚠️ 未找到任何图片文件")
        sys.exit(0)
    
    print(f"📷 已找到 {len(images)} 张照片\n")
    
    # 初始化检测器
    detectors = []
    if args.exact_only:
        print("🚀 快速模式: 仅检测完全相同的文件")
    else:
        print("🧠 正在初始化检测器...")
        ph_detector = PerceptualHashDetector()
        detectors.append(ph_detector)
        print("   ✓ 感知哈希检测器已加载")
        
        if args.deep_learning:
            try:
                dl_detector = DeepLearningDetector()
                detectors.append(dl_detector)
                print("   ✓ 深度学习检测器已加载")
            except Exception as e:
                print(f"   ⚠️ 深度学习检测器加载失败: {e}")
                print("   回退到仅使用感知哈希模式")
    
    # 创建比较器
    comparator = ImageComparator(detectors, config)
    
    # 提取特征
    print("\n🧠 正在提取特征...")
    features = comparator.extract_features(images)
    print(f"   ✓ 特征提取完成，共 {len(features)} 张图片\n")
    
    # 计算相似度并分组
    print("🔬 正在计算相似度...")
    duplicate_groups = comparator.find_duplicates(features)
    
    if not duplicate_groups:
        print("\n✅ 未发现重复照片！")
        sys.exit(0)
    
    # 显示结果
    print(f"\n📊 发现 {len(duplicate_groups)} 组重复照片\n")
    
    # 评估质量并决定保留哪张
    quality_evaluator = ImageQualityEvaluator()
    total_duplicates = 0
    total_size = 0
    
    for i, group in enumerate(duplicate_groups, 1):
        print(f"  第 {i} 组 ({len(group)} 张):")
        
        # 按质量排序
        ranked = quality_evaluator.rank_by_quality(group)
        
        # 显示组内照片
        for rank, img_info in enumerate(ranked, 1):
            marker = "✓ 保留" if rank == 1 else "  删除"
            size_str = format_size(img_info['size'])
            print(f"    {marker} [{img_info['resolution']}] {size_str} {img_info['path'].name}")
            
            if rank > 1:
                total_duplicates += 1
                total_size += img_info['size']
        print()
    
    print(f"\n📈 统计信息:")
    print(f"   - 重复组数: {len(duplicate_groups)}")
    print(f"   - 重复照片数: {total_duplicates}")
    print(f"   - 保留照片数: {len(images) - total_duplicates}")
    print(f"   - 预计释放空间: {format_size(total_size)}")
    
    # 预览模式
    if args.preview:
        print("\n🔍 预览模式: 未执行任何删除操作")
        print("   使用 --delete 参数执行删除")
        sys.exit(0)
    
    # 删除模式
    if args.delete:
        print("\n⚠️ 即将删除重复照片")
        if not args.permanent:
            print("   照片将被移动到回收站（可使用 --permanent 永久删除）")
        
        if not confirm_action("确认继续?"):
            print("\n❌ 操作已取消")
            sys.exit(0)
        
        # 执行删除
        deleted_count = 0
        for group in duplicate_groups:
            ranked = quality_evaluator.rank_by_quality(group)
            # 保留第一张，删除其余
            for img_info in ranked[1:]:
                try:
                    if args.permanent:
                        os.remove(img_info['path'])
                    else:
                        from send2trash import send2trash
                        send2trash(str(img_info['path']))
                    deleted_count += 1
                except Exception as e:
                    print(f"   ❌ 删除失败 {img_info['path']}: {e}")
        
        print(f"\n🗑️ 已处理 {deleted_count} 张重复照片")
        if not args.permanent:
            print("   照片已移动到回收站")
        print("\n✅ 清理完成!")
    else:
        print("\n💡 提示: 使用 --delete 参数执行删除操作")
        print("   使用 --preview 参数仅预览不删除")
    
    # 生成报告
    if args.report:
        import json
        report = {
            'total_images': len(images),
            'duplicate_groups': len(duplicate_groups),
            'duplicate_count': total_duplicates,
            'space_saved': total_size,
            'groups': [
                {
                    'images': [
                        {
                            'path': str(img['path']),
                            'size': img['size'],
                            'resolution': img['resolution']
                        }
                        for img in group
                    ],
                    'keep': str(quality_evaluator.rank_by_quality(group)[0]['path'])
                }
                for group in duplicate_groups
            ]
        }
        
        with open(args.report, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\n📝 报告已保存: {args.report}")


if __name__ == '__main__':
    main()
