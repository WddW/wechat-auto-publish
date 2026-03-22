# WeChat Auto Publish - Python 核心模块

这是 WeChat Auto Publish 技能的 Python 核心模块，负责与微信公众号 API 的交互和文章发布逻辑。

## 文件说明

### 核心文件
- `publisher.py` - 主发布脚本，提供命令行接口
- `wechat_api.py` - 微信 API 封装，处理所有微信接口调用
- `config.py` - 配置文件，管理应用设置
- `article_processor.py` - 文章处理器，处理 Markdown 转换和 Front Matter 解析

### 辅助文件
- `fast_publish.py` - 快速发布工具，用于测试和快速发布
- `quick_test.py` - 快速测试脚本，验证系统功能
- `test_system.py` - 系统测试脚本，完整的测试流程
- `quick_fix.py` - 快速修复工具，处理常见问题

### 配置文件
- `requirements.txt` - Python 依赖包列表
- `.env.example` - 环境变量配置示例

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境
复制 `.env.example` 为 `.env` 并填写你的微信公众号信息：
```bash
cp .env.example .env
```

编辑 `.env` 文件：
```env
WECHAT_APPID=你的AppID
WECHAT_SECRET=你的AppSecret
```

### 3. 测试连接
```bash
python publisher.py status
```

### 4. 发布文章
```bash
# 发布单篇文章
python publisher.py publish articles/示例文章.md

# 批量发布
python publisher.py publish-all

# 查看帮助
python publisher.py --help
```

## 命令行接口

### 主要命令

#### `publish` - 发布单篇文章
```bash
python publisher.py publish <文章路径> [选项]
```

选项：
- `--cover-image <图片路径>` - 指定封面图
- `--cover-image-name <图片名>` - 使用素材库中的图片
- `--dry-run` - 试运行，不实际发布
- `--author <作者名>` - 指定作者（覆盖 Front Matter）
- `--title <标题>` - 指定标题（覆盖 Front Matter）

#### `publish-all` - 批量发布
```bash
python publisher.py publish-all [目录路径]
```

#### `status` - 系统状态
```bash
python publisher.py status
```

#### `list` - 列出文章
```bash
python publisher.py list [目录路径]
```

#### `new` - 创建新文章模板
```bash
python publisher.py new "文章标题"
```

#### `history` - 查看发布历史
```bash
python publisher.py history [数量]
```

## API 设计

### WeChatAPI 类
`wechat_api.py` 中的 `WeChatAPI` 类提供了完整的微信 API 封装：

```python
class WeChatAPI:
    def __init__(self, appid, secret):
        # 初始化
        pass
    
    def get_access_token(self):
        # 获取 Access Token
        pass
    
    def upload_image(self, image_path):
        # 上传图片到素材库
        pass
    
    def get_material_list(self, type='image', offset=0, count=20):
        # 获取素材列表
        pass
    
    def add_draft(self, articles):
        # 添加草稿
        pass
    
    def get_draft_list(self, offset=0, count=20):
        # 获取草稿列表
        pass
```

### 错误处理
所有 API 调用都包含完整的错误处理：
- 网络错误重试
- Token 自动刷新
- 详细的错误日志

## 文章格式

### Front Matter 要求
每篇文章必须包含 Front Matter：
```yaml
---
title: "文章标题"
author: "作者名"
date: "YYYY-MM-DD"
tags: ["标签1", "标签2"]
summary: "文章摘要"
---
```

