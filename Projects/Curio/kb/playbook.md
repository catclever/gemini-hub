---
title: Curio 构建、测试与打包操作手册（Playbook）
description: Curio Xcode 工具链切换、SwiftPM 沙盒测试命令及 Release dist/Curio.app 打包与验签标准操作手册。
date: '2026-12-02'
---

# Curio 构建、测试与打包操作手册（Playbook）

## 1. 工具链与环境约定
- 本机 `xcode-select -p` 默认可能指向 `/Library/Developer/CommandLineTools`（缺少 SwiftUI 宏编译所需的 `libSwiftUIMacros.dylib`）。
- 编译 `CurioApp` 或执行含 SwiftUI 宏的构建/测试时，必须显式设置：
  `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"`

## 2. 单元测试命令（沙盒隔离缓存）
```bash
DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" \
TMPDIR="$PWD/.build/tmp" \
CLANG_MODULE_CACHE_PATH="$PWD/.build/clang-cache" \
SWIFTPM_MODULECACHE_OVERRIDE="$PWD/.build/swift-cache" \
swift test --disable-sandbox \
  --cache-path "$PWD/.build/spm-cache" \
  --config-path "$PWD/.build/spm-config" \
  --security-path "$PWD/.build/spm-security"
```

## 3. Release 构建与 `dist/Curio.app` 打包
- 执行打包脚本（非 App Sandbox，ad-hoc 签名，Bundle ID `dev.local.curio`）：
  `bash scripts/build_app.sh`
- 产物路径：`/Users/kael/Projects/Curio/dist/Curio.app`
- 验签与权限校验：
  - `codesign --verify --verbose=2 dist/Curio.app`
  - `codesign -d --entitlements - dist/Curio.app`（确认无 `com.apple.security.app-sandbox` 权限限制）
  - `plutil -p dist/Curio.app/Contents/Info.plist`
- 启动应用：`open /Users/kael/Projects/Curio/dist/Curio.app`
