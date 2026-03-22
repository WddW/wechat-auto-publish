#!/usr/bin/env node

/**
 * 简化的技能打包脚本
 * 创建可以直接分享的技能包
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

console.log('📦 WeChat Auto Publish 技能打包开始...\n');

// 读取版本信息
const packageJson = require('./package.json');
const version = packageJson.version;
const skillName = packageJson.name;

console.log(`📦 技能: ${skillName}`);
console.log(`🏷️  版本: ${version}`);
console.log(`📅 打包时间: ${new Date().toISOString()}\n`);

// 创建打包目录
const packageDir = path.join(__dirname, 'package');
const distDir = path.join(__dirname, 'dist');

if (fs.existsSync(packageDir)) {
  fs.rmSync(packageDir, { recursive: true });
}
if (fs.existsSync(distDir)) {
  fs.rmSync(distDir, { recursive: true });
}

fs.mkdirSync(packageDir, { recursive: true });
fs.mkdirSync(distDir, { recursive: true });

console.log('📁 创建技能包结构...');

// 复制所有必要文件
const filesToCopy = [
  'SKILL.md',
  'package.json',
  'README.md',
  'LICENSE',
  'scripts/',
  'references/',
  'assets/',
  'examples/',
  'src/'
];

function copyItem(source, dest) {
  const stat = fs.statSync(source);
  
  if (stat.isDirectory()) {
    if (!fs.existsSync(dest)) {
      fs.mkdirSync(dest, { recursive: true });
    }
    
    const items = fs.readdirSync(source);
    items.forEach(item => {
      copyItem(path.join(source, item), path.join(dest, item));
    });
  } else {
    fs.copyFileSync(source, dest);
  }
}

filesToCopy.forEach(item => {
  const source = path.join(__dirname, item);
  const dest = path.join(packageDir, item);
  
  if (fs.existsSync(source)) {
    copyItem(source, dest);
    console.log(`  ✅ ${item}`);
  } else {
    console.log(`  ⚠️  文件不存在: ${item}`);
  }
});

// 创建安装说明
const installGuide = `# WeChat Auto Publish 技能安装指南

## 技能信息
- **名称**: ${skillName}
- **版本**: ${version}
- **打包时间**: ${new Date().toISOString()}
- **OpenClaw要求**: >=1.0.0

## 安装方法

### 方法1：从文件夹安装（推荐）
1. 将整个技能包文件夹复制到 OpenClaw 技能目录：
   \`\`\`bash
   cp -r wechat-auto-publish ~/.openclaw/skills/
   \`\`\`

2. 重启 OpenClaw 或重新加载技能：
   \`\`\`bash
   openclaw skills reload
   \`\`\`

### 方法2：使用 ClawHub（如果已发布）
\`\`\`bash
npx clawhub install ${skillName}
\`\`\`

### 方法3：从 GitHub 安装
\`\`\`bash
npx clawhub install https://github.com/yourusername/${skillName}.git
\`\`\`

## 配置步骤

### 1. 安装 Python 依赖
\`\`\`bash
cd ~/.openclaw/skills/${skillName}/src
pip install -r requirements.txt
\`\`\`

### 2. 配置微信公众号
1. 登录微信公众号平台
2. 获取 AppID 和 AppSecret
3. 添加服务器 IP 到白名单

### 3. 创建配置文件
\`\`\`bash
cd ~/.openclaw/skills/${skillName}/src
cp .env.example .env
# 编辑 .env 文件，填写你的微信公众号信息
\`\`\`

### 4. 测试连接
\`\`\`bash
cd ~/.openclaw/skills/${skillName}/src
python publisher.py status
\`\`\`

## 使用方法

### 基本命令
\`\`\`bash
# 发布单篇文章
帮我发布文章.md到微信公众号

# 指定封面图
发布文章.md，封面用images/封面.jpg

# 批量发布
发布本周的所有文章
\`\`\`

### 文章格式要求
文章需要包含 Front Matter：
\`\`\`markdown
---
title: "文章标题"
author: "作者名"
date: "YYYY-MM-DD"
tags: ["标签1", "标签2"]
summary: "文章摘要"
---

# 文章内容
...
\`\`\`

## 故障排除

### 常见问题
1. **IP白名单错误**: 添加服务器IP到微信公众号白名单
2. **Access Token错误**: 检查AppID和AppSecret
3. **文件不存在**: 检查文章路径是否正确

### 获取帮助
- 查看完整文档: README.md
- 报告问题: GitHub Issues
- 社区支持: OpenClaw Discord

## 许可证
本项目采用 MIT 许可证 - 查看 LICENSE 文件了解详情。

---

**祝使用愉快！** 🚀
`;

fs.writeFileSync(path.join(packageDir, 'INSTALL.md'), installGuide);

// 创建版本信息
const versionInfo = {
  skill: skillName,
  version: version,
  buildDate: new Date().toISOString(),
  files: filesToCopy.length,
  openclaw: {
    minVersion: "1.0.0",
    skillFormat: "v1"
  },
  python: {
    minVersion: "3.7",
    dependencies: ["requests", "python-dotenv", "PyYAML", "markdown"]
  }
};

fs.writeFileSync(
  path.join(packageDir, 'version.json'),
  JSON.stringify(versionInfo, null, 2)
);

// 创建压缩包（使用系统zip命令）
console.log('\n📦 创建压缩包...');
const zipFileName = `${skillName}-${version}.zip`;
const zipFilePath = path.join(distDir, zipFileName);

try {
  // Windows 使用 PowerShell Compress-Archive
  if (process.platform === 'win32') {
    execSync(`powershell Compress-Archive -Path "${packageDir}\\*" -DestinationPath "${zipFilePath}" -Force`);
  } else {
    // Linux/Mac 使用 zip
    execSync(`cd "${packageDir}" && zip -r "${zipFilePath}" .`);
  }
  
  const stats = fs.statSync(zipFilePath);
  const sizeMB = (stats.size / 1024 / 1024).toFixed(2);
  
  console.log(`🎉 打包完成！`);
  console.log(`📦 文件: ${zipFileName}`);
  console.log(`📊 大小: ${sizeMB} MB`);
  console.log(`📁 位置: ${distDir}`);
  
  // 创建校验和
  const crypto = require('crypto');
  const fileBuffer = fs.readFileSync(zipFilePath);
  const hashSum = crypto.createHash('sha256');
  hashSum.update(fileBuffer);
  const checksum = hashSum.digest('hex');
  
  console.log(`🔐 SHA256: ${checksum}`);
  
  // 保存校验和
  fs.writeFileSync(
    path.join(distDir, 'checksum.sha256'),
    `${checksum}  ${zipFileName}`
  );
  
  // 创建发布信息
  const releaseInfo = {
    skill: skillName,
    version: version,
    filename: zipFileName,
    size: stats.size,
    size_human: `${sizeMB} MB`,
    checksum_sha256: checksum,
    build_date: new Date().toISOString(),
    install_methods: [
      "手动复制到 ~/.openclaw/skills/",
      "使用 openclaw skills install (需要重命名为 .claw)",
      "从 GitHub 克隆"
    ]
  };
  
  fs.writeFileSync(
    path.join(distDir, 'release-info.json'),
    JSON.stringify(releaseInfo, null, 2)
  );
  
  console.log('\n📋 分享说明：');
  console.log(`1. 分享 ${zipFileName} 文件给其他用户`);
  console.log('2. 用户解压后复制到 OpenClaw 技能目录');
  console.log('3. 或重命名为 .claw 文件使用 openclaw skills install 安装');
  console.log('\n💡 提示：要创建标准的 .claw 文件，需要安装 archiver 模块');
  console.log('    运行: npm install archiver');
  console.log('    然后运行: node package-claw.js');
  
} catch (error) {
  console.log('❌ 创建压缩包失败:', error.message);
  console.log('\n💡 替代方案：');
  console.log('1. 直接分享 package/ 文件夹');
  console.log('2. 或手动创建 zip 文件');
}

// 创建简单的安装脚本
const simpleInstall = `#!/bin/bash
# 简化的 WeChat Auto Publish 安装脚本

echo "安装 WeChat Auto Publish 技能 v${version}"
echo "======================================"

# 检测 OpenClaw 技能目录
OPENCLAW_SKILLS_DIR="\\$HOME/.openclaw/skills"
if [ -n "\\$OPENCLAW_HOME" ]; then
    OPENCLAW_SKILLS_DIR="\\$OPENCLAW_HOME/skills"
fi

if [ ! -d "\\$OPENCLAW_SKILLS_DIR" ]; then
    echo "❌ 未找到 OpenClaw 技能目录: \\$OPENCLAW_SKILLS_DIR"
    echo "请先安装 OpenClaw"
    exit 1
fi

# 复制技能文件
SKILL_DIR="\\$OPENCLAW_SKILLS_DIR/${skillName}"
echo "复制技能文件到: \\$SKILL_DIR"

if [ -d "\\$SKILL_DIR" ]; then
    echo "⚠️  技能已存在，备份旧版本..."
    mv "\\$SKILL_DIR" "\\$SKILL_DIR.backup.\\$(date +%Y%m%d%H%M%S)"
fi

cp -r "${path.basename(packageDir)}" "\\$SKILL_DIR"

echo "✅ 技能安装完成！"
echo ""
echo "📋 下一步："
echo "1. 安装 Python 依赖: cd \\$SKILL_DIR/src && pip install -r requirements.txt"
echo "2. 配置微信公众号信息"
echo "3. 测试连接: cd \\$SKILL_DIR/src && python publisher.py status"
echo "4. 在 OpenClaw 中使用自然语言命令发布文章"
echo ""
echo "💡 详细指南请查看: \\$SKILL_DIR/INSTALL.md"
`;

fs.writeFileSync(path.join(packageDir, 'install.sh'), simpleInstall);
fs.chmodSync(path.join(packageDir, 'install.sh'), '755');

console.log('\n🚀 技能包已准备好分享！');
console.log(`📁 完整技能包在: ${packageDir}`);
console.log(`📦 压缩包在: ${distDir}`);