### Markdown 支持
支持标准 Markdown 语法：
- 标题 (#, ##, ###)
- 列表（有序、无序）
- 代码块（```）
- 表格
- 引用
- 图片（相对路径或 URL）
- 链接

### 图片处理
- 本地图片：自动上传到微信素材库
- 网络图片：保持原链接
- 封面图：单独处理，获取 media_id

## 日志系统

### 日志文件
- `logs/publish_YYYYMMDD.log` - 每日发布日志
- `logs/error.log` - 错误日志
- `logs/debug.log` - 调试日志（DEBUG 模式启用）

### 日志格式
```log
2024-01-01 10:30:00,123 - INFO - 开始发布文章: example.md
2024-01-01 10:30:01,456 - INFO - 获取 Access Token 成功
2024-01-01 10:30:02,789 - INFO - 文章发布成功，草稿ID: xxx
```

### 日志级别
- DEBUG - 调试信息
- INFO - 常规信息
- WARNING - 警告信息
- ERROR - 错误信息
- CRITICAL - 严重错误

## 配置管理

### 环境变量
支持通过环境变量配置：
```bash
export WECHAT_APPID="your_appid"
export WECHAT_SECRET="your_secret"
export LOG_LEVEL="DEBUG"
```

### 配置文件
`config.py` 中的 `Config` 类管理所有配置：
```python
class Config:
    WECHAT_APPID = os.environ.get('WECHAT_APPID', 'default_appid')
    WECHAT_SECRET = os.environ.get('WECHAT_SECRET', 'default_secret')
    ARTICLES_DIR = "articles"
    IMAGES_DIR = "images"
    LOGS_DIR = "logs"
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
```

## 性能优化

### 缓存机制
- Access Token 缓存（2 小时）
- 素材列表缓存（5 分钟）
- 封面图匹配结果缓存

### 并发控制
- 单篇文章发布：串行处理
- 批量发布：并行处理（最多 3 篇同时发布）
- API 调用限流：每秒最多 5 次

### 资源管理
- 自动清理临时文件
- 内存使用监控
- 文件句柄管理

## 测试

### 单元测试
```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试
python -m pytest tests/test_wechat_api.py

# 生成测试报告
python -m pytest --html=report.html
```

### 集成测试
```bash
# 测试 API 连接
python quick_test.py

# 完整系统测试
python test_system.py

# 快速修复测试
python quick_fix.py --test
```

### 测试覆盖率
```bash
# 生成覆盖率报告
python -m pytest --cov=. --cov-report=html
```

## 部署

### 生产环境建议
1. **使用固定 IP**：确保 IP 在微信公众号白名单中
2. **监控日志**：定期检查错误日志
3. **备份配置**：定期备份 .env 文件和文章
4. **更新依赖**：定期更新 Python 包

### Docker 部署
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "publisher.py", "status"]
```

### 系统服务
创建 systemd 服务文件：
```ini
[Unit]
Description=WeChat Auto Publish Service
After=network.target

[Service]
Type=simple
User=wechat
WorkingDirectory=/opt/wechat-auto-publish
EnvironmentFile=/opt/wechat-auto-publish/.env
ExecStart=/usr/bin/python publisher.py daemon
Restart=always

[Install]
WantedBy=multi-user.target
```

## 故障排除

### 常见问题

#### Q1: Access Token 获取失败
**可能原因**：
- AppID 或 AppSecret 错误
- 网络连接问题
- IP 不在白名单中

**解决方案**：
```bash
# 检查配置
python quick_test.py --check-config

# 检查网络
curl -v https://api.weixin.qq.com/

# 检查 IP 白名单
python quick_fix.py --check-ip
```

#### Q2: 图片上传失败
**可能原因**：
- 图片格式不支持
- 图片大小超过限制
- 网络问题

**解决方案**：
```bash
# 检查图片
python quick_fix.py --check-image images/cover.jpg

# 使用素材库图片
python publisher.py publish article.md --cover-image-name "existing_image"
```

#### Q3: 草稿创建失败
**可能原因**：
- 文章内容格式错误
- 标题或摘要过长
- API 调用频率限制

**解决方案**：
```bash
# 验证文章格式
python quick_fix.py --validate article.md

# 简化文章内容
python quick_fix.py --simplify article.md

# 等待后重试
sleep 60 && python publisher.py publish article.md
```

### 调试模式
启用调试日志：
```bash
export LOG_LEVEL=DEBUG
python publisher.py publish article.md
```

## 贡献指南

### 代码规范
- 遵循 PEP 8 规范
- 使用类型提示
- 添加文档字符串
- 编写单元测试

### 提交更改
1. Fork 仓库
2. 创建功能分支
3. 提交更改
4. 运行测试
5. 创建 Pull Request

### 发布流程
1. 更新版本号
2. 更新 CHANGELOG.md
3. 运行完整测试
4. 创建发布标签
5. 构建发布包

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](../LICENSE) 文件了解详情。

## 支持

- 文档：查看 [完整文档](../README.md)
- 问题：提交 [GitHub Issues](https://github.com/yourusername/wechat-auto-publish/issues)
- 讨论：加入 [OpenClaw 社区](https://discord.gg/openclaw)

---

*最后更新：2024年1月1日*  
*版本：v1.0.0*