---
id: mac_kavita_webkit_shell_009
title: AiEbookApp 重构：WKWebView 内嵌 Kavita 阅读壳与 rclone 书库管理双模式
status: backlog
priority: medium
tags:
- mac
- swift
- webkit
- kavita
session: null
---

### 目标
将 `AiEbookApp` 重构为“Kavita WebKit 阅读壳 + 本地 rclone 书库管理与 EPUB 处理”双模式原生 Mac 应用。

### 前置依赖
- `pve_kavita_mount_and_deploy`（提供可访问的 Kavita 服务地址）
- `mac_aiebook_env_fix_and_slimming`（移除旧版内嵌 `foliate-js` 后的干净工程底座）

### 关键技术要点（参考 `kb/architecture_v2_pve_kavita.md`）
- 新增可配置的 Kavita 服务地址与 API Key 设置项（`@AppStorage`），使用 `WKWebView` 加载 PVE Kavita Web UI，配置持久化 `WKWebsiteDataStore` 保持登录态。
- 支持沉浸无标题栏窗口与自定义 CSS 注入（`WKUserScript`）微调 Kavita 网页顶部留白/视觉风格。
- 保留侧边导航/模式切换：一键在“Kavita 阅读”与“本地 `rclone` 书库管理 / EPUB 流水线工具 / AI 脚本工作台”之间切换；EPUB 工具写回原文件后提供快捷触发 Kavita 扫盘按钮（调用 Kavita REST API）。

### 验收标准
1. `AiEbookApp` 可稳定打开 PVE 上的 Kavita，重启 App 后无需重复登录。
2. 书库管理模式正常挂载本地 `rclone` 的 `CyberData/books` 目录并运行 EPUB 工具。
3. `swift build` 编译通过并完成实机打开验证。
