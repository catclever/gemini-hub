---
id: finneganapp_macos_打包脚本_177
title: Finnegan.app macOS 打包脚本
status: completed
priority: high
tags:
- build
- packaging
- host-freeze
session: null
---

# Finnegan.app macOS 打包脚本

## 变更概述
创建 `scripts/build_finnegan.sh` macOS 打包脚本，支持 production/dev 模式、可选 plugin 编译、前端 npm install+build、wails build -trimpath。首次本地 Mac 打包成功产出 19MB arm64 Finnegan.app。

## 验证结论

### 质量验证
- `wails build` exit code 0，耗时 22s
- 产物: `build/bin/Finnegan.app` (19MB, Mach-O 64-bit arm64)
- App bundle 结构完整: `Contents/MacOS/Finnegan` + `Contents/Resources/iconfile.icns` + `Contents/Info.plist`
- 自签名已完成 (Self-signing application: Done)
- 修复: 移除 `-upx` flag (upx 未安装), 改为条件检测

### 交付痕迹
- 新增: `scripts/build_finnegan.sh` (chmod +x)
- 产出: `build/bin/Finnegan.app` (darwin/arm64 production build)

## 验证结论
- [x] 核心逻辑已实现并通过验证
