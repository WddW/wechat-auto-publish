#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号自动发布 - 配置文件
"""

import os
from pathlib import Path

# ==================== 基础配置 ====================
class Config:
    # 微信公众号配置（从环境变量读取）
    WECHAT_APPID = os.environ.get('WECHAT_APPID', '')
    WECHAT_SECRET = os.environ.get('WECHAT_SECRET', '')
    
    # API配置
    API_BASE_URL = "https://api.weixin.qq.com/cgi-bin"
    
    # 文件路径配置
    BASE_DIR = Path(__file__).parent
    ARTICLES_DIR = BASE_DIR / "articles"
    IMAGES_DIR = BASE_DIR / "images"
    LOGS_DIR = BASE_DIR / "logs"
    
    # 默认封面图
    DEFAULT_COVER_IMAGE = IMAGES_DIR / "default_cover.jpg"
    
    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # 文章默认配置
    DEFAULT_AUTHOR = "示例作者"
    DEFAULT_SHOW_COVER = 1
    DEFAULT_NEED_COMMENT = 0
    DEFAULT_ONLY_FANS_COMMENT = 0

# ==================== 环境变量覆盖 ====================
def load_from_env():
    """从环境变量加载配置"""
    config = Config()
    
    # 从环境变量读取微信公众号配置
    appid = os.environ.get('WECHAT_APPID')
    secret = os.environ.get('WECHAT_SECRET')
    
    if appid:
        config.WECHAT_APPID = appid
    if secret:
        config.WECHAT_SECRET = secret
    
    return config

# 创建配置实例
config = load_from_env()

# ==================== 目录初始化 ====================
def init_directories():
    """初始化必要的目录"""
    directories = [
        config.ARTICLES_DIR,
        config.IMAGES_DIR,
        config.LOGS_DIR
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"[OK] 目录已创建/确认: {directory}")

if __name__ == "__main__":
    print("微信公众号自动发布配置")
    print("=" * 50)
    print(f"AppID: {config.WECHAT_APPID[:8]}...")
    print(f"Secret: {config.WECHAT_SECRET[:8]}...")
    print(f"文章目录: {config.ARTICLES_DIR}")
    print(f"图片目录: {config.IMAGES_DIR}")
    print(f"日志目录: {config.LOGS_DIR}")
    
    # 初始化目录
    init_directories()