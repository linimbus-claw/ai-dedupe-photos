# AI 智能清理重复照片

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/AI-Repeat--Photo-Cleaner-orange.svg" alt="AI Dedupe">
</p>

🤖 基于**感知哈希 (Perceptual Hashing)** 和**深度学习**的智能重复照片检测与清理工具。

## ✨ 功能特性

- 🔍 **感知哈希算法** - 使用 pHash、dHash、aHash 检测视觉相似图片
- 🧠 **深度学习特征** - 基于 ResNet 提取图像特征进行相似度匹配
- 📊 **多维度检测** - 结合多种算法，综合判断重复/相似照片
- 🗑️ **安全删除** - 保留质量最好的照片，智能移动其他照片到回收站
- 📁 **批量处理** - 支持整个文件夹批量扫描和清理
- 📈 **可视化报告** - 生成详细的处理报告

## 🛠️ 安装

```bash
# 克隆项目
git clone https://github.com/linimbus-claw/ai-dedupe-photos.git
cd ai-dedupe-photos

# 创建虚拟环境 (可选)
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

## 🚀 使用方法

### 基础用法

```bash
# 扫描文件夹中的重复照片
python main.py --path /path/to/photos

# 预览重复照片（不删除）
python main.py --path /path/to/photos --preview

# 执行清理（删除重复照片）
python main.py --path /path/to/photos --delete

# 使用深度学习模式（更精确）
python main.py --path /path/to/photos --deep-learning

# 设置相似度阈值 (0-100, 默认 90)
python main.py --path /path/to/photos --threshold 85
```

### 高级选项

```bash
# 指定输出目录
python main.py --path /path/to/photos --output /path/to/output

# 排除特定文件夹
python main.py --path /path/to/photos --exclude "screenshots,temp"

# 生成详细报告
python main.py --path /path/to/photos --report report.json

# 仅检测完全相同的文件（快速模式）
python main.py --path /path/to/photos --exact-only
```

## 📊 工作流程

```
┌─────────────┐     ┌──────────────┐     ┌───────────────┐
│  加载照片   │ ──▶ │  特征提取    │ ──▶ │  相似度计算  │
└─────────────┘     └──────────────┘     └───────────────┘
                                                │
                    ┌──────────────┐            ▼
                    │   保留最佳   │     ┌───────────────┐
                    │   标记重复   │ ◀── │  分组聚类     │
                    └──────────────┘     └───────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │  安全删除/   │
                    │  移动到回收站 │
                    └──────────────┘
```

## 🧠 算法原理

### 1. 感知哈希 (Perceptual Hashing)

| 算法 | 原理 | 速度 | 准确率 |
|------|------|------|--------|
| **pHash** | DCT 变换后比较 | 慢 | 高 |
| **dHash** | 梯度差异比较 | 快 | 中 |
| **aHash** | 平均值比较 | 最快 | 中 |
| **ResNet** | 深度学习特征 | 最慢 | 最高 |

### 2. 质量评估

- **分辨率** - 保留分辨率更高的照片
- **文件大小** - 保留文件更大的照片
- **EXIF 完整性** - 优先保留带有完整 EXIF 信息的照片

## 📁 项目结构

```
ai-dedupe-photos/
├── main.py                 # 主程序入口
├── config.py               # 配置文件
├── perceptual_hash.py      # 感知哈希算法
├── deep_learning.py        # 深度学习特征提取
├── comparator.py          # 相似度比较器
├── image_quality.py       # 图像质量评估
├── utils.py               # 工具函数
├── requirements.txt       # 依赖列表
└── README.md              # 项目说明
```

## ⚙️ 配置说明

可以在 `config.py` 中修改默认配置：

```python
# 相似度阈值 (0-100)
SIMILARITY_THRESHOLD = 90

# 是否使用深度学习模式
USE_DEEP_LEARNING = False

# 保留照片质量标准
QUALITY_CRITERIA = ['resolution', 'filesize', 'exif']

# 删除模式: 'trash' (回收站) 或 'permanent' (永久删除)
DELETE_MODE = 'trash'
```

## 📝 示例输出

```
🔍 正在扫描文件夹: /path/to/photos
📷 已找到 150 张照片

🧠 正在提取特征...
✓ pHash 特征提取完成
✓ ResNet 特征提取完成

🔬 正在计算相似度...
✓ 发现 12 组重复照片

📊 处理报告:
  - 重复组数: 12
  - 重复照片数: 45
  - 保留照片数: 105
  - 预计释放空间: 1.2 GB

🗑️ 已将 45 张重复照片移动到回收站
✅ 清理完成!
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License - 请随意使用和修改。

---

⭐ 如果这个项目对你有帮助，请点个 Star！
