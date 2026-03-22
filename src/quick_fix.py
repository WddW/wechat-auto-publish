#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速修复 - 使用永久素材API上传图片
"""

import requests
import json
import time
from pathlib import Path

def upload_permanent_image(access_token, image_path):
    """上传永久素材图片"""
    print(f"上传永久素材图片: {image_path.name}")
    
    url = "https://api.weixin.qq.com/cgi-bin/material/add_material"
    params = {
        "access_token": access_token,
        "type": "image"
    }
    
    with open(image_path, 'rb') as f:
        files = {'media': f}
        response = requests.post(url, params=params, files=files, timeout=30)
    
    result = response.json()
    print(f"上传结果: {result}")
    
    if 'media_id' in result:
        return result['media_id']
    else:
        print(f"永久素材上传失败，错误: {result}")
        return None

def test_fixed_publish():
    """测试修复后的发布"""
    print("测试修复后的发布功能")
    print("=" * 50)
    
    # 1. 获取token
    print("1. 获取access_token...")
    token_url = "https://api.weixin.qq.com/cgi-bin/token"
    
    # 从环境变量读取配置
    import os
    appid = os.environ.get('WECHAT_APPID', '')
    secret = os.environ.get('WECHAT_SECRET', '')
    
    if not appid or not secret:
        print("❌ 请设置环境变量 WECHAT_APPID 和 WECHAT_SECRET")
        return
    
    params = {
        "grant_type": "client_credential",
        "appid": appid,
        "secret": secret
    }
    
    response = requests.get(token_url, params=params, timeout=10)
    token_result = response.json()
    
    if 'access_token' not in token_result:
        print(f"获取token失败: {token_result}")
        return
    
    access_token = token_result['access_token']
    print(f"  成功获取token: {access_token[:20]}...")
    
    # 2. 上传永久素材图片
    print("\n2. 上传封面图...")
    image_path = Path(r"D:\Python\wechat_auto_publish\images\3.jpg")
    
    if not image_path.exists():
        print(f"图片文件不存在: {image_path}")
        return
    
    thumb_media_id = upload_permanent_image(access_token, image_path)
    
    if not thumb_media_id:
        print("图片上传失败，使用素材库现有图片")
        # 获取素材库第一张图片
        material_url = "https://api.weixin.qq.com/cgi-bin/material/batchget_material"
        material_params = {"access_token": access_token}
        material_data = {
            "type": "image",
            "offset": 0,
            "count": 1
        }
        
        response = requests.post(material_url, params=material_params,
                               data=json.dumps(material_data))
        material_result = response.json()
        
        if 'item' in material_result and material_result['item']:
            thumb_media_id = material_result['item'][0].get('media_id')
            print(f"使用素材库图片: {thumb_media_id}")
        else:
            print("无法获取封面图，发布终止")
            return
    
    # 3. 创建草稿
    print("\n3. 创建草稿...")
    draft_url = "https://api.weixin.qq.com/cgi-bin/draft/add"
    draft_params = {"access_token": access_token}
    
    article = {
        "title": f"修复测试 {time.strftime('%H:%M:%S')}",
        "author": "示例作者",
        "digest": "测试修复后的发布功能，使用永久素材图片",
        "content": "<p>测试修复后的发布功能，验证图片上传问题。</p>",
        "content_source_url": "",
        "thumb_media_id": thumb_media_id,
        "show_cover_pic": 1,
        "need_open_comment": 0,
        "only_fans_can_comment": 0
    }
    
    draft_data = {"articles": [article]}
    
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(draft_url, params=draft_params, headers=headers,
                               data=json.dumps(draft_data, ensure_ascii=False).encode('utf-8'))
        result = response.json()
        
        print(f"创建草稿结果: {result}")
        
        if 'media_id' in result:
            print(f"\n[OK] 发布成功!")
            print(f"   草稿ID: {result['media_id']}")
        else:
            print(f"\n[ERROR] 发布失败")
            print(f"   错误码: {result.get('errcode')}")
            print(f"   错误信息: {result.get('errmsg')}")
            
    except Exception as e:
        print(f"\n[ERROR] 发布失败: {e}")

if __name__ == "__main__":
    test_fixed_publish()