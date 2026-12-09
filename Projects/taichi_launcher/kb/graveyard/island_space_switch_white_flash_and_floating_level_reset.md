---
title: macOS 27 灵动岛切屏闪现大白块与 NSPanel.isFloatingPanel 重置层级防坑记录
description: 记录 macOS 27 下灵动岛因 CGSAddWindowsToSpaces 双重 Space 挂载与大画布透明层回退导致切屏闪白块，以及
  isFloatingPanel = true 重置 level 导致刘海下沉 33pt 的根因与修复规范。
date: '2026-11-24'
---

# macOS 27 灵动岛切屏闪现大白块与 `isFloatingPanel` 层级重置防坑记录

## 1. 试图解决什么问题
1. 在 macOS 27.2.1 (26B131) 上，TaiChi 灵动岛主面板（`IslandManager.window`）及辅助面板需要常驻于物理刘海上方、跨所有 Space / 全屏桌面平滑显示，且切换 Space 时不得在刘海下方闪现透明/白色矩形底板；
2. 统一配置 `IslandManager` 全部 3 个 `NSPanel`（`window` / `lyricWindow` / `multiAppListWindow`）时，必须确保窗口层级稳固处于 `mainMenu + 3` (`27`)，不被系统菜单栏（`layer=24`）下推遮挡。

---

## 2. 失败的方案是什么

### 反模式 A：仅用 `CGSAddWindowsToSpaces` + 未初始化 `wantsLayer` 的固定 `800×200` 常驻 `orderFront` 面板
- **做法**：
  1. `CGSSpace.swift` 仅调用 `CGSAddWindowsToSpaces` 将面板加入私有 `CGSSpace(level: 2147483647)`，且为避免 Mission Control 切屏拉回而移除了 `.canJoinAllSpaces`；
  2. `IslandManager.window` 启动即固定 `800×200` 并 `orderFront(nil)`，从不调用 `orderOut(nil)`，隐藏仅靠 `alphaValue = 0.0`；
  3. 对 `AcceptingFirstMouseHostingView` 仅执行 `hostView.layer?.backgroundColor = NSColor.clear.cgColor`，未提前设置 `wantsLayer = true`（导致 `layer == nil` 空操作）；
  4. 3 个 `NSPanel` 均未配置 `hidesOnDeactivate = false`、`canHide = false`、`animationBehavior = .none`。
- **现象**：切换 Space 过渡动画期间，刘海下方出现约 `800×200` 大小的横向白屏/浅色矩形，动画落地约 350–500ms 后消失。

### 反模式 B：先设置 `panel.level = mainMenu + 3` (`27`)，后设置 `panel.isFloatingPanel = true`
- **做法**：在 `configureOverlayPanel(_:)` 中将 `panel.level = mainMenu + 3` 放在函数开头，紧接着设置 `panel.isFloatingPanel = true`。
- **现象**：重启后灵动岛整体下沉 `33pt`，卡在系统菜单栏正下方。实时 `CGWindowListCopyWindowInfo` 实测抓到窗口处于 `layer=3`、`bounds=(719, 33, 289, 32)`（正常应为 `layer=27`、`y=0`）。

---

## 3. 为什么失败

1. **双重 Space 挂载与切屏快照失真**：
   - `CGSAddWindowsToSpaces` 只做“追加”，不会将窗口从其诞生的普通桌面 Space（如 Space #1）中移出。实测 `SLSCopySpacesForWindows(..., 0x7, ...)` 显示窗口仍留在 `[4]` 中；当同时不带 `.canJoinAllSpaces` 时，WindowServer 在切屏动画帧仍按桌面 Space 窗口对其进行离屏快照合成。
   - 当 `NSHostingView` 未显式开启 `wantsLayer = true` 且 `layer?.isOpaque = false` 时，切屏重建/快照缓冲易短暂回退为不透明白色底板；而固定 `800×200` 且永不 `orderOut(nil)` 让整个刘海下方 `160pt` 区域都暴露在这一风险中。
2. **`NSPanel.isFloatingPanel` 的隐藏副作用**：
   - 在 AppKit 中，`NSPanel.isFloatingPanel = true` 的 setter 内部会**无条件将 `panel.level` 重置为 `NSWindow.Level.floating` (`3`)**。
   - 因为 `layer=3` 低于系统菜单栏（`layer=24`），WindowServer 会强制将面板顶部限制在菜单栏（`33pt`）之下，导致物理刘海区下沉错位。

---

## 4. 正确方案与绝对禁忌

1. **独占 SkyLight Space 托管（替代单纯 `CGSAddWindowsToSpaces`）**：
   - 动态解析 `/System/Library/PrivateFrameworks/SkyLight.framework/Versions/A/SkyLight` 中的 `SLSMainConnectionID` 与 `SLSSpaceAddWindowsAndRemoveFromSpaces`（mask `7`），在加入私有 `CGSSpace` 的同时原子移出全部常规桌面 Space（实测 `Spaces(0x7)=[]`、`onScreen=true`、`Spaces(0xFF)=[sid]`）。
2. **托管视图强制透明层 + 动态缩窗 + 真实 `orderOut(nil)`**：
   - 在 `AcceptingFirstMouseHostingView` 的 `init`、`viewDidMoveToWindow()`、`updateLayer()` 中强制锁定 `isOpaque = false`、`wantsLayer = true`、`layer?.isOpaque = false`、`layer?.backgroundColor = NSColor.clear.cgColor`。
   - `IslandManager.window` 在非悬停/非展开的待机态收缩至紧贴胶囊的尺寸，并在收起动画结束后（`0.45s` 防抖）回缩窗口；无媒体且非悬停/非展开时，以及 `lyricWindow`、`multiAppListWindow` 隐藏时，必须从 `notchSpace.windows` 移除并调用 `orderOut(nil)`。
   - 监听 `NSWorkspace.activeSpaceDidChangeNotification` 执行即时 + `0.55s` 防抖双阶段重同步，仅对当前可见面板执行 `orderFrontRegardless()` 与 `notchSpace.delegate(panel)`。
3. **绝对不要**在设置 `panel.level = mainMenu + 3` (`27`) 之后再调用 `panel.isFloatingPanel = true`：`panel.level` **必须**放在 `panel.isFloatingPanel = true` 之后设置。
4. **绝对不要**在 `IslandManager` 面板上重新加回 `.canJoinAllSpaces`（会触发 Mission Control 切屏拉回与鼠标瞬跳，违背 `0727f99` 修复）。
