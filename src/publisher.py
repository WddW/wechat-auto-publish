#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文章发布器
主发布逻辑和命令行接口
"""

import sys
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

from config import config
from wechat_api import get_client, WeChatAPIError
from article_processor import ArticleProcessor

logger = logging.getLogger(__name__)

class ArticlePublisher:
    """文章发布器"""
    
    def __init__(self):
        self.client = get_client()
        self.processor = ArticleProcessor()
        self.setup_logging()
    
    def setup_logging(self):
        """设置日志"""
        log_file = config.LOGS_DIR / f"publish_{datetime.now().strftime('%Y%m%d')}.log"
        
        # 创建日志处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(config.LOG_FORMAT)
        file_handler.setFormatter(file_formatter)
        
        # 添加到根日志记录器
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        root_logger.addHandler(file_handler)
        
        # 添加控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        logger.info(f"日志文件: {log_file}")
    
    def publish_article(self, article_file: Path, 
                       cover_image: Optional[Path] = None,
                       cover_image_name: Optional[str] = None,
                       dry_run: bool = False) -> Dict:
        """
        发布单篇文章
        
        Args:
            article_file: 文章文件路径
            cover_image: 封面图路径
            cover_image_name: 封面图名称（素材库中）
            dry_run: 试运行，不实际发布
            
        Returns:
            发布结果字典
        """
        logger.info(f"开始发布文章: {article_file.name}")
        
        result = {
            'success': False,
            'article_file': str(article_file),
            'article_title': '',
            'draft_id': None,
            'cover_image_used': None,
            'error': None,
            'timestamp': datetime.now().isoformat(),
            'dry_run': dry_run
        }
        
        try:
            # 1. 处理文章
            article_data = self.processor.process_article_file(
                article_file, cover_image, cover_image_name
            )
            result['article_title'] = article_data['title']
            
            if dry_run:
                logger.info(f"试运行模式，不实际发布")
                result['success'] = True
                result['message'] = "试运行完成"
                return result
            
            # 2. 获取或上传封面图
            thumb_media_id = None
            
            if cover_image and cover_image.exists():
                # 上传新图片
                logger.info(f"上传封面图: {cover_image.name}")
                thumb_media_id = self.client.upload_image(cover_image)
                result['cover_image_used'] = f"uploaded:{cover_image.name}"
                
            elif cover_image_name:
                # 使用素材库中指定名称的图片
                logger.info(f"使用素材库图片: {cover_image_name}")
                thumb_media_id = self.client.get_image_material_id(cover_image_name)
                result['cover_image_used'] = f"material:{cover_image_name}"
                
            else:
                # 使用素材库中第一张图片
                logger.info("使用素材库第一张图片")
                thumb_media_id = self.client.get_image_material_id()
                result['cover_image_used'] = "material:first"
            
            if not thumb_media_id:
                raise WeChatAPIError("无法获取封面图media_id")
            
            # 3. 创建文章数据结构
            article = self.client.create_article(
                title=article_data['title'],
                content=article_data['content'],
                thumb_media_id=thumb_media_id,
                author=article_data['author'],
                digest=article_data['digest'],
                content_source_url=article_data['content_source_url'],
                show_cover_pic=article_data['show_cover_pic'],
                need_open_comment=article_data['need_open_comment'],
                only_fans_can_comment=article_data['only_fans_can_comment']
            )
            
            # 4. 发布到草稿箱
            logger.info(f"发布到草稿箱: {article_data['title']}")
            draft_id = self.client.add_draft([article])
            
            result['success'] = True
            result['draft_id'] = draft_id
            result['message'] = f"文章发布成功，草稿ID: {draft_id}"
            
            logger.info(f"[OK] 文章发布成功: {article_data['title']} -> {draft_id}")
            
            # 5. 记录发布日志
            self.record_publish_log(result)
            
        except Exception as e:
            error_msg = f"发布失败: {e}"
            logger.error(error_msg, exc_info=True)  # 添加异常堆栈信息
            result['error'] = str(e)
            result['message'] = error_msg
            
            # 记录错误日志
            self.record_publish_log(result)
        
        return result
    
    def publish_multiple_articles(self, article_files: List[Path], 
                                cover_image: Optional[Path] = None,
                                cover_image_name: Optional[str] = None,
                                dry_run: bool = False) -> List[Dict]:
        """
        发布多篇文章
        
        Args:
            article_files: 文章文件路径列表
            cover_image: 封面图路径
            cover_image_name: 封面图名称
            dry_run: 试运行模式
            
        Returns:
            发布结果列表
        """
        logger.info(f"开始批量发布 {len(article_files)} 篇文章")
        
        results = []
        for i, article_file in enumerate(article_files, 1):
            logger.info(f"发布第 {i}/{len(article_files)} 篇: {article_file.name}")
            
            result = self.publish_article(
                article_file, cover_image, cover_image_name, dry_run
            )
            results.append(result)
            
            # 短暂延迟，避免API限制
            if not dry_run and i < len(article_files):
                import time
                time.sleep(1)
        
        # 统计结果
        success_count = sum(1 for r in results if r['success'])
        logger.info(f"批量发布完成: {success_count}/{len(results)} 篇成功")
        
        return results
    
    def record_publish_log(self, result: Dict):
        """记录发布日志"""
        log_file = config.LOGS_DIR / "publish_history.jsonl"
        
        # 确保日志文件存在
        if not log_file.exists():
            log_file.write_text('', encoding='utf-8')
        
        # 转换所有路径对象为字符串
        serializable_result = {}
        for key, value in result.items():
            if hasattr(value, '__str__'):
                # 如果是Path对象或其他可转换为字符串的对象
                serializable_result[key] = str(value)
            else:
                serializable_result[key] = value
        
        # 追加日志
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(serializable_result, ensure_ascii=False) + '\n')
    
    def get_publish_history(self, limit: int = 50) -> List[Dict]:
        """获取发布历史"""
        log_file = config.LOGS_DIR / "publish_history.jsonl"
        
        if not log_file.exists():
            return []
        
        history = []
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    try:
                        history.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        
        # 按时间倒序排序
        history.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        return history[:limit]
    
    def check_status(self) -> Dict:
        """检查系统状态"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'config': {
                'appid': config.WECHAT_APPID[:8] + '...',
                'articles_dir': str(config.ARTICLES_DIR),
                'images_dir': str(config.IMAGES_DIR),
                'logs_dir': str(config.LOGS_DIR)
            },
            'wechat_api': {
                'connected': False,
                'token_valid': False,
                'material_count': 0,
                'draft_count': 0
            },
            'local_files': {
                'articles_count': 0,
                'images_count': 0,
                'log_files': 0
            }
        }
        
        try:
            # 测试API连接
            token = self.client._get_access_token()
            status['wechat_api']['connected'] = True
            status['wechat_api']['token_valid'] = True
            
            # 获取素材数量
            images = self.client.get_material_list('image', count=1)
            status['wechat_api']['material_count'] = len(images)
            
            # 获取草稿数量
            drafts = self.client.get_drafts(count=1)
            status['wechat_api']['draft_count'] = len(drafts)
            
        except Exception as e:
            status['wechat_api']['error'] = str(e)
        
        # 统计本地文件
        if config.ARTICLES_DIR.exists():
            articles = list(config.ARTICLES_DIR.glob("*.md")) + list(config.ARTICLES_DIR.glob("*.markdown"))
            status['local_files']['articles_count'] = len(articles)
        
        if config.IMAGES_DIR.exists():
            images = list(config.IMAGES_DIR.glob("*.jpg")) + list(config.IMAGES_DIR.glob("*.png")) + list(config.IMAGES_DIR.glob("*.jpeg"))
            status['local_files']['images_count'] = len(images)
        
        if config.LOGS_DIR.exists():
            logs = list(config.LOGS_DIR.glob("*.log")) + list(config.LOGS_DIR.glob("*.jsonl"))
            status['local_files']['log_files'] = len(logs)
        
        return status

