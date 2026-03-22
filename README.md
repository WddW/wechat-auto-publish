# WeChat Auto Publish Skill

微信公众号自动发布技能 - 让AI帮你自动发布文章到微信公众号

## 🚀 功能特性

- **一键发布**：通过自然语言命令发布Markdown文章
- **自动封面**：智能匹配封面图或使用素材库图片
- **批量发布**：支持批量发布多篇文章
- **草稿箱管理**：发布到微信公众号草稿箱，可预览后发布
- **完整日志**：详细的发布日志和错误记录

## 📋 快速开始

### 安装技能
```bash
# 方法1：使用clawhub安装（推荐）
npx clawhub install wechat-auto-publish

# 方法2：手动安装
git clone https://github.com/yourusername/wechat-auto-publish.git
cd wechat-auto-publish
npm link
```

### 配置微信公众号
1. 登录[微信公众号平台](https://mp.weixin.qq.com/)
2. 获取AppID和AppSecret
3. 添加服务器IP到白名单
4. 配置技能（见下文）

### 基本使用
```bash
# 发布单篇文章
帮我发布文章.md到微信公众号

# 指定封面图
发布文章.md，封面用images/封面.jpg

# 批量发布
发布本周的所有文章
```

## ⚙️ 配置说明

### 1. 环境变量配置
在`.env`文件中配置：
```env
WECHAT_APPID=你的AppID
WECHAT_SECRET=你的AppSecret
```

### 2. 项目结构
```
wechat_auto_publish/
├── articles/          # 文章目录
├── images/           # 图片目录
├── logs/            # 日志目录
├── publisher.py     # 发布脚本
├── wechat_api.py    # 微信API封装
└── config.py        # 配置文件
```

### 3. 文章格式要求
文章需要Front Matter：
```markdown
---
title: "文章标题"
author: "作者名"
date: "2024-01-01"
tags: ["标签1", "标签2"]
summary: "文章摘要"
---

# 文章内容
...
```

## 📖 详细使用指南

### 单篇文章发布
```bash
# 基本发布
帮我发布职场心得.md到微信公众号

# 指定封面
发布职场心得.md，封面用images/职场封面.jpg

# 使用素材库图片
发布职场心得.md，封面用素材库第一张图
```

### 批量发布
```bash
# 发布articles目录下所有文章
批量发布所有文章

# 发布指定目录
发布目录articles/weekly/下的文章
```

### 系统状态检查
```bash
# 检查API连接状态
检查微信公众号连接状态

# 查看发布历史
查看发布历史记录
```

## 🔧 高级功能

### 自定义封面匹配规则
在`config.py`中配置：
```python
COVER_MATCH_RULES = [
    "{basename}_cover.{ext}",
    "{basename}.{ext}",
    "default_cover.{ext}"
]
```

### 定时发布
使用OpenClaw的cron功能：
```json
{
  "name": "每日文章发布",
  "schedule": "0 9 * * *",
  "command": "发布今日文章.md到微信公众号"
}
```

### 发布回调
支持发布成功后的回调通知：
- 飞书消息通知
- 邮件通知
- Webhook回调

## 🐛 故障排除

### 常见问题

#### 1. IP白名单错误
**错误信息**：`invalid ip xxx.xxx.xxx.xxx, not in whitelist`
**解决方案**：
1. 登录微信公众号后台
2. 进入"开发-基本配置"
3. 添加服务器IP到IP白名单

#### 2. Access Token失效
**错误信息**：`access_token is invalid`
**解决方案**：
- 等待2小时自动刷新
- 或重启技能重新获取

#### 3. 封面图上传失败
**错误信息**：`invalid media_id`
**解决方案**：
- 检查图片格式（支持jpg/png）
- 检查图片大小（<2MB）
- 使用素材库现有图片

### 调试模式
```bash
# 启用调试日志
export LOG_LEVEL=DEBUG

# 试运行（不实际发布）
发布文章.md --dry-run
```

## 📊 监控与日志

### 日志文件
- `logs/publish_YYYYMMDD.log` - 每日发布日志
- `logs/publish_history.jsonl` - 发布历史记录
- `logs/error.log` - 错误日志

### 监控指标
- 发布成功率
- 平均发布时长
- API调用次数
- 错误类型统计

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

### 开发环境设置
```bash
# 克隆仓库
git clone https://github.com/yourusername/wechat-auto-publish.git

# 安装依赖
cd wechat-auto-publish
pip install -r requirements.txt

# 运行测试
python -m pytest tests/
```

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- 感谢OpenClaw团队提供的技能框架
- 感谢微信公众平台提供的API
- 感谢所有贡献者和用户

## 📞 支持与反馈

- **问题反馈**：[GitHub Issues](https://github.com/yourusername/wechat-auto-publish/issues)
- **功能建议**：[GitHub Discussions](https://github.com/yourusername/wechat-auto-publish/discussions)
- **紧急支持**：通过OpenClaw社区联系

---

**让内容创作更简单，让发布更高效！** 🚀