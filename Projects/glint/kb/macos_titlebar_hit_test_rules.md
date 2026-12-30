---
title: macOS 27.2.1 标题栏区自定义控件命中与事件投递规范
description: macOS 27.2.1 下 .titled + .fullSizeContentView 顶部 32pt 标题栏排除区内自定义 NSView
  与 NSScrollView 的命中测试与点击事件投递规范。
date: '2026-12-30'
domain: ui-appkit
---

## 背景
在 macOS 27.2.1 (Build 26B131) 下，Glint Mode B（`ToolWindowPanel`）使用 `.titled + .fullSizeContentView`、`titleVisibility = .hidden`、`titlebarAppearsTransparent = true`、`isMovable = true`、`isMovableByWindowBackground = false`。顶栏 `ToolSubTabBarView` 高度为 `28pt`，完全落在 AppKit `contentLayoutRect` 留出的 `32pt` 标题栏排除区内，导致用户无法切回第一标签也无法关闭第二标签。

## 实测确认的四个叠加根因
1. **`NSScrollView.automaticallyAdjustsContentInsets = true`（标题栏内边距吞噬命中）**：AppKit 自动为顶部 `28pt` `NSScrollView` 施加 `contentInsets.top = 32.0`、`contentView.contentInsets = (top: 32.0, bottom: 4.0)`，导致 `NSThemeFrame.hitTest(_:)` 对栏内所有点位均在 `NSScrollView` 处截断，点击全部落入 `performDrag`。
2. **`hasHorizontalScroller = true`（legacy 滚动条压扁高度）**：即便显式设置 `scrollerStyle = .overlay`，macOS 27.2.1 在内容溢出时仍可能退化为 `.legacy` 并占用 `17pt` 垂直高度，把 `28pt` 标签栏压成 `11pt`。
3. **macOS 27.2.1 标题栏事件投递门槛（`mouseDownCanMoveWindow` + `acceptsFirstResponder`）**：在 `window.isMovable == true` 且点击落在顶部 `32pt` 标题栏排除区内时，仅设置 `mouseDownCanMoveWindow = false` 仍会被 `NSWindow.sendEvent(_:)` 静默丢弃 `leftMouseDown`/`leftMouseUp`（`down=0, up=0`）；**必须同时满足 `acceptsFirstResponder == true`** 才能正常收到点击事件。
4. **缺少 `hitTest(_:)` 与 `acceptsFirstMouse(for:)`**：点击标题文字/关闭图标会命中内部 `NSTextField`/`NSImageView` 子控件。

## 规范写法（`ToolSubTabBarView` 已落地）
- `NSScrollView` 位于顶部标题栏区域时必须显式设置：
  - `automaticallyAdjustsContentInsets = false`
  - `contentInsets = NSEdgeInsetsZero`
  - `scrollerInsets = NSEdgeInsetsZero`
  - `hasHorizontalScroller = false`（保留触控板/滚轮横向滚动与 `scrollToVisible(_:)`）
- 位于 `.titled + .fullSizeContentView` 顶部 `32pt` 区域内的自定义交互 `NSView` 必须同时覆写：
  - `override var mouseDownCanMoveWindow: Bool { false }`
  - `override var acceptsFirstResponder: Bool { true }`（可配 `override var focusRingType: NSFocusRingType { .none }`）
  - `override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }`
  - 精准 `hitTest(_:)`（避免内部 `NSTextField`/`NSImageView` 截获）
  - `isPressed` 状态保护 `mouseUp(with:)`，防止越界抬起误触发。
- 空白可拖拽区域（如 `SubTabStripDocumentView`、`ToolSubTabBarView`）保留默认 `mouseDownCanMoveWindow == true` 与 `window?.performDrag(with: event)`。

## 待排查的同类视图
- `PeekHeaderView.swift`：`PeekHeaderDomainRegionView`、`PeekStatusBadgeView`
- `OAuthPopupController.swift`：`OAuthHeaderCloseButton`
这些视图同样是位于 `28pt` 顶栏的纯 `NSView` 子类，未覆写 `mouseDownCanMoveWindow` / `acceptsFirstResponder` / `acceptsFirstMouse(for:)`。
