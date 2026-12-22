---
id: sync_wallpaper_swap_history_054
title: Sync wallpaper history on Hammerspoon swap to prevent screen disconnect revert
status: completed
priority: high
tags:
- wallpaper
- multiscreen
- bugfix
session: conversation://79cfa02a-d63d-4eb9-b9df-b4f38d70762f
---

# Sync wallpaper history on Hammerspoon swap to prevent screen disconnect revert

## 任务目标与背景
新增 POST /api/wallpaper/sync_swap 接口及 WallpaperManager.syncSwappedWallpapers，同步更新 TaiChiSettings.shared.wallpaperHistory 并支持 WallpaperHistoryEntry.localPath 恢复，防止断屏/重连触发 screensChanged 时将已交换的壁纸回滚。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - `luajit -bl Sources/TaiChi/Resources/Hammerspoon/actions/wallpaper_action.lua > /dev/null` → `TEMPLATE_OK`
  - `cd /Users/kael/Projects/taichi_launcher && ./build_app.sh` → `Build complete! (7.87秒)`，`codesign --verify --deep --strict TaiChi.app` 通过（使用 `TaiChi Self-Signed` 签名，新增代码零编译警告/错误）。
- **交付轨迹**：
  - 已修改 `Sources/TaiChi/Models.swift`（`WallpaperHistoryEntry` 新增向后兼容可选字段 `localPath: String?`）、`Sources/TaiChi/WallpaperManager.swift`（新增 `SwapSyncItem` 与 `syncSwappedWallpapers`，并在 `onScreensChanged`/`revertToPrevious`/`saveCurrent`/`processEaglePendingQueue` 统一走 `resolvedImagePath(for:)`）、`Sources/TaiChi/ServerManager.swift`（新增 `POST /api/wallpaper/sync_swap` 路由）及 `Sources/TaiChi/Resources/Hammerspoon/actions/wallpaper_action.lua`。
  - 已重新打包 `/Users/kael/Projects/taichi_launcher/TaiChi.app`（严格遵守规范未自动重启运行中的 TaiChi 进程）。
