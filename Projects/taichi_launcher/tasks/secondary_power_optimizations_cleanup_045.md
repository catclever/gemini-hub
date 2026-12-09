---
id: secondary_power_optimizations_cleanup_045
title: 清理 4 项次要耗电点（收起器差量防抖、权限按需轮询、图标封面缓存、音频保活精简订阅）
status: completed
priority: medium
tags:
- power
- performance
- menubar
- island
session: 5be557f6-45a3-46ef-b995-7681379ee97a
---

# 清理 4 项次要耗电点（收起器差量防抖、权限按需轮询、图标封面缓存、音频保活精简订阅）

## 任务目标与背景
待补充具体需求背景。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 修改范围（6 个文件，严格未触碰 MenuBarLyricManager.swift）
1. `Sources/TaiChi/Island/MenuBarCollapserManager.swift`：缓存 `expandedChevronImage`，对 `spacerItem` / `toggleItem` 可见性、宽度、`alphaValue`、`title`、`attributedTitle`、`image`、`toolTip` 做差量写入防抖，并在主线程 `.mouseMoved` 节流分支优先使用 `MainActor.assumeIsolated` 避免无效 `Task` 分配。
2. `Sources/TaiChi/Permissions.swift` & `Sources/TaiChi/SettingsView.swift`：移除 `PermissionsManager.init()` 中的永久 1Hz 轮询定时器，改为 `SettingsWindowManager.show()` / `NSWindow.willCloseNotification` 按需启停（授权未完成时弹窗后同样按需开启，全部授权后自动停止），并对 `@Published` 权限属性加变更守卫。
3. `Sources/TaiChi/Island/IslandView.swift`：为 `getAppIcon(bundleId:)` 增加 `@MainActor` 内存缓存；将 10Hz `localElapsedTime` 状态替换为 `currentLyricIndex` 仅在切句时刷新视图。
4. `Sources/TaiChi/Island/ExpandedPanelView.swift`：通过 `@State cachedArtwork` 与静态兜底图标缓存专辑封面 `NSImage`，仅在 `artworkData` 变更时解码，消除 10Hz 重复 `NSImage(data:)` 解码开销。
5. `Sources/TaiChi/AudioKeepAliveManager.swift`：将 `MediaObserver.shared.$state` 订阅精简为 `.map { $0.isPlaying }.removeDuplicates()`。

## 验证结论
- **质量验证**：
  - `dev` 子代理沙盒校验：`swiftc -parse` 全量 6 份草稿退出码 `0`（零语法错误）；`Permissions` 草稿经 `swiftc -swift-version 6 -typecheck -sdk MacOSX27.2.sdk` 退出码 `0`。
  - 合入后全量编译打包：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer bash build_app.sh` 退出码 `0`，输出 `Build complete! (6.03秒)`，仅含历史既有警告（`WindowList.swift:224`、`TaiChi.swift:637`），6 个改动文件零新增警告/错误；`codesign --verify --deep --strict` 校验通过，成功打包 [`TaiChi.app`](file:///Users/kael/Projects/taichi_launcher/TaiChi.app)。
- **交付链路**：
  - 基线存量快照（23 个文件，排除 `*.bak`/`*.draft`）：本地 commit `d20cb4f`（未 push）。
  - 本次 4 项耗电优化独立提交（仅上述 6 个文件）：本地 commit `f78ff66`（未 push）。
