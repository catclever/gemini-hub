---
title: macOS 27 菜单栏前景应用宽度自适应与原生 « 点击联动规范
description: 记录通过 AX 测量前景应用菜单宽度与检测点击系统原生 « 自动消除空白隔离条的架构规范。
date: '2026-11-24'
---

# macOS 27 菜单栏前景应用宽度自适应与原生 `«` 点击联动规范

## 1. 问题背景
1. **短菜单前景应用左端漏图标**：在无刘海宽屏（如 `1920pt`）上，当切换到菜单很短的前景应用（如 Finder）时，固定占 `40%` 宽度（`768pt`）的隔离条右侧虽然触发了收起，但隔离条左端仍会露出空间盈余的图标。
2. **点击系统原生 `«` 展开出现大段空白**：由于隔离条本身也会被 `MenuBarAgent` 计入溢出区，用户习惯性地去点 macOS 27 原生 `«` 展开时，隔离条仍保持宽占位，导致界面出现大段空白。

---

## 2. 解决方案（纯原生 AX 感知，无进程对抗）

### 2.1 前景应用菜单宽度实时测算 (`measureFrontmostLeadingMenuWidth`)
- 前置校验 `AXIsProcessTrusted()`，取 `NSWorkspace.shared.frontmostApplication` 并设置 `AXUIElementSetMessagingTimeout(axApp, 0.05)`（50ms 超时上限，绝不阻塞主线程）；
- 读取 `kAXMenuBarAttribute -> kAXChildrenAttribute`，统计所有菜单项 `minX...maxX` 跨度并加 `24pt` 安全余量（钳位 `180...950pt`，失败回退 `380pt`）；
- 动态计算隔离条宽度：`desired = floor(screen.frame.width - leadingWidth - 300.0)`，并钳位在 `[650.0, floor(screen.frame.width * 0.72)]` 内——既彻底覆盖左端漏图标空隙，又稳妥低于屏幕总宽，避免被 `MenuBarAgent` 的 `RemoveOptionalTrailingItemsPass` 跳过。

### 2.2 点击原生 `«` 自动消隐空白 (`isNativeOverflowIndicator`)
- 全局监听 `.leftMouseDown`（仅在启用收起器且存在非刘海屏时注册）；
- 当非刘海屏处于收起态且点击落在顶部 `40pt` 菜单栏带内时，用主屏高度换算 Quartz 坐标 `(loc.x, primaryHeight - loc.y)` 调用 `AXUIElementCopyElementAtPosition`；
- 沿 `kAXParentAttribute` 向上遍历至多 4 层，校验所属进程为 `com.apple.MenuBarAgent` 且 `kAXIdentifierAttribute` 包含 `overflow-indicator`（或描述/标题匹配系统隐藏/显示菜单栏项目文案）；
- 命中即立刻将 `isCollapsed` 置 `false`，把隔离条缩回 `4pt`，使原生 `«` 展开时**零空白**并在倒计时后自动重新收起。
