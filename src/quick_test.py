#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试脚本
"""

import sys
import os

# 设置编码
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("微信公众号自动发布工具 - 快速测试")
print("=" * 50)

# 1. 检查目录结构
print("\n1. 检查目录结构...")
from config import config

directories = [
    ("文章目录", config.ARTICLES_DIR),
    ("图片目录", config.IMAGES_DIR),
    ("日志目录", config.LOGS_DIR)
]

for name, path in directories:
    if path.exists():
        print(f"   [OK] {name}: {path}")
    else:
        print(f"   [创建] {name}: {path}")
        path.mkdir(parents=True, exist_ok=True)

# 2. 检查配置文件
print(f"\n2. 检查配置...")
print(f"   AppID: {config.WECHAT_APPID[:8]}...")
print(f"   Secret: {config.WECHAT_SECRET[:8]}...")

# 3. 测试API连接
print("\n3. 测试API连接...")
try:
    from wechat_api import WeChatAPIClient
    client = WeChatAPIClient()
    
    # 获取token
    token = client._get_access_token()
    print(f"   [OK] API连接成功")
    print(f"       Token: {token[:20]}...")
    
    # 获取素材数量
    images = client.get_material_list('image', count=2)
    print(f"   [OK] 素材库: {len(images)} 张图片")
    
    # 获取草稿数量
    drafts = client.get_drafts(count=2)
    print(f"   [OK] 草稿箱: {len(drafts)} 篇文章")
    
except Exception as e:
    print(f"   [ERROR] API测试失败: {e}")
    print(f"   可能原因:")
    print(f"   1. AppID或Secret错误")
    print(f"   2. IP地址不在白名单中")
    print(f"   3. 网络连接问题")

# 4. 检查文章文件
print("\n4. 检查文章文件...")
from pathlib import Path
articles_dir = config.ARTICLES_DIR
articles = list(articles_dir.glob("*.md")) + list(articles_dir.glob("*.markdown"))

if articles:
    print(f"   找到 {len(articles)} 篇文章:")
    for article in articles[:3]:  # 只显示前3篇
        print(f"     - {article.name}")
else:
    print(f"   没有找到文章文件")
    print(f"   使用命令创建文章: python publisher.py new '文章标题'")

# 5. 显示使用说明
print("\n" + "=" * 50)
print("使用说明:")
print("\n基本命令:")
print("  python publisher.py status          # 检查系统状态")
print("  python publisher.py list            # 列出所有文章")
print("  python publisher.py new '标题'      # 创建新文章")
print("  python publisher.py publish <文件>  # 发布文章")
print("  python publisher.py publish-all     # 批量发布")

print("\n发布示例:")
print("  # 发布文章（使用默认封面）")
print("  python publisher.py publish articles/示例文章.md")
print("")
print("  # 发布文章（指定封面图）")
print("  python publisher.py publish articles/示例文章.md --cover-image images/封面.jpg")
print("")
print("  # 试运行（不实际发布）")
print("  python publisher.py publish articles/示例文章.md --dry-run")

print("\n详细说明请查看 README.md 文件")