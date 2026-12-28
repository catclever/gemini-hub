---
id: island_multi_app_playback_redesign_055
title: 灵动岛多应用同时/交替播控重构与左右图标交互升级
status: in_review
priority: high
tags:
- island
- media-control
- multi-app
- ui
session: conversation://a45a16ff-d5dc-4e68-9fa7-14bf2d83209a
---

# 灵动岛多应用同时/交替播控重构与左右图标交互升级

## 任务目标与背景
重构灵动岛播控以完善多应用同时播放与交替播放支持（阶段一 + 阶段二）：
1. MediaSession 多会话状态池（按 bundleIdentifier 隔离 title/artist/artworkData/status/duration/elapsedTime/mediaType/isLiked/controlCapability），新增 systemNowPlayingBundleId / pinnedSessionId / activeSessionId。
2. 修复 MediaObserver.parseJSON 跨 App diff 增量污染（切换 bundleIdentifier 时从对应会话恢复或重置瞬态字段，按需单次 get 补齐），并自动沉淀所有流式/CDP/AppleScript 音源进 sessions 列表。
3. 焦点仲裁（自动跟随 + 手动锁定 Pin）、防抢占抖动、暂停/退出平滑回退到其他活跃音源。
4. HTTP/CDP 推送（/api/media/like_status、/api/lyrics/push）与 LyricManager 按 bundleIdentifier 隔离防污染。
5. ControlCapability 分级路由，消除 sendCommand/toggleApp 假定向误控；修复 seek(to:) 秒/微秒单位问题。
6. 收起态左右图标交互升级：左侧左键唤醒当前应用、右键播/停；右侧左键弹出/收起播放列表（哪怕只有 1 个音源也弹出）、右键播/停；多音源时右侧显示徽标/锁标。
7. 升级 MultiAppListView（点击整行切换并锁定焦点、顶部自动/锁定开关、按可控能力显示播停或唤醒、修复分隔线）、ExpandedPanelView 及 MenuBarPlayerView 顶部轻量音源切换胶囊。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - 草稿语法校验：`swiftc -parse` 8/8 文件通过（0 error）。
  - 合并后完整编译与打包：`bash build_app.sh`（Xcode 工具链 Swift 6）退出码 0，`Build complete! (4.91s)`，完成 `TaiChi.app` 自签打包（`TaiChi Self-Signed`）。
- **交付轨迹**：
  - 已合并 8 个源文件（`MediaObserver.swift`、`LyricManager.swift`、`ServerManager.swift`、`IslandView.swift`、`MultiAppListView.swift`、`ExpandedPanelView.swift`、`MenuBarLyricManager.swift`、`IslandManager.swift`），待用户手动重启 `TaiChi.app` 体验验收。

- **交互微调（已合入）**：按用户验收反馈，将 [IslandView.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/IslandView.swift) 收起态左右图标左右键互换：左右两侧统一左键播/停，左侧右键弹出应用、右侧右键弹出列表（单音源也弹），与展开态唱片保持一致。

- **Bug 修复（已合入）**：修复弹出 `.multiAppList` 后鼠标从刘海移到下方独立面板时触发 `handleHover(false)` 立即自动关闭的问题（[IslandView.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/IslandView.swift) 中 `.multiAppList` 状态不再被悬停离开或切歌横幅打断，统一由外部点击或再次右键关闭；[IslandManager.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/IslandManager.swift) 将 `isMultiAppHovered` 计入 `effectiveHover`）。

- **Bug 修复（已合入）**：修复 [MediaObserver.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/MediaObserver.swift) 在 diff 模式下无法区分 JSON 显式 `null`（字段清空/播放停止）与缺省字段、且忽略空 `payload` 导致已停止音源（如企业微信）长期残留并错绑后续音频的问题；新增三态 `PatchField<T>` 解码、`parentApplicationBundleIdentifier` 解析、`clearSystemNowPlayingSession` 清理以及切换系统焦点时旧 `.mediaRemoteGlobal` 会话降级。
