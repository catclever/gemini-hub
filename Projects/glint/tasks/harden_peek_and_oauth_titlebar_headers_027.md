---
id: harden_peek_and_oauth_titlebar_headers_027
title: 加固 Mode A 与 OAuth 弹窗顶栏标题栏区点击投递
status: completed
priority: high
tags:
- macos-27
- appkit
- titlebar
- bugfix
session: conversation://5a670da8-7617-49cb-8054-5db257ce96b2
---

# 加固 Mode A 与 OAuth 弹窗顶栏标题栏区点击投递

## 任务目标与背景
在 macOS 27.2.1 下对 PeekHeaderView 与 OAuthPopupController 顶部 28pt 标题栏区域内的自定义交互 NSView 执行相同的命中与事件投递加固，随后与 task 025、task 026 一起打包安装 `/Applications/Glint.app` 并提交 Git。

## 加固范围
- `Sources/Glint/PeekHeaderView.swift`：`PeekHeaderDomainRegionView`、`PeekStatusBadgeView` 及顶栏内其他自定义交互控件（检查 `NSButton` 与空白拖拽区）。
- `Sources/Glint/OAuthPopupController.swift`：`OAuthHeaderCloseButton` 及顶栏内其他自定义交互控件。
- 复用 `kb/macos_titlebar_hit_test_rules.md` 规范：对位于顶部 32pt 标题栏排除区内的自定义交互 `NSView` 覆写 `mouseDownCanMoveWindow = false`、`acceptsFirstResponder = true`（`focusRingType = .none`）、`acceptsFirstMouse(for:) = true`、精准 `hitTest(_:)` 与 `isPressed` 防误触保护。
- 使用 AppKit 探针验证修复前后行为，并通过 `swift build` + `swift test` 后打包安装及提交。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
