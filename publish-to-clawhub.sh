#!/bin/bash

# WeChat Auto Publish 一键发布脚本
# 自动完成 GitHub 仓库创建和 ClawHub 发布

set -e

echo "🚀 WeChat Auto Publish 一键发布脚本"
echo "======================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 检查依赖
echo -e "${BLUE}🔍 检查依赖...${NC}"

check_dependency() {
    if ! command -v $1 &> /dev/null; then
        echo -e "${RED}❌ 未找到 $1，请先安装${NC}"
        exit 1
    fi
    echo -e "${GREEN}✅ $1 已安装${NC}"
}

check_dependency git
check_dependency node
check_dependency npm

# 检查当前目录
if [ ! -f "SKILL.md" ]; then
    echo -e "${RED}❌ 请在技能目录中运行此脚本${NC}"
    exit 1
fi

echo -e "${GREEN}✅ 所有依赖检查通过${NC}"

# 读取配置
read -p "📝 请输入你的 GitHub 用户名: " GITHUB_USERNAME
read -p "📝 请输入技能名称 [wechat-auto-publish]: " SKILL_NAME
SKILL_NAME=${SKILL_NAME:-wechat-auto-publish}
read -p "📝 请输入技能描述 [微信公众号自动发布技能]: " SKILL_DESC
SKILL_DESC=${SKILL_DESC:-微信公众号自动发布技能}

echo -e "${BLUE}📋 发布配置:${NC}"
echo "  GitHub 用户名: $GITHUB_USERNAME"
echo "  技能名称: $SKILL_NAME"
echo "  技能描述: $SKILL_DESC"

# 确认发布
read -p "🚀 确认发布？(y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}⚠️  发布取消${NC}"
    exit 0
fi

# 步骤1: 准备文件
echo -e "${BLUE}📁 步骤1: 准备发布文件...${NC}"

# 创建临时目录
TEMP_DIR=$(mktemp -d)
echo "临时目录: $TEMP_DIR"

# 复制所有文件
cp -r . "$TEMP_DIR/$SKILL_NAME"
cd "$TEMP_DIR/$SKILL_NAME"

# 重命名 README
if [ -f "GITHUB_README.md" ]; then
    mv GITHUB_README.md README.md
fi

# 更新 package.json 中的仓库信息
if [ -f "package.json" ]; then
    sed -i "s|yourusername|$GITHUB_USERNAME|g" package.json
    sed -i "s|WeChat Auto Publish Team|$GITHUB_USERNAME|g" package.json
fi

# 更新 .clawhub.json
if [ -f ".clawhub.json" ]; then
    sed -i "s|yourusername|$GITHUB_USERNAME|g" .clawhub.json
    sed -i "s|WeChat Auto Publish Team|$GITHUB_USERNAME|g" .clawhub.json
fi

echo -e "${GREEN}✅ 文件准备完成${NC}"

# 步骤2: 创建 GitHub 仓库
echo -e "${BLUE}📦 步骤2: 创建 GitHub 仓库...${NC}"

# 检查是否已登录 GitHub CLI
if command -v gh &> /dev/null; then
    echo "使用 GitHub CLI 创建仓库..."
    gh repo create "$SKILL_NAME" --description "$SKILL_DESC" --public --confirm
else
    echo -e "${YELLOW}⚠️  未安装 GitHub CLI，请手动创建仓库:${NC}"
    echo "  1. 访问 https://github.com/new"
    echo "  2. 仓库名: $SKILL_NAME"
    echo "  3. 描述: $SKILL_DESC"
    echo "  4. 选择 Public"
    echo "  5. 不要初始化 README"
    echo "  按回车继续..."
    read
fi

# 步骤3: 初始化 Git 仓库
echo -e "${BLUE}🔧 步骤3: 初始化 Git 仓库...${NC}"

# 移除现有的 .git 目录（如果有）
rm -rf .git

# 初始化 Git
git init
git add .
git commit -m "Initial release: $SKILL_NAME v1.0.0"

# 添加远程仓库
GIT_REPO="https://github.com/$GITHUB_USERNAME/$SKILL_NAME.git"
git remote add origin "$GIT_REPO"
git branch -M main

echo -e "${GREEN}✅ Git 仓库初始化完成${NC}"

# 步骤4: 推送到 GitHub
echo -e "${BLUE}📤 步骤4: 推送到 GitHub...${NC}"

read -p "🚀 推送到 GitHub？(y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    git push -u origin main
    
    # 创建标签
    git tag v1.0.0
    git push origin v1.0.0
    
    echo -e "${GREEN}✅ 代码已推送到 GitHub${NC}"
    echo -e "${BLUE}🔗 仓库地址: https://github.com/$GITHUB_USERNAME/$SKILL_NAME${NC}"
else
    echo -e "${YELLOW}⚠️  跳过 GitHub 推送${NC}"
fi

# 步骤5: 发布到 ClawHub
echo -e "${BLUE}🎯 步骤5: 发布到 ClawHub...${NC}"

echo -e "${YELLOW}📝 ClawHub 发布说明:${NC}"
echo "  1. 访问 https://clawhub.com"
echo "  2. 点击 'Submit a Skill'"
echo "  3. 输入仓库 URL: https://github.com/$GITHUB_USERNAME/$SKILL_NAME"
echo "  4. 填写技能信息"
echo "  5. 提交审核"
echo ""
echo -e "${YELLOW}📝 或使用 ClawHub CLI:${NC}"
echo "  npm install -g @clawhub/cli"
echo "  clawhub login"
echo "  clawhub publish"
echo ""

# 步骤6: 清理
echo -e "${BLUE}🧹 步骤6: 清理临时文件...${NC}"

cd ..
rm -rf "$SKILL_NAME"
cd ~

echo -e "${GREEN}✅ 临时文件已清理${NC}"

# 完成
echo -e "${GREEN}🎉 发布准备完成！${NC}"
echo ""
echo -e "${BLUE}📋 下一步行动:${NC}"
echo "  1. 访问 GitHub 仓库确认文件"
echo "  2. 提交到 ClawHub 审核"
echo "  3. 在 OpenClaw Discord 社区分享"
echo "  4. 监控用户反馈和问题"
echo ""
echo -e "${BLUE}🔗 重要链接:${NC}"
echo "  GitHub 仓库: https://github.com/$GITHUB_USERNAME/$SKILL_NAME"
echo "  ClawHub: https://clawhub.com"
echo "  OpenClaw Discord: https://discord.gg/openclaw"
echo "  发布指南: PUBLISH_TO_CLAWHUB.md"
echo ""
echo -e "${GREEN}🚀 祝发布顺利！${NC}"