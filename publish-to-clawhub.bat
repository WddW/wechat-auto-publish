@echo off
chcp 65001 >nul
echo.
echo 🚀 WeChat Auto Publish 一键发布脚本
echo ======================================
echo.

REM 检查依赖
echo 🔍 检查依赖...
where git >nul 2>nul
if errorlevel 1 (
    echo ❌ 未找到 git，请先安装 Git
    pause
    exit /b 1
)
echo ✅ git 已安装

where node >nul 2>nul
if errorlevel 1 (
    echo ❌ 未找到 node，请先安装 Node.js
    pause
    exit /b 1
)
echo ✅ node 已安装

where npm >nul 2>nul
if errorlevel 1 (
    echo ❌ 未找到 npm，请先安装 npm
    pause
    exit /b 1
)
echo ✅ npm 已安装

echo ✅ 所有依赖检查通过
echo.

REM 检查当前目录
if not exist SKILL.md (
    echo ❌ 请在技能目录中运行此脚本
    pause
    exit /b 1
)

REM 读取配置
set /p GITHUB_USERNAME="📝 请输入你的 GitHub 用户名: "
set /p SKILL_NAME="📝 请输入技能名称 [wechat-auto-publish]: "
if "%SKILL_NAME%"=="" set SKILL_NAME=wechat-auto-publish
set /p SKILL_DESC="📝 请输入技能描述 [微信公众号自动发布技能]: "
if "%SKILL_DESC%"=="" set SKILL_DESC=微信公众号自动发布技能

echo.
echo 📋 发布配置:
echo   GitHub 用户名: %GITHUB_USERNAME%
echo   技能名称: %SKILL_NAME%
echo   技能描述: %SKILL_DESC%
echo.

REM 确认发布
set /p CONFIRM="🚀 确认发布？(y/N): "
if /i not "%CONFIRM%"=="y" (
    echo ⚠️  发布取消
    pause
    exit /b 0
)

REM 步骤1: 准备文件
echo.
echo 📁 步骤1: 准备发布文件...

REM 创建临时目录
set TEMP_DIR=%TEMP%\%SKILL_NAME%-%RANDOM%
mkdir "%TEMP_DIR%"
echo 临时目录: %TEMP_DIR%

REM 复制所有文件
xcopy /E /I /Y . "%TEMP_DIR%\%SKILL_NAME%\" >nul
cd /d "%TEMP_DIR%\%SKILL_NAME%"

REM 重命名 README
if exist GITHUB_README.md (
    ren GITHUB_README.md README.md
)

REM 更新 package.json
if exist package.json (
    powershell -Command "(Get-Content package.json) -replace 'yourusername', '%GITHUB_USERNAME%' | Set-Content package.json"
    powershell -Command "(Get-Content package.json) -replace 'WeChat Auto Publish Team', '%GITHUB_USERNAME%' | Set-Content package.json"
)

REM 更新 .clawhub.json
if exist .clawhub.json (
    powershell -Command "(Get-Content .clawhub.json) -replace 'yourusername', '%GITHUB_USERNAME%' | Set-Content .clawhub.json"
    powershell -Command "(Get-Content .clawhub.json) -replace 'WeChat Auto Publish Team', '%GITHUB_USERNAME%' | Set-Content .clawhub.json"
)

echo ✅ 文件准备完成

REM 步骤2: 创建 GitHub 仓库
echo.
echo 📦 步骤2: 创建 GitHub 仓库...

REM 检查是否已登录 GitHub CLI
where gh >nul 2>nul
if not errorlevel 1 (
    echo 使用 GitHub CLI 创建仓库...
    gh repo create "%SKILL_NAME%" --description "%SKILL_DESC%" --public --confirm
) else (
    echo ⚠️  未安装 GitHub CLI，请手动创建仓库:
    echo   1. 访问 https://github.com/new
    echo   2. 仓库名: %SKILL_NAME%
    echo   3. 描述: %SKILL_DESC%
    echo   4. 选择 Public
    echo   5. 不要初始化 README
    echo   按回车继续...
    pause
)

REM 步骤3: 初始化 Git 仓库
echo.
echo 🔧 步骤3: 初始化 Git 仓库...

REM 移除现有的 .git 目录
if exist .git rmdir /s /q .git

REM 初始化 Git
git init
git add .
git commit -m "Initial release: %SKILL_NAME% v1.0.0"

REM 添加远程仓库
set GIT_REPO=https://github.com/%GITHUB_USERNAME%/%SKILL_NAME%.git
git remote add origin "%GIT_REPO%"
git branch -M main

echo ✅ Git 仓库初始化完成

REM 步骤4: 推送到 GitHub
echo.
echo 📤 步骤4: 推送到 GitHub...

set /p PUSH_GIT="🚀 推送到 GitHub？(y/N): "
if /i "%PUSH_GIT%"=="y" (
    git push -u origin main
    
    REM 创建标签
    git tag v1.0.0
    git push origin v1.0.0
    
    echo ✅ 代码已推送到 GitHub
    echo 🔗 仓库地址: https://github.com/%GITHUB_USERNAME%/%SKILL_NAME%
) else (
    echo ⚠️  跳过 GitHub 推送
)

REM 步骤5: 发布到 ClawHub
echo.
echo 🎯 步骤5: 发布到 ClawHub...
echo.
echo 📝 ClawHub 发布说明:
echo   1. 访问 https://clawhub.com
echo   2. 点击 'Submit a Skill'
echo   3. 输入仓库 URL: https://github.com/%GITHUB_USERNAME%/%SKILL_NAME%
echo   4. 填写技能信息
echo   5. 提交审核
echo.
echo 📝 或使用 ClawHub CLI:
echo   npm install -g @clawhub/cli
echo   clawhub login
echo   clawhub publish
echo.

REM 步骤6: 清理
echo.
echo 🧹 步骤6: 清理临时文件...

cd ..
rmdir /s /q "%SKILL_NAME%"
cd %USERPROFILE%

echo ✅ 临时文件已清理

REM 完成
echo.
echo 🎉 发布准备完成！
echo.
echo 📋 下一步行动:
echo   1. 访问 GitHub 仓库确认文件
echo   2. 提交到 ClawHub 审核
echo   3. 在 OpenClaw Discord 社区分享
echo   4. 监控用户反馈和问题
echo.
echo 🔗 重要链接:
echo   GitHub 仓库: https://github.com/%GITHUB_USERNAME%/%SKILL_NAME%
echo   ClawHub: https://clawhub.com
echo   OpenClaw Discord: https://discord.gg/openclaw
echo   发布指南: PUBLISH_TO_CLAWHUB.md
echo.
echo 🚀 祝发布顺利！
echo.
pause