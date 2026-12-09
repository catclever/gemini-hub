---
id: phase1_transient_peek_panel_003
title: 'Phase 1.2: Mode A 无边框电弧青瞬态窗与无痕 WebKit 交互闭环'
status: completed
priority: high
tags:
- phase1
- appkit
- webkit
session: null
---

# Phase 1.2: Mode A 无边框电弧青瞬态窗与无痕 WebKit 交互闭环

## 变更概述
实现 Mode A（Little Arc 瞬态预览窗）完整闭环，并完成启动稳定性、本地代理自动穿透与纯键盘跨空间 `Esc` 秒退打磨：
1. **窗口与视觉基座**：平级双层 `PeekSurfaceView`（根治 `addSubview` 互调栈溢出）、全屏辅助穿透 `.floating` 无标题栏 `PeekPanel`、`28pt` 极简无按钮毛玻璃顶栏与 `1.5pt` 电弧青进度条；
2. **`WKWebsiteDataStore.proxyConfigurations` 本地代理桥接（`ProxySettings`）**：解决 macOS 系统全局代理关闭时 `WKWebView` 独立网络进程忽略终端 `https_proxy` 导致 `github.com` 无法加载的问题，支持 `~/.config/glint/config.json`（`proxyUrl`）、环境变量（过滤 IDE 内部 `65050` RPC 代理）及 `127.0.0.1` 常用本地代理端口（`7898/7890/7897/6152/10808`）毫秒级自动探测，附带深色内联错误提示层；
3. **仅面板可见期生效的纯键盘全局 `Esc` 热键（`EscapeHotKeyMonitor`）**：基于零权限 `Carbon.HIToolbox.RegisterEventHotKey` 在面板弹出时注册 `Esc`、收起瞬间立即注销，即使焦点位于背后其他应用亦可一键 `Esc` 销毁悬浮窗且不抢夺当前活跃应用焦点。

## 验证结论
- **质量与功能验证**：
  1) `swift test` 退出码 `0`（Swift 6 零警告零错误，`Executed 24 tests, with 0 failures in 0.010s`，覆盖 `URLRouterTests` 10 项、`GlintThemeTests` 8 项、`ProxySettingsTests` 6 项）；
  2) 纯净 `launchd` 无环境变量模拟实测（`env -u http_proxy -u https_proxy ... Glint "https://github.com"`）+ `CGWindowListCopyWindowInfo([.optionOnScreenOnly])`：`ON_SCREEN_COUNT=1`（`960×720`）正常加载上屏。
- **交付与环境流向**：合并落盘至 `/Users/kael/Projects/glint` 并组装签名注册产物 `/Users/kael/Projects/glint/build/Glint.app`。
