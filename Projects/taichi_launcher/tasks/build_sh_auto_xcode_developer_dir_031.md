---
id: build_sh_auto_xcode_developer_dir_031
title: build_app.sh 自动优先使用完整 Xcode 工具链
status: completed
priority: medium
tags:
- build
- macos27
- xcode
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 背景与原因
macOS 27.2+ 升级后默认 `CommandLineTools` 缺少 `libSwiftUIMacros.dylib`，直接运行 `bash build_app.sh` 会报 `SwiftUIMacros.StateMacro` 找不到。

## 修改内容
在 `build_app.sh` 构建前增加自动检测逻辑：当环境变量 `DEVELOPER_DIR` 未手动指定且 `/Applications/Xcode.app/Contents/Developer` 存在时，自动 `export DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"`。

## 验证结论
- **质量与构建验证**：
  - `bash -n build_app.sh` 语法检查退出码 `0`；
  - 直接运行 `bash build_app.sh`（不额外传 `DEVELOPER_DIR`）输出 `Using Xcode toolchain: /Applications/Xcode.app/Contents/Developer`，并完成编译打包与签名（`Build complete! (0.26秒)`，退出码 `0`）。
  - 遵循 Playbook 规范未自动 kill 或重启 `TaiChi.app`。
- **交付跟踪**：
  - 修改文件：`build_app.sh`
