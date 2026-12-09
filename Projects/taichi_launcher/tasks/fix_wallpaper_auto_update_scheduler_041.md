---
id: fix_wallpaper_auto_update_scheduler_041
title: 修复壁纸自动更新调度器休眠冻结与配置覆盖隐患
status: completed
priority: high
tags:
- bugfix
- wallpaper
session: 5ce12d0a-ffce-4534-a687-3206ef091336
---

# 修复壁纸自动更新调度器休眠冻结与配置覆盖隐患

## 变更概述
修复 TaiChi 壁纸自动更新在 macOS 休眠唤醒后失效的问题（7200s SuspendingClock 阻塞、缺少唤醒监听、屏幕拓扑未刷新、拉取失败防抖过长及 wallpaper.json 解析失败覆盖隐患）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - 修改 [WallpaperManager.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/WallpaperManager.swift)：将 7200s `SuspendingClock` 睡眠改为每 300s 的 `ContinuousClock` 轮询；新增 `NSWorkspace.didWakeNotification`（延迟 8s）与 `NSWorkspace.screensDidWakeNotification`（延迟 5s）监听；每次定时/唤醒检查主动刷新屏幕拓扑；拆分纯函数 `shouldUpdateWallpaper` 与实际结果回写（成功冷却 60s / 失败退避 120s），并增加 `inFlightScreens` 并发保护与 `onScreensChanged` 的 `enableAutoChange` / `screenConfig.enabled` 门控。
  - 修改 [Models.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Models.swift)：`saveWallpaperEngineConfig()` 增加 `!isInitializing` 保护；`loadWallpaperEngineConfig()` 仅在 `wallpaper.json` 文件不存在时写入默认配置，避免解析失败误覆盖现有配置；开启 `isWallpaperEngineEnabled` 时主动唤醒调度器。
  - 执行 `bash build_app.sh`：使用 `/Applications/Xcode.app/Contents/Developer` 工具链编译完成（`Build complete! (7.97秒)`），成功生成并签名 `TaiChi.app`（exit code 0）；`find Sources -name '*.bak.swift'` 无残留备份文件。
- **交付状态**：
  - 已完成本地代码修复与 `TaiChi.app` 打包构建（未执行 Git commit/push，未自动重启运行中的 `TaiChi` 进程，遵循 `playbook.md` 规范待用户手动重启生效）。
