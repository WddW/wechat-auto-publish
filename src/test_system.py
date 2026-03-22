#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统测试脚本
验证微信公众号自动发布系统的各个组件
"""

import sys
import json
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def test_config():
    """测试配置模块"""
    print("1. 测试配置模块...")
    from config import config, init_directories
    
    print(f"   AppID: {config.WECHAT_APPID[:8]}...")
    print(f"   Secret: {config.WECHAT_SECRET[:8]}...")
    print(f"   文章目录: {config.ARTICLES_DIR}")
    print(f"   图片目录: {config.IMAGES_DIR}")
    print(f"   日志目录: {config.LOGS_DIR}")
    
    # 初始化目录
    init_directories()
    print("   ✅ 目录初始化完成")
    
    return True

def test_article_processor():
    """测试文章处理器"""
    print("\n2. 测试文章处理器...")
    from article_processor import ArticleProcessor
    
    processor = ArticleProcessor()
    
    # 列出文章
    articles = processor.list_articles()
    print(f"   找到 {len(articles)} 篇文章")
    
    if articles:
        # 处理第一篇文章
        try:
            article_data = processor.process_article_file(articles[0])
            print(f"   ✅ 文章处理成功: {article_data['title']}")
            print(f"      作者: {article_data['author']}")
            print(f"      摘要: {article_data['digest'][:50]}...")
            return True
        except Exception as e:
            print(f"   ❌ 文章处理失败: {e}")
            return False
    else:
        print("   ⚠ 没有找到文章文件")
        return True  # 这不是错误，只是没有文章

def test_wechat_api():
    """测试微信API客户端"""
    print("\n3. 测试微信API客户端...")
    from wechat_api import WeChatAPIClient
    
    try:
        client = WeChatAPIClient()
        
        # 测试连接
        token = client._get_access_token()
        print(f"   ✅ API连接成功 (token: {token[:20]}...)")
        
        # 测试获取素材列表
        images = client.get_material_list('image', count=2)
        print(f"   ✅ 获取到 {len(images)} 张图片素材")
        
        # 测试获取草稿列表
        drafts = client.get_drafts(count=2)
        print(f"   ✅ 获取到 {len(drafts)} 篇草稿")
        
        return True
        
    except Exception as e:
        print(f"   ❌ API测试失败: {e}")
        return False

def test_publisher():
    """测试发布器"""
    print("\n4. 测试发布器...")
    from publisher import ArticlePublisher
    
    try:
        publisher = ArticlePublisher()
        
        # 测试状态检查
        status = publisher.check_status()
        print(f"   ✅ 系统状态检查完成")
        print(f"      API连接: {'正常' if status['wechat_api']['connected'] else '异常'}")
        print(f"      素材数量: {status['wechat_api']['material_count']}")
        print(f"      草稿数量: {status['wechat_api']['draft_count']}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 发布器测试失败: {e}")
        return False

def create_test_article():
    """创建测试文章"""
    print("\n5. 创建测试文章...")
    from article_processor import ArticleProcessor
    
    processor = ArticleProcessor()
    
    try:
        article_path = processor.create_template_article("系统测试文章")
        print(f"   ✅ 测试文章创建成功: {article_path.name}")
        return article_path
    except Exception as e:
        print(f"   ❌ 创建测试文章失败: {e}")
        return None

def main():
    """主测试函数"""
    print("微信公众号自动发布系统测试")
    print("=" * 50)
    
    tests_passed = 0
    tests_total = 4
    
    # 运行测试
    if test_config():
        tests_passed += 1
    
    if test_article_processor():
        tests_passed += 1
    
    if test_wechat_api():
        tests_passed += 1
    
    if test_publisher():
        tests_passed += 1
    
    # 创建测试文章
    test_article = create_test_article()
    if test_article:
        print(f"\n📝 测试文章已创建: {test_article}")
        print("   编辑此文件后使用以下命令发布:")
        print(f"   python publisher.py publish \"{test_article}\" --dry-run")
    
    # 测试结果
    print("\n" + "=" * 50)
    print(f"测试完成: {tests_passed}/{tests_total} 项通过")
    
    if tests_passed == tests_total:
        print("✅ 所有测试通过！系统可以正常使用。")
        print("\n下一步:")
        print("1. 编辑测试文章内容")
        print("2. 运行试发布: python publisher.py publish <文章文件> --dry-run")
        print("3. 确认无误后正式发布")
    else:
        print("⚠ 部分测试未通过，请检查错误信息")
    
    print("\n完整使用说明请查看 README.md")

if __name__ == "__main__":
    main()