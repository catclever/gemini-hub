---
title: macOS 27+ 非刘海屏原生菜单栏极简收起器与刘海屏让位架构规范
description: 记录 macOS 27 MenuBarAgent / MenuBarOverflowComponent 在非刘海屏不收起的原因、Thaw
  3.0.0-alpha.15 系统替身冲突机制，以及 TaiChi 纯原生双 NSStatusItem 收起与刘海屏自动让位架构。
date: '2026-11-24'
---

# macOS 27+ 非刘海屏原生菜单栏极简收起器与刘海屏让位架构规范

## 1. 背景与机制分析 (`MenuBarAgent` vs `Thaw`)

1. **为什么 macOS 27 原生收起在非刘海屏全部铺开**：
   - `/System/Library/CoreServices/MenuBarAgent.app` 的 `MenuBarOverflowComponent` 基于 `屏幕宽度 - 左侧应用菜单 - exclusionArea（刘海区）` 计算右侧空间预算。
   - 在带刘海的内建屏上，`NSScreen.auxiliaryTopRightArea` 与 `safeAreaInsets.top` 将右侧可用宽度压缩，因而自动触发原生 `«` 折叠；
   - 在非刘海屏（例如外接 `1920×1080` 显示器 `2490W1`，`exclusionArea = nil`、`safeAreaInsets.top = 0`）上可用宽度超过 `1400pt`，系统判定空间充裕而全部铺开，且 `MenuBarAgent` 的 `DefaultsKVO` 无非刘海屏专用阈值参数。
2. **为什么 Thaw `3.0.0-alpha.15` 在 macOS 27 出现双图标与无法移动**：
   - **双图标**：Thaw 3.0 的 `SystemExtraStandIn` / `SystemExtraTakeoverCoordinator` 会为专注模式、输入法、Time Machine 等创建替身图标并尝试接管/隐藏系统原图标；当 `MenuBarAgent` 拒绝隐藏或恢复原图标时，就会出现一真一假两个图标。
   - **无法移动**：macOS 27 的 `NSSceneStatusItem` 不再暴露独立的 `layer=25` `CGWindow`，跨进程改写排序偏好与 `MenuBarAgent` 锚定规则或单应用多图标规则冲突时会弹回锁定。

---

## 2. 纯原生不与系统对抗的设计原则

`MenuBarCollapserManager.swift` 只使用 `TaiChi` 自有的两个原生 `NSStatusItem`（不截屏、不合成 `CGEvent` 拖拽、不做其他应用替身、不使用 `NSPanel` 遮罩）：
1. **`toggleItem` (`TaiChiMenuBarCollapseToggle`, `22pt`)**：SF Symbol `chevron.left`（收起态）/ `chevron.right`（展开态），左键切换、右键弹出配置菜单。
2. **`spacerItem` (`TaiChiMenuBarCollapseSpacer`)**：位于 `toggleItem` 左侧，用户通过系统原生 `⌘ + 拖动` 把需要隐藏的图标放到分隔线 `|` 左侧即可。
   - **展开态**：`12pt` 宽，显示淡色 `"|"` 分隔符；开启 `collapserAutoRehide` 时倒计时自动收回。
   - **收起态**：
     - `fullHide` 模式：`5000.0pt` 透明占位（实测 `MenuBarAgent` 将单 `NSStatusItem` 钳位至 `5000.0pt` 且保持 `isVisible = 1, activeState = 1`），干净推走左侧图标；
     - `virtualNotch` 模式：可调宽度（`300–1400pt`，默认 `750pt`），在外接屏模拟刘海排除宽以触发 macOS 27 原生 `«` 溢出折叠。

---

## 3. 刘海屏原生兼容（自动让位协议）

通过 `NSScreen.hasHardwareNotch`（`auxiliaryTopRightArea != nil || safeAreaInsets.top > 0`）判定显示器类型：
1. **纯刘海屏拓扑（如拔掉外接屏单用 MacBook）**：
   - 当 `collapserYieldToNotch == true` 且所有屏幕均带刘海时，隐藏 `toggleItem` 与 `spacerItem`（`isVisible = false`），注销鼠标监听，100% 交还给 macOS 27 原生 `«` 收起，零占用。
2. **混合双屏拓扑（刘海主屏 + 非刘海外接屏）**：
   - 通过 `didChangeScreenParametersNotification`、`didActivateApplicationNotification`、`activeSpaceDidChangeNotification` 及仅在混合双屏下启用的 `250ms` 节流鼠标事件（点击切屏或指针进入顶部 `40pt` 菜单栏带）追踪当前活跃屏：
   - **活跃屏带刘海**：立即设 `spacerItem.isVisible = false`（让位 `0pt`，`toggleItem` 降透明度至 `0.55` 提示待命），避免挤压刘海区破坏原生 `«` 收起；
   - **活跃屏无刘海**：恢复 `spacerItem.isVisible = true` 并应用收起/展开状态。
