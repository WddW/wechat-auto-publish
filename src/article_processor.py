#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文章处理器
处理Markdown文件，转换为微信公众号格式
"""

import re
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple, List
import logging

from config import config

logger = logging.getLogger(__name__)

class ArticleProcessor:
    """文章处理器"""
    
    def __init__(self):
        self.articles_dir = config.ARTICLES_DIR
    
    def read_markdown_file(self, file_path: Path) -> Tuple[str, Dict]:
        """
        读取Markdown文件，提取文章内容和元数据
        
        Args:
            file_path: Markdown文件路径
            
        Returns:
            (文章内容HTML, 元数据字典)
            
        Raises:
            FileNotFoundError: 文件不存在时抛出
            ValueError: 文件格式错误时抛出
        """
        if not file_path.exists():
            raise FileNotFoundError(f"文章文件不存在: {file_path}")
        
        logger.info(f"读取Markdown文件: {file_path.name}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 解析Front Matter（YAML格式的元数据）
        metadata = {}
        body = content
        
        # 检查是否有Front Matter（以---开头和结尾）
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                front_matter = parts[1].strip()
                body = parts[2].strip()
                
                # 解析YAML格式的Front Matter
                try:
                    import yaml
                    metadata = yaml.safe_load(front_matter) or {}
                except ImportError:
                    logger.warning("未安装PyYAML库，无法解析Front Matter")
                    # 简单解析
                    for line in front_matter.split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            metadata[key.strip()] = value.strip().strip('"\'')
        
        # 如果没有元数据，从文件名和内容推断
        if not metadata.get('title'):
            # 从第一行提取标题
            first_line = body.split('\n')[0].strip()
            if first_line.startswith('# '):
                metadata['title'] = first_line[2:].strip()
            else:
                metadata['title'] = file_path.stem
        
        # 如果没有作者，使用默认作者
        if not metadata.get('author'):
            metadata['author'] = config.DEFAULT_AUTHOR
        
        # 如果没有日期，使用文件修改时间
        if not metadata.get('date'):
            mtime = file_path.stat().st_mtime
            metadata['date'] = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d')
        
        # 转换Markdown为HTML
        html_content = self.markdown_to_html(body)
        
        # 添加文章尾部信息
        html_content = self.add_article_footer(html_content, metadata)
        
        logger.debug(f"文章元数据: {json.dumps(metadata, ensure_ascii=False, indent=2)}")
        return html_content, metadata
    
    def markdown_to_html(self, markdown: str) -> str:
        """
        将Markdown转换为微信公众号兼容的HTML
        
        Args:
            markdown: Markdown文本
            
        Returns:
            微信公众号兼容的HTML
        """
        # 简单的Markdown到HTML转换
        # 注意：微信公众号对HTML有限制，需要特殊处理
        
        html = markdown
        
        # 标题转换
        html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        
        # 粗体和斜体
        html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
        
        # 列表
        html = re.sub(r'^\s*[-*+] (.*?)$', r'<li>\1</li>', html, flags=re.MULTILINE)
        
        # 段落（将连续的非空行合并为段落）
        lines = html.split('\n')
        paragraphs = []
        current_para = []
        
        for line in lines:
            line = line.strip()
            if line:
                current_para.append(line)
            elif current_para:
                paragraphs.append('<p>' + ' '.join(current_para) + '</p>')
                current_para = []
        
        if current_para:
            paragraphs.append('<p>' + ' '.join(current_para) + '</p>')
        
        html = '\n'.join(paragraphs)
        
        # 处理列表项
        html = re.sub(r'(<li>.*?</li>\n?)+', r'<ul>\g<0></ul>', html)
        
        # 链接（微信公众号需要特殊处理）
        html = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', html)
        
        # 图片（微信公众号需要上传到素材库，这里只保留占位符）
        html = re.sub(r'!\[(.*?)\]\((.*?)\)', r'[图片: \1]', html)
        
        # 代码块（简单处理）
        html = re.sub(r'```(.*?)```', r'<pre><code>\1</code></pre>', html, flags=re.DOTALL)
        html = re.sub(r'`(.*?)`', r'<code>\1</code>', html)
        
        # 引用
        html = re.sub(r'^> (.*?)$', r'<blockquote>\1</blockquote>', html, flags=re.MULTILINE)
        
        # 水平线
        html = re.sub(r'^---$', r'<hr>', html, flags=re.MULTILINE)
        
        # 清理多余的空行
        html = re.sub(r'\n\s*\n', '\n', html)
        
        # 添加基本样式
        styled_html = f"""
        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', 'PingFang SC', 'Microsoft YaHei', sans-serif; line-height: 1.6; color: #333;">
        {html}
        </div>
        """
        
        return styled_html.strip()
    
    def add_article_footer(self, html: str, metadata: Dict) -> str:
        """
        添加文章尾部信息
        
        Args:
            html: 文章HTML内容
            metadata: 文章元数据
            
        Returns:
            添加了尾部信息的HTML
        """
        footer = f"""
        <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
        
        <div style="color: #888; font-size: 12px; text-align: center;">
        <p>—— 来自「{metadata.get('author', config.DEFAULT_AUTHOR)}」</p>
        <p>发布时间: {metadata.get('date', datetime.now().strftime('%Y-%m-%d'))}</p>
        </div>
        """
        
        return html + footer
    
    def generate_digest(self, html: str, max_length: int = 100) -> str:
        """
        从文章内容生成摘要
        
        Args:
            html: 文章HTML内容
            max_length: 摘要最大长度（微信公众号限制摘要长度）
            
        Returns:
            文章摘要
        """
        # 移除HTML标签
        text = re.sub('<[^<]+?>', '', html)
        
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text).strip()
        
        # 截取指定长度（微信公众号摘要限制较严格）
        if len(text) > max_length:
            text = text[:max_length] + "..."
        
        return text
    
    def process_article_file(self, file_path: Path, 
                           cover_image: Optional[Path] = None,
                           cover_image_name: Optional[str] = None) -> Dict:
        """
        处理文章文件，准备发布数据
        
        Args:
            file_path: Markdown文件路径
            cover_image: 封面图路径（上传新图片）
            cover_image_name: 封面图名称（使用素材库中已有图片）
            
        Returns:
            文章发布数据字典
        """
        logger.info(f"处理文章文件: {file_path}")
        
        # 读取文章
        html_content, metadata = self.read_markdown_file(file_path)
        
        # 生成摘要
        if not metadata.get('digest'):
            metadata['digest'] = self.generate_digest(html_content)
        
        # 准备文章数据
        article_data = {
            'title': metadata['title'],
            'author': metadata.get('author', config.DEFAULT_AUTHOR),
            'digest': metadata['digest'],
            'content': html_content,
            'content_source_url': metadata.get('url', ''),
            'show_cover_pic': metadata.get('show_cover_pic', config.DEFAULT_SHOW_COVER),
            'need_open_comment': metadata.get('need_open_comment', config.DEFAULT_NEED_COMMENT),
            'only_fans_can_comment': metadata.get('only_fans_can_comment', config.DEFAULT_ONLY_FANS_COMMENT),
            'cover_image': str(cover_image) if cover_image else None,  # 转换为字符串
            'cover_image_name': cover_image_name,
            'source_file': file_path.name,
            'processed_at': datetime.now().isoformat()
        }
        
        logger.info(f"文章处理完成: {article_data['title']}")
        logger.debug(f"文章数据: {json.dumps(article_data, ensure_ascii=False, indent=2)}")
        
        return article_data
    
    def list_articles(self) -> List[Path]:
        """
        列出articles目录中的所有Markdown文件
        
        Returns:
            Markdown文件路径列表
        """
        if not self.articles_dir.exists():
            logger.warning(f"文章目录不存在: {self.articles_dir}")
            return []
        
        articles = list(self.articles_dir.glob("*.md")) + list(self.articles_dir.glob("*.markdown"))
        articles.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        logger.info(f"找到 {len(articles)} 篇文章")
        return articles
    
    def create_template_article(self, title: str = None) -> Path:
        """
        创建模板文章文件
        
        Args:
            title: 文章标题，为None时使用默认标题
            
        Returns:
            创建的模板文件路径
        """
        if title is None:
            title = f"新文章_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 清理文件名
        import re
        filename = re.sub(r'[^\w\u4e00-\u9fa5\-]', '_', title)
        filename = filename[:50]  # 限制文件名长度
        
        file_path = self.articles_dir / f"{filename}.md"
        
        # 创建模板内容
        template = f"""---
title: "{title}"
author: "{config.DEFAULT_AUTHOR}"
date: "{datetime.now().strftime('%Y-%m-%d')}"
tags: []
summary: "文章摘要..."
---

# {title}

在这里开始你的文章内容...

## 二级标题

段落内容...

### 三级标题

- 列表项1
- 列表项2
- 列表项3

**加粗文字** *斜体文字*

> 引用内容

`代码片段`

---

文章结束。
"""
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(template)
        
        logger.info(f"创建模板文章: {file_path}")
        return file_path

if __name__ == "__main__":
    # 测试文章处理器
    import logging
    logging.basicConfig(level=logging.INFO, format=config.LOG_FORMAT)
    
    processor = ArticleProcessor()
    
    # 创建测试文章目录
    config.ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    
    # 创建模板文章
    template_path = processor.create_template_article("测试文章")
    
    # 处理文章
    try:
        article_data = processor.process_article_file(template_path)
        print(f"✓ 文章处理成功:")
        print(f"  标题: {article_data['title']}")
        print(f"  作者: {article_data['author']}")
        print(f"  摘要: {article_data['digest'][:50]}...")
        print(f"  内容长度: {len(article_data['content'])} 字符")
        
    except Exception as e:
        print(f"✗ 文章处理失败: {e}")