def main():
    """命令行主函数"""
    parser = argparse.ArgumentParser(
        description='微信公众号自动发布工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 发布单篇文章
  python publisher.py publish article.md
  
  # 发布单篇文章并指定封面图
  python publisher.py publish article.md --cover-image cover.jpg
  
  # 使用素材库中的图片作为封面
  python publisher.py publish article.md --cover-image-name "封面图"
  
  # 批量发布所有文章
  python publisher.py publish-all
  
  # 试运行（不实际发布）
  python publisher.py publish article.md --dry-run
  
  # 检查系统状态
  python publisher.py status
  
  # 列出所有文章
  python publisher.py list
  
  # 创建模板文章
  python publisher.py new "文章标题"
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # publish 命令
    publish_parser = subparsers.add_parser('publish', help='发布单篇文章')
    publish_parser.add_argument('article', help='文章文件路径')
    publish_parser.add_argument('--cover-image', help='封面图路径')
    publish_parser.add_argument('--cover-image-name', help='封面图名称（素材库中）')
    publish_parser.add_argument('--dry-run', action='store_true', help='试运行模式')
    
    # publish-all 命令
    publish_all_parser = subparsers.add_parser('publish-all', help='批量发布所有文章')
    publish_all_parser.add_argument('--cover-image', help='封面图路径')
    publish_all_parser.add_argument('--cover-image-name', help='封面图名称（素材库中）')
    publish_all_parser.add_argument('--dry-run', action='store_true', help='试运行模式')
    
    # status 命令
    subparsers.add_parser('status', help='检查系统状态')
    
    # list 命令
    subparsers.add_parser('list', help='列出所有文章')
    
    # new 命令
    new_parser = subparsers.add_parser('new', help='创建模板文章')
    new_parser.add_argument('title', nargs='?', help='文章标题')
    
    # history 命令
    subparsers.add_parser('history', help='查看发布历史')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 初始化发布器
    publisher = ArticlePublisher()
    
    try:
        if args.command == 'publish':
            article_file = Path(args.article)
            cover_image = Path(args.cover_image) if args.cover_image else None
            
            result = publisher.publish_article(
                article_file, cover_image, args.cover_image_name, args.dry_run
            )
            
            print("\n发布结果:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
            
            if result['success']:
                print(f"\n[OK] 发布成功!")
                if result['draft_id']:
                    print(f"   草稿ID: {result['draft_id']}")
            else:
                print(f"\n[ERROR] 发布失败: {result.get('error')}")
        
        elif args.command == 'publish-all':
            processor = ArticleProcessor()
            articles = processor.list_articles()
            
            if not articles:
                print("[ERROR] 没有找到文章文件")
                return
            
            print(f"找到 {len(articles)} 篇文章:")
            for article in articles:
                print(f"  - {article.name}")
            
            confirm = input(f"\n确认发布以上 {len(articles)} 篇文章？(y/N): ")
            if confirm.lower() != 'y':
                print("取消发布")
                return
            
            cover_image = Path(args.cover_image) if args.cover_image else None
            
            results = publisher.publish_multiple_articles(
                articles, cover_image, args.cover_image_name, args.dry_run
            )
            
            # 显示结果摘要
            success_count = sum(1 for r in results if r['success'])
            print(f"\n发布完成: {success_count}/{len(results)} 篇成功")
            
            for i, result in enumerate(results, 1):
                status = "[OK]" if result['success'] else "[ERROR]"
                print(f"{status} {i}. {result['article_title']}")
                if result['draft_id']:
                    print(f"     草稿ID: {result['draft_id']}")
        
        elif args.command == 'status':
            status = publisher.check_status()
            print("\n系统状态:")
            print(json.dumps(status, ensure_ascii=False, indent=2))
            
            # 简单状态显示
            print(f"\n[STATUS] 状态摘要:")
            print(f"  API连接: {'[OK] 正常' if status['wechat_api']['connected'] else '[ERROR] 失败'}")
            print(f"  素材数量: {status['wechat_api']['material_count']}")
            print(f"  草稿数量: {status['wechat_api']['draft_count']}")
            print(f"  本地文章: {status['local_files']['articles_count']}")
            print(f"  本地图片: {status['local_files']['images_count']}")
        
        elif args.command == 'list':
            processor = ArticleProcessor()
            articles = processor.list_articles()
            
            if not articles:
                print("[ERROR] 没有找到文章文件")
                return
            
            print(f"找到 {len(articles)} 篇文章:\n")
            for i, article in enumerate(articles, 1):
                mtime = datetime.fromtimestamp(article.stat().st_mtime)
                print(f"{i:2d}. {article.name}")
                print(f"     修改时间: {mtime.strftime('%Y-%m-%d %H:%M')}")
                print(f"     路径: {article}")
                print()
        
        elif args.command == 'new':
            title = args.title or f"新文章_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            processor = ArticleProcessor()
            
            # 确保目录存在
            config.ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
            
            template_path = processor.create_template_article(title)
            print(f"[OK] 模板文章已创建: {template_path}")
            print(f"   请编辑此文件后使用 publish 命令发布")
        
        elif args.command == 'history':
            history = publisher.get_publish_history(limit=20)
            
            if not history:
                print("[ERROR] 没有发布历史")
                return
            
            print(f"最近 {len(history)} 次发布记录:\n")
            for i, record in enumerate(history, 1):
                time_str = record.get('timestamp', '未知时间')
                if 'T' in time_str:
                    time_str = time_str.replace('T', ' ').split('.')[0]
                
                status = "[OK]" if record.get('success') else "[ERROR]"
                title = record.get('article_title', '未知标题')
                
                print(f"{i:2d}. {status} {time_str} - {title}")
                if record.get('draft_id'):
                    print(f"     草稿ID: {record['draft_id']}")
                if record.get('error'):
                    print(f"     错误: {record['error']}")
                print()
    
    except KeyboardInterrupt:
        print("\n操作已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # 初始化目录
    from config import init_directories
    init_directories()
    
    main()