---
title: Glint 构建、打包与协议联调 Playbook
description: Glint 日常 SwiftPM 编译单测、本地固定代码签名证书配置、Glint.app 打包签名、LaunchServices 协议刷新与命令行唤起实测标准指令集。
date: '2026-12-07'
---

## 1. 编译与单元测试（沙盒内可直接执行）
```bash
# 增量编译检查
swift build

# 运行单元测试套件
swift test

# 沙盒内指定 Xcode 工具链与本地缓存路径执行 Release 编译（免 manifest 沙盒阻断）
CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache SWIFT_MODULECACHE_PATH=/tmp/glint-swift-cache swift build --disable-sandbox -c release --product Glint
```

## 2. 本地固定代码签名证书（一次配置，防止重编丢辅助功能 TCC）
> 需访问 `~/Library/Keychains/login.keychain-db` 并弹出一次系统信任验证，在主对话授权执行：
```bash
bash scripts/setup_codesign_cert.sh
```
- 使用 `/usr/bin/openssl`（macOS LibreSSL）生成 `Glint Local Dev Signing` 自签 `codeSigning` 证书并导入信任；已存在有效身份时自动跳过。

## 3. 组装本地 Glint.app 应用包
```bash
# 编译并组装 build/Glint.app（自动检测 'Glint Local Dev Signing'，无证书时回退 Ad-hoc '-'）
bash scripts/build_app.sh
```

## 4. 安装至 /Applications 并刷新 LaunchServices（供 Velja 识别）
> 涉及访问钥匙串签名、写入 `/Applications` 与调用系统 `lsregister`，需在主对话授权执行：
```bash
# Debug 或 Release 安装
bash scripts/build_app.sh --release --install
```
内部关键刷新与签名验证参考：
```bash
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f /Applications/Glint.app
codesign -dr - /Applications/Glint.app
```

## 5. 命令行唤起联调测试
```bash
# 测试自定义 Scheme 唤起 Mode A 预览窗
open "glint://peek?url=https%3A%2F%2Fexample.com%3Futm_source%3Dtest"

# 测试指定 Glint 打开普通 HTTPS 链接（模拟 Velja 分发）
open -a /Applications/Glint.app "https://example.com"
```
