#!/usr/bin/env node

/**
 * WeChat Auto Publish 技能构建脚本
 * 构建完整的技能包，包括所有依赖和配置
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');
const archiver = require('archiver');

console.log('🔨 WeChat Auto Publish 技能构建开始...\n');

// 检查依赖
try {
  require('archiver');
} catch (error) {
  console.log('❌ 需要安装 archiver: npm install archiver');
  process.exit(1);
}

// 读取版本信息
const packageJson = require('./package.json');
const version = packageJson.version;
const skillName = packageJson.name;

console.log(`📦 技能: ${skillName}`);
console.log(`🏷️  版本: ${version}`);
console.log(`📅 构建时间: ${new Date().toISOString()}\n`);

// 创建构建目录
const buildDir = path.join(__dirname, 'build');
const distDir = path.join(__dirname, 'dist');

if (fs.existsSync(buildDir)) {
  fs.rmSync(buildDir, { recursive: true });
}
if (fs.existsSync(distDir)) {
  fs.rmSync(distDir, { recursive: true });
}

fs.mkdirSync(buildDir, { recursive: true });
fs.mkdirSync(distDir, { recursive: true });

console.log('📁 创建目录结构...');

// 复制核心文件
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
  const dest = path.join(buildDir, item);
  
  if (fs.existsSync(source)) {
    copyItem(source, dest);
    console.log(`  ✅ ${item}`);
  } else {
    console.log(`  ⚠️  文件不存在: ${item}`);
  }
});

// 创建版本信息文件
const buildInfo = {
  skill: skillName,
  version: version,
  buildDate: new Date().toISOString(),
  openclaw: packageJson.openclaw,
  nodeVersion: process.version,
  platform: process.platform,
  architecture: process.arch
};

fs.writeFileSync(
  path.join(buildDir, 'build-info.json'),
  JSON.stringify(buildInfo, null, 2)
);

// 创建安装脚本
const installScript = `#!/usr/bin/env bash

# WeChat Auto Publish 技能安装脚本
# 版本: ${version}

set -e

echo "🚀 开始安装 WeChat Auto Publish 技能 v${version}"
echo "=========================================="

# 检查 OpenClaw
if ! command -v openclaw &> /dev/null; then
    echo "❌ 未找到 OpenClaw，请先安装 OpenClaw"
    exit 1
fi

OPENCLAW_VERSION=$(openclaw --version 2>/dev/null || echo "未知")
echo "✅ 检测到 OpenClaw: \$OPENCLAW_VERSION"

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python 3，请先安装 Python 3.7+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1)
echo "✅ 检测到 Python: \$PYTHON_VERSION"

# 检查 pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ 未找到 pip3，请先安装 pip"
    exit 1
fi

# 创建项目目录
PROJECT_DIR="\${HOME}/.openclaw/wechat_auto_publish"
echo "📁 创建项目目录: \$PROJECT_DIR"

mkdir -p "\$PROJECT_DIR/articles"
mkdir -p "\$PROJECT_DIR/images"
mkdir -p "\$PROJECT_DIR/logs"

# 复制 Python 文件
echo "📄 复制核心文件..."
cp -r src/* "\$PROJECT_DIR/"

# 安装 Python 依赖
echo "📦 安装 Python 依赖..."
cd "\$PROJECT_DIR"
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
else
    echo "⚠️  未找到 requirements.txt，跳过依赖安装"
fi

# 创建配置文件
if [ ! -f "\$PROJECT_DIR/.env" ]; then
    echo "⚙️  创建配置文件..."
    cat > "\$PROJECT_DIR/.env.example" << EOF
# WeChat Auto Publish 配置文件
# 请复制此文件为 .env 并填写你的信息

# 微信公众号配置
WECHAT_APPID="你的AppID"
WECHAT_SECRET="你的AppSecret"

# 目录配置
ARTICLES_DIR="\${PROJECT_DIR}/articles"
IMAGES_DIR="\${PROJECT_DIR}/images"
LOGS_DIR="\${PROJECT_DIR}/logs"

# 可选：代理配置
# HTTP_PROXY="http://proxy.example.com:8080"
# HTTPS_PROXY="http://proxy.example.com:8080"

# 可选：日志级别
# LOG_LEVEL="DEBUG"
EOF
    
    echo "📝 配置文件模板已创建: \$PROJECT_DIR/.env.example"
    echo "💡 请复制 .env.example 为 .env 并填写你的微信公众号信息"
fi

# 创建示例文章
if [ ! -f "\$PROJECT_DIR/articles/示例文章.md" ]; then
    echo "📝 创建示例文章..."
    cat > "\$PROJECT_DIR/articles/示例文章.md" << 'EOF'
---
title: "WeChat Auto Publish 示例文章"
author: "技能测试员"
date: "$(date +%Y-%m-%d)"
tags: ["示例", "测试", "微信公众号"]
summary: "这是一个演示如何使用 WeChat Auto Publish 技能的示例文章。"
---

# 欢迎使用 WeChat Auto Publish

恭喜！你已经成功安装了 WeChat Auto Publish 技能。

## 下一步操作

1. **配置微信公众号**
   - 登录微信公众号平台
   - 获取 AppID 和 AppSecret
   - 添加服务器 IP 到白名单

2. **编辑配置文件**
   - 复制 .env.example 为 .env
   - 填写你的微信公众号信息

3. **测试连接**
   \`\`\`bash
   cd \$PROJECT_DIR
   python3 publisher.py status
   \`\`\`

4. **发布文章**
   \`\`\`bash
   # 在 OpenClaw 中使用
   帮我发布示例文章.md到微信公众号
   \`\`\`

## 获取帮助

- 查看完整文档: README.md
- 报告问题: GitHub Issues
- 社区支持: OpenClaw Discord

---

*祝使用愉快！* 🚀
EOF
fi

# 创建启动脚本
cat > "\$PROJECT_DIR/start.sh" << 'EOF'
#!/usr/bin/env bash

cd "$(dirname "$0")"

# 加载环境变量
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# 运行发布系统
python3 publisher.py "$@"
EOF

chmod +x "\$PROJECT_DIR/start.sh"

echo ""
echo "🎉 安装完成！"
echo ""
echo "📋 下一步操作："
echo "1. 编辑配置文件: \$PROJECT_DIR/.env"
echo "2. 将服务器IP添加到微信公众号白名单"
echo "3. 测试连接: cd \$PROJECT_DIR && python3 publisher.py status"
echo "4. 在 OpenClaw 中使用自然语言命令发布文章"
echo ""
echo "💡 提示：查看 \$PROJECT_DIR/README.md 获取详细使用指南。"
echo ""
`;

fs.writeFileSync(path.join(buildDir, 'install.sh'), installScript);
fs.chmodSync(path.join(buildDir, 'install.sh'), '755');

// 创建 Windows 安装脚本
const installBat = `@echo off
echo WeChat Auto Publish 技能安装脚本 v${version}
echo ==========================================

REM 检查 OpenClaw
where openclaw >nul 2>nul
if errorlevel 1 (
    echo ❌ 未找到 OpenClaw，请先安装 OpenClaw
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('openclaw --version 2^>nul') do set OPENCLAW_VERSION=%%i
echo ✅ 检测到 OpenClaw: %OPENCLAW_VERSION%

REM 检查 Python
where python >nul 2>nul
if errorlevel 1 (
    echo ❌ 未找到 Python，请先安装 Python 3.7+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ 检测到 Python: %PYTHON_VERSION%

REM 检查 pip
where pip >nul 2>nul
if errorlevel 1 (
    echo ❌ 未找到 pip，请先安装 pip
    pause
    exit /b 1
)

REM 创建项目目录
set PROJECT_DIR=%USERPROFILE%\\.openclaw\\wechat_auto_publish
echo 📁 创建项目目录: %PROJECT_DIR%

if not exist "%PROJECT_DIR%" mkdir "%PROJECT_DIR%"
if not exist "%PROJECT_DIR%\\articles" mkdir "%PROJECT_DIR%\\articles"
if not exist "%PROJECT_DIR%\\images" mkdir "%PROJECT_DIR%\\images"
if not exist "%PROJECT_DIR%\\logs" mkdir "%PROJECT_DIR%\\logs"

REM 复制 Python 文件
echo 📄 复制核心文件...
xcopy /E /I /Y "src\\*" "%PROJECT_DIR%\\"

REM 安装 Python 依赖
echo 📦 安装 Python 依赖...
cd "%PROJECT_DIR%"
if exist "requirements.txt" (
    pip install -r requirements.txt
) else (
    echo ⚠️  未找到 requirements.txt，跳过依赖安装
)

REM 创建配置文件
if not exist "%PROJECT_DIR%\\.env" (
    echo ⚙️  创建配置文件...
    (
        echo # WeChat Auto Publish 配置文件
        echo # 请复制此文件为 .env 并填写你的信息
        echo.
        echo # 微信公众号配置
        echo WECHAT_APPID=你的AppID
        echo WECHAT_SECRET=你的AppSecret
        echo.
        echo # 目录配置
        echo ARTICLES_DIR=%PROJECT_DIR%\\articles
        echo IMAGES_DIR=%PROJECT_DIR%\\images
        echo LOGS_DIR=%PROJECT_DIR%\\logs
        echo.
        echo # 可选：代理配置
        echo # HTTP_PROXY=http://proxy.example.com:8080
        echo # HTTPS_PROXY=http://proxy.example.com:8080
        echo.
        echo # 可选：日志级别
        echo # LOG_LEVEL=DEBUG
    ) > "%PROJECT_DIR%\\.env.example"
    
    echo 📝 配置文件模板已创建: %PROJECT_DIR%\.env.example
    echo 💡 请复制 .env.example 为 .env 并填写你的微信公众号信息
)

REM 创建示例文章
if not exist "%PROJECT_DIR%\\articles\\示例文章.md" (
    echo 📝 创建示例文章...
    (
        echo ---
        echo title: "WeChat Auto Publish 示例文章"
        echo author: "技能测试员"
        for /f "tokens=1-3 delims=/" %%a in ('date /t') do echo date: "2024-%%a-%%b"
        echo tags: ["示例", "测试", "微信公众号"]
        echo summary: "这是一个演示如何使用 WeChat Auto Publish 技能的示例文章。"
        echo ---
        echo.
        echo # 欢迎使用 WeChat Auto Publish
        echo.
        echo 恭喜！你已经成功安装了 WeChat Auto Publish 技能。
        echo.
        echo ## 下一步操作
        echo.
        echo 1. **配置微信公众号**
        echo    - 登录微信公众号平台
        echo    - 获取 AppID 和 AppSecret
        echo    - 添加服务器 IP 到白名单
        echo.
        echo 2. **编辑配置文件**
        echo    - 复制 .env.example 为 .env
        echo    - 填写你的微信公众号信息
        echo.
        echo 3. **测试连接**
        echo    \`\`\`bash
        echo    cd %PROJECT_DIR%
        echo    python publisher.py status
        echo    \`\`\`
        echo.
        echo 4. **发布文章**
        echo    \`\`\`bash
        echo    # 在 OpenClaw 中使用
        echo    帮我发布示例文章.md到微信公众号
        echo    \`\`\`
        echo.
        echo ## 获取帮助
        echo.
        echo - 查看完整文档: README.md
        echo - 报告问题: GitHub Issues
        echo - 社区支持: OpenClaw Discord
        echo.
        echo ---
        echo.
        echo *祝使用愉快！* 🚀
    ) > "%PROJECT_DIR%\\articles\\示例文章.md"
)

REM 创建启动脚本
(
    echo @echo off
    echo cd /d "%%~dp0"
    echo.
    echo REM 加载环境变量
    echo if exist ".env" (
    echo     for /f "usebackq tokens=*" %%i in (".env") do set %%i
    echo )
    echo.
    echo REM 运行发布系统
    echo python publisher.py %%*
) > "%PROJECT_DIR%\\start.bat"

echo.
echo 🎉 安装完成！
echo.
echo 📋 下一步操作：
echo 1. 编辑配置文件: %PROJECT_DIR%\.env
echo 2. 将服务器IP添加到微信公众号白名单
echo 3. 测试连接: cd %PROJECT_DIR% ^&^& python publisher.py status
echo 4. 在 OpenClaw 中使用自然语言命令发布文章
echo.
echo 💡 提示：查看 %PROJECT_DIR%\README.md 获取详细使用指南。
echo.
pause
`;

fs.writeFileSync(path.join(buildDir, 'install.bat'), installBat);

// 创建 .claw 文件
console.log('\n📦 创建 .claw 文件...');
const clawFileName = `${skillName}-${version}.claw`;
const clawFilePath = path.join(distDir, clawFileName);

const output = fs.createWriteStream(clawFilePath);
const archive = archiver('zip', {
  zlib: { level: 9 }
});

output.on('close', () => {
  const sizeMB = (archive.pointer() / 1024 / 1024).toFixed(2);
  
  console.log(`\n🎉 构建完成！`);
  console.log(`📦 技能包: ${clawFileName}`);
  console.log(`📊 大小: ${sizeMB} MB`);
  console.log(`📁 位置: ${distDir}`);
  
  // 创建校验文件
  const checksum = require('crypto')
    .createHash('sha256')
    .update(fs.readFileSync(clawFilePath))
    .digest('hex');
  
  const releaseInfo = {
    skill: skillName,
    version: version,
    filename: clawFileName,
    size: archive.pointer(),
    size_human: `${sizeMB} MB`,
    checksum_sha256: checksum,
    build_date: new Date().toISOString(),
    files: filesToCopy.length,
    openclaw_compatibility: packageJson.openclaw?.compatibility || ">=1.0.0"
  };
  
  fs.writeFileSync(
    path.join(distDir, 'release-info.json'),
    JSON.stringify(releaseInfo, null, 2)
  );
  
  fs.writeFileSync(
    path.join(distDir, 'checksum.sha256'),
    `${checksum}  ${clawFileName}`
  );
  
  console.log(`🔐 SHA256: ${checksum}`);
  
  // 清理构建目录
  fs.rmSync(buildDir, { recursive: true });
  
  console.log('\n📋 发布说明：');
  console.log('1. 分享 .claw 文件给其他用户');
  console.log(`2. 用户安装: openclaw skills install ${clawFilePath}`);
  console.log('3. 或上传到 ClawHub 供更多人使用');
  console.log('\n🚀 技能已准备好分享！');
});

archive.on('error', (err) => {
  throw err;
});

archive.pipe(output);
archive.directory(buildDir, false);
archive.finalize();