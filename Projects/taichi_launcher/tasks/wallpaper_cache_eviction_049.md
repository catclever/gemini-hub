---
id: wallpaper_cache_eviction_049
title: 实现壁纸磁盘缓存清理与生命周期管理
status: in_review
priority: medium
tags:
- wallpaper
- cache
- swift
session: conversation://e49d85e4-e9c6-438d-b161-2193b2ef3078
---

# 实现壁纸磁盘缓存清理与生命周期管理

## 任务目标与背景
为 TaiChi 壁纸引擎实现本地磁盘缓存清理与生命周期管理：
1. Pinned Set 保护：保护 wallpaperHistory 各屏幕最后一条（含断连外接屏）及 eaglePendingTasks 中的 photoId；不清除已断开屏幕的 wallpaperHistory 键与 desiredByScreen。
2. TTL + LRU 双保险：应用/命中壁纸时刷新文件 modificationDate 作为最后使用时间；先淘汰超过保留天数（默认 30 天）的非受保护文件，再按 LRU 淘汰超出容量上限（默认 500 MB）的非受保护文件至上限的 90% 水位；downloadAndApply 使用 .reloadIgnoringLocalCacheData 避免系统 URLCache 重复缓存。
3. 触发时机：WallpaperManager.startEngine() 启动延迟 180s 异步清理 + downloadAndApply 新图片落盘后按需异步清理（不加入 setupTimerLoop 定时巡检）。
4. 配置与 UI：TaiChiSettings（UserDefaults）新增 wallpaperCacheMaxSizeMB / wallpaperCacheTTLDays（不改 wallpaper.json 写入）；SettingsView WallpaperEngineSection 增加缓存占用统计、上限/周期配置、清空缓存（保留 Pinned Set）与打开缓存目录按钮。
5. 容错：revertToPrevious 自动跳过本地文件已缺失的历史条目并回退到最近一条存在的缓存。
参考 KB：multiscreen_wallpaper_mapping_gotchas.md（多屏壁纸保护及 SwiftPM 禁止 .bak.swift 规则）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `dev` 子代理语法与 Swift 6 严格并发类型检查：`swiftc -parse -swift-version 6` 与 `swiftc -typecheck -swift-version 6 -target arm64-apple-macosx13.0` 均以退出码 `0` 通过（0 errors, 0 concurrency warnings）。
   - `dev` 子代理独立逻辑单测（`test_wallpaper_cache_eviction.swift`）：**10 passed, 0 failed**（覆盖默认值与 `0` 不限配置、Pinned Set 保护全屏最后一张与 Eagle 待传队列、TTL 过期淘汰、90% 水位 LRU 淘汰、手动保留当前壁纸清空缓存、`revertToPrevious` 跳过缺失文件与历史保护）。
   - 合并后全量包编译验证：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer swift build` 退出码 `0`（`Build complete! (15.85秒)`），`Models.swift` / `WallpaperManager.swift` / `SettingsView.swift` 零报错零新增警告。
2. **交付与变更文件**：
   - 修改文件：`Sources/TaiChi/Models.swift`、`Sources/TaiChi/WallpaperManager.swift`、`Sources/TaiChi/SettingsView.swift`（原文件已备份为 `.swift.bak`）。
   - 状态：已进入 `in_review`，待用户验收后确认是否打包 `TaiChi.app` 及标记 `completed`。

- **应用打包**：已执行 `bash build_app.sh`（退出码 `0`，`Build complete! (0.35秒)`，完成签名），生成产物 `/Users/kael/Projects/taichi_launcher/TaiChi.app`（遵循 Iron Rules 未自动重启进程，待用户手动重启并验收）。
