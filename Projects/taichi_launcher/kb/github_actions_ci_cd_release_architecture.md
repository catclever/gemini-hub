---
title: TaiChi GitHub Actions 云端自动构建与 DMG 发布架构
description: 记录 TaiChi 基于 GitHub Actions (macos-latest) 实现的自动打包流水线与 DMG/ZIP 产物发布标准
date: '2026-11-12'
---

# TaiChi GitHub Actions 云端自动构建与 DMG 发布架构

## 核心机制
- **工作流路径**: `.github/workflows/release.yml`
- **Runner 规格**: `macos-latest`（注意：GitHub Actions 于 2026 年 11 月正式退役 `macos-14`，需使用 `macos-latest` 或 `macos-15`）。
- **触发机制**:
  - `git push origin v*`（推送版本 Tag 自动触发云端构建和发布）
  - `workflow_dispatch`（支持在 GitHub 网页手动传入 tag_name 一键构建）

## 打包脚本链路
- 脚本：`build_app.sh --dmg [version]`
- 生成产物：
  - `TaiChi.app`（组装可执行文件、SwiftPM Bundle 资源与生成的 AppIcon）
  - `releases/TaiChi.dmg`（基于 hdiutil UDZO 压缩封装）
  - `releases/TaiChi.zip`（基于 ditto 保留 resource fork 封装）
- 动作：通过 `softprops/action-gh-release@v2` 自动挂载至 GitHub Release。
