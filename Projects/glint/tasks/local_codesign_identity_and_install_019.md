---
id: local_codesign_identity_and_install_019
title: 支持本地固定代码签名证书并打包安装 Glint.app
status: completed
priority: medium
tags:
- codesign
- tcc
- packaging
session: conversation://18ffe720-1cde-4d9b-a608-c2a0ffe9cec9
---

# 支持本地固定代码签名证书并打包安装 Glint.app

## 任务目标与背景
Add persistent local Code Signing identity support to scripts/build_app.sh (auto-detecting GLINT_CODESIGN_IDENTITY or 'Glint Local Dev Signing' with fallback to ad-hoc '-'), generate & trust the local Code Signing certificate in Login Keychain so macOS Accessibility TCC persists across rebuilds, and build + install /Applications/Glint.app with lsregister.
KB refs: playbook.md, graveyard/appkit_cold_launch_weak_delegate.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 执行 `bash scripts/setup_codesign_cert.sh` 成功生成并信任本地自签证书（`security find-identity -v -p codesigning` 输出 `C235735361C4F6B03C04A8631B9DE6B73DE1DB3B "Glint Local Dev Signing"`，退出码 `0`）。
  - 执行 `codesign -dr - /Applications/Glint.app` 实测绑定固定证书叶哈希：`designated => identifier "dev.local.glint" and certificate leaf = H"c235735361c4f6b03c04a8631b9de6b73de1db3b"`（`codesign -dv --verbose=2` 显示 `Signature size=1686`）。
- **交付与环境流向**：
  - 新增 `/Users/kael/Projects/glint/scripts/setup_codesign_cert.sh` 并更新 `/Users/kael/Projects/glint/scripts/build_app.sh` 自动识别 `"Glint Local Dev Signing"`（无证书回退 `-`）。
  - 执行 `bash scripts/build_app.sh --release --install` 完成 Release 编译（`Build complete! (12.05秒)`）、固定证书签名、安装至 `/Applications/Glint.app` 并执行 `lsregister -f /Applications/Glint.app`（退出码 `0`）。
