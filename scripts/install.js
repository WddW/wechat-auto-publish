#!/usr/bin/env node

/**
 * WeChat Auto Publish 技能安装脚本
 * 自动安装Python依赖、创建目录结构、配置环境
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

console.log('🚀 开始安装 WeChat Auto Publish 技能...\n');

// 检查Python环境
try {
  const pythonVersion = execSync('python --version', { encoding: 'utf8' });
  console.log(`✅ Python 环境: ${pythonVersion.trim()}`);
} catch (error) {
  console.log('❌ 未找到Python环境，请先安装Python 3.7+');
  process.exit(1);
}

// 检查pip
try {
  const pipVersion = execSync('pip --version', { encoding: 'utf8' });
  console.log(`✅ pip 环境: ${pipVersion.split('\n')[0]}`);
} catch (error) {
  console.log('❌ 未找到pip，请先安装pip');
  process.exit(1);
}

// 创建项目目录
const projectDir = path.join(process.cwd(), 'wechat_auto_publish');
const dirs = ['articles', 'images', 'logs'];

console.log('\n📁 创建项目目录结构...');
dirs.forEach(dir => {
  const dirPath = path.join(projectDir, dir);
  if (!fs.existsSync(dirPath)) {
    fs.mkdirSync(dirPath, { recursive: true });
    console.log(`  ✅ 创建目录: ${dirPath}`);
  } else {
    console.log(`  ⚠️  目录已存在: ${dirPath}`);
  }
});

// 复制核心文件
console.log('\n📄 复制核心文件...');
const sourceDir = path.join(__dirname, '..', 'src');
const filesToCopy = [
  'publisher.py',
  'wechat_api.py',
  'config.py',
  'article_processor.py',
  'requirements.txt',
  'README.md'
];

if (fs.existsSync(sourceDir)) {
  filesToCopy.forEach(file => {
    const sourceFile = path.join(sourceDir, file);
    const destFile = path.join(projectDir, file);
    
    if (fs.existsSync(sourceFile)) {
      fs.copyFileSync(sourceFile, destFile);
      console.log(`  ✅ 复制文件: ${file}`);
    }
  });
}

// 创建示例文件
console.log('\n📝 创建示例文件...');
const exampleArticle = `---
title: "示例文章"
author: "你的名字"
date: "${new Date().toISOString().split('T')[0]}"
tags: ["示例", "测试"]
summary: "这是一篇示例文章，用于测试微信公众号发布功能。"
---

# 欢迎使用 WeChat Auto Publish

这是一篇示例文章，展示了微信公众号自动发布技能的基本功能。

## 功能特点

- **一键发布**：通过自然语言命令发布文章
- **自动封面**：智能匹配封面图
- **批量发布**：支持批量处理多篇文章
- **完整日志**：详细的发布记录

## 使用方法

1. 配置微信公众号信息
2. 编写Markdown文章
3. 使用命令发布：
   \`\`\`bash
   帮我发布示例文章.md到微信公众号
   \`\`\`

## 下一步

1. 修改此文件内容
2. 添加封面图到 images/ 目录
3. 开始发布你的文章！

---

*祝使用愉快！* 🚀
`;

fs.writeFileSync(path.join(projectDir, 'articles', '示例文章.md'), exampleArticle);
console.log('  ✅ 创建示例文章: articles/示例文章.md');

// 创建默认封面图（占位符）
const defaultCover = `# 默认封面图
请将此文件替换为实际的封面图片（jpg/png格式）
建议尺寸：900x500像素
`;
fs.writeFileSync(path.join(projectDir, 'images', 'default_cover.txt'), defaultCover);
console.log('  ✅ 创建封面图占位符: images/default_cover.txt');

// 安装Python依赖
console.log('\n📦 安装Python依赖...');
const requirementsFile = path.join(projectDir, 'requirements.txt');
if (fs.existsSync(requirementsFile)) {
  try {
    execSync(`pip install -r "${requirementsFile}"`, { stdio: 'inherit' });
    console.log('  ✅ Python依赖安装完成');
  } catch (error) {
    console.log('  ⚠️  Python依赖安装失败，请手动安装');
  }
}

// 创建配置文件
console.log('\n⚙️  创建配置文件...');
const configTemplate = `# WeChat Auto Publish 配置文件
# 请填写你的微信公众号信息

# 微信公众号配置
WECHAT_APPID="你的AppID"
WECHAT_SECRET="你的AppSecret"

# 目录配置（一般无需修改）
ARTICLES_DIR="${path.join(projectDir, 'articles').replace(/\\/g, '/')}"
IMAGES_DIR="${path.join(projectDir, 'images').replace(/\\/g, '/')}"
LOGS_DIR="${path.join(projectDir, 'logs').replace(/\\/g, '/')}"

# 可选：代理配置（如果需要）
# HTTP_PROXY="http://proxy.example.com:8080"
# HTTPS_PROXY="http://proxy.example.com:8080"
`;

fs.writeFileSync(path.join(projectDir, '.env.example'), configTemplate);
console.log('  ✅ 创建配置文件模板: .env.example');

// 创建启动脚本
console.log('\n🚪 创建启动脚本...');
const startScript = `@echo off
echo WeChat Auto Publish 启动中...
echo.

REM 设置Python路径（如果需要）
REM set PYTHONPATH=%PYTHONPATH%;%~dp0

REM 加载环境变量
if exist ".env" (
  echo 加载环境变量...
  for /f "usebackq tokens=*" %%i in (".env") do set %%i
)

REM 运行发布系统
python publisher.py %*

pause
`;

fs.writeFileSync(path.join(projectDir, 'start.bat'), startScript);
console.log('  ✅ 创建Windows启动脚本: start.bat');

// 创建使用指南
console.log('\n📖 创建使用指南...');
const guide = `# WeChat Auto Publish 使用指南

## 快速开始

### 1. 配置微信公众号
1. 登录微信公众号平台 (https://mp.weixin.qq.com/)
2. 进入"开发-基本配置"
3. 获取 AppID 和 AppSecret
4. 添加服务器IP到白名单

### 2. 配置环境变量
复制 .env.example 为 .env，并填写你的信息：
\`\`\`bash
cp .env.example .env
# 编辑 .env 文件，填写你的AppID和AppSecret
\`\`\`

### 3. 测试连接
\`\`\`bash
python publisher.py status
\`\`\`

### 4. 发布文章
\`\`\`bash
# 发布单篇文章
python publisher.py publish "articles/示例文章.md"

# 批量发布
python publisher.py publish-all

# 查看帮助
python publisher.py --help
\`\`\`

## 与OpenClaw集成

### 安装技能
\`\`\`bash
npx clawhub install wechat-auto-publish
\`\`\`

### 使用自然语言命令
\`\`\`bash
帮我发布示例文章.md到微信公众号

发布示例文章.md，封面用images/封面.jpg

批量发布所有文章
\`\`\`

## 目录结构
\`\`\`
wechat_auto_publish/
├── articles/     # 存放Markdown文章
├── images/      # 存放封面图片
├── logs/       # 日志文件
├── publisher.py # 主发布脚本
├── wechat_api.py # 微信API封装
├── config.py    # 配置文件
├── .env        # 环境变量（不提交到Git）
└── start.bat   # Windows启动脚本
\`\`\`

## 获取帮助
- 查看详细文档: README.md
- 报告问题: GitHub Issues
- 社区支持: OpenClaw Discord
`;

fs.writeFileSync(path.join(projectDir, 'QUICKSTART.md'), guide);
console.log('  ✅ 创建快速开始指南: QUICKSTART.md');

console.log('\n🎉 安装完成！');
console.log('\n📋 下一步操作：');
console.log('1. 编辑 .env 文件，填写微信公众号信息');
console.log('2. 将你的IP添加到微信公众号白名单');
console.log('3. 运行测试: python publisher.py status');
console.log('4. 开始发布文章！');
console.log('\n💡 提示：查看 QUICKSTART.md 获取详细使用指南。\n');