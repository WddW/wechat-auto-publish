#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号API客户端
封装微信公众平台最新API调用
"""

import json
import requests
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

from config import config

logger = logging.getLogger(__name__)

class WeChatAPIError(Exception):
    """微信公众号API错误"""
    pass

class WeChatAPIClient:
    """微信公众号API客户端"""
    
    def __init__(self, appid: str = None, secret: str = None):
        """
        初始化API客户端
        
        Args:
            appid: 微信公众号AppID
            secret: 微信公众号AppSecret
        """
        self.appid = appid or config.WECHAT_APPID
        self.secret = secret or config.WECHAT_SECRET
        self.access_token = None
        self.token_expires_at = 0
        
        # API端点
        self.base_url = config.API_BASE_URL
        
        # 设置请求会话
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "WeChatAutoPublish/1.0"
        })
        
        logger.info(f"初始化WeChatAPI客户端 (AppID: {self.appid[:8]}...)")
    
    def _get_access_token(self, force_refresh: bool = False) -> str:
        """
        获取access_token
        
        Args:
            force_refresh: 是否强制刷新token
            
        Returns:
            access_token字符串
            
        Raises:
            WeChatAPIError: 获取token失败时抛出
        """
        # 检查token是否有效
        current_time = int(time.time())
        if not force_refresh and self.access_token and self.token_expires_at > current_time + 60:
            return self.access_token
        
        logger.info("获取access_token...")
        
        url = f"{self.base_url}/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.appid,
            "secret": self.secret
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if 'access_token' in result:
                self.access_token = result['access_token']
                self.token_expires_at = current_time + result.get('expires_in', 7200)
                
                logger.info(f"access_token获取成功 (有效期: {result.get('expires_in')}秒)")
                logger.debug(f"token: {self.access_token[:20]}...")
                
                return self.access_token
            else:
                error_msg = f"获取access_token失败: {result}"
                logger.error(error_msg)
                raise WeChatAPIError(error_msg)
                
        except requests.exceptions.RequestException as e:
            error_msg = f"网络请求失败: {e}"
            logger.error(error_msg)
            raise WeChatAPIError(error_msg)
    
    def _make_request(self, endpoint: str, method: str = "POST", 
                     data: Dict = None, params: Dict = None, 
                     files: Dict = None, retry: bool = True) -> Dict:
        """
        发送API请求
        
        Args:
            endpoint: API端点路径
            method: 请求方法 (GET/POST)
            data: 请求数据
            params: 查询参数
            files: 文件上传
            retry: 是否在token过期时重试
            
        Returns:
            API响应数据
            
        Raises:
            WeChatAPIError: API调用失败时抛出
        """
        # 确保有有效的access_token
        token = self._get_access_token()
        
        # 准备请求参数
        if params is None:
            params = {}
        params['access_token'] = token
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        # 准备请求数据
        json_data = None
        if data and not files:
            json_data = json.dumps(data, ensure_ascii=False).encode('utf-8')
            headers = {"Content-Type": "application/json"}
        else:
            headers = {}
        
        logger.debug(f"发送请求: {method} {url}")
        if data and logger.isEnabledFor(logging.DEBUG):
            logger.debug(f"请求数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, headers=headers, timeout=30)
            elif method.upper() == "POST":
                if files:
                    response = self.session.post(url, params=params, files=files, timeout=30)
                elif json_data:
                    response = self.session.post(url, params=params, data=json_data, 
                                               headers=headers, timeout=30)
                else:
                    response = self.session.post(url, params=params, timeout=30)
            else:
                raise WeChatAPIError(f"不支持的请求方法: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            # 检查API错误
            errcode = result.get('errcode', 0)
            if errcode != 0:
                errmsg = result.get('errmsg', '未知错误')
                
                # token过期，尝试刷新后重试
                if errcode == 40001 and retry:
                    logger.warning(f"token可能过期，尝试刷新后重试 (errcode: {errcode})")
                    self._get_access_token(force_refresh=True)
                    return self._make_request(endpoint, method, data, params, files, retry=False)
                
                error_msg = f"API调用失败 (errcode: {errcode}, errmsg: {errmsg})"
                logger.error(error_msg)
                raise WeChatAPIError(error_msg)
            
            logger.debug(f"API响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return result
            
        except requests.exceptions.RequestException as e:
            error_msg = f"网络请求失败: {e}"
            logger.error(error_msg)
            raise WeChatAPIError(error_msg)
    
    # ==================== 素材管理API ====================
    
    def upload_image(self, image_path: Path) -> str:
        """
        上传图片到素材库（使用永久素材API）
        
        Args:
            image_path: 图片文件路径
            
        Returns:
            图片media_id
            
        Raises:
            WeChatAPIError: 上传失败时抛出
            FileNotFoundError: 图片文件不存在时抛出
        """
        if not image_path.exists():
            raise FileNotFoundError(f"图片文件不存在: {image_path}")
        
        logger.info(f"上传图片: {image_path.name}")
        
        # 使用永久素材API /cgi-bin/material/add_material
        with open(image_path, 'rb') as f:
            files = {'media': f}
            result = self._make_request('material/add_material', method='POST', 
                                       params={'type': 'image'}, files=files)
        
        media_id = result.get('media_id')
        if not media_id:
            raise WeChatAPIError(f"上传图片失败，未返回media_id: {result}")
        
        logger.info(f"[OK] 图片上传成功（永久素材）: media_id={media_id}")
        if result.get('url'):
            logger.info(f"    图片URL: {result.get('url')}")
        
        return media_id
    
    def get_material_list(self, material_type: str = 'image', 
                         offset: int = 0, count: int = 20) -> List[Dict]:
        """
        获取素材列表
        
        Args:
            material_type: 素材类型 (image/voice/video/news)
            offset: 起始位置
            count: 获取数量
            
        Returns:
            素材列表
        """
        logger.info(f"获取{material_type}素材列表 (offset={offset}, count={count})")
        
        data = {
            "type": material_type,
            "offset": offset,
            "count": count
        }
        
        result = self._make_request('material/batchget_material', data=data)
        return result.get('item', [])
    
    def get_image_material_id(self, image_name: str = None) -> Optional[str]:
        """
        获取图片素材的media_id
        
        Args:
            image_name: 图片名称（模糊匹配），为None时返回第一张图片
            
        Returns:
            图片media_id，未找到时返回None
        """
        images = self.get_material_list('image', count=50)
        
        if not images:
            logger.warning("素材库中没有图片素材")
            return None
        
        if image_name:
            # 模糊匹配图片名称
            image_name_lower = image_name.lower()
            for img in images:
                if image_name_lower in img.get('name', '').lower():
                    media_id = img.get('media_id')
                    logger.info(f"找到匹配图片: {img.get('name')} -> {media_id}")
                    return media_id
        
        # 返回第一张图片
        first_image = images[0]
        media_id = first_image.get('media_id')
        logger.info(f"使用第一张图片: {first_image.get('name')} -> {media_id}")
        return media_id
    
    # ==================== 草稿箱API ====================
    
    def add_draft(self, articles: List[Dict]) -> str:
        """
        添加草稿
        
        Args:
            articles: 文章列表，每个文章是一个字典
            
        Returns:
            草稿media_id
            
        Raises:
            WeChatAPIError: 添加失败时抛出
        """
        logger.info(f"添加草稿，包含 {len(articles)} 篇文章")
        
        data = {
            "articles": articles
        }
        
        result = self._make_request('draft/add', data=data)
        
        media_id = result.get('media_id')
        if not media_id:
            raise WeChatAPIError(f"添加草稿失败，未返回media_id: {result}")
        
        logger.info(f"草稿添加成功: media_id={media_id}")
        return media_id
    
    def get_drafts(self, offset: int = 0, count: int = 20, 
                  no_content: int = 1) -> List[Dict]:
        """
        获取草稿列表
        
        Args:
            offset: 起始位置
            count: 获取数量
            no_content: 是否不返回文章内容 (1: 不返回, 0: 返回)
            
        Returns:
            草稿列表
        """
        logger.info(f"获取草稿列表 (offset={offset}, count={count})")
        
        data = {
            "offset": offset,
            "count": count,
            "no_content": no_content
        }
        
        result = self._make_request('draft/batchget', data=data)
        return result.get('item', [])
    
    def get_draft_count(self) -> int:
        """
        获取草稿数量
        
        Returns:
            草稿数量
        """
        drafts = self.get_drafts(count=1)
        return len(drafts)
    
    # ==================== 便捷方法 ====================
    
    def create_article(self, title: str, content: str, 
                      thumb_media_id: str, author: str = None,
                      digest: str = None, content_source_url: str = "",
                      show_cover_pic: int = None, need_open_comment: int = None,
                      only_fans_can_comment: int = None) -> Dict:
        """
        创建文章数据结构
        
        Args:
            title: 文章标题
            content: 文章内容 (HTML格式)
            thumb_media_id: 封面图media_id
            author: 作者
            digest: 摘要
            content_source_url: 原文链接
            show_cover_pic: 是否显示封面 (0/1)
            need_open_comment: 是否打开评论 (0/1)
            only_fans_can_comment: 是否粉丝才可评论 (0/1)
            
        Returns:
            文章数据字典
        """
        if digest is None:
            # 从内容生成摘要（微信公众号摘要限制较严格）
            import re
            text_content = re.sub('<[^<]+?>', '', content)
            # 微信公众号摘要长度限制，安全起见取80字符
            digest = text_content[:80] + "..." if len(text_content) > 80 else text_content
        
        article = {
            "title": title,
            "author": author or config.DEFAULT_AUTHOR,
            "digest": digest,
            "content": content,
            "content_source_url": content_source_url,
            "thumb_media_id": thumb_media_id,
            "show_cover_pic": show_cover_pic or config.DEFAULT_SHOW_COVER,
            "need_open_comment": need_open_comment or config.DEFAULT_NEED_COMMENT,
            "only_fans_can_comment": only_fans_can_comment or config.DEFAULT_ONLY_FANS_COMMENT
        }
        
        return article
    
    def publish_article(self, title: str, content: str, 
                       image_path: Path = None, image_name: str = None,
                       **kwargs) -> str:
        """
        发布文章到草稿箱（便捷方法）
        
        Args:
            title: 文章标题
            content: 文章内容
            image_path: 封面图路径（上传新图片）
            image_name: 封面图名称（使用素材库中已有图片）
            **kwargs: 其他文章参数
            
        Returns:
            草稿media_id
            
        Raises:
            WeChatAPIError: 发布失败时抛出
        """
        logger.info(f"发布文章: {title}")
        
        # 获取封面图media_id
        thumb_media_id = None
        
        if image_path:
            # 上传新图片
            thumb_media_id = self.upload_image(image_path)
        elif image_name:
            # 使用素材库中指定名称的图片
            thumb_media_id = self.get_image_material_id(image_name)
        else:
            # 使用素材库中第一张图片
            thumb_media_id = self.get_image_material_id()
        
        if not thumb_media_id:
            raise WeChatAPIError("无法获取封面图media_id")
        
        # 创建文章
        article = self.create_article(title, content, thumb_media_id, **kwargs)
        
        # 发布到草稿箱
        return self.add_draft([article])

# 单例客户端实例
_client_instance = None

def get_client() -> WeChatAPIClient:
    """获取API客户端单例"""
    global _client_instance
    if _client_instance is None:
        _client_instance = WeChatAPIClient()
    return _client_instance

if __name__ == "__main__":
    # 测试API客户端
    import logging
    logging.basicConfig(level=logging.INFO, format=config.LOG_FORMAT)
    
    client = WeChatAPIClient()
    
    try:
        # 测试连接
        token = client._get_access_token()
        print(f"✓ 连接测试成功 (token: {token[:20]}...)")
        
        # 测试获取素材列表
        images = client.get_material_list('image', count=5)
        print(f"✓ 获取到 {len(images)} 张图片素材")
        
        # 测试获取草稿列表
        drafts = client.get_drafts(count=5)
        print(f"✓ 获取到 {len(drafts)} 篇草稿")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")