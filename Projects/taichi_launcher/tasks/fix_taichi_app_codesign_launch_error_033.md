---
id: fix_taichi_app_codesign_launch_error_033
title: 修复 TaiChi.app Bundle 签名破坏导致启动报 POSIX 162 的问题
status: completed
priority: high
tags:
- codesign
- build
- macos27
- bugfix
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 问题原因
1. `build_app.sh` 先前将 `TaiChi_TaiChi.bundle` 额外复制到 `TaiChi.app/` 根目录和 `TaiChi.app/Contents/MacOS/`，导致 `codesign --force --deep --sign - TaiChi.app` 报错 `unsealed contents present in the bundle root` 中止签名，残留旧 `CodeResources` 且 `Info.plist=not bound`；
2. 原地 `cp` 覆盖 `Contents/MacOS/TaiChi` 复用旧 inode，叠加签名损坏触发 macOS 27 Launchd / RunningBoard `RBSRequestErrorDomain Code=5` / `NSPOSIXErrorDomain Code=162`。

## 修复内容
修改 `build_app.sh`：
1. 拷贝二进制前先 `rm -f "$APP_BUNDLE/Contents/MacOS/$APP_NAME"` 分配新 inode；
2. 移除 `TaiChi.app/` 根目录和 `Contents/MacOS/` 中的冗余 `TaiChi_TaiChi.bundle`，仅保留 `Contents/Resources/TaiChi_TaiChi.bundle`（`Bundle.module` 首位候选路径）；
3. 签名前清理旧 `_CodeSignature`，并在 `codesign --force --deep --sign -` 后强制校验 `codesign --verify --deep --strict "$APP_BUNDLE"`。

## 验证结论
- **质量与签名验证**：
  - `bash build_app.sh` 退出码 `0`（无 `unsealed contents` 报错）；
  - `ls -la TaiChi.app` 根目录仅含 `Contents`；
  - `codesign -vvv --deep --strict TaiChi.app` 输出 `TaiChi.app: valid on disk` 与 `satisfies its Designated Requirement`；
  - `codesign -dvvv TaiChi.app` 确认 `Identifier=com.kael.taichi`、`Info.plist entries=10`、`Sealed Resources version=2 rules=13 files=49`。
- **交付跟踪**：
  - 修改文件：`build_app.sh`
  - 公墓记录：`graveyard/bundle_root_unsealed_codesign_launch_162.md`
