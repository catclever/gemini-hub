---
title: CatHouse Wallpaper Deletion & Eagle Sync State Machine
description: Documents the persistent offline blacklist manifest, CatHouse 50-wallpaper
  normal top-up, wake triggers, caxins pending sync retry, and Eagle launch hooks.
date: '2026-11-20'
---

# CatHouse Wallpaper Deletion & Eagle Sync State Machine

## 1. 核心问题与设计要点
- **离线黑名单机制 (Offline Blacklist)**:
  - `sensitive_manifest.json` 作为全量敏感黑名单持久化存储，离线删除时不予清空；每当 Eagle 在线时，在线核查会自动拉取全库带有“色气”标签的所有项更新补充该黑名单。
  - `syncEagleWallpapers` 与 `ensureMinimumWallpapers` 仅将实际带有 `色气` 标签的项写入 `sensitive_manifest.json`，避免普通壁纸被误杀。
- **猫窝休眠唤醒保障与普通壁纸保底补齐 (CatHouse Cleanup & Top-up)**:
  - 进入猫窝、猫窝内休眠唤醒（`reason == "wake"`）或猫窝内打开 Eagle 时，统一调用 `cleanupAndTopUpInCatHouse()`：
    1. 先执行 `removeEagleWallpapers("色气")` 清除敏感壁纸；
    2. 回调中执行 `ensureMinimumWallpapers(50, "wallpaper", "色气")`，若本地壁纸数不足 50 张，则从 Eagle 自动补充带有 `wallpaper` 且不含 `色气` 标签的普通壁纸至 50 张；若 Eagle 离线则置 `pending_cathouse_topup = true`，待 Eagle 启动或下次唤醒自动补齐。
- **公司网络唤醒重试机制 (Caxins Wake Retry)**:
  - 在 `caxins` 网络下若因 Eagle API 尚未就绪导致同步失败，标记 `pending_caxins_sync = true`。
  - 在 `applyNetworkProfile` 中增加 `elseif new_location == "caxins" and pending_caxins_sync and reason == "wake"` 分支，唤醒时延时 3 秒自动重试同步，成功后解除 pending。
- **Eagle 应用启动监听 (App Watcher)**:
  - 通过 `hs.application.watcher` 监听 Eagle 启动：
    1. 在 `caxins`（公司）：触发壁纸同步（如 `pending_caxins_sync`）；
    2. 在 `CatHouse`（猫窝）：延时 3 秒待 Eagle API 就绪后，主动触发 `cleanupAndTopUpInCatHouse()` 进行二次审查清理与 50 张普通壁纸保底补齐。
