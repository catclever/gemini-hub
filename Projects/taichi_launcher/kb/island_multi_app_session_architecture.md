---
title: 灵动岛多应用播控会话池与收起态双图标交互规范
description: 记录灵动岛多应用播控 MediaSession 状态池、可控能力分级、歌词/红心隔离与收起态左右图标（左键统一播停、左侧右键唤醒、右侧右键弹列表）交互规范
date: '2026-12-28'
domain: island
---

# 灵动岛多应用播控会话池与收起态双图标交互规范

## 1. 多会话状态池架构 (`MediaObserver`)
- 以 `sessions: [String: MediaSession]`（按 `bundleIdentifier` 为键）隔离存储各音源完整元数据（`title`、`artist`、`artworkData`、`status`、`duration`、`elapsedTime`、`mediaType`、`isLiked`、`controlCapability`）。
- 维护三指针：`systemNowPlayingBundleId`（MediaRemote 当前系统焦点）、`pinnedSessionId`（用户手动锁定源，`nil` 为自动跟随）、`activeSessionId`（当前灵动岛/菜单栏展示源，`state` 为其派生投影）。
- **跨 App Diff 隔离**：保持 `mediaremote-adapter.pl stream` diff 模式以维持低功耗，但在 `parseJSON` 检测到 `bundleIdentifier` 切换时仅合并目标会话自身快照、重置瞬态字段（`mediaType`/`artworkData`/`isLiked`），缺失核心元数据时触发单次防抖 `adapter get` 补齐。
- **焦点仲裁与平滑回退**：锁定模式下不被后台音频抢占；自动模式采用 1.5s 防抖窗口抑制双播放抖动；当前 App 暂停或退出（`didTerminateApplicationNotification`）时自动晋升其他活跃会话，而非直接清空为 `.stopped`。

## 2. 可控能力分级与防误控
- `MediaControlCapability` 分为 `.cyberCDP`、`.appleScript`、`.mediaRemoteGlobal` 三级。
- 仅当目标会话为 `.cyberCDP`/`.appleScript`，或为当前 `systemNowPlayingBundleId` 时，才直接下发后台播控指令；后台非焦点第三方应用严禁盲目发送全局 MediaRemote 指令，改为通过三步 `activateMediaApp` 唤醒接管。
- `seek(to:)` 按 `MediaRemoteAdapter.h` 约定将秒转为微秒（`Int64(time * 1_000_000)`），并限定仅作用于系统当前 NowPlaying 焦点。

## 3. HTTP / 歌词按 `bundleIdentifier` 隔离
- `/api/media/like_status` 与 `/api/lyrics/push` 支持可选 `bundleIdentifier`；`LyricManager` 按 `"\(bundleId ?? "global")::\(query)"` 隔离 16 条有界缓存与 10 秒防覆盖窗口，杜绝后台音源污染前台歌词与红心。

## 4. 收起态左右图标交互契约
- **左侧图标（唱片 / `RecordClickOverlay`）**：
  - **左键单击**：播放 / 暂停当前主控音源（`sendTargetedCommand(2)`，与展开态大唱片一致）。
  - **右键单击 / Control+左键**：弹出 / 唤醒当前媒体应用（`activateMediaApp`，含 200ms 防抖）。
- **右侧图标（App 图标 / `RightAppIconClickOverlay`）**：
  - **左键单击**：播放 / 暂停当前主控音源（`sendTargetedCommand(2)`）。
  - **右键单击 / Control+左键**：弹出 / 收起播放列表（`.multiAppList`），**哪怕只有 1 个音源也弹出**。
  - 多音源时（`orderedSessions.count > 1`）在图标角落显示极简数量/锁标徽标；单音源时保持原有极简外观。
