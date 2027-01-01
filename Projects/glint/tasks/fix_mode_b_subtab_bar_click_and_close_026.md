---
id: fix_mode_b_subtab_bar_click_and_close_026
title: 修复 Mode B 顶栏子标签无法切换与关闭问题
status: completed
priority: high
tags:
- mode-b
- bugfix
- subtab
- appkit
session: conversation://5a670da8-7617-49cb-8054-5db257ce96b2
---

# 修复 Mode B 顶栏子标签无法切换与关闭问题

## 任务目标与背景
排查并修复 Mode B 顶栏多标签栏（ToolSubTabBarView）无法切回第一个标签、无法关闭第二个标签的问题。

## 根因定位
1. `ToolSubTabBarView` 位于 `.titled + .fullSizeContentView` 窗口顶部 28pt 标题栏区域内，且 `SubTabCloseButton`、`ToolSubTabPillView`、`ToolSubTabBarView`、`SubTabStripDocumentView` 均未覆写 `mouseDownCanMoveWindow = false`（普通非不透明 `NSView` 默认为 `true`），导致 AppKit 标题栏拖拽逻辑截获 `mouseDown` 并吞掉 `mouseUp`。
2. `ToolSubTabBarView.scrollView` 未设置 `automaticallyAdjustsContentInsets = false` 与 `contentInsets = NSEdgeInsetsZero`（该 `scrollView` 是仓库内唯一完全处于顶部 28pt 标题栏区的滚动视图）。
3. `SubTabCloseButton` 与 `ToolSubTabPillView` 未覆写 `hitTest(_:)` 与 `acceptsFirstMouse(for:)`，点击标题文字/关闭图标分别命中内部 `NSTextField`/`NSImageView` 子控件。

## 修复范围
- `Sources/Glint/ToolSubTabBarView.swift`：禁用 `scrollView.automaticallyAdjustsContentInsets` 并归零 `contentInsets`；为交互视图（`SubTabCloseButton`、`ToolSubTabPillView`）覆写 `mouseDownCanMoveWindow = false`、`acceptsFirstMouse(for:) = true` 与精准 `hitTest(_:)`；仅在空白拖拽区允许 `performDrag`。
- 验证 macOS 运行时 `NSWindow` 实际命中链（确认 `NSTitlebarContainerView` 不再吞掉点击），并跑通 `swift build`、`swift test` 及打包。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
