#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速发布脚本 - 减少启动时间
"""

import sys
import os

# 预加载常用库
print("预加载库...")
import time
start = time.time()

import requests
import json
from pathlib import Path

print(f"基础库加载耗时: {time.time()-start:.2f}秒")

class FastPublisher:
    """快速发布器"""
    
    def __init__(self):
        # 从环境变量读取配置
        self.appid = os.environ.get('WECHAT_APPID', '')
        self.secret = os.environ.get('WECHAT_SECRET', '')
        self.access_token = None
        self.token_expires = 0
        
    def get_token(self):
        """快速获取token"""
        if self.access_token and time.time() < self.token_expires - 60:
            return self.access_token
        
        print("获取access_token...")
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.appid,
            "secret": self.secret
        }
        
        response = requests.get(url, params=params, timeout=5)
        result = response.json()
        
        if 'access_token' in result:
            self.access_token = result['access_token']
            self.token_expires = time.time() + result['expires_in']
            print(f"✅ Token获取成功: {self.access_token[:20]}...")
            return self.access_token
        else:
            print(f"❌ Token获取失败: {result}")
            return None
    
    def quick_publish(self, title, content):
        """快速发布"""
        print(f"\n发布文章: {title}")
        
        # 1. 获取token
        token = self.get_token()
        if not token:
            return False
        
        # 2. 获取图片素材
        print("获取封面图...")
        material_url = "https://api.weixin.qq.com/cgi-bin/material/batchget_material"
        material_params = {"access_token": token}
        material_data = {
            "type": "image",
            "offset": 0,
            "count": 1
        }
        
        response = requests.post(material_url, params=material_params,
                               data=json.dumps(material_data))
        material_result = response.json()
        
        thumb_media_id = None
        if 'item' in material_result and material_result['item']:
            thumb_media_id = material_result['item'][0].get('media_id')
            print(f"✅ 使用封面图: {material_result['item'][0].get('name', '未命名')}")
        else:
            print("❌ 没有找到封面图")
            return False
        
        # 3. 发布草稿
        print("发布到草稿箱...")
        draft_url = "https://api.weixin.qq.com/cgi-bin/draft/add"
        draft_params = {"access_token": token}
        
        article = {
            "title": title,
            "author": "示例作者",
            "digest": content[:100] + "..." if len(content) > 100 else content,
            "content": f"<p>{content}</p>",
            "content_source_url": "",
            "thumb_media_id": thumb_media_id,
            "show_cover_pic": 1,
            "need_open_comment": 0,
            "only_fans_can_comment": 0
        }
        
        draft_data = {"articles": [article]}
        
        headers = {"Content-Type": "application/json"}
        response = requests.post(draft_url, params=draft_params, headers=headers,
                               data=json.dumps(draft_data, ensure_ascii=False).encode('utf-8'))
        draft_result = response.json()
        
        if 'media_id' in draft_result:
            print(f"✅ 发布成功! 草稿ID: {draft_result['media_id']}")
            return draft_result['media_id']
        else:
            print(f"❌ 发布失败: {draft_result}")
            return False

def main():
    """主函数"""
    print("微信公众号快速发布工具")
    print("=" * 40)
    
    publisher = FastPublisher()
    
    # 测试发布
    test_title = f"快速测试 {time.strftime('%H:%M:%S')}"
    test_content = "这是一个快速测试文章，验证发布速度。"
    
    start_time = time.time()
    result = publisher.quick_publish(test_title, test_content)
    total_time = time.time() - start_time
    
    print(f"\n⏱️ 总耗时: {total_time:.2f}秒")
    
    if result:
        print(f"\n✅ 测试成功!")
        print(f"   请登录微信公众平台查看草稿箱")
    else:
        print(f"\n❌ 测试失败")

if __name__ == "__main__":
    main()