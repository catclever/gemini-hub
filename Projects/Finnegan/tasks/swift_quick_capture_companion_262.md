---
id: swift_quick_capture_companion_262
title: 原生扩展(路线C)：macOS Swift 轻量全局速记浮窗与菜单栏伴侣
status: backlog
priority: medium
tags:
- architecture
- macos
- swift
- companion
- quick-capture
session: null
---

# 原生扩展(路线C)：macOS Swift 轻量全局速记浮窗与菜单栏伴侣

## 任务目标与背景
面向 macOS 极致原生速记体验的轻量 Swift 伴侣工具（路线 C · 原生轻壳，非主应用重写）：

### 背景与目标
保留 Finnegan 主应用（Wails + Svelte）的完整空间舞台与插件生态，同时针对 macOS 上 WKWebView 难以匹敌的系统级体验，构建一个极轻量的原生 Swift / AppKit 伴侣壳（独立或附属组件）：
- **全局速记浮窗**：类似 Raycast / Spotlight 的 `NSPanel` 非抢占式浮窗，支持全局快捷键秒呼、极低常驻内存与原生 `NSVisualEffectView` 系统级毛玻璃；
- **菜单栏常驻（MenuBarExtra / NSStatusItem）**：提供快速录入灵感/备忘/截图、查看后台同步或回声状态、一键唤起 Finnegan 主窗口；
- **系统原生能力桥接**：按需承载原生剪贴板图片嗅探、系统定位、全局热键等能力。

### 关键架构约束
- 不重写 Finnegan 主舞台，避免破坏跨平台与 `ui.js` 插件生态；
- 复用 Finnegan 现有 Go 后端本地 HTTP/Unix Socket IPC 或直接遵循 `<home>/Scattering/` Markdown + ULID Frontmatter 规范（由 GlobalWatcher 自动实时热感知并触发关键词提取与舞台挂载）；
- 纳入统一 `"Finnegan Self-Signed"` 签名与安装流程，避免 TCC 权限漂移。

### 建议前置与调研项
1. 确定伴侣与主应用的通信契约（本地 Unix Socket/HTTP API 优先，主应用未启动时支持直接按标准 Frontmatter 落盘兜底）；
2. 明确首版最小交互范围（纯文本 + 截图粘贴 + `:note`/`:diary` 前缀速记）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
