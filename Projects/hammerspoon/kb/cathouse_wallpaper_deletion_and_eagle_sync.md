---
title: CatHouse Wallpaper Deletion & Eagle Sync State Machine
description: Documents the persistent offline blacklist manifest, shuffled non-repeating
  rotation history, network-agnostic daily standard wallpaper rotation, CatHouse 50-wallpaper
  top-up, wake triggers, caxins pending sync retry, and Eagle launch hooks.
date: '2026-12-22'
---

# CatHouse Wallpaper Deletion & Eagle Sync State Machine

## 1. 核心问题与设计要点
- **离线黑名单机制 (Offline Blacklist)**:
  - `sensitive_manifest.json` 作为全量敏感黑名单持久化存储，离线删除时不予清空；每当 Eagle 在线时，在线核查会自动拉取全库带有“色气”标签的所有项更新补充该黑名单。
  - `syncEagleWallpapers` 与 `ensureMinimumWallpapers` 仅将实际带有 `色气` 标签的项写入 `sensitive_manifest.json`，避免普通壁纸被误杀。
- **随机打乱 + 不重复轮换 (Shuffle + Cycle Rotation)**:
  - `syncEagleWallpapers`（当 `0 < count < #filtered_items` 时）、`ensureMinimumWallpapers` 与 `rotateDailyStandardWallpapers` 共用 `buildRotatedCandidates` + `v3/atelier/sync_history.json`。
  - 历史记录按过滤规则分桶（如 `in:wallpaper,色气|ex:|all:true` 与 `in:wallpaper|ex:色气|all:true`），互不干扰。
  - 每次按“本轮未同步 / 本轮已同步”分组，分别做 Fisher-Yates 洗牌，优先取未同步项；当跨轮回绕时重置本桶记录并仅写入本批已选 ID，确保全库轮完才重复且相邻两轮不撞车。
  - 仅在 `cp` 成功或目标文件已存在于本地时才写入历史，避免 NAS 未挂载（如 `cp status=nil`）时误消耗候选池。
- **每日普通壁纸自动轮换 (Daily Standard Rotation, 不限网络)**:
  - `rotateDailyStandardWallpapers(50, 20, "wallpaper", "色气")` 每日执行一次，状态持久化在 `v3/atelier/daily_rotation_state.json`（记录 `lastDate`、`lastPulled`、`lastRemoved`、`lastStandardCount`、`cycle`）。
  - 采用**先拉后删**策略：先从 `in:wallpaper|ex:色气|all:true` 桶拉取 20 张未在本地且未轮换过的新普通壁纸；仅在拉取成功后随机淘汰多余的旧 `eagle_sync_` 普通壁纸（排除 `sensitive_manifest.json` 与 `色气` 标签项，绝不碰自定义壁纸），维持普通池稳定在 50 张；若 `cp` 失败则中止淘汰且不写 `lastDate`，留待下次重试。
  - 在 `v3/atelier/wifi_tailscale.lua` 的 `M.init()`（启动 30s 后，句柄挂载在 `M.daily_init_timer` 防 GC）、`M.daily_rotation_timer`（每 30 分钟巡检）、唤醒/解锁（10s 后）与 Eagle 启动（10s 后）四个时机统一触发；今日已完成则秒跳过。
- **猫窝休眠唤醒保障与普通壁纸保底补齐 (CatHouse Cleanup & Top-up)**:
  - 进入猫窝、猫窝内休眠唤醒（`reason == "wake"`）或猫窝内打开 Eagle 时，统一调用 `cleanupAndTopUpInCatHouse()`：
    1. 先执行 `removeEagleWallpapers("色气")` 清除敏感壁纸；
    2. 回调中执行 `ensureMinimumWallpapers(50, "wallpaper", "色气")`，若本地壁纸数不足 50 张，则从 Eagle 自动补充带有 `wallpaper` 且不含 `色气` 标签的普通壁纸至 50 张；若 Eagle 离线则置 `pending_cathouse_topup = true`，待 Eagle 启动或下次唤醒自动补齐。
- **公司网络唤醒重试机制 (Caxins Wake Retry)**:
  - 在 `caxins` 网络下若因 Eagle API 尚未就绪导致同步失败，标记 `pending_caxins_sync = true`。
  - 在 `applyNetworkProfile` 中增加 `elseif new_location == "caxins" and pending_caxins_sync and reason == "wake"` 分支，唤醒时延时 3 秒自动重试同步，成功后解除 pending。
- **Eagle 应用启动监听 (App Watcher)**:
  - 通过 `hs.application.watcher` 监听 Eagle 启动：
    1. 无论在哪个网络，延时 10s 检查今日普通壁纸轮换；
    2. 在 `caxins`（公司）：触发壁纸同步（如 `pending_caxins_sync`）；
    3. 在 `CatHouse`（猫窝）：延时 3 秒待 Eagle API 就绪后，主动触发 `cleanupAndTopUpInCatHouse()` 进行二次审查清理与 50 张普通壁纸保底补齐。
