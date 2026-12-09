---
id: fix_island_space_switch_white_flash_040
title: 修复切屏时灵动岛窗口在刘海下方闪现大面积白屏
status: completed
priority: high
tags:
- bug
- island
- macos27
- space
session: bcb6360a-76c5-4028-87e6-2db3e992b636
---

# 修复切屏时灵动岛窗口在刘海下方闪现大面积白屏

## 任务目标与背景
消除 macOS 27.2.1 切换 Space 时 TaiChi 灵动岛主窗口（原固定 800×200）在刘海下方闪现大面积白色矩形并随后消失的问题，同步加固全部 3 个 IslandManager 悬浮面板。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 技术方案与核心改动
1. **`Sources/TaiChi/Island/CGSSpace.swift`**:
   - 新增 `SkyLightSpaceBridge`（`Sendable`），动态解析 `SLSMainConnectionID` 与 `SLSSpaceAddWindowsAndRemoveFromSpaces`（mask `7`），将 `notchSpace` 窗口从常规桌面 Space 中原子移出并独占托管于最高优先级私有 SkyLight Space（保留 `CGSAddWindowsToSpaces` 作为回退）。
   - 为 `CGSSpace` 补充 `@MainActor` 隔离并新增 `delegate(_ window: NSWindow)` 方法；移除空 `windowNumber` 过滤以消除无效调用。
2. **`Sources/TaiChi/TaiChi.swift`**:
   - 加固 `AcceptingFirstMouseHostingView`：重写 `isOpaque = false`，在 `init(rootView:)`、`init?(coder:)`、`viewDidMoveToWindow()`、`updateLayer()` 中强制开启 `wantsLayer = true` 并锁定 `layer?.isOpaque = false`、`layer?.backgroundColor = NSColor.clear.cgColor`，消除图层回退白色底板。
3. **`Sources/TaiChi/Island/IslandManager.swift`**:
   - 统一 `configureOverlayPanel(_:)` 配置全部 3 个 `NSPanel`（`window` / `lyricWindow` / `multiAppListWindow`）：保持 `collectionBehavior = [.stationary, .ignoresCycle, .fullScreenAuxiliary]`（不恢复 `.canJoinAllSpaces`），补全 `hidesOnDeactivate = false`、`canHide = false`、`isFloatingPanel = true`、`isMovable = false`、`titleVisibility = .hidden`、`titlebarAppearsTransparent = true`、`animationBehavior = .none`。
   - 为主灵动岛窗口引入 `desiredMainWindowSize` 与带 `0.45s` 收起防抖的 `applyMainWindowFrame`：待机/非悬停态从固定 `800×200` 收缩至紧贴胶囊尺寸（`ceil(max(capsuleWidth, 200)) + 24 × ceil(max(capsuleHeight, baseHeight))`），悬停或展开态即时扩至 `520×280`。
   - 补全 `window`、`lyricWindow`、`multiAppListWindow` 的真实 `orderOut(nil)` + `notchSpace.windows.remove(...)` 生命周期回收，`multiAppListWindow` 强制 `.darkAqua` 外观且隐藏时 `ignoresMouseEvents = true`。
   - 新增 `activeSpaceDidChangeNotification` 监听及即时 + `0.55s` 双阶段 `resyncVisiblePanelsOnSpaceTransition()`，仅对当前可见面板执行 `orderFrontRegardless()` 与 `notchSpace.delegate(panel)`。

## 验证结论
- **质量验证（构建与签名）**：
  - `bash build_app.sh`（使用 `/Applications/Xcode.app/Contents/Developer` 工具链）退出码 `0`，编译通过（`Build complete! (2.38秒)`）并重新打包 `TaiChi.app`。
  - `codesign --verify --deep --strict TaiChi.app` 退出码 `0`，输出 `CODESIGN_OK`。
  - 实测验证 `SLSSpaceAddWindowsAndRemoveFromSpaces`（macOS 27.2.1 `26B131`）可将窗口从桌面 Space 移出并保持 `onScreen=true` 且 `Spaces(0x7)=[]`。
- **交付状态**：已打包至本地 `TaiChi.app`（遵循 Playbook 未自动杀进程重启），待用户手动重启 `TaiChi.app` 并切换 Space 实测确认无白屏后标记 `completed` 并沉淀知识库。

## 回归修复：`NSPanel.isFloatingPanel = true` 重置窗口层级导致刘海下沉
- **现场现象与根因**：用户重启后切屏白屏已消失，但灵动岛主窗口下沉 33pt。实测 `CGWindowListCopyWindowInfo` 捕获 `id=10673` 窗口处于 `layer=3`、`bounds=(719, 33, 289, 32)`。原因是 `IslandManager.configureOverlayPanel(_:)` 先设置了 `panel.level = mainMenu + 3` (`27`)，随后又设置 `panel.isFloatingPanel = true`，AppKit 的 `isFloatingPanel = true` setter 会将 `level` 重置为 `.floating` (`3`)，导致窗口低于系统菜单栏（`layer=24`）而被下推至 `y=33`。
- **修复**：调整 `Sources/TaiChi/Island/IslandManager.swift` 中 `configureOverlayPanel(_:)` 属性顺序，将 `panel.level = NSWindow.Level(rawValue: Int(NSWindow.Level.mainMenu.rawValue) + 3)` 置于 `panel.isFloatingPanel = true` 之后（函数末尾）。
- **二次验证**：
  - `bash build_app.sh` 退出码 `0`（`Build complete! (2.58秒)`）。
  - `codesign --verify --deep --strict TaiChi.app` 退出码 `0`（`CODESIGN_OK`）。
  - 看板保持 `in_review`，待用户手动重启 `TaiChi.app` 验证刘海回归顶部物理刘海位置。

## 最终验收闭环
- **用户实测确认**：用户手动重启 `TaiChi.app` 后实测确认：切换 Space 时刘海下方不再闪现白屏，且灵动岛已稳稳回归屏幕最顶部物理刘海位置。
