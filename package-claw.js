#!/usr/bin/env node

/**
 * WeChat Auto Publish 技能打包脚本
 * 将技能打包为 .claw 文件，便于分享和安装
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');
const archiver = require('archiver');

// 检查是否安装了archiver
try {
  require('archiver');
} catch (error) {
  console.log('❌ 需要安装archiver: npm install archiver');
  process.exit(1);
}

console.log('📦 开始打包 WeChat Auto Publish 技能...\n');

// 创建临时目录
const tempDir = path.join(__dirname, '.temp-pack');
if (fs.existsSync(tempDir)) {
  fs.rmSync(tempDir, { recursive: true });
}
fs.mkdirSync(tempDir, { recursive: true });

// 复制必要文件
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

console.log('📄 复制文件到打包目录...');
filesToCopy.forEach(item => {
  const source = path.join(__dirname, item);
  const dest = path.join(tempDir, item);
  
  if (fs.existsSync(source)) {
    if (fs.statSync(source).isDirectory()) {
      copyDir(source, dest);
    } else {
      fs.copyFileSync(source, dest);
    }
    console.log(`  ✅ ${item}`);
  }
});

// 创建版本文件
const version = require('./package.json').version;
const versionInfo = {
  name: 'wechat-auto-publish',
  version: version,
  buildDate: new Date().toISOString(),
  openclawVersion: '>=1.0.0'
};

fs.writeFileSync(
  path.join(tempDir, 'version.json'),
  JSON.stringify(versionInfo, null, 2)
);

// 创建.claw文件
const outputFile = path.join(__dirname, `wechat-auto-publish-${version}.claw`);
const output = fs.createWriteStream(outputFile);
const archive = archiver('zip', {
  zlib: { level: 9 }
});

output.on('close', () => {
  console.log(`\n🎉 打包完成！`);
  console.log(`📦 文件: ${outputFile}`);
  console.log(`📊 大小: ${(archive.pointer() / 1024 / 1024).toFixed(2)} MB`);
  
  // 清理临时目录
  fs.rmSync(tempDir, { recursive: true });
  
  console.log('\n📋 安装说明：');
  console.log('1. 使用clawhub安装:');
  console.log(`   npx clawhub install ${outputFile}`);
  console.log('\n2. 或手动安装:');
  console.log(`   openclaw skills install ${outputFile}`);
  console.log('\n3. 配置微信公众号信息后即可使用！');
});

archive.on('error', (err) => {
  throw err;
});

archive.pipe(output);
archive.directory(tempDir, false);
archive.finalize();

// 辅助函数：复制目录
function copyDir(source, dest) {
  if (!fs.existsSync(dest)) {
    fs.mkdirSync(dest, { recursive: true });
  }
  
  const files = fs.readdirSync(source);
  files.forEach(file => {
    const sourcePath = path.join(source, file);
    const destPath = path.join(dest, file);
    
    if (fs.statSync(sourcePath).isDirectory()) {
      copyDir(sourcePath, destPath);
    } else {
      fs.copyFileSync(sourcePath, destPath);
    }
  });
}